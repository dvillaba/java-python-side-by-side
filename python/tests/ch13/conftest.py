"""Fixture shared by the chapter 13 tests."""

import sqlite3

import pytest

from ch13.schema import create_database


@pytest.fixture
def conn():
    """A fresh in-memory database for every test, so a test can change data freely."""
    connection = create_database()
    yield connection
    connection.close()


@pytest.fixture
def new_order(conn: sqlite3.Connection):
    """Lets a test add an order with one item: new_order(order_id, customer_id, status, day, cents)."""

    def _new_order(order_id: int, customer_id: int, status: str, day: str, cents: int) -> None:
        conn.execute("INSERT INTO orders VALUES (?, ?, ?, ?)", (order_id, customer_id, status, day))
        conn.execute(
            "INSERT INTO order_items (order_id, product, quantity, unit_price_cents) VALUES (?, 'Gift card', 1, ?)",
            (order_id, cents),
        )

    return _new_order
