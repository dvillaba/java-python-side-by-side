"""Tests for exercise 6: a parameterised query."""

import pytest

from ch13.queries import find_customers_by_city


def test_finds_customers_in_a_city_ordered_by_id(conn):
    assert find_customers_by_city(conn, "Madrid") == [(1, "Ana"), (3, "Chloe")]
    assert find_customers_by_city(conn, "Berlin") == [(4, "Dev")]


def test_unknown_city_gives_an_empty_list(conn):
    assert find_customers_by_city(conn, "Atlantis") == []


def test_the_match_is_exact(conn):
    assert find_customers_by_city(conn, "Mad") == []
    assert find_customers_by_city(conn, "%") == []


def test_a_city_with_a_quote_in_its_name_works(conn):
    # String formatting breaks here: the quote ends the SQL string too early.
    assert find_customers_by_city(conn, "L'Aquila") == [(6, "Farah")]


@pytest.mark.parametrize(
    "attack",
    [
        "' OR '1'='1",
        "Madrid' OR 'a'='a",
        "' UNION SELECT id, email FROM customers --",
        "Madrid'; DROP TABLE customers; --",
    ],
)
def test_an_injection_attempt_is_just_an_unknown_city(conn, attack):
    assert find_customers_by_city(conn, attack) == []

    # and the data is untouched
    assert conn.execute("SELECT COUNT(*) FROM customers").fetchone() == (6,)
