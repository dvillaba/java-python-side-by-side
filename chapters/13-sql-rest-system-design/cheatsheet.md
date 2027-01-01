# Cheatsheet · SQL, REST and light system design

## SQL patterns

```sql
-- rows with no match
SELECT c.name FROM customers c
LEFT JOIN orders o ON o.customer_id = c.id
WHERE o.id IS NULL;

-- count including zero (COUNT(*) would give 1)
SELECT c.name, COUNT(o.id) FROM customers c
LEFT JOIN orders o ON o.customer_id = c.id
GROUP BY c.id, c.name;

-- WHERE filters rows, HAVING filters groups
SELECT customer_id, COUNT(*) FROM orders
WHERE status = 'paid'
GROUP BY customer_id
HAVING COUNT(*) >= 3;

-- top N per group
WITH ranked AS (
    SELECT o.*, ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY created_at DESC) AS position
    FROM orders o
)
SELECT * FROM ranked WHERE position <= 2;

-- running total
SELECT day, revenue, SUM(revenue) OVER (ORDER BY day) FROM daily;

-- keyset pagination
SELECT * FROM orders WHERE id > :last_id ORDER BY id LIMIT 20;

-- optimistic locking (0 rows updated = conflict)
UPDATE accounts SET balance = :new, version = version + 1 WHERE id = :id AND version = :seen;
```

Logical order: `FROM` → `WHERE` → `GROUP BY` → `HAVING` → `SELECT` → `ORDER BY` → `LIMIT`.

## Traps

| Trap | Fix |
|---|---|
| `WHERE right.col = ...` after `LEFT JOIN` | Move the condition to `ON` |
| `x = NULL` | `x IS NULL` |
| `NOT IN (subquery with a NULL)` returns nothing | `NOT EXISTS` |
| `COUNT(*)` after joins counts joined rows | `COUNT(DISTINCT o.id)` |
| `SUM` over no rows is `NULL` | `COALESCE(SUM(x), 0)` |
| SQL built with f-strings | Placeholders: `execute("... WHERE city = ?", (city,))` |
| Query inside a loop (N+1) | One join or one `IN (...)` query |

`ROW_NUMBER` 1,2,3 · `RANK` 1,1,3 · `DENSE_RANK` 1,1,2 (for values 90, 90, 70).

## Indexes

- B-tree: equality, range, prefix `LIKE 'abc%'`, `ORDER BY`.
- Composite `(a, b)`: serves `a` and `a, b`; not `b` alone. Equality columns first.
- Not used: function on the column, `LIKE '%abc'`, type mismatch, low selectivity.
- Cost: slower writes, more storage.
- Check: `EXPLAIN` (PostgreSQL: `EXPLAIN ANALYZE`; look for `Seq Scan`).

## Transactions

ACID: Atomic, Consistent, Isolated, Durable.

| Level | Dirty read | Non-repeatable read | Phantom |
|---|---|---|---|
| `READ UNCOMMITTED` | Yes | Yes | Yes |
| `READ COMMITTED` (default PostgreSQL, Oracle, SQL Server) | No | Yes | Yes |
| `REPEATABLE READ` (default MySQL) | No | No | Yes |
| `SERIALIZABLE` | No | No | No |

| | Optimistic | Pessimistic |
|---|---|---|
| How | `version` column, check on update | `SELECT ... FOR UPDATE` |
| When | Conflicts are rare | Conflicts are frequent |

## REST

| Method | Use | Safe | Idempotent |
|---|---|---|---|
| `GET` | Read | Yes | Yes |
| `POST` | Create / action | No | No |
| `PUT` | Replace all | No | Yes |
| `PATCH` | Change some fields | No | Not guaranteed |
| `DELETE` | Remove | No | Yes |

| Code | Meaning |
|---|---|
| 200, 201, 202, 204 | OK, Created, Accepted, No Content |
| 400, 422 | Malformed request, invalid data |
| 401, 403 | Not authenticated, not allowed |
| 404, 409 | Not found, conflict |
| 429 | Rate limited |
| 500, 502, 503, 504 | Server bug, bad upstream, unavailable, upstream timeout |

- Pagination: `?limit=20&cursor=...`. Versioning: `/v1/...`.
- Retried `POST`: `Idempotency-Key` header, stored with the result.
- Session: state on the server, cookie, easy to revoke. JWT: signed claims, stateless, short-lived. OAuth 2.0: delegated access; OpenID Connect: login.
- REST: resources, HTTP + JSON. GraphQL: client picks fields, one endpoint. gRPC: binary, HTTP/2, internal services.

## System design: six steps

1. Requirements and numbers (users, requests per second, data size, latency, availability)
2. API (2-4 endpoints)
3. Data model and choice of store
4. Diagram: client → load balancer → stateless servers → database, cache, queue
5. Bottlenecks at 10× load
6. Failure modes

| Block | Gives you | Price |
|---|---|---|
| Load balancer | Horizontal scaling, health checks | Servers must be stateless |
| Cache (cache-aside, TTL) | Fast reads | Stale data, invalidation |
| Message queue | Absorbs peaks, decouples | At-least-once: idempotent consumers |
| Replication | Read scaling, failover | Replica lag |
| Sharding | Write and storage scaling | Cross-shard queries and transactions |
| CDN | Static content near the user | Invalidation |
| Rate limiter (token bucket) | Protection, fairness | Shared counters (Redis) |

Cache-aside: read cache → miss → read database → store with TTL. On write: update database, delete the cache key.

CAP: during a network partition choose consistency (refuse) or availability (answer, maybe stale).

## URL shortener in five lines

- `POST /v1/links` → 201 with a code; `GET /{code}` → 302 (or 301), 404, 410.
- `links(code PK, long_url, created_at, expires_at)`; key-value access.
- Code: counter → base 62; 7 characters ≈ 3.5 trillion.
- Far more reads than writes: cache-aside in Redis, read replicas, shard by hash of code.
- Failures: cache down → database with rate limit; replica lag → write the new link to the cache.
