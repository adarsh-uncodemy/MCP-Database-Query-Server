"""MCP server entry point (stdio transport). Run: python -m app.server"""
import atexit
import functools
import logging
import time
from typing import Any
from mcp.server.fastmcp import FastMCP
from .config import load_settings
from .database import Database, DatabaseError
from .security import QueryRejected
from .tools import metadata, query

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")  # stderr
log = logging.getLogger("mcp-db")
mcp = FastMCP("company-analytics-db")
_db: Database | None = None


def db() -> Database:
    """Create the engine lazily so the server starts even if MySQL is down."""
    global _db
    if _db is None:
        _db = Database(load_settings())
        atexit.register(_db.dispose)
    return _db


def safe(fn):
    """Log name/duration/status only; convert failures into safe messages."""
    @functools.wraps(fn)
    def wrapper(*a, **kw):
        t0, status = time.perf_counter(), "ok"
        try:
            return fn(*a, **kw)
        except (QueryRejected, DatabaseError) as e:
            status = "rejected" if isinstance(e, QueryRejected) else "db_error"
            raise ValueError(str(e)) from None
        except Exception:
            status = "error"
            raise ValueError("Unexpected server error.") from None
        finally:
            log.info("tool=%s status=%s ms=%.0f", fn.__name__, status, (time.perf_counter() - t0) * 1000)
    return wrapper


@mcp.tool()
@safe
def list_tables() -> dict[str, Any]:
    """List the table names this server is allowed to expose."""
    return metadata.list_tables()


@mcp.tool()
@safe
def describe_table(table_name: str) -> dict[str, Any]:
    """Describe columns (name, type, nullable) of an approved table."""
    return metadata.describe_table(db(), table_name)


@mcp.tool()
@safe
def query_database(sql: str, parameters: dict[str, Any] | None = None) -> dict[str, Any]:
    """Run ONE read-only SELECT on approved tables. Use :name placeholders and pass values in parameters. Results are capped."""
    return query.query_database(db(), sql, parameters)


@mcp.tool()
@safe
def get_table_sample(table_name: str, limit: int = 10) -> dict[str, Any]:
    """Return up to `limit` (max 50) rows from an approved table."""
    return metadata.get_table_sample(db(), table_name, limit)


@mcp.tool()
@safe
def get_database_stats() -> dict[str, Any]:
    """Return row counts for each approved table."""
    return metadata.get_database_stats(db())


if __name__ == "__main__":
    mcp.run()  # stdio transport
