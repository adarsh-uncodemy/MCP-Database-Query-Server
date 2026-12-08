"""SQL validation. One layer of defence: the read-only MySQL user is the other.

Limitations: sqlglot is a parser, not a MySQL server; dialect quirks may differ.
UNION/INTERSECT are rejected on purpose (simpler to reason about).
Expensive-but-valid SELECTs are limited only by timeout and row cap.
"""
import sqlglot
from sqlglot import exp
from sqlglot.errors import SqlglotError

BLOCKED_FUNCS = {"SLEEP", "BENCHMARK", "LOAD_FILE", "GET_LOCK", "RELEASE_LOCK"}
MAX_SQL_CHARS = 5000


class QueryRejected(ValueError):
    """Raised with a safe, user-facing reason."""


def check_table(name: object, allowed: frozenset[str]) -> str:
    if not isinstance(name, str) or name.lower() not in allowed:
        raise QueryRejected("Table is not in the approved list.")
    return name.lower()


def check_limit(limit: object, maximum: int) -> int:
    if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= maximum:
        raise QueryRejected(f"limit must be an integer between 1 and {maximum}.")
    return limit


def validate_select(sql: object, allowed: frozenset[str]) -> None:
    """Raise QueryRejected unless `sql` is exactly one safe SELECT on approved tables."""
    if not isinstance(sql, str) or not sql.strip():
        raise QueryRejected("sql must be a non-empty string.")
    if len(sql) > MAX_SQL_CHARS:
        raise QueryRejected("SQL is too long.")
    try:
        stmts = [s for s in sqlglot.parse(sql, read="mysql") if s is not None]
    except SqlglotError:
        raise QueryRejected("SQL could not be parsed.") from None
    if len(stmts) != 1:
        raise QueryRejected("Exactly one statement is allowed.")
    tree = stmts[0]
    if not isinstance(tree, exp.Select):
        raise QueryRejected("Only a single SELECT statement is allowed.")
    if tree.find(exp.Into, exp.Lock, exp.Parameter, exp.SessionParameter):
        raise QueryRejected("INTO, locking clauses and variables are not allowed.")
    ctes = {c.alias_or_name.lower() for c in tree.find_all(exp.CTE)}
    for t in tree.find_all(exp.Table):
        if t.db or t.catalog:
            raise QueryRejected("Schema-qualified tables are not allowed.")
        if t.name.lower() not in allowed | ctes:
            raise QueryRejected("Table is not in the approved list.")
    for f in tree.find_all(exp.Func):
        fname = (f.name if isinstance(f, exp.Anonymous) else f.sql_name()).upper()
        if fname in BLOCKED_FUNCS:
            raise QueryRejected(f"Function {fname} is not allowed.")
