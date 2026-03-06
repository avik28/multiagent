import json
from autogen import UserProxyAgent, GroupChat, GroupChatManager

from agents.planner import planner
from agents.test_generator import test_generator
from agents.code_generator import coder
from agents.explainer import explainer
from agents.reviewer import review_code


def reviewer_tool(code: str, tests: str):
    """
    Wrapper so agents can call the reviewer tool.
    """
    try:
        parsed_tests = json.loads(tests)
    except:
        return "FAIL: Could not parse tests."

    return review_code(code, parsed_tests)


def main():

    problem = input("Enter the problem:\n")

    user = UserProxyAgent(
        name="user",
        human_input_mode="NEVER"
    )

    # Tool agent that exposes review_code
    reviewer_agent = UserProxyAgent(
        name="reviewer",
        human_input_mode="NEVER",
        function_map={
            "review_code": reviewer_tool
        }
    )

    agents = [
        user,
        planner,
        test_generator,
        coder,
        reviewer_agent,
        explainer
    ]

    groupchat = GroupChat(
        agents=agents,
        messages=[],
        max_round=20
    )

    manager = GroupChatManager(
        groupchat=groupchat,
        llm_config=planner.llm_config
    )

    user.initiate_chat(
        manager,
        message=f"""
Solve the following programming problem collaboratively.

Agents available:
- planner → create optimal algorithm
- test_generator → generate test cases
- coder → write Python implementation
- reviewer → run tests using review_code tool
- explainer → explain final working code

Workflow guideline:
1. planner creates the plan.
2. test_generator generates tests.
3. coder writes code.
4. reviewer runs review_code(code, tests).
5. If FAIL → coder fixes code using feedback.
6. If PASS → explainer explains the solution and end.

Problem:
{problem}
"""
    )


if __name__ == "__main__":
    main()