# Spot the AI mistake · SQL, REST and light system design

Each snippet is the kind of code an AI assistant produces for a data-access function, a report and an endpoint. All three run and return plausible results on a small test database. Your job is the job you will have in an AI-assisted interview: read it, find what is wrong, explain the consequence, and say how you would fix it.

Set a timer for 10 minutes for the three snippets. Write your findings down before you open the answer. The tables are the ones from the practice: `customers`, `orders`, `order_items`.

## Snippet 1 · "Return a customer's orders with their items, given the customer's email"

```python
def orders_with_items(conn, email):
    orders = conn.execute(
        f"SELECT o.id, o.status FROM orders o "
        f"JOIN customers c ON c.id = o.customer_id WHERE c.email = '{email}'"
    ).fetchall()
    result = []
    for order_id, status in orders:
        items = conn.execute(
            f"SELECT product, quantity FROM order_items WHERE order_id = {order_id}"
        ).fetchall()
        result.append({"id": order_id, "status": status, "items": items})
    return result
```

<details>
<summary>Answer</summary>

1. **SQL injection.** The email is pasted into the SQL text. With the email `' OR '1'='1` the function returns the orders of every customer. A legitimate address with an apostrophe, `o'brien@example.com`, crashes with a syntax error. Use a `?` placeholder and pass the value separately.
2. **N+1 queries.** One query for the orders, then one more per order: Ana's 4 orders cost 5 statements, and a customer with 2,000 orders costs 2,001 round trips to the database. Load everything with one join (or one `IN` query) and group the rows in Python.
3. **No `ORDER BY`.** Without it the database may return rows in any order. Tests pass today and fail after the next index change, and pagination built on this would skip or repeat rows.
4. **No limit.** The result is unbounded. A real API needs pagination.

Fix:

```python
def orders_with_items(conn, email):
    rows = conn.execute(
        """
        SELECT o.id, o.status, i.product, i.quantity
        FROM customers c
        JOIN orders o ON o.customer_id = c.id
        LEFT JOIN order_items i ON i.order_id = o.id
        WHERE c.email = ?
        ORDER BY o.id, i.id
        """,
        (email,),
    ).fetchall()
    orders = {}
    for order_id, status, product, quantity in rows:
        order = orders.setdefault(order_id, {"id": order_id, "status": status, "items": []})
        if product is not None:                 # an order without items still appears
            order["items"].append((product, quantity))
    return list(orders.values())
```

What to say in the interview: "Two things I look for in any data-access code: is there string formatting near SQL, and is there a query inside a loop."

</details>

## Snippet 2 · "Report: every customer with their number of paid orders and paid revenue. Include customers with no paid orders."

```sql
SELECT c.name,
       COUNT(*) AS orders,
       SUM(i.quantity * i.unit_price_cents) AS revenue_cents
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.id
LEFT JOIN order_items i ON i.order_id = o.id
WHERE o.status = 'paid'
GROUP BY c.name
ORDER BY revenue_cents DESC;
```

On the practice data it returns `('Ana', 5, 32000)`, `('Chloe', 2, 10500)`, `('Ben', 2, 2500)`.

<details>
<summary>Answer</summary>

1. **The `WHERE` cancels the `LEFT JOIN`.** For a customer without orders `o.status` is `NULL`, and `NULL = 'paid'` is not true, so the row is removed. Dev, Emma and Farah are missing, although the prompt asks for them. The filter on the right table belongs in the `ON` clause.
2. **`COUNT(*)` counts item rows, not orders.** The join to `order_items` produces one row per item. Ana has 3 paid orders with 5 items, and the report says 5. Ben has 1 paid order and the report says 2. Use `COUNT(DISTINCT o.id)`.
3. **`NULL` revenue.** Once point 1 is fixed, customers without paid orders get a revenue of `NULL`, and with `COUNT(*)` an order count of 1. Use `COALESCE(SUM(...), 0)`.
4. **Grouping by name.** Two customers called Ana are merged into one line with the sum of both. Group by the primary key.

The revenue column happens to be right, which is what makes the report look trustworthy.

Fix:

```sql
SELECT c.name,
       COUNT(DISTINCT o.id) AS orders,
       COALESCE(SUM(i.quantity * i.unit_price_cents), 0) AS revenue_cents
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.id AND o.status = 'paid'
LEFT JOIN order_items i ON i.order_id = o.id
GROUP BY c.id, c.name
ORDER BY revenue_cents DESC, c.name;
```

It returns Ana 3 and 32000, Chloe 2 and 10500, Ben 1 and 2500, then Dev, Emma and Farah with 0 and 0.

What to say in the interview: "I check a report against a customer I can count by hand. Ana has three paid orders, and the report says five."

</details>

## Snippet 3 · "Add an endpoint to withdraw money from an account"

```python
@app.get("/accounts/{account_id}/withdraw")
def withdraw(account_id: int, amount: float, conn: sqlite3.Connection = Depends(get_conn)):
    row = conn.execute("SELECT balance FROM accounts WHERE id = ?", (account_id,)).fetchone()
    if row is None:
        return {"status": "error", "message": "Account not found"}
    balance = row[0]
    if balance < amount:
        return {"status": "error", "message": "Insufficient funds"}
    conn.execute("UPDATE accounts SET balance = ? WHERE id = ?", (balance - amount, account_id))
    conn.commit()
    return {"status": "ok", "balance": balance - amount}
```

<details>
<summary>Answer</summary>

1. **A `GET` that changes state.** `GET` must be safe. Browsers prefetch links, crawlers follow them, and proxies and clients repeat a `GET` freely; each repeat withdraws again. This is a `POST`.
2. **Lost update.** The balance is read, checked in Python, and written back as a computed value. Two concurrent withdrawals of 60 and 70 from a balance of 100 both read 100, both pass the check, and the account ends at 30: 130 paid out of 100. Check and change in one atomic statement, or lock the row.
3. **No validation of the amount.** `amount=-1000` passes the check and **adds** 1,000 to the balance. Money is also a `float` here; use integer cents or a decimal type.
4. **Errors with status 200.** "Account not found" and "Insufficient funds" are returned as successes. Use 404 and 409 (or 422).
5. **Not idempotent.** If the response is lost and the client retries, the money is withdrawn twice. A money-moving `POST` needs an idempotency key.
6. **No authentication or authorisation.** Anyone who knows an account id can withdraw from it. Expect 401 without credentials and 403 for someone else's account.

Fix for points 1 to 4:

```python
class Withdrawal(BaseModel):
    amount_cents: int = Field(gt=0)            # integer cents, never zero or negative


@app.post("/accounts/{account_id}/withdrawals", status_code=201)
def withdraw(
    account_id: int,
    body: Withdrawal,
    conn: Annotated[sqlite3.Connection, Depends(get_conn)],
):
    with conn:                                 # one transaction: commit, or roll back on an exception
        updated = conn.execute(                # the check and the change in ONE statement
            "UPDATE accounts SET balance_cents = balance_cents - ? WHERE id = ? AND balance_cents >= ?",
            (body.amount_cents, account_id, body.amount_cents),
        )
        if updated.rowcount == 0:
            exists = conn.execute("SELECT 1 FROM accounts WHERE id = ?", (account_id,)).fetchone()
            if exists is None:
                raise HTTPException(status_code=404, detail="Account not found")
            raise HTTPException(status_code=409, detail="Insufficient funds")
    return {"status": "ok"}
```

For point 5, the client sends an `Idempotency-Key` header, and the server inserts it into a table with a unique constraint **in the same transaction**; a repeated key returns the stored result instead of withdrawing again. For point 6, a dependency resolves the current user and the endpoint checks that the account belongs to them.

What to say in the interview: "For any endpoint that moves money I ask three questions: what if it is called twice, what if two calls arrive together, and who is allowed to call it."

</details>

## The habit to build

For any SQL or endpoint an assistant writes, ask:

1. Is user input ever formatted into SQL text, and is there a query inside a loop?
2. Does a `LEFT JOIN` have a `WHERE` on the right table, and does each `COUNT` and `SUM` count the thing I think it counts after the joins?
3. What happens with `NULL`, with no rows, and with two rows that share a name?
4. Is the HTTP method safe and idempotent where it must be, and does every outcome have its own status code?
5. What if two requests run at the same moment, or the same request arrives twice?
