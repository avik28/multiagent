import subprocess, tempfile, os
from openai import OpenAI
from config.llm_config import llm_config

cfg = llm_config["config_list"][0]
client = OpenAI(api_key=cfg["api_key"], base_url=cfg["base_url"])

def run_code(code, inp):
    code = code.replace("```python","").replace("```","")

    f = tempfile.NamedTemporaryFile(delete=False, suffix=".py", mode="w")
    f.write(code); f.close()

    try:
        p = subprocess.run(
            ["python3", f.name],
            input=inp,
            text=True,
            capture_output=True,
            timeout=5
        )

        if p.returncode != 0:
            out = f"ERROR: {p.stderr.strip()}"
        else:
            out = p.stdout.strip()

    except subprocess.TimeoutExpired:
        out = "ERROR: Timeout"
    except Exception as e:
        out = f"ERROR: {str(e)}"

    os.remove(f.name)
    return out


def review_code(code, tests):

    log=[]
    for t in tests:
        actual = run_code(code, t["input"])

        entry = {
            "input": t["input"],
            "expected": str(t["expected"]).strip(),
            "actual": actual
        }

        log.append(entry)

        # DEBUG OUTPUT
        print("\nTEST CASE")
        print("INPUT:", entry["input"])
        print("EXPECTED:", entry["expected"])
        print("ACTUAL:", entry["actual"])

    r = client.chat.completions.create(
        model=cfg["model"],
        messages=[{
            "role":"user",
            "content":f"""
You are a strict code reviewer.

Execution Results:
{log}

Rules:
- If ALL tests match output exactly: PASS
- Otherwise output FAIL and briefly explain failures
- No extra text
"""
        }],
        temperature=0
    )

    return r.choices[0].message.content.strip()
if __name__ == "__main__":

    sample_code = """
n = int(input())
print(n * 2)
"""

    sample_tests = [
        {"input": "3", "expected": "6"},
        {"input": "10", "expected": "20"}
    ]

    result = review_code(sample_code, sample_tests)

    print("\nFINAL REVIEW RESULT:")
    print(result)