import sys
from pathlib import Path
import streamlit as st

# Ensure src/ modules are importable
sys.path.insert(0, str(Path(__file__).parent))

from agent import run_agent
from mcp_server import list_tables

st.set_page_config(page_title="Enterprise SQL Analytics MCP Agent", page_icon="📊", layout="wide")

st.title("📊 Enterprise SQL Analytics MCP Agent")
st.caption("Ask plain-English questions against a read-only DuckDB star schema protected by AST SQL guardrails.")

with st.sidebar:
    st.subheader("Database Tables (MCP)")
    st.code(list_tables(), language="json")
    st.subheader("Try a Sample Question")
    samples = [
        "Which top 3 denial reasons have the highest total billed amount?",
        "What is the total billed and paid amount by plan name?",
        "Which 5 providers have the highest number of denied claims?",
        "What is the average days to adjudicate for Paid vs Denied claims?",
    ]
    for s in samples:
        if st.button(s, use_container_width=True):
            st.session_state["prefill"] = s

if "messages" not in st.session_state:
    st.session_state["messages"] = []

for msg in st.session_state["messages"]:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

prompt = st.chat_input("Ask a question about claims, providers, plans, or denials...")
if "prefill" in st.session_state and not prompt:
    prompt = st.session_state.pop("prefill")

if prompt:
    st.session_state["messages"].append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Inspecting schema & running guarded SQL via MCP..."):
            try:
                result = run_agent(prompt)
                answer = result["answer"]
            except Exception as e:
                answer = f"Error running agent: {e}"
            st.markdown(answer)
    st.session_state["messages"].append({"role": "assistant", "content": answer})
