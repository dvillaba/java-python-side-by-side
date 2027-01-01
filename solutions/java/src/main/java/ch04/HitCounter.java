package ch04;

import java.util.concurrent.ConcurrentHashMap;

/**
 * Solution 1: a thread-safe hit counter.
 *
 * <p>Interview points: swapping HashMap for ConcurrentHashMap is not enough. get() followed by
 * put() is still check-then-act, and two threads can read the same old value. The whole
 * read-modify-write must be ONE atomic call on the map: merge, compute or computeIfAbsent.
 */
public class HitCounter {

    private final ConcurrentHashMap<String, Long> hits = new ConcurrentHashMap<>();

    public void hit(String key) {
        // merge is atomic per key: it locks only the bin that holds this key, so threads that
        // hit other keys do not wait.
        hits.merge(key, 1L, Long::sum);
    }

    public long count(String key) {
        // Reads do not lock.
        return hits.getOrDefault(key, 0L);
    }

    public long total() {
        // Iterating a ConcurrentHashMap never throws ConcurrentModificationException. The view
        // is weakly consistent: hits that arrive during the loop may or may not be included.
        long sum = 0;
        for (long value : hits.values()) {
            sum += value;
        }
        return sum;
    }

    // Alternative for very hot keys: ConcurrentHashMap<String, LongAdder> with
    //     hits.computeIfAbsent(key, k -> new LongAdder()).increment();
    // LongAdder spreads the count over several cells, so threads rarely contend.
    // A synchronized method with a HashMap is also correct, but it is one lock for all keys.
}
