"""Tests for exercises 1 to 3: LEFT JOIN, GROUP BY, WHERE and HAVING."""

from ch13 import queries


def rows(conn, sql: str) -> list[tuple]:
    return conn.execute(sql).fetchall()


# --- Exercise 1


def test_customers_without_orders(conn):
    assert rows(conn, queries.CUSTOMERS_WITHOUT_ORDERS) == [("Dev",), ("Farah",)]


def test_a_customer_with_only_a_cancelled_order_still_has_an_order(conn):
    names = [name for (name,) in rows(conn, queries.CUSTOMERS_WITHOUT_ORDERS)]

    assert "Dev" in names
    assert "Emma" not in names


def test_customers_without_orders_follows_the_data(conn, new_order):
    conn.execute("INSERT INTO customers VALUES (7, 'Aaron', 'aaron@example.com', 'Oslo')")
    new_order(201, customer_id=4, status="pending", day="2026-03-20", cents=100)  # Dev orders

    assert rows(conn, queries.CUSTOMERS_WITHOUT_ORDERS) == [("Aaron",), ("Farah",)]


# --- Exercise 2


def test_order_counts_include_customers_with_zero_orders(conn):
    assert rows(conn, queries.ORDER_COUNTS) == [
        ("Ana", 4),
        ("Ben", 2),
        ("Chloe", 2),
        ("Emma", 1),
        ("Dev", 0),  # COUNT(*) would say 1 here
        ("Farah", 0),
    ]


def test_order_counts_follow_the_data(conn, new_order):
    new_order(201, customer_id=6, status="paid", day="2026-03-20", cents=100)
    new_order(202, customer_id=6, status="paid", day="2026-03-21", cents=100)
    new_order(203, customer_id=6, status="paid", day="2026-03-22", cents=100)

    assert rows(conn, queries.ORDER_COUNTS)[:3] == [("Ana", 4), ("Farah", 3), ("Ben", 2)]


# --- Exercise 3


def test_big_spenders(conn):
    assert rows(conn, queries.BIG_SPENDERS) == [("Ana", 32000), ("Chloe", 10500)]


def test_big_spenders_count_only_paid_orders(conn, new_order):
    # Ben's cancelled order of 180.00 must not count, and neither does a new pending one.
    new_order(201, customer_id=2, status="pending", day="2026-03-20", cents=50000)

    names = [name for name, _ in rows(conn, queries.BIG_SPENDERS)]
    assert names == ["Ana", "Chloe"]


def test_big_spenders_threshold_is_inclusive_and_follows_the_data(conn, new_order):
    new_order(201, customer_id=2, status="paid", day="2026-03-20", cents=7500)  # Ben: 2500 + 7500

    assert rows(conn, queries.BIG_SPENDERS) == [("Ana", 32000), ("Chloe", 10500), ("Ben", 10000)]
