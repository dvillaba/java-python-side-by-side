"""The practice database: a tiny shop. Read the schema and the data before you write a query.

Amounts are integers in cents. Dates are ISO text ('2026-03-05'), which sorts correctly as text.
"""

import sqlite3

SCHEMA = """
CREATE TABLE customers (
    id    INTEGER PRIMARY KEY,
    name  TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    city  TEXT NOT NULL
);

CREATE TABLE orders (
    id          INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers (id),
    status      TEXT NOT NULL CHECK (status IN ('paid', 'pending', 'cancelled')),
    created_at  TEXT NOT NULL
);

CREATE TABLE order_items (
    id               INTEGER PRIMARY KEY,
    order_id         INTEGER NOT NULL REFERENCES orders (id),
    product          TEXT NOT NULL,
    quantity         INTEGER NOT NULL CHECK (quantity > 0),
    unit_price_cents INTEGER NOT NULL
);

CREATE INDEX idx_orders_customer ON orders (customer_id);
CREATE INDEX idx_order_items_order ON order_items (order_id);
"""

# (id, name, email, city). Dev and Farah have no orders. Emma has only a cancelled one.
CUSTOMERS = [
    (1, "Ana", "ana@example.com", "Madrid"),
    (2, "Ben", "ben@example.com", "Lisbon"),
    (3, "Chloe", "chloe@example.com", "Madrid"),
    (4, "Dev", "dev@example.com", "Berlin"),
    (5, "Emma", "emma@example.com", "Lisbon"),
    (6, "Farah", "farah@example.com", "L'Aquila"),
]

# (id, customer_id, status, created_at)
ORDERS = [
    (101, 1, "paid", "2026-03-01"),
    (102, 1, "paid", "2026-03-05"),
    (103, 1, "pending", "2026-03-09"),
    (104, 2, "paid", "2026-03-02"),
    (105, 2, "cancelled", "2026-03-05"),
    (106, 3, "paid", "2026-03-05"),
    (107, 5, "cancelled", "2026-03-07"),
    (108, 1, "paid", "2026-03-12"),
    (109, 3, "paid", "2026-03-12"),
]

# (order_id, product, quantity, unit_price_cents)
ORDER_ITEMS = [
    (101, "Keyboard", 1, 4500),
    (101, "Mouse", 2, 1500),
    (102, "Monitor", 1, 18000),
    (103, "Cable", 3, 500),
    (104, "Mouse", 1, 1500),
    (104, "Cable", 2, 500),
    (105, "Monitor", 1, 18000),
    (106, "Keyboard", 2, 4500),
    (107, "Webcam", 1, 6000),
    (108, "Webcam", 1, 6000),
    (108, "Cable", 1, 500),
    (109, "Mouse", 1, 1500),
]


def create_database() -> sqlite3.Connection:
    """Returns a new in-memory database with the schema and the data above."""
    conn = sqlite3.connect(":memory:")
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(SCHEMA)
    conn.executemany("INSERT INTO customers VALUES (?, ?, ?, ?)", CUSTOMERS)
    conn.executemany("INSERT INTO orders VALUES (?, ?, ?, ?)", ORDERS)
    conn.executemany(
        "INSERT INTO order_items (order_id, product, quantity, unit_price_cents) VALUES (?, ?, ?, ?)",
        ORDER_ITEMS,
    )
    conn.commit()
    return conn
