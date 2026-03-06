import os
import subprocess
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

    for test in tests:

        try:
            process = subprocess.run(
                [
                    "docker",
                    "run",
                    "--rm",
                    "-i",
                    "--network=none",
                    "--memory=128m",
                    "--cpus=0.5",
                    "code-runner"
                ],
                input=code + "\n" + test["input"],
                text=True,
                capture_output=True,
                timeout=5
            )

            stdout = process.stdout.strip()
            stderr = process.stderr.strip()

            if process.returncode != 0:
                actual_output = f"ERROR: {stderr}"
            else:
                actual_output = stdout

        except subprocess.TimeoutExpired:
            actual_output = "ERROR: Timeout"

        except Exception as e:
            actual_output = f"ERROR: {str(e)}"

        execution_log.append({
            "input": test["input"],
            "expected": str(test["expected"]).strip(),
            "actual": actual_output
        })

    prompt = f"""
You are a strict code reviewer.

Execution Results:
{execution_log}

Rules:
- Compare expected vs actual output carefully.
- If ALL tests match → output exactly: PASS
- If ANY test fails → output FAIL and briefly explain which tests failed.
- Do not add unnecessary text.
"""

    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[{"role": "user", "content": prompt}]
        )

        content = response.choices[0].message.content

        if not content:
            return "FAIL: Reviewer returned empty response."

        return content.strip()

    except Exception as e:
        return f"FAIL: Reviewer crashed: {str(e)}"