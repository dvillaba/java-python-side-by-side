package ch02;

import java.util.List;
import java.util.Optional;

/**
 * Exercise 1: a cache with a fixed capacity that evicts the least recently used (LRU) entry.
 *
 * <p>An entry is "used" when it is read with {@link #get} or written with {@link #put}.
 * When a new key is added to a full cache, the entry that was used longest ago is removed.
 * Both get and put must run in O(1) time. Keys and values are never null.
 *
 * <p>Hint: the shortest answer uses a {@code LinkedHashMap} in access order. Interviewers
 * often follow up with "now without LinkedHashMap": a HashMap plus a doubly linked list.
 * The solutions folder shows both.
 */
public final class LruCache<K, V> {

    private final int capacity;

    /**
     * @throws IllegalArgumentException if capacity is zero or negative
     */
    public LruCache(int capacity) {
        // TODO: validate the capacity and create your data structure
        this.capacity = capacity;
    }

    /** Returns the value for the key, or empty if absent. A hit counts as a use of the entry. */
    public Optional<V> get(K key) {
        // TODO
        throw new UnsupportedOperationException("TODO");
    }

    /**
     * Adds the entry or replaces the value of an existing key. Both count as a use of the entry.
     * Replacing a value never evicts. Adding a new key to a full cache evicts the least
     * recently used entry first.
     */
    public void put(K key, V value) {
        // TODO
        throw new UnsupportedOperationException("TODO");
    }

    /** Number of entries currently in the cache, never more than the capacity. */
    public int size() {
        // TODO
        throw new UnsupportedOperationException("TODO");
    }

    /**
     * The keys from least recently used to most recently used, as an unmodifiable copy.
     * Calling this method does not count as a use.
     */
    public List<K> keys() {
        // TODO
        throw new UnsupportedOperationException("TODO");
    }
}
