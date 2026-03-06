from autogen import AssistantAgent
from config.llm_config import llm_config

explainer = AssistantAgent(
    name="explainer",
    llm_config=llm_config,
    system_message="""
You are a code explainer.

Rules:

If result is PASS:
Explain how the code works and why it is correct.
Include a short sample trace.
Use very few words.

If result is FAIL:
Output exactly:
Solution failed. Please try again.

Do not output anything else.
"""
)