# 09 · Concurrency: the GIL, threads and asyncio

**Time: 1 h** · theory 25 min · questions 10 min · AI review 5 min · practice 20 min

"What is the GIL?" is the most asked Python-specific question for anyone who claims backend experience, and the follow-up is always "so how do you run things in parallel?". Interviewers want one thing: that you can look at a workload and choose between threads, processes and asyncio, with a reason. If you come from Java, they also want to hear that you know where the two languages differ.

## What you should be able to do after this chapter

- Explain what the GIL is, why CPython has it, and what it does and does not protect.
- Classify work as CPU-bound or I/O-bound and pick threads, processes or asyncio.
- Protect shared state with a `Lock` and explain why `counter += 1` needs one.
- Use `ThreadPoolExecutor` and `ProcessPoolExecutor`, and choose between `map` and `as_completed`.
- Write asyncio code with tasks, a timeout and a concurrency limit, and spot a blocking call inside a coroutine.
- Say in three sentences where the free-threaded build and subinterpreters stand today.

## 1. The GIL

The **Global Interpreter Lock** is a lock inside CPython. A thread must hold it to run Python bytecode, so **only one thread runs Python code at a time**, however many cores you have.

Why it exists: CPython manages memory with reference counting, and the counters are not thread-safe. One big lock is the simplest way to protect them. It keeps single-threaded code fast and C extensions easy to write.

A thread gives it up when it blocks (network and file I/O, `time.sleep`, waiting for a lock), when a C extension releases it for heavy work (NumPy, `zlib`), and when another thread is waiting and the switch interval (5 ms by default) has passed.

Two consequences, and interviewers want both:

1. Threads **do not speed up CPU-bound pure Python**. Four threads doing four CPU-heavy jobs take as long as one thread doing them in turn.
2. Threads **do help I/O-bound work**, because a thread that waits for the network is not holding the GIL.

The GIL is a CPython detail, not part of the language. And it protects the interpreter, **not your data**: you still need locks (section 3).

## 2. CPU-bound or I/O-bound: the decision table

Ask first: is it waiting or computing? **I/O-bound** work spends its time waiting (HTTP calls, database queries, files). **CPU-bound** work spends it computing (parsing, image processing, maths in pure Python).

| Workload | Use | Why |
|---|---|---|
| I/O-bound, blocking libraries, tens to hundreds of calls | Threads (`ThreadPoolExecutor`) | The GIL is released while a thread waits |
| I/O-bound, thousands of connections, async libraries | `asyncio` | One thread, very cheap tasks, no thread per connection |
| CPU-bound pure Python | Processes (`ProcessPoolExecutor`) | Each process has its own interpreter and its own GIL |
| CPU-bound inside a C library that releases the GIL | Threads can work | The heavy part runs outside the GIL |

## 3. Threads and locks

```python
counter = 0
lock = threading.Lock()

def work():
    global counter
    for _ in range(200_000):
        counter = add_one(counter)      # read ... a switch can happen here ... write

threads = [threading.Thread(target=work) for _ in range(8)]
for t in threads: t.start()
for t in threads: t.join()
print(counter)                          # expected 1600000, prints for example 1125100
```

The classic question: **why is `counter += 1` a race if the GIL allows only one thread at a time?** Because it is not one step. It is read, add, store, and the GIL can change hands between the steps. Two threads read 5, both store 6, and one update is lost. The GIL keeps the interpreter's own structures consistent. It does not make a line of your code atomic.

A trap for your demo: current CPython switches threads only at certain points, such as function calls and loop jumps, so the bare line `counter += 1` often survives a test on the default build. The version above, with a call (`add_one` returns `value + 1`) between the read and the write, loses updates every time. Nothing in the language guarantees the lucky case, and the free-threaded build (section 7) has no GIL to hide it. The fix is the same everywhere:

```python
with lock:                              # acquire, and release even if the body raises
    counter = add_one(counter)
```

- **Check-then-act** is the same bug: `if key not in cache: cache[key] = load(key)` needs a lock around both steps.
- Two threads that take two locks in different orders can deadlock. Always take locks in the same order.
- `queue.Queue` is thread-safe. Prefer passing work through a queue to sharing state: producers `put`, workers `get`.

## 4. Processes

`multiprocessing` and `ProcessPoolExecutor` start separate Python processes. Each has its own memory and its own GIL, so CPU-bound code really runs in parallel. The price:

- **Pickling.** Arguments and results are serialised with `pickle` and copied between processes. Sending a 500 MB list to every worker can cost more than the work itself. Send small inputs (a file name, a range), return small results.
- **Only picklable things cross.** Top-level functions work; lambdas, open files and database connections do not.
- **Start-up cost.** A process takes much longer to start than a thread. Reuse a pool.
- **The `__main__` guard.** With the `spawn` and `forkserver` start methods the child imports your main module, so code that starts processes must sit under `if __name__ == "__main__":`. `spawn` is the default on Windows and macOS. On Linux the default changed from `fork` to `forkserver` in Python 3.14.

## 5. `concurrent.futures`: one API for both pools

```python
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

def slow_len(word):                     # stands for a blocking call
    time.sleep(0.01 * len(word))
    return len(word)

words = ["banana", "fig", "apple"]
with ThreadPoolExecutor(max_workers=3) as pool:
    print(list(pool.map(slow_len, words)))          # [6, 3, 5]  input order

    futures = {pool.submit(slow_len, w): w for w in words}
    for future in as_completed(futures):            # completion order
        print(futures[future], future.result())     # fig 3, apple 5, banana 6
```

| | `pool.map(fn, items)` | `pool.submit(fn, x)` + `as_completed` |
|---|---|---|
| Result order | Input order | Completion order |
| Errors | Raised when you reach that result | `future.result()` raises; you handle each one |
| Use when | Same function over a list | You want results as they arrive, or per-task error handling |

Swap `ThreadPoolExecutor` for `ProcessPoolExecutor` and the code stays the same. Two traps: a future whose `result()` you never call **hides its exception**, and a pool you never shut down leaks threads, so use `with`.

## 6. asyncio

asyncio runs many tasks on **one thread**. An **event loop** runs a coroutine until it reaches an `await` on something that is not ready, then runs another one. Switching happens only at `await`. That is cooperative scheduling: cheap, with fewer races, but one coroutine that does not `await` stops everything.

### Coroutine, task, `await`, `asyncio.run`

```python
import asyncio

async def fetch(name, delay):
    await asyncio.sleep(delay)          # stands for a network call
    return name

async def main():
    coro = fetch("a", 0.1)              # a coroutine object: nothing has run yet
    task = asyncio.create_task(fetch("b", 0.1))   # a Task: scheduled on the loop now
    print(await coro, await task)       # a b

asyncio.run(main())                     # creates the loop, runs main, closes the loop
```

- Calling an `async def` function does not run it. It returns a **coroutine**. Forget the `await` and you get `RuntimeWarning: coroutine 'fetch' was never awaited`, and the work never happens.
- `await coro` runs it and waits: **sequential**. Two awaits of 0.1 s take 0.2 s.
- A **Task** wraps a coroutine and runs it concurrently with the code that created it. Keep a reference: the loop holds only a weak one.
- `asyncio.run` is the entry point. The old `asyncio.get_event_loop().run_until_complete(...)` raises `RuntimeError` on Python 3.14 and later when no loop exists.

### Running things concurrently: `gather` vs `TaskGroup`

```python
results = await asyncio.gather(fetch("a", 0.1), fetch("b", 0.1))   # ['a', 'b'] after 0.1 s

async with asyncio.TaskGroup() as group:                            # Python 3.11+
    first = group.create_task(fetch("a", 0.1))
    second = group.create_task(fetch("b", 0.1))
print(first.result(), second.result())                              # a b
```

| | `asyncio.gather` | `asyncio.TaskGroup` (3.11+) |
|---|---|---|
| Results | A list, in argument order | `task.result()` after the block |
| One task fails | That exception is raised; **the others keep running** | The others are **cancelled**; raises an `ExceptionGroup` |
| Collect errors instead | `return_exceptions=True` puts them in the list | Catch with `except*` |

Prefer `TaskGroup` in new code: nothing is left running behind your back.

### Timeouts, limits and the blocking trap

```python
try:
    async with asyncio.timeout(2):      # 3.11+; older: await asyncio.wait_for(call(), 2)
        data = await call()
except TimeoutError:
    data = None                         # the slow call has been cancelled

semaphore = asyncio.Semaphore(10)       # at most 10 requests in flight

async def limited(url):
    async with semaphore:
        return await fetch_url(url)
```

The trap interviewers and reviewers look for first: **a blocking call inside `async def`**.

```python
async def bad():   time.sleep(0.1)                       # blocks the whole event loop
async def good():  await asyncio.sleep(0.1)
async def fixed(): await asyncio.to_thread(time.sleep, 0.1)   # run blocking code in a thread

await asyncio.gather(bad(), bad(), bad())       # 0.3 s: one after another
await asyncio.gather(good(), good(), good())    # 0.1 s
await asyncio.gather(fixed(), fixed(), fixed()) # 0.1 s
```

`requests.get`, `time.sleep`, a synchronous database driver or a long pure-Python loop inside a coroutine freezes every other task. Use an async library, or wrap the call in `asyncio.to_thread` (3.9+).

**Cancellation.** `task.cancel()` raises `asyncio.CancelledError` inside the task at the `await` where it is suspended. Timeouts and `TaskGroup` are built on this. `CancelledError` is a `BaseException`, so `except Exception` does not swallow it. Put clean-up in `try/finally` or `async with`, and if you catch `CancelledError` yourself, re-raise it.

## 7. Free threading and subinterpreters: what to say

- **Free-threaded build (PEP 703).** A build of CPython with no GIL, so threads run Python code on several cores. It was experimental in Python 3.13 and has been **officially supported since 3.14** (PEP 779). In 3.15 it is still an **optional, separate build** (`python3.15t`); the default `python3` keeps the GIL. Single-threaded code runs somewhat slower on it (roughly 5-10 % in 3.14, according to the release notes), and importing a C extension that is not marked as compatible switches the GIL back on.
- **It does not remove the need for locks.** It removes the lock that was hiding your races. Today you would still use processes for CPU-bound work unless every dependency supports the free-threaded build.
- **Subinterpreters (PEP 734).** Since 3.14, `concurrent.interpreters` and `InterpreterPoolExecutor` run several interpreters in one process. Each has its own GIL, so threads in different interpreters run in parallel. They share no objects: most arguments and results are copied with `pickle`. Think "the isolation of processes without leaving the process". Many third-party C extensions do not support them yet.

## 8. Compared with Java

| | Java ([chapter 04](../04-java-concurrency-jvm/README.md)) | Python (CPython) |
|---|---|---|
| Threads use several cores | Yes | Not with the GIL (the default build) |
| CPU-bound parallelism | Threads, `ForkJoinPool`, parallel streams | Processes |
| Many concurrent I/O tasks | Virtual threads (Java 21): ordinary blocking code | asyncio: explicit `async`/`await` |
| A blocking call | Parks the virtual thread; others continue | Blocks the whole event loop |
| Pool and result | `ExecutorService`, `Future`, `CompletableFuture` | `Executor`, `Future`; asyncio `Task` |
| Shared state | `synchronized`, `ReentrantLock`, atomics, `ConcurrentHashMap` | `threading.Lock`, `queue.Queue`; no atomic classes |

The sentence that shows you know both: "Java threads are truly parallel, so Java needs visibility rules such as `volatile`. Python threads take turns, so you use processes for CPU work, and asyncio makes every switch point visible as an `await`, where Java's virtual threads hide it."

## Spot the AI mistake

Open [ai-review.md](ai-review.md). Two snippets that an assistant could plausibly produce: an asyncio downloader and a thread pool. Find the defects before you open the answers, and say your reasoning aloud.

## Practice (20 min)

Code is in [`python/ch09`](../../python/ch09), tests in [`python/tests/ch09`](../../python/tests/ch09).

1. **`fetching.fetch_all`**: run an async function over many items with a concurrency limit; results in input order.
2. **`fetching.fetch_with_fallback`**: an async call with a timeout and a fallback value.
3. **`threads.parallel_map`**: run a blocking function over many items on a thread pool; results in input order.

Set up once, then run the tests from the `python` folder:

```bash
cd python
python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt   # once
pytest tests/ch09
```

They fail until you implement the `TODO`s. The tests call `asyncio.run(...)` themselves and pass in fake async functions, which is also how you would test such code in an interview. To check the reference solutions, run `SOLUTIONS=1 pytest tests/ch09`. They are in [`solutions/python/ch09`](../../solutions/python/ch09). Try for 20 minutes before you look.

## Summary

1. The GIL lets one thread at a time run Python bytecode in CPython. It protects the interpreter, not your data.
2. Threads do not speed up CPU-bound pure Python; they do speed up I/O-bound work, because waiting releases the GIL.
3. Ask "waiting or computing?": threads or asyncio for I/O, processes for CPU.
4. `counter += 1` is read, add, store. Use a `Lock` for every read-modify-write and every check-then-act.
5. Processes run in parallel but pay for start-up and for pickling arguments and results.
6. `concurrent.futures`: `map` gives input order, `as_completed` gives completion order. Use `with`, and call `result()` or errors disappear.
7. asyncio is one thread. Tasks switch only at `await`; a coroutine does nothing until it is awaited or wrapped in a task.
8. `gather` leaves other tasks running on failure; `TaskGroup` (3.11+) cancels them. Limit concurrency with a `Semaphore`, bound waits with `asyncio.timeout`.
9. Never block inside `async def`. Use an async library or `asyncio.to_thread`.
10. Free threading: experimental in 3.13, supported since 3.14, still a separate optional build. Java threads are parallel; Python's default threads take turns.

Next: [10 · FastAPI, pytest and packaging](../10-python-fastapi-pytest-packaging/README.md)
