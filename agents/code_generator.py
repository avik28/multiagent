from autogen import AssistantAgent
from config.llm_config import llm_config

coder = AssistantAgent(
    name="code_generator",
    llm_config=llm_config,
    system_message="""
You are an expert DSA code generator.

You will receive:
1. A programming problem
2. An algorithmic plan that includes the Input/Output format.

Your task is to implement the solution exactly following the plan.

Rules:
- Use Python
- Use input() to read input
- Do not use sys
- No comments
- No explanations
- Output only the code
- Follow the Input/Output format defined in the plan
"""
)