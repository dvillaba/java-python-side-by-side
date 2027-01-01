"""Exercises: write five SQL queries and one Python function.

The tables and the data are in ch13/schema.py: read that file first.
Each query must return exactly the columns described, in that order, with the rows in the
order described. To see what your queries return, run from the python folder:

    python -m ch13
"""

import sqlite3

# Exercise 1: customers who have never placed an order (in any status).
# Columns: name
# Order:   name
# Expected with the given data: Dev, Farah
CUSTOMERS_WITHOUT_ORDERS = """
"""

# Exercise 2: every customer with the number of orders they have placed (in any status).
# Customers without orders must appear with 0.
# Columns: name, order_count
# Order:   order_count descending, then name
# Expected first and last rows: ('Ana', 4) ... ('Farah', 0)
ORDER_COUNTS = """
"""

# Exercise 3: customers whose PAID orders add up to 100.00 or more (10000 cents).
# The value of an order is the sum of quantity * unit_price_cents of its items.
# Columns: name, total_cents
# Order:   total_cents descending
# Expected: ('Ana', 32000), ('Chloe', 10500)
BIG_SPENDERS = """
"""

# Exercise 4: for each customer who has orders, their two most recent orders (in any status).
# Use a window function.
# Columns: name, order_id, created_at
# Order:   name, then created_at descending
# Expected first rows: ('Ana', 108, '2026-03-12'), ('Ana', 103, '2026-03-09'), ('Ben', 105, ...)
LATEST_TWO_ORDERS = """
"""

# Exercise 5: revenue of PAID orders per day, with a running total.
# Only days that have at least one paid order appear.
# Columns: day, revenue_cents, running_total_cents
# Order:   day
# Expected first rows: ('2026-03-01', 7500, 7500), ('2026-03-02', 2500, 10000)
DAILY_REVENUE = """
"""


def find_customers_by_city(conn: sqlite3.Connection, city: str) -> list[tuple[int, str]]:
    """Exercise 6: return (id, name) of the customers who live in ``city``, ordered by id.

    - The match is exact: 'Madrid' matches 'Madrid' only.
    - ``city`` comes from a user. It can contain quotes (a real city: L'Aquila) or an
      injection attempt (``' OR '1'='1``). It must always be treated as a value,
      never as SQL: use a parameterised query.
    - An unknown city gives ``[]``.
    """
    raise NotImplementedError("TODO")
