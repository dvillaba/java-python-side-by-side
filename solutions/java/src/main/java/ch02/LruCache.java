package ch02;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;

/**
 * Solution 1: LRU cache on top of a LinkedHashMap in access order.
 *
 * <p>Interview points: LinkedHashMap is a hash table plus a doubly linked list through all
 * entries. With accessOrder = true, get and put move the entry to the end of that list, so
 * the first entry is always the least recently used one. removeEldestEntry is called after
 * every insertion and removes that first entry when it returns true.
 *
 * <p>The cache HAS a map (composition) instead of extending LinkedHashMap, so callers cannot
 * reach the other 20 map methods and break the capacity rule. This class is not thread-safe.
 *
 * <p>See {@link LruCacheByHand} for the follow-up answer without LinkedHashMap.
 */
public final class LruCache<K, V> {

    private final int capacity;
    private final Map<K, V> entries;

    public LruCache(int capacity) {
        if (capacity <= 0) {
            throw new IllegalArgumentException("capacity must be positive but was " + capacity);
        }
        this.capacity = capacity;
        // arguments: initial capacity, load factor, accessOrder (false would be insertion order)
        this.entries = new LinkedHashMap<>(16, 0.75f, true) {
            @Override
            protected boolean removeEldestEntry(Map.Entry<K, V> eldest) {
                return size() > LruCache.this.capacity;
            }
        };
    }

    public Optional<V> get(K key) {
        // in access order, get also moves the entry to the "most recently used" end
        return Optional.ofNullable(entries.get(key));
    }

    public void put(K key, V value) {
        entries.put(key, value);
    }

    public int size() {
        return entries.size();
    }

    public List<K> keys() {
        // iterating over keySet does not count as access; copyOf gives an unmodifiable snapshot
        return List.copyOf(entries.keySet());
    }
}
