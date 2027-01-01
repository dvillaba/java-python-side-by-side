# Interview questions · SQL, REST and light system design

Cover the answer, say yours aloud, then compare. A good answer is two or three sentences plus one example. The "Follow-up" lines are what interviewers usually ask next.

### 1. What is the difference between `INNER JOIN` and `LEFT JOIN`?

An inner join returns only the rows that have a match in both tables. A left join returns every row of the left table, and fills the right-hand columns with `NULL` where there is no match. So customers joined to orders with an inner join lose the customers who never ordered; with a left join they stay.

**Follow-up:** How do you find customers with no orders? `LEFT JOIN orders ... WHERE orders.id IS NULL`, or `WHERE NOT EXISTS (SELECT 1 FROM orders ...)`.

**Follow-up:** Why `IS NULL` and not `= NULL`? `NULL` means unknown, so any comparison with it is unknown and `WHERE` treats that as false. For the same reason `NOT IN` with a list that contains a `NULL` returns no rows; I use `NOT EXISTS`.

### 2. What is the difference between `WHERE` and `HAVING`?

`WHERE` filters rows before they are grouped, so it cannot use aggregates. `HAVING` filters the groups after aggregation, so it can: `HAVING COUNT(*) >= 3`. A condition on a plain column belongs in `WHERE`, because it removes rows early and can use an index.

### 3. How do you get the top N rows per group, for example the two most recent orders of each customer?

With a window function. `ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY created_at DESC)` numbers each customer's orders from the newest. I put that in a CTE or subquery and filter `WHERE position <= 2` outside, because a window function cannot be used in `WHERE`.

**Follow-up:** `ROW_NUMBER`, `RANK` or `DENSE_RANK`? They differ on ties: for 90, 90, 70 they give 1,2,3, then 1,1,3, then 1,1,2.

### 4. What is an index, and when is it not used?

An index is a sorted structure, usually a B-tree, over one or more columns with pointers to the rows, so the database can search instead of scanning the table. It is not used when I wrap the column in a function, when a `LIKE` pattern starts with a wildcard, when the types do not match, or when the condition matches so much of the table that a scan is cheaper. In a composite index the order matters: `(a, b)` does not help a query that filters only on `b`.

**Follow-up:** Why not index every column? Each index must be updated on every write and takes space. I index what the important queries filter, join and sort on.

### 5. A query is slow. What do you do?

I run `EXPLAIN` (with `ANALYZE` in PostgreSQL) and read the plan: is there a full table scan on a large table, a wrong join order, a sort of many rows? Then I check that the filter and join columns are indexed and that the query is written so the index can be used. I also check whether the real problem is the number of queries, N+1, not one slow query.

### 6. What does ACID mean?

Atomicity: a transaction happens completely or not at all. Consistency: constraints hold before and after. Isolation: concurrent transactions do not see each other's intermediate state, to the degree the isolation level defines. Durability: once committed, the change survives a crash.

**Follow-up:** Which isolation levels are there? Read uncommitted allows dirty reads. Read committed prevents them and is the default in PostgreSQL. Repeatable read also stops a row from changing between two reads in one transaction, and is the default in MySQL. Serializable also prevents phantom rows and behaves as if transactions ran one after another.

**Follow-up:** What is a phantom read? I run the same query twice in one transaction and the second time there are new rows, inserted and committed by another transaction.

### 7. Optimistic or pessimistic locking?

Optimistic locking does not lock. Each row has a version, and the update says `WHERE id = ? AND version = ?`; if no row is updated, someone changed it first and I retry or return a conflict. Pessimistic locking takes the row lock first with `SELECT ... FOR UPDATE`, and others wait. I use optimistic when conflicts are rare, which is most web applications, and pessimistic when they are frequent or a retry is expensive.

### 8. What is SQL injection, and how do you prevent it?

It happens when user input is concatenated into the SQL text, so the input can change the statement: `' OR '1'='1` returns every row. The fix is parameterised queries: the SQL has placeholders and the values are sent separately, so they are never parsed as SQL. Things that cannot be parameters, such as a column name for sorting, are checked against a fixed list.

### 9. What is the N+1 problem?

Code loads a list with one query and then runs one more query for each element, usually through an ORM's lazy relationship. With 500 rows that is 501 round trips. I fix it by loading the related data in the same query with a join, or in one second query with `IN`; in JPA that is `JOIN FETCH` or an entity graph, in SQLAlchemy `selectinload`.

### 10. Offset pagination or keyset pagination?

Offset pagination is `LIMIT 20 OFFSET 10000`: simple, and you can jump to any page, but the database reads and discards the skipped rows, and results shift if rows are inserted meanwhile. Keyset pagination remembers the last key seen and asks for `WHERE id > :last ORDER BY id LIMIT 20`: it uses the index, costs the same on any page and is stable, but it only moves forward and back.

### 11. When would you choose a NoSQL database?

My default is relational, because of joins, constraints and transactions. I choose NoSQL when the access pattern is simple and the scale is large, such as lookups by key in a key-value store, when the data is naturally a nested document with a changing shape, or when the write volume needs horizontal partitioning from the start. I say what I give up: joins, and often strong consistency.

### 12. Which HTTP methods are idempotent, and why does it matter?

`GET`, `PUT` and `DELETE` are idempotent: repeating the call leaves the same state as one call. `POST` is not, and `PATCH` is not guaranteed to be. It matters because networks fail: a client or a proxy can safely retry an idempotent request after a timeout, but retrying a `POST` may create two orders.

**Follow-up:** How do you make a `POST` safe to retry? The client sends an idempotency key; the server stores it with the result and returns the same result when the key comes again.

### 13. What is the difference between 401 and 403? Between `PUT` and `PATCH`?

401 means "I do not know who you are": the credentials are missing or invalid, and logging in may help. 403 means "I know who you are and you may not do this". `PUT` replaces the whole resource with the representation sent; `PATCH` changes only the fields sent.

### 14. Sessions or JWT?

With a session the server keeps the state and the client holds only a session id in a cookie; it is easy to revoke, but every server needs the session store. A JWT is a signed token with the claims inside, so any server can verify it without a lookup, which suits several services. It is hard to revoke before it expires, so I keep access tokens short-lived and use a refresh token.

### 15. How do you approach a system design question?

I clarify the requirements and put numbers on them first: users, reads and writes per second, data size. Then the API, the data model, and a simple diagram with a load balancer, stateless servers and a database. After that I look for the bottleneck at ten times the load and add a cache, replicas, a queue or sharding where it is needed, and I finish with the failure modes.

**Follow-up:** Where would you add a cache, and what can go wrong? In front of the read-heavy queries, with cache-aside and a TTL. The risks are stale data after a write, so I delete the key on update, and many simultaneous misses when a popular key expires.

**Follow-up:** What does the CAP theorem say? When a network partition splits a distributed system, each side must either refuse requests, to stay consistent, or answer with data that may be stale, to stay available. The choice can differ per feature: payments choose consistency, a product catalogue chooses availability.
