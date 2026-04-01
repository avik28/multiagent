import json
from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

from agents.planner import planner
from agents.test_generator import test_generator
from agents.code_generator import coder
from agents.explainer import explainer
from agents.reviewer import review_code
# 🔥 NEW: vector DB
from vector_store import find_similar, store


app = FastAPI()

# ---------- CORS CONFIG ----------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------- REQUEST MODEL ----------
class ProblemRequest(BaseModel):
    problem: str
    language: str


# ---------- LOGGER ----------
def log(msg):
    print(msg, flush=True)


# ---------- AGENT CALL ----------
def ask(agent, message):
    return agent.generate_reply(
        messages=[{"role": "user", "content": message}]
    )


# ---------- WORKFLOW ----------
def run_workflow(problem, language):

    language = language.lower().strip()
    problem = problem.strip().lower()

    log("\n==============================")
    log(" NEW REQUEST RECEIVED ")
    log("==============================")
    log(f"Problem:\n{problem}")
    log(f"Language: {language}\n")

    # 🔥 -------- VECTOR DB CHECK --------
    log("Checking vector DB for similar problems...")

    existing = find_similar(problem)

    if existing and existing["score"] > 0.8:
        log(f"🔥 CACHE HIT (score={existing['score']}) — skipping agents")

        return {
            "plan": existing["meta"]["plan"],
            "tests": existing["meta"]["tests"],
            "code": existing["meta"]["code"],
            "explanation": existing["meta"]["explanation"],
            "cached": True
        }

    log("No similar problem found. Running full workflow...\n")

    # -------- PLANNER --------
    log("Running PLANNER...")
    plan = ask(planner, problem)

    log("\n--- PLAN ---")
    log(plan)

    # -------- TEST GENERATOR --------
    log("\nRunning TEST GENERATOR...")
    tests = ask(test_generator, f"{problem}\n\n{plan}")

    log("\n--- GENERATED TESTS ---")
    log(tests)

    try:
        tests_json = json.loads(tests)
    except Exception:
        log("Test generator did not return valid JSON.")
        raise ValueError("Test generator output must be valid JSON")

    # -------- CODE LOOP --------
    code = ""
    iteration = 1

    while True:

        log(f"\nRunning CODE GENERATOR (Iteration {iteration})")

        code = ask(
            coder,
            f"""
Solve the problem using {language}.

Problem:
{problem}

Plan:
{plan}

Test Cases:
{tests}

Previous Code (if any):
{code}

IMPORTANT:
- Output ONLY code
- No explanations
"""
        )

        log("\n--- GENERATED CODE ---")
        log(code)

        log("\nRunning REVIEWER...")
        review = review_code(code, tests_json, lang=language)

        log("\n--- REVIEW RESULT ---")
        log(review)

        if "PASS" in review:
            log("\nCode PASSED all tests")
            break

        log("\nCode FAILED — applying reviewer feedback\n")

        code = f"{code}\n\nFix using this feedback:\n{review}"
        iteration += 1

        # Safety break
        if iteration > 5:
            log("Max iterations reached. Stopping.")
            break

    # -------- EXPLAINER --------
    log("\nRunning EXPLAINER...")
    explanation = ask(
        explainer,
        f"""
Explain this solution clearly.

Problem:
{problem}

Code:
{code}
"""
    )

    log("\n--- EXPLANATION ---")
    log(explanation)

    log("\nWORKFLOW COMPLETE\n")

    # 🔥 -------- STORE IN VECTOR DB --------
    try:
        store(problem, plan, tests, code, explanation)
        log("Stored result in vector DB ✅")
    except Exception as e:
        log(f"Vector DB store failed: {str(e)}")

    return {
        "plan": plan,
        "tests": tests,
        "code": code,
        "explanation": explanation,
        "cached": False
    }


# ---------- API ROUTES ----------

@app.get("/")
def root():
    return {"message": "Multi-Agent Code Generator API Running"}


@app.post("/generate")
def generate_solution(req: ProblemRequest):

    log("\nAPI CALL RECEIVED -> /generate")

    result = run_workflow(req.problem, req.language)

    log("\nSending response back to client\n")

    return result