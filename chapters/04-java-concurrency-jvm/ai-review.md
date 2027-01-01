# Spot the AI mistake · Concurrency and the JVM

Each snippet is the kind of code an AI assistant produces when asked for something concurrent. It compiles, it looks reasonable, and a test with one thread passes. That is what makes concurrency bugs dangerous: they appear under load, in production. Your job is to read the code and find them before they do.

Set a timer for 5 minutes per snippet. For each shared variable ask: which threads touch it, and what happens if two of them are in this line at the same time? Write your findings down before you open the answer.

## Snippet 1 · "Write a thread-safe cache so that we call the price service only once per product"

```java
public class PriceCache {

    private final Map<String, BigDecimal> cache = new ConcurrentHashMap<>();
    private final PriceService priceService;
    private volatile int misses = 0;

    public PriceCache(PriceService priceService) {
        this.priceService = priceService;
    }

    public BigDecimal getPrice(String sku) {
        if (!cache.containsKey(sku)) {
            misses++;
            BigDecimal price = priceService.fetchPrice(sku); // slow remote call
            cache.put(sku, price);
        }
        return cache.get(sku);
    }

    public int misses() {
        return misses;
    }
}
```

<details>
<summary>Answer</summary>

The assistant used a `ConcurrentHashMap` and `volatile`, so the code looks thread-safe. It is not.

1. **Check-then-act on the map.** `containsKey` and `put` are two separate calls. Two threads that ask for the same new product both see "not there" and both call the price service. The slower the remote call, the more threads get through. This breaks the one requirement in the prompt.
2. **`misses++` on a `volatile` field.** `volatile` gives visibility, not atomicity. The increment is still read, add, write, so the counter loses updates under load.
3. **`null` crashes it.** If the service returns `null` for an unknown product, `cache.put(sku, null)` throws `NullPointerException`, because `ConcurrentHashMap` does not allow null values.
4. **The cache never forgets.** There is no size limit and no expiry: it grows with every product ever asked for (a memory leak in a long-running service), and a price that changes is stale forever.

Fix for 1 to 3: make "look up, and load if absent" one atomic call, and count with an atomic type.

```java
private final LongAdder misses = new LongAdder();

public BigDecimal getPrice(String sku) {
    return cache.computeIfAbsent(sku, key -> {
        misses.increment();
        return priceService.fetchPrice(key); // runs at most once per key; a null result is not cached
    });
}
```

Worth saying aloud: `computeIfAbsent` runs the function while it holds the lock of that bin, so other writers to the same bin wait for the remote call. For slow loaders and for point 4, the production answer is a cache library such as Caffeine, which loads once per key and adds a maximum size and expiry.

What to say in the interview: "Each method of `ConcurrentHashMap` is atomic, but two calls in a row are not. The test I would write starts two threads on the same key with a latch inside the fake service, and asserts that the service was called once."

</details>

## Snippet 2 · "Generate the reports for these customers in parallel and return them"

```java
public List<Report> generateAll(List<Long> customerIds) {
    ExecutorService executor = Executors.newFixedThreadPool(customerIds.size());
    List<Report> reports = new ArrayList<>();
    for (Long id : customerIds) {
        executor.submit(() -> reports.add(reportService.generate(id)));
    }
    executor.shutdown();
    return reports;
}
```

<details>
<summary>Answer</summary>

1. **It returns before the work is done.** `shutdown()` does not wait; it only stops the executor from accepting new tasks. The method returns a list that is empty or half full, and the tasks keep adding to it after the caller has it.
2. **`ArrayList` is shared and not thread-safe.** Several threads call `add` at the same time. Elements can be lost, slots can stay `null`, or `add` throws `ArrayIndexOutOfBoundsException`.
3. **The order is random.** Even with a thread-safe list, reports arrive in completion order, not in the order of `customerIds`. The caller cannot tell which report belongs to which customer position.
4. **Failures vanish.** `submit` stores an exception from `generate` in the returned `Future`, and nobody reads that future. A failed report is simply missing.
5. **One platform thread per customer.** `newFixedThreadPool(customerIds.size())` with 10 000 customers starts 10 000 threads. With an empty list it throws `IllegalArgumentException`, because a pool needs at least one thread.

Fix: keep the futures in input order and read each result. If `generate` mostly waits for a database or another service, use virtual threads:

```java
public List<Report> generateAll(List<Long> customerIds) throws InterruptedException, ExecutionException {
    try (ExecutorService executor = Executors.newVirtualThreadPerTaskExecutor()) {
        List<Future<Report>> futures = customerIds.stream()
                .map(id -> executor.submit(() -> reportService.generate(id)))
                .toList();
        List<Report> reports = new ArrayList<>(); // touched only by this thread
        for (Future<Report> future : futures) {
            reports.add(future.get()); // input order; a failed report throws here
        }
        return reports;
    }
}
```

If `generate` is CPU work, virtual threads do not help: use one shared fixed pool with about as many threads as cores, created once and not per call. If the reports hit a database, also limit how many run at once, for example with a `Semaphore`, so 10 000 tasks do not ask for 10 000 connections.

</details>

## The habit to build

For any concurrent code an assistant writes, ask these five questions:

1. Which objects are shared between threads, and is every one of them immutable, thread-safe or guarded by one lock?
2. Is there a check-then-act or a read-modify-write made of two calls? Thread-safe collections and `volatile` do not make those atomic.
3. Does the method wait for its tasks, and where do their exceptions go?
4. How many threads can this create, and what happens with 0 inputs and with 100 000?
5. Is every executor shut down, every lock released in `finally`, and every `ThreadLocal` removed?
