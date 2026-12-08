"""The validated free-form SELECT tool."""
from typing import Any
from ..config import APPROVED_TABLES
from ..database import Database
from ..security import QueryRejected, validate_select


def query_database(db: Database, sql: str, parameters: dict[str, Any] | None = None) -> dict[str, Any]:
    validate_select(sql, APPROVED_TABLES)
    if parameters is not None and (not isinstance(parameters, dict)
                                   or not all(isinstance(k, str) for k in parameters)):
        raise QueryRejected("parameters must be an object with string keys.")
    return db.run(sql, parameters)
