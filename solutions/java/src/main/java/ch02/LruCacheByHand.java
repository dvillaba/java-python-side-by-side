package ch02;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;

/**
 * Solution 1, follow-up: the same LRU cache without LinkedHashMap.
 *
 * <p>Interview points: the HashMap finds the node in O(1); the doubly linked list keeps the
 * usage order and lets you unlink a node in O(1) because each node knows both neighbours.
 * The two sentinel nodes (head and tail) remove every null check for "first" and "last".
 * The node stores its key so that eviction can also remove the entry from the map.
 */
public final class LruCacheByHand<K, V> {

    private static final class Node<K, V> {
        final K key;
        V value;
        Node<K, V> previous;
        Node<K, V> next;

        Node(K key, V value) {
            this.key = key;
            this.value = value;
        }
    }

    private final int capacity;
    private final Map<K, Node<K, V>> nodes = new HashMap<>();
    private final Node<K, V> head = new Node<>(null, null); // head.next is the least recently used
    private final Node<K, V> tail = new Node<>(null, null); // tail.previous is the most recently used

    public LruCacheByHand(int capacity) {
        if (capacity <= 0) {
            throw new IllegalArgumentException("capacity must be positive but was " + capacity);
        }
        this.capacity = capacity;
        head.next = tail;
        tail.previous = head;
    }

    public Optional<V> get(K key) {
        Node<K, V> node = nodes.get(key);
        if (node == null) {
            return Optional.empty();
        }
        moveToEnd(node);
        return Optional.of(node.value);
    }

    public void put(K key, V value) {
        Node<K, V> node = nodes.get(key);
        if (node != null) {
            node.value = value;
            moveToEnd(node);
            return;
        }
        if (nodes.size() == capacity) {
            Node<K, V> eldest = head.next;
            unlink(eldest);
            nodes.remove(eldest.key);
        }
        node = new Node<>(key, value);
        nodes.put(key, node);
        linkAtEnd(node);
    }

    public int size() {
        return nodes.size();
    }

    public List<K> keys() {
        List<K> keys = new ArrayList<>(nodes.size());
        for (Node<K, V> node = head.next; node != tail; node = node.next) {
            keys.add(node.key);
        }
        return List.copyOf(keys);
    }

    private void moveToEnd(Node<K, V> node) {
        unlink(node);
        linkAtEnd(node);
    }

    private void unlink(Node<K, V> node) {
        node.previous.next = node.next;
        node.next.previous = node.previous;
    }

    private void linkAtEnd(Node<K, V> node) {
        node.previous = tail.previous;
        node.next = tail;
        tail.previous.next = node;
        tail.previous = node;
    }
}
