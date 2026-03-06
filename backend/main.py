import streamlit as st
import json

from agents.planner import planner
from agents.test_generator import test_generator
from agents.code_generator import coder
from agents.explainer import explainer
from agents.reviewer import review_code


def ask(agent, message):
    return agent.generate_reply(
        messages=[{"role": "user", "content": message}]
    )


st.set_page_config(page_title="Multi-Agent Code Generator")

st.title("Multi-Agent Code Generator")

problem = st.text_area(
    "Enter Problem Statement",
    height=200
)

col1, col2 = st.columns(2)

run = col1.button("▶ Run Workflow")
stop = col2.button("⏹ Stop Execution")


if "stop" not in st.session_state:
    st.session_state.stop = False


if stop:
    st.session_state.stop = True
    st.warning("Execution stopped")


if run:

    st.session_state.stop = False

    try:

        # ---------------- PLANNER ----------------

        print("\n--- PLANNER ---")

        plan = ask(planner, problem)
        print(plan)

        if st.session_state.stop:
            st.stop()

        # ---------------- TEST GENERATOR ----------------

        print("\n--- TEST GENERATOR ---")

        tests = ask(test_generator, f"{problem}\n\n{plan}")
        print(tests)

        tests_json = json.loads(tests)

        if st.session_state.stop:
            st.stop()

        # ---------------- CODE GENERATION LOOP ----------------

        code = ""

        while True:

            if st.session_state.stop:
                st.stop()

            print("\n--- CODE GENERATOR ---")

            code = ask(
                coder,
                f"{problem}\n\n{plan}\n\n{tests}\n\n{code}"
            )

            print(code)

            print("\n--- REVIEWER ---")

            review = review_code(code, tests_json)
            print(review)

            if "PASS" in review:
                break

            code = f"{code}\n\nFix using reviewer feedback:\n{review}"

        # ---------------- EXPLAINER ----------------

        print("\n--- EXPLAINER ---")

        explanation = ask(
            explainer,
            f"{problem}\n\n{plan}\n\n{code}"
        )

        print(explanation)

        # ---------------- STREAMLIT OUTPUT ----------------

        st.subheader("Final Code")
        st.code(code, language="python")

        st.subheader("Explanation")
        st.markdown(explanation)

    except Exception as e:
        st.error(str(e))