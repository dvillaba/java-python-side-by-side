# 04 · Concurrency and the JVM

**Time: 1.5 h** · theory 40 min · questions 15 min · AI review 10 min · practice 25 min

Every backend serves many requests at the same time, so interviewers use concurrency to separate people who have run Java in production from people who have only written it. You do not need to know every class in `java.util.concurrent`. You need to explain a race condition, pick the right tool to fix it, and say what you would look at when a service hangs or runs out of memory.

## What you should be able to do after this chapter

- Explain why `count++` is not thread-safe and fix it in three different ways.
- Say what `synchronized`, `volatile` and the atomic classes each guarantee, and what they do not.
- Name the four conditions of a deadlock, prevent one with lock ordering, and find one in a thread dump.
- Choose an executor, shut it down correctly, and chain calls with `CompletableFuture`.
- Explain how `ConcurrentHashMap` works and why check-then-act on it is still a race.
- Say what virtual threads are, when they help and when they do not.
- Describe the JVM memory areas, what the garbage collector does, and how a Java program can still leak memory.

## 1. Threads and tasks

A **thread** is a path of execution. A **task** is the work you give it. Keep the two apart: you write tasks, and something else (an executor) decides which thread runs them.

| | What it is | Returns a value | Checked exceptions |
|---|---|---|---|
| `Thread` | The worker. `start()` runs its task in a new thread | - | - |
| `Runnable` | A task: `void run()` | No | No |
| `Callable<V>` | A task: `V call() throws Exception` | Yes | Yes |

Classic trap: `thread.run()` is a normal method call in the current thread. Only `thread.start()` creates a new thread.

A thread is always in one of six states (`Thread.State`), and a thread dump shows them:

| State | Meaning |
|---|---|
| `NEW` | Created, `start()` not called yet |
| `RUNNABLE` | Running, or ready to run when the OS gives it a CPU |
| `BLOCKED` | Waiting to enter a `synchronized` block that another thread holds |
| `WAITING` | Waiting with no time limit: `wait()`, `join()`, `lock()` on a `ReentrantLock`, `take()` on an empty queue |
| `TIMED_WAITING` | The same with a timeout: `sleep(ms)`, `wait(ms)`, `poll(timeout)` |
| `TERMINATED` | `run()` has finished |

You cannot kill a thread. You **interrupt** it: `thread.interrupt()` sets a flag, and blocking methods react with `InterruptedException`. If you catch it and cannot rethrow it, set the flag again with `Thread.currentThread().interrupt()`. Never swallow it.

## 2. Race conditions: why `count++` is not atomic

`count++` is three steps: read the value, add one, write it back. Two threads can both read 5 and both write 6. One update is lost, and no exception tells you.

```java
class Counter {
    private int count;
    void increment() { count++; } // read, add, write: another thread can run in between
}
```

A **race condition** is any bug where the result depends on the timing of threads. The two usual shapes are **read-modify-write** (`count++`) and **check-then-act** (`if (!map.containsKey(k)) map.put(k, v)`).

There is a second, less obvious problem: **visibility**. Without synchronization, a thread may never see a value that another thread wrote, because each CPU core can work on its own cached copy. So shared mutable state needs two guarantees: atomic updates and visible updates.

The ways out, in order of preference: do not share (local variables), do not mutate (immutable objects, chapter [01](../01-java-core-oop/README.md)), or synchronize.

## 3. `synchronized`, `volatile`, atomics and locks

| Tool | Mutual exclusion | Visibility | Use it for |
|---|---|---|---|
| `synchronized` | Yes | Yes | A group of statements that must run as one unit |
| `volatile` | No | Yes | A flag or reference that one thread writes and others read |
| `AtomicInteger`, `AtomicLong`, `AtomicReference` | Single variable, lock-free | Yes | Counters, sequence numbers |
| `ReentrantLock` | Yes | Yes | When you need `tryLock`, a timeout or fairness |

**`synchronized`** uses the monitor (intrinsic lock) that every object has. A synchronized instance method locks `this`; a static one locks the `Class` object; a block locks the object you name, so it can protect less code and use a private lock object. The lock is reentrant: a thread that holds it can enter again. Reads need the same lock as writes: a synchronized `increment()` next to an unsynchronized `get()` is still broken.

**`volatile`** gives visibility, not atomicity. `volatile boolean running` is a correct stop flag. `volatile int count` with `count++` still loses updates.

**Atomic classes** use **CAS** (compare-and-set), a CPU instruction: "set the value to B only if it is still A; otherwise tell me". `incrementAndGet()` retries until the CAS succeeds, so no thread ever blocks. Under heavy contention `LongAdder` is faster for counters.

**`ReentrantLock`** does what `synchronized` does, plus `tryLock()`, `tryLock(timeout)`, interruptible waiting and optional fairness. The price: you must unlock yourself, always in `finally`.

The counter from section 2, fixed in three ways:

```java
synchronized (lock) { count++; }                     // 1. monitor of a private lock object

count.incrementAndGet();                             // 2. AtomicInteger, lock-free

reentrantLock.lock();                                // 3. explicit lock
try { count++; } finally { reentrantLock.unlock(); }
```

Default answer: `synchronized` for simple cases, an atomic for a single counter, a concurrent collection for shared maps and queues, `ReentrantLock` only when you need its extra features.

## 4. Deadlock

Two threads each hold a lock and wait forever for the lock the other one has.

```java
void transfer(Account from, Account to, long cents) {
    synchronized (from) {
        synchronized (to) { from.withdraw(cents); to.deposit(cents); }
    }
}
// Thread 1: transfer(a, b) locks a, wants b.  Thread 2: transfer(b, a) locks b, wants a.
```

A deadlock needs all **four conditions**: mutual exclusion (only one holder per lock), hold and wait (hold one lock while waiting for another), no preemption (a lock cannot be taken away), and circular wait. Break one and the deadlock is impossible.

The practical fix is **lock ordering**: everybody takes the locks in the same global order, for example by account id, so a cycle cannot form. Another fix is `tryLock` with a timeout and a retry.

```java
Account first = from.id() < to.id() ? from : to;
Account second = first == from ? to : from;
synchronized (first) { synchronized (second) { /* move the money */ } }
```

**How to diagnose:** take a thread dump with `jstack <pid>` or `jcmd <pid> Thread.print`. The JVM detects the cycle and prints `Found one Java-level deadlock`, with the threads, the lock each one holds and the lock each one waits for. Many `BLOCKED` threads on the same lock without a cycle is contention, not deadlock.

## 5. Executors and thread pools

Why not `new Thread(task).start()` for every task? A platform thread is an operating system thread: slow to create, and it reserves about 1 MB for its stack by default. Under load you create thousands, and the process dies. A pool reuses a fixed set of threads and queues the extra work.

```java
ExecutorService pool = Executors.newFixedThreadPool(8);
Future<Integer> future = pool.submit(() -> slowCalculation()); // a Callable
Integer result = future.get(); // blocks until done; throws ExecutionException if the task threw
```

| Factory in `Executors` | Behaviour | Watch out |
|---|---|---|
| `newFixedThreadPool(n)` | `n` threads, unbounded queue | The queue can grow until memory runs out |
| `newCachedThreadPool()` | New thread whenever none is idle, idle threads die after 60 s | Unbounded number of threads |
| `newSingleThreadExecutor()` | One thread, tasks run in order | Same unbounded queue |
| `newScheduledThreadPool(n)` | Delayed and periodic tasks | |
| `newVirtualThreadPerTaskExecutor()` | A new virtual thread per task (Java 21) | Not a pool; see section 9 |

`ForkJoinPool.commonPool()` is the shared pool behind parallel streams and `CompletableFuture.supplyAsync`. It is sized for CPU work (about one thread per core), so blocking calls in it starve everything else that uses it.

In production, many teams build a `ThreadPoolExecutor` directly, with a **bounded** queue and a rejection policy, so overload is visible instead of silent. Sizing rule: CPU-bound work needs about one thread per core; I/O-bound work can use more, because its threads mostly wait.

**Shutdown.** Pool threads keep the JVM alive, so always shut a pool down. `shutdown()` stops accepting tasks and lets queued ones finish. `shutdownNow()` also interrupts running tasks and returns the ones that never started. `awaitTermination(timeout)` waits. Since Java 19 `ExecutorService` is `AutoCloseable`: try-with-resources calls `close()`, which shuts down and waits.

Trap: an exception in a task passed to `submit` is stored in the `Future`. If nobody calls `get()`, it disappears.

## 6. `Future` and `CompletableFuture`

A `Future` can only be asked: `get()` blocks until the result is there. A `CompletableFuture` can be **chained**: you say what happens next, and no thread waits.

```java
CompletableFuture<Order> order = CompletableFuture.supplyAsync(() -> loadOrder(id), executor);
CompletableFuture<Customer> customer = order.thenCompose(o -> loadCustomerAsync(o.customerId()));
CompletableFuture<Invoice> invoice = order.thenCombine(customer, Invoice::new)
        .orTimeout(2, TimeUnit.SECONDS)
        .exceptionally(failure -> Invoice.unavailable());
```

| Method | Use it when | Like in streams |
|---|---|---|
| `thenApply(f)` | Transform the result with a normal function | `map` |
| `thenCompose(f)` | The next step is itself asynchronous and needs this result | `flatMap` |
| `thenCombine(other, f)` | Two independent futures, one combined result | - |
| `allOf(a, b, c)` | Wait for many futures | - |
| `exceptionally(f)` / `handle(f)` | Replace a failure with a fallback / see result or failure in one place | - |
| `orTimeout(t, unit)` / `completeOnTimeout(v, t, unit)` | Fail with `TimeoutException` / use a default value if too slow (Java 9) | - |

Points that come up:

- `supplyAsync(task)` with no executor runs in the common pool. For blocking I/O pass your own executor.
- `get()` throws the checked `ExecutionException`; `join()` throws the unchecked `CompletionException`. In both the real failure is the cause.
- Calling `get()` or `join()` in the middle of a chain blocks a thread and defeats the purpose.
- Where you put `exceptionally` decides what it covers: at the end it hides every failure before it.

## 7. Concurrent collections

**`ConcurrentHashMap`** is the answer to "how do I share a map between threads". At interview depth:

- **Reads do not lock.** `get` never blocks, even during a write.
- **Writes lock one bin**, not the map (since Java 8: CAS for an empty bin, `synchronized` on the first node of the bin otherwise). Threads that write to different bins do not wait for each other. Java 7 used lock segments, 16 by default; that answer is outdated.
- **No `null` keys or values.** With `null` allowed, `get` returning `null` could mean "absent" or "present with null", and you cannot check without a race.
- **Atomic compound operations**: `putIfAbsent`, `computeIfAbsent`, `compute`, `merge`.
- Iterators are weakly consistent: they never throw `ConcurrentModificationException`, and may or may not show changes made during the iteration.

The trap that interviewers and code reviews look for: every single method is thread-safe, but **two calls in a row are not one atomic operation**.

```java
if (!map.containsKey(key)) {       // two threads can both get "false" here ...
    map.put(key, load(key));       // ... and both load
}
map.put(key, map.get(key) + 1);    // read-modify-write: loses updates

map.computeIfAbsent(key, k -> load(k)); // atomic: the function runs at most once per key
map.merge(key, 1, Integer::sum);        // atomic counter
```

**Synchronized vs concurrent collections.** `Collections.synchronizedMap(map)`, `Hashtable` and `Vector` put one lock around every method: correct, but only one thread works at a time, and you must lock manually while iterating. Concurrent collections (`ConcurrentHashMap`, `CopyOnWriteArrayList`, `ConcurrentLinkedQueue`) are designed for many threads. `CopyOnWriteArrayList` copies the array on every write, so use it for data that is read often and rarely changed, such as listener lists.

**`BlockingQueue` and producer-consumer.** `put` waits while the queue is full, `take` waits while it is empty. That is the whole producer-consumer pattern, with back-pressure when the queue is bounded.

```java
BlockingQueue<Job> queue = new ArrayBlockingQueue<>(100);
queue.put(job);          // producer: blocks when 100 jobs are waiting
Job next = queue.take(); // consumer: blocks when there is nothing to do
```

`wait`/`notify` is the low-level way to do the same, and you may be asked for its rules: call them only while holding the object's monitor, always `wait` inside a `while` loop that rechecks the condition (wakeups can be spurious), and prefer `notifyAll`. Then say: "in real code I use a `BlockingQueue`".

## 8. `ThreadLocal`

A `ThreadLocal<T>` holds a separate value for each thread. Frameworks use it to pass context without method parameters: Spring keeps the current transaction in a thread local, and Spring Security does the same with the logged-in user.

The trap: pool threads are reused, so a value you set stays there for the next task that runs on that thread. That is a memory leak and it can show one user's data to another. Always clean up:

```java
CURRENT_USER.set(user);
try { handle(request); } finally { CURRENT_USER.remove(); }
```

Scoped values (`ScopedValue`, final in Java 25) are the modern replacement for this use case: immutable, and bound only for the duration of a call.

## 9. Virtual threads and structured concurrency

**Virtual threads** are final since **Java 21** (JEP 444). A platform thread is a thin wrapper around an operating system thread. A virtual thread is an object managed by the JVM. It runs on a platform thread, called its carrier, and when it blocks on I/O, a lock or `sleep`, the JVM unmounts it and gives the carrier to another virtual thread. Blocking becomes cheap, so you can write simple blocking code, one thread per request, and still handle tens of thousands of concurrent requests.

```java
try (ExecutorService executor = Executors.newVirtualThreadPerTaskExecutor()) {
    List<Future<String>> pages = urls.stream().map(url -> executor.submit(() -> fetch(url))).toList();
    // ... future.get() for each
} // close() waits for all tasks. For a single task: Thread.startVirtualThread(task)
```

| Question | Answer |
|---|---|
| When do they help? | Many tasks that spend most of their time **waiting**: HTTP calls, JDBC, message queues |
| When do they not help? | **CPU-bound** work. They do not run code faster, and you still have only as many cores as before |
| Should I pool them? | **No.** They are cheap: create one per task. To limit concurrent access to a resource use a `Semaphore` |
| What is pinning? | In Java 21 to 23, a virtual thread that blocked inside `synchronized` kept its carrier blocked too. **JEP 491 in Java 24** removed this. Blocking inside native code still pins |
| Thread locals? | They work, but with a million threads a heavy value per thread is costly |
| In Spring Boot? | `spring.threads.virtual.enabled=true` (since Boot 3.2) handles each request in a virtual thread |

**Structured concurrency** (`StructuredTaskScope`) treats subtasks started in a block as one unit: the block ends only when all of them have ended, and if one fails the others are cancelled. Its status matters in an interview: it is **still a preview API**, in Java 21, in Java 25 (fifth preview, JEP 505) and in the releases after it, and the API changed between previews. You need `--enable-preview` to use it, so know the idea and do not promise it in production code.

## 10. The JVM: from source to running code

- **JVM**: the virtual machine that runs bytecode. **JRE**: JVM plus the standard library, enough to run a program. **JDK**: JRE plus the tools to build one (`javac`, `jar`, `jcmd`, `jshell`). Since Java 11 Oracle no longer ships a separate JRE: you install a JDK.
- `javac` compiles `.java` to **bytecode** (`.class`), which is the same on every platform. The JVM first interprets it, then the **JIT compiler** turns the methods that run often ("hot" code) into optimised native code. This is why Java is slow for the first seconds and fast afterwards (warm-up).

| Memory area | Holds | Notes |
|---|---|---|
| **Heap** | All objects | Shared by all threads. Managed by the garbage collector. `-Xms`, `-Xmx` |
| Young generation | New objects (eden + two survivor spaces) | Collected often and fast |
| Old generation | Objects that survived several collections | Collected less often |
| **Stack** (one per thread) | A frame per method call: local variables, references | Freed when the method returns. `-Xss` |
| **Metaspace** | Class metadata | Native memory, not heap. Replaced PermGen in Java 8 |

Short version: objects live on the heap, local variables and references to objects live on the stack.

## 11. Garbage collection, leaks and tools

**What it does.** The collector starts from the **GC roots** (local variables on thread stacks, static fields, running threads) and follows references. Every object it can reach is alive; everything else is garbage and its memory is reused. Java does not count references, so two objects that point at each other are still collected when nothing else reaches them.

**Generations.** Most objects die young. New objects go to the young generation, a minor collection copies the few survivors, and objects that survive several times are promoted to the old generation. Parts of a collection stop the application threads ("stop-the-world" pause); modern collectors keep these pauses short.

**Collectors.** **G1** is the default since Java 9: it splits the heap into regions and aims at a pause-time goal, a good balance of throughput and latency. **ZGC** (`-XX:+UseZGC`) does almost all its work while the application runs: pauses below a millisecond even on very large heaps, at the cost of some throughput. Parallel maximises throughput with longer pauses; Serial is for tiny heaps. Detail for containers: before Java 27 the JVM chose Serial instead of G1 on a machine with one CPU or less than about 1.8 GB of memory.

**Memory leaks in Java.** The collector only frees what is unreachable. A leak is an object you no longer need and can still reach:

- a `static` collection or cache that only grows (no eviction, no size limit);
- listeners and callbacks that are registered and never removed;
- `ThreadLocal` values on pool threads without `remove()`;
- unclosed resources: connections, streams and files hold memory and handles outside the heap.

**Two errors to tell apart.** `OutOfMemoryError`: the heap (or metaspace) is full, because of a leak, a huge result set loaded into memory, or a heap that is too small. First step: a heap dump, to see what holds the memory. `StackOverflowError`: the stack of one thread is full, almost always recursion without a base case. First step: read the stack trace, it repeats.

**Flags and tools worth naming.**

| Flag or tool | Use |
|---|---|
| `-Xms512m` / `-Xmx2g` | Initial / maximum heap size |
| `-XX:MaxRAMPercentage=75` | Maximum heap as a share of the container's memory (the default is 25%) |
| `-XX:+HeapDumpOnOutOfMemoryError` | Write a heap dump when the heap runs out |
| `jstack <pid>` | Thread dump: what every thread is doing, deadlocks |
| `jmap -dump:live,format=b,file=heap.hprof <pid>` | Heap dump, to open in Eclipse MAT or VisualVM |
| `jcmd <pid> Thread.print` / `GC.heap_dump <file>` / `VM.flags` | The all-in-one tool: thread dump, heap dump, active flags |

A strong answer to "the service is slow, what do you do?": check the GC log and CPU first, take two or three thread dumps a few seconds apart to see where threads are stuck, and take a heap dump if memory keeps growing after each collection.

## Spot the AI mistake

Open [ai-review.md](ai-review.md). Two snippets that an assistant could plausibly produce for a concurrency task. Both compile and both pass a single-threaded test. Find what breaks under load before you open the answers.

## Practice (25 min)

Code is in [`java/src/main/java/ch04`](../../java/src/main/java/ch04), tests in [`java/src/test/java/ch04`](../../java/src/test/java/ch04).

1. **`HitCounter`**: the class works with one thread and loses hits with many. Make it thread-safe without one lock for the whole map, and add `total()`.
2. **`ProfileLoader.load`**: start two asynchronous calls, combine them with `CompletableFuture`, and fall back to an empty list when the optional call fails or is too slow.
3. **`ParallelFetcher.fetchAll`**: run blocking calls in parallel on virtual threads and return the results in input order.

Run the tests from the `java` folder, or use the Testing panel in VS Code:

```bash
cd java && mvn test -Dtest='ch04.**'
```

They fail until you implement the `TODO`s. Read the tests too: they use latches and hand-completed futures instead of `sleep`, which is how you test concurrent code without flakiness. Solutions are in [`solutions/java/src/main/java/ch04`](../../solutions/java/src/main/java/ch04). Try for 25 minutes before you look.

## Summary

1. `count++` is read, add, write. Without synchronization, updates are lost and writes may not even be visible to other threads.
2. `synchronized` gives mutual exclusion and visibility; `volatile` gives only visibility; atomics give lock-free updates of one variable with CAS.
3. Deadlock needs four conditions. Take locks in one global order, and diagnose with a thread dump (`jstack`, `jcmd Thread.print`).
4. Do not create a thread per task. Use an `ExecutorService`, know that the default queues are unbounded, and always shut it down.
5. `CompletableFuture`: `thenApply` transforms, `thenCompose` chains a dependent call, `thenCombine` joins two independent ones, `exceptionally` and `orTimeout` handle failure.
6. `ConcurrentHashMap`: lock-free reads, per-bin locking on writes, no nulls. Use `merge`, `compute` and `computeIfAbsent`; check-then-act is still a race.
7. Prefer a `BlockingQueue` to `wait`/`notify`, and always `remove()` a `ThreadLocal` on pool threads.
8. Virtual threads (Java 21) make blocking I/O cheap. They do not speed up CPU work, are never pooled, and since Java 24 `synchronized` no longer pins them. Structured concurrency is still in preview.
9. Objects live on the heap (young and old generation), frames on per-thread stacks, class metadata in metaspace. The GC frees what is unreachable from the GC roots; G1 is the default.
10. A Java memory leak is a reachable object nobody needs. `OutOfMemoryError` means heap dump; `StackOverflowError` means runaway recursion.

Next: [05 · Spring Boot, JPA and testing](../05-java-spring-boot-jpa-testing/README.md)
