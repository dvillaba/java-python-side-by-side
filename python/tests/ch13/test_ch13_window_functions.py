"""Tests for exercises 4 and 5: window functions."""

from ch13 import queries


def rows(conn, sql: str) -> list[tuple]:
    return conn.execute(sql).fetchall()


# --- Exercise 4


def test_latest_two_orders_per_customer(conn):
    assert rows(conn, queries.LATEST_TWO_ORDERS) == [
        ("Ana", 108, "2026-03-12"),
        ("Ana", 103, "2026-03-09"),
        ("Ben", 105, "2026-03-05"),
        ("Ben", 104, "2026-03-02"),
        ("Chloe", 109, "2026-03-12"),
        ("Chloe", 106, "2026-03-05"),
        ("Emma", 107, "2026-03-07"),  # only one order: one row
    ]


def test_latest_two_orders_follow_the_data(conn, new_order):
    new_order(201, customer_id=2, status="paid", day="2026-03-20", cents=100)
    new_order(202, customer_id=4, status="paid", day="2026-03-21", cents=100)

    result = rows(conn, queries.LATEST_TWO_ORDERS)

    assert [row for row in result if row[0] == "Ben"] == [
        ("Ben", 201, "2026-03-20"),
        ("Ben", 105, "2026-03-05"),
    ]
    assert [row for row in result if row[0] == "Dev"] == [("Dev", 202, "2026-03-21")]


# --- Exercise 5


def test_daily_revenue_with_running_total(conn):
    assert rows(conn, queries.DAILY_REVENUE) == [
        ("2026-03-01", 7500, 7500),
        ("2026-03-02", 2500, 10000),
        ("2026-03-05", 27000, 37000),  # two paid orders on this day; the cancelled one is ignored
        ("2026-03-12", 8000, 45000),
    ]


def test_daily_revenue_follows_the_data(conn, new_order):
    new_order(201, customer_id=4, status="paid", day="2026-03-03", cents=1000)
    new_order(202, customer_id=4, status="pending", day="2026-03-04", cents=9999)

    assert rows(conn, queries.DAILY_REVENUE) == [
        ("2026-03-01", 7500, 7500),
        ("2026-03-02", 2500, 10000),
        ("2026-03-03", 1000, 11000),
        ("2026-03-05", 27000, 38000),
        ("2026-03-12", 8000, 46000),
    ]
