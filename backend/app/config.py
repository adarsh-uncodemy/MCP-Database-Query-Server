"""Settings loaded from environment variables / .env (never hard-coded)."""
import os
from dataclasses import dataclass
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[2] / ".env")  # project-root .env

# Tables the server may expose. Anything else is rejected.
APPROVED_TABLES = frozenset({"customers", "products", "orders", "order_items"})


@dataclass(frozen=True)
class Settings:
    host: str
    port: int
    name: str
    user: str
    password: str
    max_rows: int
    max_chars: int
    timeout_s: int


def load_settings() -> Settings:
    e = os.environ.get
    return Settings(
        host=e("DB_HOST", "127.0.0.1"), port=int(e("DB_PORT", "3306")),
        name=e("DB_NAME", "company_analytics"), user=e("DB_USER", "mcp_readonly"),
        password=e("DB_PASSWORD", ""), max_rows=int(e("MAX_ROWS", "100")),
        max_chars=int(e("MAX_RESPONSE_CHARS", "100000")),
        timeout_s=int(e("QUERY_TIMEOUT_SECONDS", "5")),
    )
