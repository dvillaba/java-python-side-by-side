"""Solutions: five queries and one parameterised query function."""

import sqlite3

# Query 1: LEFT JOIN keeps every customer; where there is no order, the order columns are NULL.
# Test a column that can never be NULL in a real match (the primary key).
# Emma is not in the result: she has an order, even if it is cancelled.
CUSTOMERS_WITHOUT_ORDERS = """
SELECT c.name
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.id
WHERE o.id IS NULL
ORDER BY c.name
"""
# Equivalent, and often the clearest: WHERE NOT EXISTS (SELECT 1 FROM orders o WHERE o.customer_id = c.id)

# Query 2: COUNT(o.id) counts only non-NULL values, so customers without orders get 0.
# COUNT(*) would count the one NULL-filled row that the LEFT JOIN produces and report 1.
ORDER_COUNTS = """
SELECT c.name, COUNT(o.id) AS order_count
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.id
GROUP BY c.id, c.name
ORDER BY order_count DESC, c.name
"""

# Query 3: WHERE filters rows before grouping (only paid orders),
# HAVING filters groups after aggregation (only totals of 100.00 or more).
BIG_SPENDERS = """
SELECT c.name, SUM(i.quantity * i.unit_price_cents) AS total_cents
FROM customers c
JOIN orders o ON o.customer_id = c.id
JOIN order_items i ON i.order_id = o.id
WHERE o.status = 'paid'
GROUP BY c.id, c.name
HAVING SUM(i.quantity * i.unit_price_cents) >= 10000
ORDER BY total_cents DESC
"""

# Query 4: "top N per group". Number the rows inside each customer, newest first, then keep
# the first two. A window function cannot be used in WHERE, so the numbering goes in a CTE.
LATEST_TWO_ORDERS = """
WITH ranked AS (
    SELECT c.name,
           o.id AS order_id,
           o.created_at,
           ROW_NUMBER() OVER (PARTITION BY o.customer_id ORDER BY o.created_at DESC) AS position
    FROM orders o
    JOIN customers c ON c.id = o.customer_id
)
SELECT name, order_id, created_at
FROM ranked
WHERE position <= 2
ORDER BY name, created_at DESC
"""

# Query 5: aggregate per day first, then a running total: SUM(...) OVER (ORDER BY day)
# adds up every row from the first day to the current one.
DAILY_REVENUE = """
WITH daily AS (
    SELECT o.created_at AS day,
           SUM(i.quantity * i.unit_price_cents) AS revenue_cents
    FROM orders o
    JOIN order_items i ON i.order_id = o.id
    WHERE o.status = 'paid'
    GROUP BY o.created_at
)
SELECT day,
       revenue_cents,
       SUM(revenue_cents) OVER (ORDER BY day) AS running_total_cents
FROM daily
ORDER BY day
"""


def find_customers_by_city(conn: sqlite3.Connection, city: str) -> list[tuple[int, str]]:
    # The ? placeholder sends the value separately from the SQL text, so the database never
    # parses it as SQL. Quotes in the value (L'Aquila, or an attack) are just characters.
    # Never build the statement with an f-string, % or +.
    cursor = conn.execute(
        "SELECT id, name FROM customers WHERE city = ? ORDER BY id",
        (city,),  # a tuple: (city) without the comma would be a plain string
    )
    return cursor.fetchall()
