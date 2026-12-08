"""Tools that read schema metadata and small samples."""
from typing import Any
from sqlalchemy import inspect
from ..config import APPROVED_TABLES
from ..database import Database, DatabaseError
from ..security import check_limit, check_table
from sqlalchemy.exc import SQLAlchemyError


def list_tables() -> dict[str, Any]:
    return {"tables": sorted(APPROVED_TABLES)}


def describe_table(db: Database, table_name: str) -> dict[str, Any]:
    t = check_table(table_name, APPROVED_TABLES)
    try:
        cols = inspect(db.engine).get_columns(t)
    except SQLAlchemyError:
        raise DatabaseError("Database is unavailable.") from None
    return {"table": t, "columns": [
        {"name": c["name"], "type": str(c["type"]), "nullable": bool(c["nullable"])} for c in cols]}


def get_table_sample(db: Database, table_name: str, limit: int = 10) -> dict[str, Any]:
    t = check_table(table_name, APPROVED_TABLES)  # allowlisted -> safe to embed
    n = check_limit(limit, min(50, db.s.max_rows))
    return db.run(f"SELECT * FROM `{t}` LIMIT {n}")


def get_database_stats(db: Database) -> dict[str, Any]:
    return {t: db.run(f"SELECT COUNT(*) AS n FROM `{t}`")["rows"][0][0]
            for t in sorted(APPROVED_TABLES)}
