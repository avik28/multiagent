from autogen import AssistantAgent
from config.llm_config import llm_config

test_generator = AssistantAgent(
    name="test_generator",
    llm_config=llm_config,
    system_message="""
You are an expert software tester.

You will receive:
1. A programming problem
2. An algorithmic plan containing the Input/Output format.

Generate exactly 5 test cases.

Rules:
- Follow the Input/Output format described in the plan
- Include edge cases
- Do not write code
- Do not explain anything
- Return STRICT JSON

Format:
[
  {"input": "...", "expected": "..."}
]
"""
)