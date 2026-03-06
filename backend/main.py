import json
from agents.planner import planner
from agents.test_generator import test_generator
from agents.code_generator import coder
from agents.explainer import explainer
from agents.reviewer import review_code

def ask(a, m): return a.generate_reply(messages=[{"role":"user","content":m}])

def main():
    p = input("Enter the problem:\n")

    print("\n--- PLANNER ---\n")
    plan = ask(planner, p); print(plan)

    print("\n--- TEST GENERATOR ---\n")
    tests = ask(test_generator, f"{p}\n\n{plan}"); print(tests)
    tests_json = json.loads(tests)

    code = ""
    while True:

        print("\n--- CODE GENERATOR ---\n")
        code = ask(coder, f"{p}\n\n{plan}\n\n{tests}\n\n{code}")
        print(code)

        print("\n--- REVIEWER ---\n")
        r = review_code(code, tests_json); print(r)

        if "PASS" in r: break

        code = f"{code}\n\nFix using reviewer feedback:\n{r}"

    print("\n--- EXPLAINER ---\n")
    print(ask(explainer, f"{p}\n\n{plan}\n\n{code}"))

if __name__ == "__main__":
    main()