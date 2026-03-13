import json
from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

from agents.planner import planner
from agents.test_generator import test_generator
from agents.code_generator import coder
from agents.explainer import explainer
from agents.reviewer import review_code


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


# ---------- LOGGER ----------
def log(msg):
    print(msg, flush=True)


# ---------- AGENT CALL ----------
def ask(agent, message):
    return agent.generate_reply(
        messages=[{"role": "user", "content": message}]
    )


# ---------- WORKFLOW ----------
def run_workflow(problem):

    log("\n==============================")
    log(" NEW REQUEST RECEIVED ")
    log("==============================")
    log(f"Problem:\n{problem}\n")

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
            f"{problem}\n\n{plan}\n\n{tests}\n\n{code}"
        )

        log("\n--- GENERATED CODE ---")
        log(code)

        log("\nRunning REVIEWER...")
        review = review_code(code, tests_json)

        log("\n--- REVIEW RESULT ---")
        log(review)

        if "PASS" in review:
            log("\nCode PASSED all tests")
            break

        log("\nCode FAILED — applying reviewer feedback\n")

        code = f"{code}\n\nFix using reviewer feedback:\n{review}"
        iteration += 1

    # -------- EXPLAINER --------
    log("\nRunning EXPLAINER...")
    explanation = ask(
        explainer,
        f"{problem}\n\n{plan}\n\n{code}"
    )

    log("\n--- EXPLANATION ---")
    log(explanation)

    log("\nWORKFLOW COMPLETE\n")

    return {
        "plan": plan,
        "tests": tests,
        "code": code,
        "explanation": explanation
    }


# ---------- API ROUTES ----------

@app.get("/")
def root():
    return {"message": "Multi-Agent Code Generator API Running"}


@app.post("/generate")
def generate_solution(req: ProblemRequest):

    log("\nAPI CALL RECEIVED -> /generate")

    result = run_workflow(req.problem)

    log("\nSending response back to client\n")

    return result