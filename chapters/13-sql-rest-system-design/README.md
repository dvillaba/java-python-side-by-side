# 13 · SQL, REST and light system design

**Time: 1.5 h** · theory 40 min · questions 15 min · AI review 10 min · practice 25 min

Whatever the language on the job description, a backend interview contains a SQL question, a REST question and, from mid-level up, a small design question. None of them is about Java or Python, and all of them separate people who have run a service in production from people who have only written code. The examples use the practice database of this chapter: `customers`, `orders` (with a `status` and a `created_at`) and `order_items`.

## What you should be able to do after this chapter

- Write joins, including "rows with no match", and aggregate with `GROUP BY`, `WHERE` and `HAVING`.
- Use a window function for "top N per group" and for a running total.
- Explain what an index is, when it is not used, and how you check with `EXPLAIN`.
- Explain ACID, the isolation levels, and optimistic versus pessimistic locking.
- Design a small REST API with the right verbs and status codes, pagination and idempotency.
- Lead a 30-minute design discussion with a fixed framework and name the standard building blocks.

## 1. Joins

`INNER JOIN` returns only the pairs that match. `LEFT JOIN` returns **every row of the left table**; where nothing matches, the right-hand columns are `NULL`.

```sql
SELECT c.name, o.id
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.id;    -- ('Ben', 104), ('Ben', 105), ('Dev', NULL), ...
```

The pattern asked most often, **rows with no match**: keep the rows where the right side is missing.

```sql
SELECT c.name
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.id
WHERE o.id IS NULL;                            -- customers who never ordered
```

Three traps:

- A condition on the right table in `WHERE` (`WHERE o.status = 'paid'`) removes the `NULL` rows and silently turns the `LEFT JOIN` into an inner join. Put it in the `ON` clause.
- `COUNT(*)` counts the `NULL`-filled row, so a customer without orders gets 1. Use `COUNT(o.id)`.
- A join repeats the left row once per match. Joining customers to orders and then summing a customer column counts it several times.

## 2. `GROUP BY`, `WHERE` and `HAVING`

```sql
SELECT c.name, SUM(i.quantity * i.unit_price_cents) AS total_cents
FROM customers c
JOIN orders o ON o.customer_id = c.id
JOIN order_items i ON i.order_id = o.id
WHERE o.status = 'paid'                               -- filters ROWS, before grouping
GROUP BY c.id, c.name
HAVING SUM(i.quantity * i.unit_price_cents) >= 10000  -- filters GROUPS, after aggregation
ORDER BY total_cents DESC;
```

The logical order is `FROM` → `WHERE` → `GROUP BY` → `HAVING` → `SELECT` → `ORDER BY` → `LIMIT`. That is why `WHERE` cannot use an aggregate, and why every selected column must be in the `GROUP BY` or inside an aggregate.

## 3. Subqueries or joins

"Customers with at least one paid order" can be written three ways:

```sql
SELECT name FROM customers WHERE id IN (SELECT customer_id FROM orders WHERE status = 'paid');
SELECT name FROM customers c WHERE EXISTS (SELECT 1 FROM orders o WHERE o.customer_id = c.id AND o.status = 'paid');
SELECT DISTINCT c.name FROM customers c JOIN orders o ON o.customer_id = c.id WHERE o.status = 'paid';
```

Use `EXISTS` or `IN` when you only ask **whether** a match exists; use a join when you need **columns** from the other table. The join needs `DISTINCT` here, because Ana has three paid orders and would appear three times. Modern optimisers usually produce the same plan for all three, so choose the clearest. A **correlated** subquery (one that refers to the outer row, like the `EXISTS` above) is fine in `EXISTS`, but in the `SELECT` list it can run once per row.

## 4. `NULL`

`NULL` means "unknown", and any comparison with it is unknown too, which `WHERE` treats as false.

| Expression | Result |
|---|---|
| `NULL = NULL`, `NULL <> 1`, `1 + NULL` | `NULL` |
| `x IS NULL`, `x IS NOT NULL` | The only correct tests |
| `COUNT(*)` / `COUNT(x)` / `AVG(x)` over 10, NULL, 20 | 3 / 2 / 15 (aggregates skip `NULL`) |
| `3 NOT IN (1, 2, NULL)` | `NULL`: the row is **not** returned |
| `COALESCE(x, 0)` | `x`, or 0 when `x` is `NULL` |

The `NOT IN` trap is a favourite: if the subquery returns a single `NULL`, `NOT IN` returns no rows at all. Use `NOT EXISTS`. Also remember that `WHERE city <> 'Madrid'` does not return rows where `city` is `NULL`.

## 5. Window functions

A window function computes a value for each row from a set of related rows, **without collapsing them** as `GROUP BY` does. `PARTITION BY` defines the groups, `ORDER BY` the order inside each.

| points in one team | `ROW_NUMBER()` | `RANK()` | `DENSE_RANK()` |
|---|---|---|---|
| 90 | 1 | 1 | 1 |
| 90 | 2 | 1 | 1 |
| 70 | 3 | 3 | 2 |

**Top N per group** (the two most recent orders of each customer). A window function cannot appear in `WHERE`, so number the rows in a CTE and filter outside:

```sql
WITH ranked AS (
    SELECT o.*, ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY created_at DESC) AS position
    FROM orders o
)
SELECT * FROM ranked WHERE position <= 2;
```

**Running total**: `SUM(revenue) OVER (ORDER BY day)` adds everything from the first row to the current one. If the `ORDER BY` values can repeat, add `ROWS UNBOUNDED PRECEDING`; by default rows with the same value share one total. Also worth naming: `LAG` and `LEAD` read the previous and the next row.

## 6. Indexes and `EXPLAIN`

An index is a sorted copy of one or more columns with pointers to the rows, normally a **B-tree**. It turns a full table scan into a search of a few steps, and it serves equality, ranges (`>`, `BETWEEN`), prefix `LIKE 'abc%'` and `ORDER BY`.

- **Composite index and column order.** An index on `(status, created_at)` works for `status = ?`, and for `status = ? AND created_at >= ?`. It does not help `created_at >= ?` alone: the index is sorted by `status` first (the **leftmost prefix** rule). Put equality columns first, then the range or sort column.
- **When an index is not used.** A function on the column (`WHERE lower(email) = ?`), a leading wildcard (`LIKE '%gmail.com'`), an implicit type conversion, or a condition that matches a large share of the table.
- **The cost.** Every `INSERT`, `UPDATE` and `DELETE` must also update each index, and indexes take space. Index what your queries filter, join and sort on; foreign keys are the usual first candidates.

`EXPLAIN` shows the plan the database chose. In SQLite:

```
EXPLAIN QUERY PLAN SELECT * FROM orders WHERE customer_id = 1;
  SEARCH orders USING INDEX idx_orders_customer (customer_id=?)
EXPLAIN QUERY PLAN SELECT * FROM orders WHERE status = 'paid';
  SCAN orders                                   -- full table scan: no index on status
```

In PostgreSQL the same thing reads `Index Scan` versus `Seq Scan`, and `EXPLAIN ANALYZE` also runs the query and shows real times. The interview answer to "this query is slow" starts with "I look at the plan".

## 7. Transactions, isolation and locking

A transaction groups statements so that they succeed or fail together. **ACID**: **A**tomic (all or nothing), **C**onsistent (constraints hold before and after), **I**solated (concurrent transactions do not see each other's half-done work), **D**urable (a committed change survives a crash).

Isolation has levels. Each level prevents more anomalies and costs more:

| Level | Dirty read | Non-repeatable read | Phantom read |
|---|---|---|---|
| `READ UNCOMMITTED` | Possible | Possible | Possible |
| `READ COMMITTED` | Prevented | Possible | Possible |
| `REPEATABLE READ` | Prevented | Prevented | Possible |
| `SERIALIZABLE` | Prevented | Prevented | Prevented |

- **Dirty read**: you read data that another transaction has not committed and may roll back.
- **Non-repeatable read**: you read a row twice and it changed in between.
- **Phantom read**: you run a query twice and new rows appeared in between.

The default is `READ COMMITTED` in PostgreSQL, Oracle and SQL Server, and `REPEATABLE READ` in MySQL (InnoDB). The anomaly that hurts in practice is the **lost update**: two transactions read a balance of 100, both subtract 10, and both write 90. Two ways to stop it:

| | Optimistic locking | Pessimistic locking |
|---|---|---|
| How | A `version` column: `UPDATE ... SET ..., version = version + 1 WHERE id = ? AND version = ?`. Zero rows updated means someone else was first: retry or report a conflict | `SELECT ... FOR UPDATE` locks the row until commit; others wait |
| Good when | Conflicts are rare (most web applications). JPA: `@Version` | Conflicts are frequent or a retry is expensive |
| Risk | Retries under heavy contention | Waiting, deadlocks, locks held during slow work |

For a simple counter, an atomic statement is enough: `UPDATE accounts SET balance = balance - 10 WHERE id = ?`.

## 8. Data modelling and access: short answers

- **Normalisation**: 1NF, one value per cell and no repeating groups. 2NF, every non-key column depends on the whole key. 3NF, non-key columns depend on nothing but the key. The point is that each fact is stored once; you denormalise on purpose, for read speed.
- **SQL or NoSQL**: start relational, for joins, constraints and transactions. Choose NoSQL for a reason: a document store (MongoDB) for flexible nested documents, a key-value store (Redis, DynamoDB) for simple lookups at very large scale, a wide-column store (Cassandra) for huge write volumes. You give up joins and often strong consistency.
- **Offset or keyset pagination**: `LIMIT 20 OFFSET 100000` makes the database read and throw away 100,000 rows, and rows shift when data is inserted between two page requests. Keyset pagination continues after the last row seen, `WHERE id > :last_id ORDER BY id LIMIT 20`: it uses the index and is stable, but cannot jump to page 500.
- **SQL injection**: never build SQL from user input with string formatting. Use placeholders, and the driver sends the values separately from the SQL text: `conn.execute("SELECT id FROM customers WHERE city = ?", (city,))`. Table and column names cannot be parameters, so check them against a fixed list.
- **N+1**: one query for the list and then one query per row, usually hidden behind an ORM's lazy loading. Fix it with a join or one `WHERE id IN (...)` query: `JOIN FETCH` in JPA ([chapter 05](../05-java-spring-boot-jpa-testing/README.md)), `selectinload` in SQLAlchemy ([chapter 10](../10-python-fastapi-pytest-packaging/README.md)).

## 9. REST: resources, verbs and status codes

A REST API exposes **resources** named with nouns (`/orders`, `/orders/42`, `/orders/42/items`), and the HTTP method says what to do with them. **Safe** means the call does not change state. **Idempotent** means that repeating it leaves the same state as doing it once, so a client can retry.

| Method | Use | Safe | Idempotent |
|---|---|---|---|
| `GET` | Read | Yes | Yes |
| `POST` | Create, or start an action | No | No |
| `PUT` | Replace the whole resource | No | Yes |
| `PATCH` | Change some fields | No | Not guaranteed |
| `DELETE` | Remove | No | Yes |

**`PUT` or `PATCH`**: `PUT` sends the complete new representation, and fields you leave out are reset. `PATCH` sends only the changes.

| Code | Meaning | Typical use |
|---|---|---|
| 200 / 201 / 204 | OK / Created / No Content | Read or update / successful `POST`, with a `Location` header / successful `DELETE` |
| 202 | Accepted | The work will be done later (queued) |
| 400 / 422 | Bad Request / Unprocessable Content | Malformed request / well-formed but invalid data |
| **401** / **403** | Unauthorized / Forbidden | **Not authenticated**: no or bad credentials / **authenticated but not allowed** |
| 404 / 409 | Not Found / Conflict | Unknown id / duplicate, or a version conflict |
| 429 | Too Many Requests | Rate limit reached; send `Retry-After` |
| 500 / 502 / 503 / 504 | Server error / Bad Gateway / Unavailable / Gateway Timeout | A bug / a failing upstream / overloaded or down / a slow upstream |

4xx: the problem is in the request. 5xx: the server failed, and a retry may work.

## 10. REST in practice

- **Pagination**: never return an unbounded list. `GET /orders?limit=20&cursor=...` returns the page and the cursor for the next one (keyset pagination underneath). Offset and page number are acceptable for small data.
- **Versioning**: most APIs put it in the path (`/v1/orders`); a header or media type is the alternative. Adding a field does not break clients; removing or renaming one does, and needs a new version.
- **Idempotency keys**: a `POST` that times out leaves the client unsure whether the payment was created. The client sends a unique `Idempotency-Key` header, the server stores the key with the result, and a retry with the same key returns the stored result instead of charging twice.
- **Authentication** is who you are; **authorisation** is what you may do. A **session** keeps the state on the server, and the browser sends a cookie with the session id; it is easy to revoke. A **JWT** is a signed token that carries the claims (user id, expiry), so any server can verify it without a lookup; it is hard to revoke, so keep it short-lived, and it is signed, not encrypted, so put no secrets in it. **OAuth 2.0** is delegated authorisation: a user lets an application call an API on their behalf without giving it the password. OpenID Connect adds login on top of it ("Sign in with Google").
- **REST, GraphQL, gRPC**: REST is resources over HTTP and JSON, simple and cacheable, the default for public APIs. GraphQL has one endpoint where the client asks for exactly the fields it needs, which suits many different front-ends but is harder to cache and to protect. gRPC is binary Protocol Buffers over HTTP/2 with generated clients and streaming, which is fast and typed and is used between internal services.

## 11. System design in 30 minutes

The interviewer grades the process more than the result. Use the same six steps every time, and say them aloud:

| Step | Minutes | What you do |
|---|---|---|
| 1. Requirements | 5 | Three or four features. Then the numbers: users, reads and writes per second, data size, latency, availability. Ask, and state your assumptions |
| 2. API | 3 | Two to four endpoints with methods, inputs and outputs |
| 3. Data model | 5 | Entities, keys, the main queries. Pick the store and give the reason |
| 4. High-level diagram | 7 | Client → load balancer → stateless application servers → database, plus cache and queue where needed |
| 5. Bottlenecks | 5 | What breaks first at 10× the load, and what you add: cache, replicas, sharding, asynchronous work |
| 6. Failure modes | 5 | What happens when the database, the cache or a dependency is down: timeouts, retries, idempotency, monitoring |

### Building blocks

- **Load balancer**: spreads requests over identical servers and removes unhealthy ones. It only works if the servers are **stateless**: sessions go to a shared store or into a token.
- **Cache** (Redis): the standard pattern is **cache-aside**. Read the cache; on a miss read the database and store the result with a TTL. On a write, update the database and then **delete** the cache entry. The hard parts are stale data and many requests missing at once when a popular entry expires.
- **Message queue** (Kafka, RabbitMQ, SQS): the producer returns at once and a consumer does the work later. It absorbs peaks and separates services. Delivery is usually at-least-once, so consumers must be idempotent.
- **Replication or sharding**: replication keeps **copies** of the same data. A leader takes the writes and replicas serve reads; it scales reads and gives failover, but replicas lag. Sharding **splits** the data over nodes by a shard key; it scales writes and storage, but queries and transactions across shards become hard.
- **CDN**: serves static files and cacheable responses from a location close to the user.
- **Rate limiting**: limit requests per user or API key and answer 429. The usual algorithm is the **token bucket**: tokens are added at a fixed rate, each request takes one, and the bucket size allows short bursts. The counters live in a shared store such as Redis, so that all servers see them.

**CAP** in one paragraph: when the network splits a distributed system into parts that cannot talk (a **P**artition), each part must choose. It can refuse requests to stay **C**onsistent, or answer with data that may be stale to stay **A**vailable. Partitions do happen, so the real choice is CP or AP per feature: a bank transfer wants consistency, a shopping cart or a news feed wants availability.

### Worked example: a URL shortener

**1. Requirements.** Create a short link for a long URL; redirect from the short link; optional expiry. Assume 100 million new links per month: about 40 writes per second. Reads are 100 times that: about 4,000 redirects per second. Redirects must be fast and highly available, and a link must never be lost. Five years of links is 6 billion rows, about 3 TB at 500 bytes each.

**2. API.**

```
POST /v1/links   {"url": "https://example.com/a/long/path", "expires_at": null}
                 → 201 {"code": "aZ3kP9x", "short_url": "https://sho.rt/aZ3kP9x"}
GET  /{code}     → 302 with a Location header; 404 if unknown; 410 if expired
```

A 301 is cached by browsers, which saves load but hides the clicks from you. A 302 keeps every click visible. Say which one you choose and why.

**3. Data model.** One table, `links(code PRIMARY KEY, long_url, created_at, expires_at)`. Every access is by key and there are no joins, so a key-value store works as well as a relational database. Both are acceptable answers if you give the reason.

The code: seven characters of base 62 (`a-z`, `A-Z`, `0-9`) give 62⁷ ≈ 3.5 trillion values. Option A: take a unique number from a counter and encode it in base 62. There are no collisions; let each server reserve a block of numbers so that the counter is not a bottleneck. Option B: random codes with a unique constraint, and retry on a collision. Option A is the usual answer.

**4. Diagram.**

```
client ──> load balancer ──> app servers (stateless) ──> cache (Redis): code → long_url
                                   │                          │ miss
                                   │                          v
                                   ├────────────────────> database (leader + read replicas)
                                   └──> queue ──> click statistics
```

**5. Bottlenecks.** Reads dominate, so redirects use cache-aside: a few popular links take most of the traffic. Read replicas take the cache misses. When one node is too small for the table, shard by the hash of `code`. Click statistics go through a queue, so that a slow statistics store never slows a redirect.

**6. Failure modes.** Cache down: serve from the database, with a rate limit to protect it. Leader down: promote a replica; creating links fails for a moment while redirects keep working. Replica lag: a link created a second ago may be missing on a replica, so write the new link to the cache when you create it. Abuse: rate-limit link creation per user, and check targets against a blocklist.

## Spot the AI mistake

Open [ai-review.md](ai-review.md). Three snippets: a repository function, a SQL report and a REST endpoint. Find the defects before you open the answers, and say your reasoning aloud.

## Practice (25 min)

Code is in [`python/ch13`](../../python/ch13), tests in [`python/tests/ch13`](../../python/tests/ch13). The database is SQLite in memory, created for every test, so there is nothing to install. Read [`schema.py`](../../python/ch13/schema.py) first, then fill in the SQL strings in [`queries.py`](../../python/ch13/queries.py):

1. **`CUSTOMERS_WITHOUT_ORDERS`**: the `LEFT JOIN` "no match" pattern.
2. **`ORDER_COUNTS`**: orders per customer, including customers with zero.
3. **`BIG_SPENDERS`**: `GROUP BY` with `WHERE` and `HAVING`.
4. **`LATEST_TWO_ORDERS`**: top N per group with a window function.
5. **`DAILY_REVENUE`**: revenue per day with a running total.
6. **`find_customers_by_city`**: a Python function with a parameterised query that survives an injection attempt.

Run `python -m ch13` from the `python` folder to see what your queries return. Then run the tests:

```bash
cd python
python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt   # once
pytest tests/ch13
```

They fail until you write the queries. To check the reference solutions, run `SOLUTIONS=1 pytest tests/ch13`. They are in [`solutions/python/ch13`](../../solutions/python/ch13). Try for 25 minutes before you look.

## Summary

1. `LEFT JOIN ... WHERE right.id IS NULL` finds rows with no match. A filter on the right table belongs in `ON`; count with `COUNT(right.id)`.
2. `WHERE` filters rows before grouping; `HAVING` filters groups after aggregation.
3. Nothing equals `NULL`: test with `IS NULL`, and use `NOT EXISTS` instead of `NOT IN`.
4. Window functions keep the rows: `ROW_NUMBER() OVER (PARTITION BY ... ORDER BY ...)` for top N per group, `SUM() OVER (ORDER BY ...)` for a running total.
5. An index is a sorted B-tree. Column order matters in a composite index, functions on the column disable it, every index slows writes. Check with `EXPLAIN`.
6. ACID, four isolation levels, three read anomalies. Prevent lost updates with a version column (optimistic) or `SELECT ... FOR UPDATE` (pessimistic).
7. Always parameterise SQL. Prefer keyset to offset pagination. Watch for N+1 queries.
8. `GET`, `PUT` and `DELETE` are idempotent and `POST` is not: use an idempotency key. 401 is "who are you?", 403 is "you may not".
9. Design in six steps: requirements, API, data model, diagram, bottlenecks, failure modes. Say your assumptions and numbers aloud.
10. Know the blocks and their price: load balancer (stateless servers), cache (stale data), queue (idempotent consumers), replicas (lag), shards (no cross-shard joins).

Next: [14 · Working with AI: review, debug, delegate](../14-working-with-ai/README.md)
