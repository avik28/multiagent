import os
import subprocess
import tempfile
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1"
)


def review_code(code: str, tests: list):

    if not code:
        return "FAIL: Code generator returned empty output."

    if not tests:
        return "FAIL: Test generator returned no tests."

    execution_log = []

    with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False) as f:
        f.write(code)
        filename = f.name

    for test in tests:

        try:
            process = subprocess.run(
                ["python", filename],
                input=test["input"],
                text=True,
                capture_output=True,
                timeout=5
            )

            actual_output = process.stdout.strip()

        except Exception as e:
            actual_output = f"ERROR: {str(e)}"

        execution_log.append({
            "input": test["input"],
            "expected": test["expected"],
            "actual": actual_output
        })

    prompt = f"""
You are a strict code reviewer.

Given execution results, determine whether the implementation is correct.

Execution Results:
{execution_log}

Rules:
- Compare expected vs actual output carefully.
- If ALL tests match → output exactly: PASS
- If ANY test fails → output FAIL and briefly explain which tests failed.
- Do not add unnecessary text.
"""

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {"role": "user", "content": prompt}
        ]
    )

    content = response.choices[0].message.content

    if content is None:
        return "FAIL: Reviewer returned empty response."

    return content