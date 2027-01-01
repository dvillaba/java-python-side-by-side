# Cheatsheet · Concurrency: the GIL, threads and asyncio

## The GIL in four lines

- One lock in CPython; only the thread that holds it runs Python bytecode.
- Exists because reference counting is not thread-safe.
- Released while a thread blocks (I/O, `sleep`, locks) and by some C extensions.
- Protects the interpreter, not your data. You still need locks.

## Which tool

| Workload | Tool |
|---|---|
| I/O-bound, blocking libraries | `ThreadPoolExecutor` |
| I/O-bound, very many connections, async libraries | `asyncio` |
| CPU-bound pure Python | `ProcessPoolExecutor` |
| Blocking call needed inside async code | `await asyncio.to_thread(func, *args)` |

## Threads

```python
lock = threading.Lock()
with lock:                    # every read-modify-write and check-then-act
    counter += 1

q = queue.Queue()             # thread-safe hand-off
q.put(item); item = q.get()
```

- `counter += 1` = read, add, store. Not atomic.
- Same lock order everywhere, or deadlock.
- `RLock`: the owning thread may acquire it again.

## concurrent.futures

```python
with ThreadPoolExecutor(max_workers=8) as pool:       # or ProcessPoolExecutor
    results = list(pool.map(func, items))             # input order
    futures = [pool.submit(func, x) for x in items]
    for future in as_completed(futures):              # completion order
        future.result()                               # raises the worker's exception
```

- No `result()` call = the exception is never seen.
- Processes: arguments and results are pickled; no lambdas; `if __name__ == "__main__":` guard.
- Process start method: `spawn` on Windows and macOS, `forkserver` on Linux since 3.14.

## asyncio

```python
async def main():
    async with asyncio.TaskGroup() as group:          # 3.11+
        t1 = group.create_task(fetch(1))
        t2 = group.create_task(fetch(2))
    return t1.result(), t2.result()

asyncio.run(main())
```

| Need | Use |
|---|---|
| Run and wait, in order | `await coro()` |
| Start now, await later | `asyncio.create_task(coro())` (keep the reference) |
| Many at once, results in order | `await asyncio.gather(*coros)` |
| Many at once, cancel the rest on failure | `asyncio.TaskGroup()` (3.11+) |
| Time limit | `async with asyncio.timeout(2):` (3.11+) or `asyncio.wait_for(aw, 2)` |
| At most N at once | `async with asyncio.Semaphore(N):` |
| Blocking function | `await asyncio.to_thread(func, *args)` (3.9+) |
| Sleep | `await asyncio.sleep(1)`, never `time.sleep(1)` |

| | `gather` | `TaskGroup` |
|---|---|---|
| On first failure | Raises it; the rest keep running | Cancels the rest; raises `ExceptionGroup` |
| Errors as values | `return_exceptions=True` | `except*` |

- Calling `async def` returns a coroutine. Nothing runs until `await` or `create_task`.
- Tasks switch only at `await`.
- Timeout raises the built-in `TimeoutError` and cancels the inner call.
- `CancelledError` is a `BaseException`. Clean up in `finally`, then let it propagate.

## Free threading and subinterpreters

| | Status |
|---|---|
| Free-threaded build (PEP 703) | Experimental in 3.13, officially supported since 3.14 (PEP 779), still a separate optional build (`python3.15t`) |
| Cost | Slower single-threaded code; incompatible C extensions re-enable the GIL |
| Check | `sys._is_gil_enabled()` |
| Subinterpreters (PEP 734) | `concurrent.interpreters`, `InterpreterPoolExecutor` since 3.14; own GIL each, no shared objects |

## Java vs Python

| | Java | Python |
|---|---|---|
| Parallel threads | Yes | Not with the GIL |
| CPU-bound | Threads, `ForkJoinPool` | Processes |
| Mass I/O | Virtual threads (21) | asyncio |
| Blocking call | Parks the virtual thread | Blocks the event loop |
| Pools | `ExecutorService` | `concurrent.futures` |
| Locks | `synchronized`, `ReentrantLock`, atomics | `threading.Lock`, `queue.Queue` |
