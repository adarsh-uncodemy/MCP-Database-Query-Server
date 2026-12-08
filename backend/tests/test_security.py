import pytest
from app.config import APPROVED_TABLES as T
from app.security import QueryRejected, check_limit, check_table, validate_select


@pytest.mark.parametrize("sql", [
    "SELECT * FROM customers",
    "SELECT city, COUNT(*) FROM customers WHERE city = :c GROUP BY city",
    "SELECT o.order_id FROM orders o JOIN order_items i ON i.order_id = o.order_id",
    "WITH x AS (SELECT * FROM orders) SELECT * FROM x",
])
def test_valid_select(sql):
    validate_select(sql, T)


@pytest.mark.parametrize("sql", [
    "INSERT INTO customers (full_name) VALUES ('x')",
    "UPDATE orders SET status='x'", "DELETE FROM orders", "DROP TABLE orders",
    "ALTER TABLE orders ADD c INT", "SELECT 1; DROP TABLE orders",
    "SELECT * FROM mysql.user", "SELECT * FROM secrets",
    "SELECT SLEEP(10)", "SELECT * FROM orders INTO OUTFILE '/tmp/x'",
    "SELECT * FROM orders FOR UPDATE", "SELEC * FROM", "", "   ", None, 123,
])
def test_rejected(sql):
    with pytest.raises(QueryRejected):
        validate_select(sql, T)


def test_unknown_table():
    with pytest.raises(QueryRejected):
        check_table("users", T)


@pytest.mark.parametrize("n", [0, -1, 51, "5", True, None])
def test_bad_limit(n):
    with pytest.raises(QueryRejected):
        check_limit(n, 50)
