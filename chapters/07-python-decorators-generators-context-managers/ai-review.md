# Spot the AI mistake · Decorators, generators and context managers

Each snippet is the kind of code an AI assistant produces when asked for something simple. It runs, and the first manual try looks fine. Your job is the job you will have in an AI-assisted interview: read it, find what is wrong, explain the consequence, and say how you would fix it.

Set a timer for 3 minutes per snippet. Write your findings down before you open the answer.

## Snippet 1 · "Write a decorator that logs how long a function takes"

```python
import time


def timed(func):
    def wrapper(*args):
        start = time.time()
        func(*args)
        elapsed = time.time() - start
        print(f"{func.__name__} took {elapsed:.3f}s")
    return wrapper


@timed
def find_user(user_id, include_orders=False):
    """Loads a user from the database."""
    return {"id": user_id, "orders": [] if include_orders else None}
```

<details>
<summary>Answer</summary>

1. **The result is thrown away.** The wrapper calls `func(*args)` and returns nothing, so `find_user(1)` now returns `None`. The timing line is printed, which makes it look as if it works.
2. **No `**kwargs`.** `find_user(1, include_orders=True)` raises `TypeError: ... got an unexpected keyword argument`. The decorator changed the signature of every function it touches.
3. **No `functools.wraps`.** `find_user.__name__` is `"wrapper"` and the docstring is `None`. Logs, documentation and any framework that registers functions by name now see `wrapper`.
4. **Nothing is logged when the function raises.** The line after the call is skipped, so the slowest calls, the ones that end in a timeout, never appear. The measurement belongs in `finally`.
5. **Wrong clock.** `time.time()` is the wall clock and can jump when the system time is adjusted. Durations are measured with `time.perf_counter()`.
6. **`print` instead of logging.** Minor, but a library should use the `logging` module so that the application decides where the output goes.

Fix:

```python
def timed(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            logger.info("%s took %.3fs", func.__name__, time.perf_counter() - start)
    return wrapper
```

What to say in the interview: "I check three things in any decorator: does it pass all arguments, does it return the result, does it use `wraps`. This one fails all three."

</details>

## Snippet 2 · "The log file can be several GB. Write a function that returns its ERROR lines, and a report"

```python
def read_errors(path):
    f = open(path, encoding="utf-8")
    lines = f.readlines()
    errors = (line for line in lines if "ERROR" in line)
    f.close()
    return errors


def report(path):
    errors = read_errors(path)
    print(f"{len(list(errors))} errors found")
    for line in errors:
        print(line.strip())
```

<details>
<summary>Answer</summary>

1. **It only looks lazy.** `f.readlines()` loads the whole file into a list. The generator expression on the next line filters a list that is already in memory. With a file of several GB the process runs out of memory, which is the one case the prompt asked to handle.
2. **The generator is consumed twice.** `len(list(errors))` exhausts it. The `for` loop that follows gets nothing, so the report prints the count and then not a single line. No exception, no warning.
3. **File not closed on failure.** If `readlines()` raises (bad encoding, I/O error), `f.close()` is skipped. Use `with`.

Careful with the obvious repair. This version fails with `ValueError: I/O operation on closed file`, because the `with` block ends when the function returns, before anyone reads from the generator:

```python
def read_errors(path):
    with open(path, encoding="utf-8") as f:
        return (line for line in f if "ERROR" in line)
```

Fix: make the function itself a generator, so that the file stays open while the consumer iterates, and count in the same single pass.

```python
def read_errors(path):
    with open(path, encoding="utf-8") as f:
        for line in f:                  # one line in memory at a time
            if "ERROR" in line:
                yield line.rstrip("\n")


def report(path):
    count = 0
    for line in read_errors(path):
        print(line)
        count += 1
    print(f"{count} errors found")
```

</details>

## Snippet 3 · "Write a context manager that commits a database transaction, or rolls it back on error"

```python
class Transaction:
    """with Transaction(connection): ... commits on success, rolls back on error."""

    def __init__(self, connection):
        self.connection = connection

    def __enter__(self):
        print("Transaction started")

    def __exit__(self, exc_type, exc_value, traceback):
        if exc_type:
            self.connection.rollback()
            print(f"Transaction failed: {exc_value}")
        else:
            self.connection.commit()
        return True


def transfer(connection, source, target, amount):
    with Transaction(connection):
        connection.execute("UPDATE accounts SET balance = balance - ? WHERE id = ?", (amount, source))
        connection.execute("UPDATE accounts SET balance = balance + ? WHERE id = ?", (amount, target))
    return "transfer complete"
```

<details>
<summary>Answer</summary>

1. **`__exit__` returns `True`, so every exception is swallowed.** When an `UPDATE` fails, the transaction is rolled back, a line is printed, and execution continues after the `with` block: `transfer` returns `"transfer complete"` for a transfer that did not happen. The same `return True` also swallows a `NameError` from a typo in the block and a `KeyboardInterrupt`.
2. **The error only goes to `print`.** The caller gets no exception and no return value that signals failure, and nothing reaches the logs or the monitoring.
3. **`__enter__` returns nothing.** `with Transaction(connection) as tx:` binds `None` to `tx`. Return `self` or the connection.

Fix: roll back and let the exception propagate.

```python
    def __enter__(self):
        return self.connection

    def __exit__(self, exc_type, exc_value, traceback):
        if exc_type is None:
            self.connection.commit()
        else:
            self.connection.rollback()
        return False        # the caller must see the error
```

Also worth saying: a `sqlite3` connection already works as a context manager that commits or rolls back (`with connection:`), and SQLAlchemy has `with session.begin():`. Ask whether the custom class is needed at all.

</details>

## The habit to build

For any decorator, generator or context manager an assistant writes, ask these five questions:

1. Decorator: does the wrapper pass `*args, **kwargs`, return the result, and use `functools.wraps`?
2. What happens when the wrapped function or the `with` block raises? Is the cleanup in `finally`, and is the exception still visible to the caller?
3. Is it really lazy, or is there a `list(...)`, `readlines()` or `sorted(...)` hiding in the pipeline?
4. Is an iterator used twice?
5. Does the standard library already do this (`lru_cache`, `contextlib`, `itertools`)?
