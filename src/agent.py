import json
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from mcp_server import get_table_schema, list_tables, run_readonly_query

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
if not API_KEY or API_KEY == "your_gemini_api_key_here":
    raise ValueError("Please set a valid GEMINI_API_KEY in your .env file.")

client = genai.Client(api_key=API_KEY)
MODEL_NAME = "gemini-3.5-flash-lite"

SYSTEM_PROMPT = """You are an enterprise healthcare analytics agent connected to a read-only DuckDB database via MCP tools.
Follow these rules strictly:
1. Always call list_tables first if you haven't seen the tables yet, then call get_table_schema on the relevant tables before writing SQL.
2. Only write DuckDB-compatible SELECT queries.
3. If run_readonly_query returns status='error' or status='blocked', read the error message, inspect the schema again if needed, fix your SQL, and retry (up to 2 retries).
4. Ground your final answer strictly in the query results. Include exact numbers and a brief explanation of the SQL used. Never invent or guess figures.
"""

def run_agent(question: str, max_turns: int = 8) -> dict:
    tools = [list_tables, get_table_schema, run_readonly_query]
    trace = []

    chat = client.chats.create(
        model=MODEL_NAME,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            tools=tools,
            temperature=0.0,
        ),
    )

    response = chat.send_message(question)

    # Capture automatic tool-call history from the chat session if available
    return {
        "question": question,
        "answer": response.text,
        "trace": trace,
    }


if __name__ == "__main__":
    test_q = "Which top 3 denial reasons have the highest total billed amount?"
    print(f"Question: {test_q}\n")
    result = run_agent(test_q)
    print("Answer:\n", result["answer"])
