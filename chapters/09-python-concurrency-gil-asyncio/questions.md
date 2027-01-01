# Interview questions · Concurrency: the GIL, threads and asyncio

Cover the answer, say yours aloud, then compare. A good answer is two or three sentences plus one example. The "Follow-up" lines are what interviewers usually ask next.

### 1. What is the GIL?

The Global Interpreter Lock is a lock in CPython that a thread must hold to execute Python bytecode, so only one thread runs Python code at a time. It exists because CPython's reference counting is not thread-safe, and one lock was the simplest way to protect it. The effect is that threads do not make CPU-bound Python code faster, but they still help with I/O, because a thread releases the GIL while it waits.

**Follow-up:** Is the GIL part of the Python language? No, it is a CPython implementation detail. There is also a free-threaded CPython build without it.

### 2. If only one thread runs at a time, do I still need locks?

Yes. The GIL protects the interpreter's internals, not my invariants. `counter += 1` is a read, an add and a store, and the GIL can pass to another thread between them, so updates get lost. Any read-modify-write or check-then-act on shared state needs a `Lock`.

**Follow-up:** How do you avoid locks altogether? Do not share state: pass work and results through a `queue.Queue`, or return values from pool tasks and combine them in one thread.

### 3. When do you use threads, multiprocessing or asyncio?

I ask whether the work waits or computes. For I/O-bound work with blocking libraries I use a thread pool. For I/O-bound work with very many connections and async libraries I use asyncio. For CPU-bound pure Python I use processes, because each process has its own GIL.

**Follow-up:** Why not always asyncio for I/O? Every library in the call path must be async. One blocking driver blocks the whole loop, and then a thread pool is simpler.

### 4. What is the difference between concurrency and parallelism?

Concurrency is dealing with several tasks in overlapping time periods; they may take turns on one core. Parallelism is executing several tasks at the same instant on several cores. asyncio and GIL-bound threads give concurrency; processes give parallelism.

### 5. How would you speed up a CPU-bound function in Python?

First measure and look for a better algorithm or a library that does the work in C, such as NumPy. If it must stay pure Python, I split the input and use a `ProcessPoolExecutor`. Threads would not help because of the GIL.

**Follow-up:** What does multiprocessing cost? Process start-up, and pickling every argument and result. Large objects are copied, and lambdas or open connections cannot be sent at all.

### 6. What is a coroutine, and how is it different from a task?

A coroutine is what you get when you call an `async def` function: an object that can be paused at each `await`. Nothing runs until it is awaited or wrapped in a task. A task is a coroutine scheduled on the event loop, so it makes progress concurrently with the code that created it.

**Follow-up:** What happens if you forget `await`? The function body never runs, and Python prints "coroutine ... was never awaited" when the object is garbage collected.

### 7. What is the event loop?

It is the scheduler of asyncio: a single thread that keeps a queue of ready tasks and a list of things being waited for, such as sockets and timers. It runs one task until that task reaches an `await` that cannot complete yet, then picks the next ready task. There is no pre-emption; a task gives up control only at `await`.

### 8. What happens if you call a blocking function inside `async def`?

The whole event loop stops until the call returns, because the loop has only one thread. Every other request waits, so a server looks frozen. I use an async library for that call, or move it off the loop with `await asyncio.to_thread(func, args)`.

**Follow-up:** How do you find such a call? asyncio's debug mode logs callbacks that run longer than 100 ms. In review I look for `requests`, `time.sleep` and synchronous database drivers inside `async def`.

### 9. `asyncio.gather` or `TaskGroup`?

Both run awaitables concurrently. `gather` returns a list of results in argument order; if one fails it raises that exception but the others keep running. `TaskGroup`, since Python 3.11, cancels the remaining tasks when one fails and raises an `ExceptionGroup`, so nothing is left running. I use `TaskGroup` in new code and `gather(..., return_exceptions=True)` when I want every result or error.

### 10. How do you stop asyncio code from opening 10,000 connections at once, or waiting for ever?

I limit concurrency with an `asyncio.Semaphore`: each task does `async with semaphore:` around the call, so at most N are in flight. I bound time with `async with asyncio.timeout(seconds):`, or `asyncio.wait_for` before 3.11. Both raise `TimeoutError` and cancel the slow call.

### 11. How does cancellation work in asyncio?

`task.cancel()` requests cancellation, and the task receives `asyncio.CancelledError` at the `await` where it is suspended. It can clean up in `finally` and should let the exception propagate. `CancelledError` derives from `BaseException`, so `except Exception` does not catch it by accident. Timeouts and task groups use the same mechanism.

### 12. In `concurrent.futures`, what is the difference between `map` and `submit`?

`map` applies one function to an iterable and yields results in input order; an exception is raised when I reach that result. `submit` returns a `Future` per call, which I can pass to `as_completed` to handle results in completion order and deal with each error separately.

**Follow-up:** What is a common bug with `submit`? Never calling `result()`. The exception stays inside the future and the failure is silent.

### 13. Is Python getting rid of the GIL?

There is a free-threaded build of CPython, from PEP 703. It was experimental in 3.13 and has been officially supported since 3.14, but it is still a separate, optional build, and the default interpreter keeps the GIL. It runs threads in parallel at the price of some single-threaded speed, and C extensions must declare support or the GIL is switched back on. Python 3.14 also added subinterpreters to the standard library: isolated interpreters in one process, each with its own GIL.

**Follow-up:** Does free threading mean locks are no longer needed? The opposite. Races that the GIL made rare become likely, so correct locking matters more.

### 14. How do Python threads compare with Java threads?

Java threads run in parallel on several cores, so Java uses threads for CPU-bound work and has a rich toolkit: `synchronized`, atomics, concurrent collections. CPython threads take turns because of the GIL, so they are for I/O only, and CPU-bound work goes to processes. For many concurrent I/O tasks Java 21 has virtual threads, where blocking code is cheap; Python has asyncio, where every suspension point is an explicit `await`.
