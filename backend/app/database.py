"""SQLAlchemy engine and bounded, read-only query execution."""
import json
from typing import Any
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL, Engine
from sqlalchemy.exc import OperationalError, SQLAlchemyError
from .config import Settings


class DatabaseError(RuntimeError):
    """Carries a message that is safe to show to the client."""


def _plain(v: Any) -> Any:
    return v if v is None or isinstance(v, (int, float, str, bool)) else str(v)


class Database:
    def __init__(self, s: Settings) -> None:
        self.s = s
        url = URL.create("mysql+pymysql", s.user, s.password, s.host, s.port, s.name)
        self.engine: Engine = create_engine(
            url, pool_size=3, pool_pre_ping=True,
            connect_args={"connect_timeout": 5, "read_timeout": s.timeout_s})

    def run(self, sql: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        """Execute one SELECT with timeout, row cap and response-size cap."""
        try:
            with self.engine.connect() as c:
                c.execute(text("SET SESSION TRANSACTION READ ONLY"))
                c.execute(text(f"SET SESSION MAX_EXECUTION_TIME={self.s.timeout_s * 1000}"))
                res = c.execute(text(sql), params or {})
                cols = list(res.keys())
                raw = res.fetchmany(self.s.max_rows + 1)
        except OperationalError:
            raise DatabaseError("Database is unavailable or the query timed out.") from None
        except SQLAlchemyError:
            raise DatabaseError("The query failed. Check table/column names and parameters.") from None
        truncated = len(raw) > self.s.max_rows
        rows: list[list[Any]] = []
        size = 0
        for r in raw[: self.s.max_rows]:
            row = [_plain(v) for v in r]
            size += len(json.dumps(row))
            if size > self.s.max_chars:
                truncated = True
                break
            rows.append(row)
        return {"columns": cols, "rows": rows, "row_count": len(rows), "truncated": truncated}

    def dispose(self) -> None:
        self.engine.dispose()
