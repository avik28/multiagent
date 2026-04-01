import subprocess, os, uuid
from openai import OpenAI
from config.llm_config import llm_config

cfg = llm_config["config_list"][0]
client = OpenAI(api_key=cfg["api_key"], base_url=cfg["base_url"])


def run_code(code, inp, lang="python"):
    code = code.strip()

    # Remove markdown wrappers
    code = code.replace("```python", "").replace("```java", "") \
               .replace("```cpp", "").replace("```csharp", "") \
               .replace("```", "")

    unique_id = str(uuid.uuid4())

    try:
        if lang == "python":
            filename = f"{unique_id}.py"
            with open(filename, "w") as f:
                f.write(code)

            cmd = ["python3", filename]

        elif lang == "cpp":
            filename = f"{unique_id}.cpp"
            exe_file = f"{unique_id}.out"

            with open(filename, "w") as f:
                f.write(code)

            compile_proc = subprocess.run(
                ["g++", filename, "-o", exe_file],
                capture_output=True,
                text=True
            )

            if compile_proc.returncode != 0:
                return f"ERROR: {compile_proc.stderr.strip()}"

            cmd = [f"./{exe_file}"]

        elif lang == "java":
            classname = f"Main{unique_id.replace('-', '')[:8]}"
            filename = f"{classname}.java"

            # Replace ONLY if Main exists
            if "class Main" in code:
                code = code.replace("class Main", f"class {classname}")

            with open(filename, "w") as f:
                f.write(code)

            compile_proc = subprocess.run(
                ["javac", filename],
                capture_output=True,
                text=True
            )

            if compile_proc.returncode != 0:
                return f"ERROR: {compile_proc.stderr.strip()}"

            cmd = ["java", classname]

        elif lang == "csharp":
            filename = f"{unique_id}.cs"
            exe_file = f"{unique_id}.exe"

            with open(filename, "w") as f:
                f.write(code)

            compile_proc = subprocess.run(
                ["mcs", filename, "-out:" + exe_file],
                capture_output=True,
                text=True
            )

            if compile_proc.returncode != 0:
                return f"ERROR: {compile_proc.stderr.strip()}"

            cmd = ["mono", exe_file]

        else:
            return "ERROR: Unsupported language"

        p = subprocess.run(
            cmd,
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

    finally:
        # Cleanup only related files
        for f in os.listdir():
            if unique_id in f or f.endswith(".class"):
                try:
                    os.remove(f)
                except:
                    pass

    return out


def review_code(code, tests, lang="python"):
    log = []

    for t in tests:
        actual = run_code(code, t["input"], lang)

        entry = {
            "input": t["input"],
            "expected": str(t["expected"]).strip(),
            "actual": actual
        }

        log.append(entry)

        print("\nTEST CASE")
        print("INPUT:", entry["input"])
        print("EXPECTED:", entry["expected"])
        print("ACTUAL:", entry["actual"])

    r = client.chat.completions.create(
        model=cfg["model"],
        messages=[{
            "role": "user",
            "content": f"""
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