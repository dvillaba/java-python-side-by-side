# Interview questions · Concurrency and the JVM

Cover the answer, say yours aloud, then compare. A good answer is two or three sentences plus one example. The "Follow-up" lines are what interviewers usually ask next.

### 1. What is a race condition? Why is `count++` not thread-safe?

A race condition is a bug where the result depends on how the threads interleave. `count++` is three steps, read, add and write, so two threads can read the same value and one increment is lost. I fix it with `synchronized`, an `AtomicInteger`, or by not sharing the variable at all.

**Follow-up:** Does `volatile` fix it? No. `volatile` makes writes visible to other threads, but the three steps are still not atomic.

### 2. What is the difference between `synchronized` and `volatile`?

`synchronized` gives mutual exclusion and visibility: only one thread runs the block, and its changes are visible to the next thread that takes the lock. `volatile` gives only visibility for one variable, with no locking. So `volatile` is enough for a flag that one thread sets and others read, and not enough for any read-modify-write.

**Follow-up:** Which lock does a synchronized method use? The monitor of `this`; for a static method, the monitor of the `Class` object.

### 3. How do the atomic classes work without locks?

They use compare-and-set, a CPU instruction that writes a new value only if the current value is still the one the thread read. `incrementAndGet` reads, computes and tries the CAS, and retries if another thread was faster. No thread blocks, which makes atomics fast for single variables.

**Follow-up:** When would you use `ReentrantLock` instead of `synchronized`? When I need `tryLock`, a timeout, interruptible waiting or fairness. Then I must unlock in a `finally` block.

### 4. What is a deadlock and how do you prevent it?

Two or more threads each hold a lock and wait for a lock that another one holds, so none can continue. It needs four conditions: mutual exclusion, hold and wait, no preemption and circular wait. The usual prevention is to take locks always in the same global order, which makes the circular wait impossible; `tryLock` with a timeout is another option.

**Follow-up:** How do you find one in production? A thread dump with `jstack` or `jcmd <pid> Thread.print`. The JVM reports "Found one Java-level deadlock" with the threads and the locks involved.

### 5. Why use an `ExecutorService` instead of creating threads?

Platform threads are expensive to create and each one reserves stack memory, so a thread per task does not scale and can crash the process under load. An executor reuses a limited number of threads, queues extra work, and gives me a `Future` for the result. It also separates what to run from how it is run.

**Follow-up:** What is the risk of `Executors.newFixedThreadPool`? Its queue is unbounded, so if tasks arrive faster than they finish, memory grows until the process fails. `newCachedThreadPool` has the opposite risk: an unbounded number of threads.

**Follow-up:** `shutdown` vs `shutdownNow`? `shutdown` accepts no new tasks and lets the queued ones finish. `shutdownNow` also interrupts the running tasks and returns the ones that never started.

### 6. `Runnable` vs `Callable`? `execute` vs `submit`?

`Runnable.run` returns nothing and cannot throw checked exceptions; `Callable.call` returns a value and can throw. `execute` takes a `Runnable` and returns nothing. `submit` returns a `Future`, and if the task throws, the exception is stored in that future and only appears when someone calls `get`.

### 7. `Future` vs `CompletableFuture`?

A `Future` only lets me block with `get` or poll with `isDone`. A `CompletableFuture` lets me attach the next steps without blocking: transform the result, chain another asynchronous call, combine several futures, and handle errors and timeouts.

**Follow-up:** `thenApply` vs `thenCompose`? `thenApply` takes a function that returns a plain value, like `map`. `thenCompose` takes a function that returns another `CompletableFuture` and flattens it, like `flatMap`.

**Follow-up:** Which thread runs `supplyAsync`? A thread of the common `ForkJoinPool`, unless I pass an executor. For blocking I/O I pass my own, so I do not starve the common pool.

### 8. How does `ConcurrentHashMap` work, and how is it different from `Collections.synchronizedMap`?

A synchronized map has one lock for every operation, so only one thread uses it at a time. `ConcurrentHashMap` does not lock on reads, and a write locks only the bin it changes, so many threads read and write at once. It does not allow null keys or values, and its iterators never throw `ConcurrentModificationException`.

**Follow-up:** Is this thread-safe: `if (!map.containsKey(k)) map.put(k, v)`? No. Each call is safe alone, but another thread can insert between them. Use `putIfAbsent`, `computeIfAbsent`, `compute` or `merge`, which are atomic.

**Follow-up:** Why no nulls? Because `get` returning null would be ambiguous between "no mapping" and "mapped to null", and in a concurrent map you cannot check with `containsKey` without a race.

### 9. How would you implement producer-consumer?

With a bounded `BlockingQueue`: producers call `put`, which blocks when the queue is full, and consumers call `take`, which blocks when it is empty. The bound gives back-pressure, so a fast producer cannot exhaust memory.

**Follow-up:** And with `wait`/`notify`? Both sides synchronize on the same object; a thread calls `wait` inside a `while` loop that checks the condition, and the other side calls `notifyAll` after changing the state. It is easy to get wrong, which is why I use the queue.

### 10. What is a `ThreadLocal` and what is the danger?

A variable with a separate value for each thread, used to carry context such as the current transaction or user without passing parameters. In a thread pool the threads are reused, so a value that is not removed stays for the next task: a memory leak, and possibly one user's data seen by another. I always call `remove()` in a `finally` block.

### 11. What are virtual threads? When do they help?

Virtual threads, final in Java 21, are threads managed by the JVM instead of the operating system. When one blocks on I/O, the JVM unmounts it from its carrier thread, so the carrier can run another virtual thread, and an application can have a very large number of them. They help when many tasks spend their time waiting, like a server that calls databases and other services. They do not make CPU-bound code faster.

**Follow-up:** Should you pool them? No. They are cheap, so you create one per task, for example with `Executors.newVirtualThreadPerTaskExecutor()`. To limit concurrency, use a semaphore.

**Follow-up:** What is pinning? A virtual thread that cannot unmount while it blocks, so it blocks its carrier too. In Java 21 to 23 that happened inside `synchronized`; Java 24 removed that case with JEP 491. It still happens while blocking inside native code.

### 12. Explain JDK, JRE and JVM. What does the JIT do?

The JVM executes bytecode. The JRE is the JVM plus the standard library. The JDK adds the development tools, such as the compiler. `javac` produces platform-independent bytecode; the JVM interprets it at first and the JIT compiler translates frequently executed methods into optimised machine code at runtime.

### 13. How is JVM memory organised?

The heap holds all objects and is shared by all threads; it is divided into a young generation for new objects and an old generation for long-lived ones. Each thread has its own stack with a frame per method call, holding local variables and references. Class metadata is in metaspace, which is native memory outside the heap.

**Follow-up:** `OutOfMemoryError` vs `StackOverflowError`? The first means the heap (or metaspace) is exhausted: I take a heap dump and look for what holds the memory. The second means one thread's stack is exhausted, almost always by recursion that is too deep or never ends.

### 14. How does garbage collection decide what to free?

By reachability. The collector starts from the GC roots, which are local variables on thread stacks, static fields and running threads, and marks everything it can reach; the rest is garbage. Because most objects die young, the heap is generational: the young generation is collected often and cheaply, and survivors are promoted to the old generation.

**Follow-up:** Which collector is the default? G1, since Java 9. ZGC is the low-latency option with sub-millisecond pauses.

**Follow-up:** Can you force a collection? `System.gc()` is only a request; the JVM may ignore it, and application code should not call it.

### 15. Java has a garbage collector. How can it leak memory?

The collector frees only unreachable objects, so a leak is an object that is no longer needed and still referenced. Typical causes are static collections or caches that grow without limit, listeners that are never unregistered, `ThreadLocal` values on pooled threads, and resources that are never closed. I would confirm it with a heap dump, from `jcmd <pid> GC.heap_dump` or `-XX:+HeapDumpOnOutOfMemoryError`, and look at which objects hold the most memory and what references them.
