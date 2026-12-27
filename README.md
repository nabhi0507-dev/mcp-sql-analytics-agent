# Enterprise SQL Analytics MCP Agent

A guarded, natural-language-to-SQL analytics assistant built with the **Model Context Protocol (MCP)**, **DuckDB**, **sqlglot AST validation**, **Google Gemini**, and **Streamlit**.

## Key Features
- **Custom MCP Server (src/mcp_server.py)**: Exposes read-only database tools (list_tables, get_table_schema, run_readonly_query) using mcp 2.x (MCPServer).
- **AST-Based SQL Guardrails (src/guardrails.py)**: Uses sqlglot to enforce single-statement, read-only SELECT queries, blocking mutating/DDL operations and automatically capping row limits.
- **Tool-Calling Analytics Agent (src/agent.py)**: Connects Gemini (gemini-3.5-flash-lite) to the MCP tools to inspect schemas before generating SQL, with grounded numerical explanations.
- **Interactive UI (src/app.py)**: Streamlit chat interface displaying live MCP table metadata and sample analytical prompts.
- **Automated Evaluation Suite (eval/)**: Golden-set benchmark measuring answer accuracy against verified SQL ground-truth values.

## Quickstart
1. python -m venv .venv
2. .\.venv\Scripts\Activate.ps1
3. pip install -r requirements.txt
4. copy .env.example .env (add your GEMINI_API_KEY)
5. python data\seed_db.py
6. streamlit run src\app.py

## Run Evaluation
python eval\run_eval.py



## Screenshots

![Screenshot 1](images/Screenshot%202026-12-27%20101244.png)
![Screenshot 2](images/Screenshot%202026-12-27%20101307.png)
![Screenshot 3](images/Screenshot%202026-12-27%20101321.png)
![Screenshot 4](images/Screenshot%202026-12-27%20101331.png)
![Screenshot 5](images/Screenshot%202026-12-27%20101343.png)
![Screenshot 6](images/Screenshot%202026-12-27%20101410.png)
