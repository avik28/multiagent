import json
from autogen import UserProxyAgent

from agents.planner import planner
from agents.test_generator import test_generator
from agents.code_generator import coder
from agents.reviewer import review_code
from agents.explainer import explainer


def main():

    problem = input("Enter the problem:\n")

    user = UserProxyAgent(
        name="user",
        human_input_mode="NEVER",
        max_consecutive_auto_reply=1
    )

    max_attempts = 5
    attempt = 1

    while attempt <= max_attempts:

        print(f"\n========== ATTEMPT {attempt} ==========")

        # -------- Planner --------
        print("\n--- Planner ---")

        plan_chat = user.initiate_chat(
            planner,
            message=problem,
            max_turns=1
        )

        plan = plan_chat.summary
        print(plan)

        # -------- Test Generator --------
        print("\n--- Test Generator ---")

        test_chat = user.initiate_chat(
            test_generator,
            message=f"""
Problem:
{problem}

Plan:
{plan}
""",
            max_turns=1
        )

        tests_text = test_chat.summary
        print(tests_text)

        try:
            tests = json.loads(tests_text)
        except Exception:
            print("Test parsing failed. Retrying...")
            attempt += 1
            continue

        # -------- Code Generator --------
        print("\n--- Code Generator ---")

        code_chat = user.initiate_chat(
            coder,
            message=f"""
Problem:
{problem}

Plan:
{plan}
""",
            max_turns=1
        )

        code = code_chat.summary
        print(code)

        # -------- Reviewer --------
        print("\n--- Reviewer ---")

        review_result = review_code(code, tests)
        print(review_result)

        # -------- PASS condition --------
        if "PASS" in review_result.upper():

            print("\nSolution passed tests!")

            print("\n--- Explainer ---")

            explain_chat = user.initiate_chat(
                explainer,
                message=f"""
Result:
{review_result}

Code:
{code}
""",
                max_turns=1
            )

            explanation = explain_chat.summary
            print(explanation)

            return

        else:
            print("\nSolution failed. Retrying...\n")
            attempt += 1

    print("\n❌ Not working for now. Please try again later.")


if __name__ == "__main__":
    main()