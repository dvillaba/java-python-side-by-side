package ch04;

import java.util.HashMap;
import java.util.Map;

/**
 * Exercise 1: make this class thread-safe.
 *
 * <p>It counts hits per key, for example page views per URL. In a web application one instance
 * is shared by all request threads, so {@code hit} is called by many threads at the same time.
 *
 * <p>The code below is correct with one thread. With several threads it loses hits, and a
 * {@code HashMap} that is modified concurrently can even be corrupted. Fix it so that no hit is
 * ever lost. Threads that hit different keys should not wait for each other, so do not solve it
 * with one lock around the whole map.
 */
public class HitCounter {

    // TODO: choose a thread-safe data structure
    private final Map<String, Long> hits = new HashMap<>();

    /** Records one hit for the key. The key is never null. */
    public void hit(String key) {
        // TODO: read-modify-write in three steps is a race. Make the update atomic.
        Long current = hits.get(key);
        if (current == null) {
            hits.put(key, 1L);
        } else {
            hits.put(key, current + 1);
        }
    }

    /** Returns the hits recorded for the key so far, or 0 for a key that was never hit. */
    public long count(String key) {
        return hits.getOrDefault(key, 0L);
    }

    /**
     * Returns the sum of the hits of all keys.
     *
     * <p>It must be safe to call while other threads are calling {@code hit}: no exception, and
     * once all those threads have finished it returns the exact total.
     */
    public long total() {
        // TODO
        throw new UnsupportedOperationException("TODO");
    }
}
