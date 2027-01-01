# Cheatsheet · Concurrency and the JVM

## Threads and tasks

| | Returns | Throws checked | Run it with |
|---|---|---|---|
| `Runnable` | nothing | no | `executor.execute` / `submit`, `new Thread(r).start()` |
| `Callable<V>` | `V` | yes | `executor.submit` → `Future<V>` |

- `start()` creates a thread; `run()` is a plain method call.
- States: `NEW` → `RUNNABLE` ⇄ `BLOCKED` (monitor) / `WAITING` / `TIMED_WAITING` → `TERMINATED`.
- `InterruptedException`: rethrow it, or `Thread.currentThread().interrupt()`. Never swallow.

## Making shared state safe

| Tool | Atomic | Visible | Typical use |
|---|---|---|---|
| `synchronized` | yes | yes | Several statements as one unit |
| `volatile` | no | yes | Stop flag, published reference |
| `AtomicInteger` / `AtomicLong` / `AtomicReference` | yes (CAS) | yes | One counter or reference |
| `LongAdder` | yes | yes | Counter under heavy contention |
| `ReentrantLock` | yes | yes | `tryLock`, timeout, fairness |

```java
synchronized (lock) { count++; }
count.incrementAndGet();                       // AtomicInteger
lock.lock(); try { count++; } finally { lock.unlock(); }
```

- `count++` = read, add, write. Not atomic, not even when `volatile`.
- `synchronized` method locks `this` (static: the `Class`). Reads need the lock too.
- Race shapes: read-modify-write, check-then-act.

## Deadlock

- Four conditions: mutual exclusion, hold and wait, no preemption, circular wait.
- Prevent: one global lock order; or `tryLock(timeout)`; or fewer locks.
- Diagnose: `jstack <pid>` / `jcmd <pid> Thread.print` → `Found one Java-level deadlock`.

## Executors

| Factory | Threads | Queue | Risk |
|---|---|---|---|
| `newFixedThreadPool(n)` | `n` | unbounded | Queue grows without limit |
| `newCachedThreadPool()` | 0 to unlimited | none (hand-off) | Too many threads |
| `newSingleThreadExecutor()` | 1 | unbounded | Queue grows without limit |
| `newScheduledThreadPool(n)` | `n` | delay queue | |
| `newVirtualThreadPerTaskExecutor()` | one virtual thread per task | none | Not a pool |
| `ForkJoinPool.commonPool()` | about one per core | work stealing | Do not block in it |

- `shutdown()`: finish queued tasks. `shutdownNow()`: interrupt, return unstarted tasks. `awaitTermination(t)`: wait.
- Java 19+: `try (var executor = ...) { }` closes and waits.
- `submit` hides exceptions in the `Future`; `get()` throws `ExecutionException` (real error = cause).
- Sizing: CPU-bound ≈ number of cores; I/O-bound can be larger. Prefer a bounded queue.

## CompletableFuture

| Method | Meaning |
|---|---|
| `supplyAsync(fn, executor)` | Start an asynchronous task (common pool if no executor) |
| `thenApply(fn)` | Transform the result (`map`) |
| `thenCompose(fn)` | Chain a dependent asynchronous call (`flatMap`) |
| `thenCombine(other, fn)` | Combine two independent futures |
| `allOf(...)` / `anyOf(...)` | Wait for all / the first |
| `exceptionally(fn)` | Fallback value on failure |
| `handle(fn)` | Result or failure, both in one function |
| `orTimeout(t, unit)` | Fail with `TimeoutException` (Java 9) |
| `completeOnTimeout(v, t, unit)` | Default value on timeout (Java 9) |
| `join()` / `get()` | Block; unchecked `CompletionException` / checked `ExecutionException` |

## Concurrent collections

| Need | Use |
|---|---|
| Shared map | `ConcurrentHashMap` |
| Counter per key | `map.merge(key, 1L, Long::sum)` |
| Load once per key | `map.computeIfAbsent(key, k -> load(k))` |
| Read-mostly list (listeners) | `CopyOnWriteArrayList` |
| Producer-consumer | `ArrayBlockingQueue` / `LinkedBlockingQueue`: `put`, `take` |
| Legacy, one big lock | `Collections.synchronizedMap`, `Hashtable`, `Vector` |

`ConcurrentHashMap`: reads do not lock · writes lock one bin (Java 8+) · no `null` key or value · iterators never throw `ConcurrentModificationException` · `containsKey` + `put` and `get` + `put` are still races.

`wait`/`notify`: hold the monitor, `wait` in a `while` loop, prefer `notifyAll`. In real code: `BlockingQueue`.

`ThreadLocal`: one value per thread. On pool threads always `remove()` in `finally`.

## Virtual threads (final in Java 21, JEP 444)

| | Platform thread | Virtual thread |
|---|---|---|
| Backed by | One OS thread | A JVM object, mounted on a carrier thread |
| Cost | About 1 MB stack, slow to create | Small, created in huge numbers |
| Blocking I/O | Blocks the OS thread | Unmounts, the carrier runs another virtual thread |
| Pool them | Yes | Never; limit with a `Semaphore` |
| Good for | CPU work | Many tasks that wait (HTTP, JDBC) |

- Not faster for CPU-bound work.
- Pinning inside `synchronized`: Java 21 to 23 only; removed in Java 24 (JEP 491). Native calls still pin.
- Structured concurrency (`StructuredTaskScope`): still a preview API, including in Java 25.
- Scoped values: final in Java 25.

## JVM memory

| Area | Holds | Flag |
|---|---|---|
| Heap: young (eden, survivors) + old | Objects | `-Xms`, `-Xmx` |
| Stack, one per thread | Frames, local variables, references | `-Xss` |
| Metaspace (native memory) | Class metadata | `-XX:MaxMetaspaceSize` |

- JDK ⊃ JRE ⊃ JVM. `javac` → bytecode → interpreted → hot methods compiled by the JIT.
- GC roots: thread stacks, static fields, running threads. Unreachable = garbage. Cycles are not a problem.
- G1: default since Java 9. ZGC: sub-millisecond pauses, `-XX:+UseZGC`.
- Leaks: static collections, listeners never removed, `ThreadLocal` on pool threads, unclosed resources.
- `OutOfMemoryError`: heap full → heap dump. `StackOverflowError`: recursion too deep → read the trace.

## Tools

| Command | Gives you |
|---|---|
| `jps` | Process ids of running JVMs |
| `jstack <pid>` | Thread dump |
| `jcmd <pid> Thread.print` | Thread dump |
| `jcmd <pid> GC.heap_dump heap.hprof` | Heap dump |
| `jmap -dump:live,format=b,file=heap.hprof <pid>` | Heap dump |
| `jcmd <pid> VM.flags` | Active JVM flags |
| `-XX:+HeapDumpOnOutOfMemoryError` | Heap dump at the moment of the error |
| `-Xlog:gc*` | GC log |
