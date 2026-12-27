import json
import os
import duckdb
from dotenv import load_dotenv
from mcp.server.mcpserver import MCPServer
from guardrails import SQLGuardrailError, validate_and_sanitize_sql

load_dotenv()

DB_PATH = os.getenv("DB_PATH", "data/sample_analytics.duckdb")
MAX_ROWS = int(os.getenv("MAX_ROWS", "100"))

mcp = MCPServer("enterprise-sql-analytics")


def get_connection():
    return duckdb.connect(DB_PATH, read_only=True)


@mcp.tool()
def list_tables() -> str:
    """List all tables available in the analytics database."""
    con = get_connection()
    try:
        rows = con.execute("SHOW TABLES").fetchall()
        tables = [r[0] for r in rows]
        return json.dumps({"tables": tables}, indent=2)
    finally:
        con.close()


@mcp.tool()
def get_table_schema(table_name: str) -> str:
    """Return column names, types, and 3 sample rows for a given table."""
    con = get_connection()
    try:
        valid_tables = {r[0] for r in con.execute("SHOW TABLES").fetchall()}
        if table_name not in valid_tables:
            return json.dumps({"error": f"Table '{table_name}' not found. Available: {sorted(valid_tables)}"})

        cols = con.execute(f"DESCRIBE {table_name}").fetchall()
        schema = [{"column": c[0], "type": c[1]} for c in cols]

        sample_df = con.execute(f"SELECT * FROM {table_name} LIMIT 3").fetchdf()
        samples = json.loads(sample_df.to_json(orient="records", date_format="iso"))

        return json.dumps({"table": table_name, "schema": schema, "sample_rows": samples}, indent=2)
    finally:
        con.close()


@mcp.tool()
def run_readonly_query(sql: str) -> str:
    """Validate and execute a read-only SELECT query against DuckDB."""
    try:
        safe_sql = validate_and_sanitize_sql(sql, max_rows=MAX_ROWS)
    except SQLGuardrailError as e:
        return json.dumps({"status": "blocked", "error": str(e), "sql": sql})

    con = get_connection()
    try:
        df = con.execute(safe_sql).fetchdf()
        rows = json.loads(df.to_json(orient="records", date_format="iso"))
        return json.dumps({
            "status": "ok",
            "sanitized_sql": safe_sql,
            "row_count": len(rows),
            "rows": rows,
        }, indent=2)
    except Exception as e:
        return json.dumps({"status": "error", "error": str(e), "sanitized_sql": safe_sql})
    finally:
        con.close()


if __name__ == "__main__":
    mcp.run()
