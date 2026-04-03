import json
from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

from agents.planner import planner
from agents.test_generator import test_generator
from agents.code_generator import coder
from agents.explainer import explainer
from agents.reviewer import review_code

from vector_store import find_similar, store


app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ProblemRequest(BaseModel):
    problem: str
    language: str


def log(msg):
    print(msg, flush=True)


def ask(agent, message):
    return agent.generate_reply(
        messages=[{"role": "user", "content": message}]
    )


# 🔥 STRICT LANGUAGE ENFORCER
def enforce_language(code, language):
    return ask(
        coder,
        f"""
Rewrite this code STRICTLY in {language}.

RULES:
- Output MUST be valid {language}
- Include full runnable structure (main/class if needed)
- NO syntax from other languages
- NO explanations

Code:
{code}
"""
    )


# 🔥 SMART COMPARISON (STRUCTURED)
def compare_plans(plan1, plan2):
    result = ask(
        coder,
        f"""
Compare these two plans deeply.

Plan A:
{plan1}

Plan B:
{plan2}

Analyze:

1. Algorithm used
2. Control flow
3. Constraints handled
4. Output goal

Return JSON ONLY:
{{
  "same_algorithm": true/false,
  "same_logic": true/false,
  "same_constraints": true/false,
  "same_output": true/false
}}
"""
    )

    try:
        data = json.loads(result)
    except:
        return "DIFFERENT"

    if all(data.values()):
        return "SAME"

    if data["same_algorithm"]:
        return "SIMILAR"

    return "DIFFERENT"


# ---------- WORKFLOW ----------
def run_workflow(problem, language):

    language = language.lower().strip()
    problem = problem.strip()

    log("\n==============================")
    log(" NEW REQUEST RECEIVED ")
    log("==============================")
    log(f"Problem:\n{problem}")
    log(f"Language: {language}\n")

    # -------- PLAN --------
    log("Running PLANNER...")
    plan = ask(planner, problem)

    log("\n--- PLAN ---")
    log(plan)

    # -------- RETRIEVAL --------
    log("\nChecking memory...")

    try:
        existing = find_similar(plan)
    except Exception as e:
        log(f"Vector search failed: {str(e)}")
        existing = None

    if existing:
        log(f"Candidate found (score={existing['score']})")

        decision = compare_plans(existing["plan"], plan)
        log(f"LLM Decision: {decision}")

        # -------- SAME --------
        if decision == "SAME":

            log("Same logic → enforcing language")

            code = existing["code"]

            if existing["language"] != language:
                code = enforce_language(code, language)

            return {
                "plan": existing["plan"],
                "tests": existing["tests"],
                "code": code,
                "explanation": existing["explanation"],
                "cached": True
            }

        # -------- SIMILAR --------
        elif decision == "SIMILAR":
            log("Similar → adapting with STRICT language")

            base_code = existing["code"]

            # 🔥 ALWAYS FIX LANGUAGE FIRST
            if existing["language"] != language:
                log("Converting base code FIRST")
                base_code = enforce_language(base_code, language)

            adapted = ask(
                coder,
                f"""
Modify this code to solve the new problem.

STRICT RULES:
- Code MUST remain in {language}
- Follow input/output EXACTLY
- Do NOT change language

Existing Plan:
{existing['plan']}

New Plan:
{plan}

Code:
{base_code}
"""
            )

            # 🔥 FINAL SAFETY PASS
            adapted = enforce_language(adapted, language)

            return {
                "plan": plan,
                "tests": "Adapted",
                "code": adapted,
                "explanation": "Adapted from similar solution",
                "cached": True
            }

        else:
            log("Different → full pipeline")

    else:
        log("No candidate → full pipeline")

    # -------- FULL PIPELINE --------
    log("Running TEST GENERATOR...")
    tests = ask(test_generator, f"{problem}\n\n{plan}")

    try:
        tests_json = json.loads(tests)
    except:
        raise ValueError("Invalid test JSON")

    code = ""
    iteration = 1

    while True:

        log(f"\nRunning CODE GENERATOR ({iteration})")

        code = ask(
            coder,
            f"""
Solve the problem using {language}.

STRICT RULES:
- Output MUST be valid {language}
- Include full runnable structure
- Follow input/output EXACTLY

Problem:
{problem}

Plan:
{plan}

Test Cases:
{tests}

Previous Code:
{code}
"""
        )

        review = review_code(code, tests_json, lang=language)

        if "PASS" in review:
            log("Code PASSED")
            break

        code = f"{code}\n\nFix:\n{review}"
        iteration += 1

        if iteration > 5:
            break

    explanation = ask(
        explainer,
        f"""
Explain this solution.

Problem:
{problem}

Code:
{code}
"""
    )

    try:
        store(problem, plan, tests, code, explanation, language)
        log("Stored ✅")
    except Exception as e:
        log(f"Store failed: {str(e)}")

    return {
        "plan": plan,
        "tests": tests,
        "code": code,
        "explanation": explanation,
        "cached": False
    }


# ---------- API ----------
@app.get("/")
def root():
    return {"message": "API running"}


@app.post("/generate")
def generate_solution(req: ProblemRequest):
    log("\nAPI CALL -> /generate")

    result = run_workflow(req.problem, req.language)

    log("\nResponse sent\n")
    return result
