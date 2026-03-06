import os, subprocess, tempfile
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1"
)

def run_code(code, inp):
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".py", mode="w") as f:
            f.write(code)
            path = f.name

        p = subprocess.run(
            ["python", path],
            input=inp,
            text=True,
            capture_output=True,
            timeout=5
        )

        return p.stdout.strip() if p.returncode == 0 else f"ERROR: {p.stderr.strip()}"

    except subprocess.TimeoutExpired:
        return "ERROR: Timeout"
    except Exception as e:
        return f"ERROR: {e}"


def review_code(code: str, tests: list):

    if not code:
        return "FAIL: Code generator returned empty output."

    if not tests:
        return "FAIL: Test generator returned no tests."

    execution_log = []

    for t in tests:
        actual = run_code(code, t["input"])
        execution_log.append({
            "input": t["input"],
            "expected": str(t["expected"]).strip(),
            "actual": actual
        })

    prompt = f"""
You are a strict code reviewer.

Execution Results:
{execution_log}

Rules:
- If ALL tests match → output exactly: PASS
- If ANY test fails → output FAIL and briefly explain which tests failed
- No extra text
"""

    try:
        r = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[{"role": "user", "content": prompt}]
        )

        out = r.choices[0].message.content
        return out.strip() if out else "FAIL: Reviewer returned empty response."

    except Exception as e:
        return f"FAIL: Reviewer crashed: {e}"