import sqlglot
from sqlglot import exp

class SQLGuardrailError(ValueError):
    """Raised when a SQL query violates read-only or safety rules."""
    pass

FORBIDDEN_NODES = (
    exp.Insert,
    exp.Update,
    exp.Delete,
    exp.Drop,
    exp.Create,
    exp.Alter,
    exp.Command,
    exp.TruncateTable,
    exp.Merge,
    exp.Grant,
    exp.Revoke,
)

def validate_and_sanitize_sql(sql: str, max_rows: int = 100) -> str:
    if not sql or not sql.strip():
        raise SQLGuardrailError("Query is empty.")

    # Strip trailing semicolons for clean parsing
    cleaned = sql.strip().rstrip(";").strip()

    try:
        statements = sqlglot.parse(cleaned, read="duckdb")
    except sqlglot.errors.ParseError as e:
        raise SQLGuardrailError(f"SQL syntax error: {e}")

    if len(statements) != 1 or statements[0] is None:
        raise SQLGuardrailError("Exactly one SQL statement is allowed.")

    tree = statements[0]

    # Must be a SELECT query (WITH/CTE queries also parse as exp.Select)
    if not isinstance(tree, exp.Select):
        raise SQLGuardrailError(
            f"Only read-only SELECT queries are allowed (got {type(tree).__name__})."
        )

    # Walk the entire AST to catch hidden mutating nodes
    for node in tree.walk():
        if isinstance(node, FORBIDDEN_NODES):
            raise SQLGuardrailError(
                f"Forbidden SQL operation detected: {type(node).__name__}."
            )

    # Enforce row limit
    existing_limit = tree.args.get("limit")
    if existing_limit is None:
        tree = tree.limit(max_rows)
    else:
        try:
            limit_val = int(existing_limit.expression.this)
            if limit_val > max_rows:
                tree = tree.limit(max_rows)
        except Exception:
            tree = tree.limit(max_rows)

    return tree.sql(dialect="duckdb")


if __name__ == "__main__":
    # Quick self-test
    safe_q = "SELECT provider_id, SUM(billed_amount) AS total FROM fact_claims GROUP BY 1"
    print("PASS (limit added):", validate_and_sanitize_sql(safe_q, max_rows=50))

    for bad_q in [
        "DROP TABLE fact_claims",
        "SELECT * FROM fact_claims; DELETE FROM fact_claims",
        "UPDATE fact_claims SET paid_amount = 0",
    ]:
        try:
            validate_and_sanitize_sql(bad_q)
            print("FAIL (should have blocked):", bad_q)
        except SQLGuardrailError as err:
            print("BLOCKED AS EXPECTED:", bad_q, "->", err)
