# Cheatsheet · Collections and generics

## Which collection

| Need | Use |
|---|---|
| List, default | `ArrayList` |
| Stack or queue | `ArrayDeque` (`push`/`pop`, `offer`/`poll`) |
| Smallest or largest first | `PriorityQueue` |
| Key → value, default | `HashMap` |
| Keep insertion order | `LinkedHashMap`, `LinkedHashSet` |
| Keep sorted, range queries | `TreeMap`, `TreeSet` |
| Unique elements | `HashSet` |
| Shared between threads | `ConcurrentHashMap` |
| Avoid | `LinkedList`, `Stack`, `Vector`, `Hashtable`, raw types |

## Big-O

| Structure | Read | Add | Remove |
|---|---|---|---|
| `ArrayList` | `get(i)` O(1), `contains` O(n) | End O(1)*, elsewhere O(n) | O(n) |
| `LinkedList` | `get(i)` O(n) | Ends O(1) | Ends O(1), by value O(n) |
| `ArrayDeque` | `peek` O(1) | Ends O(1)* | Ends O(1) |
| `HashMap` / `HashSet` | O(1) | O(1)* | O(1) |
| `TreeMap` / `TreeSet` | O(log n) | O(log n) | O(log n) |
| `PriorityQueue` | `peek` O(1) | O(log n) | `poll` O(log n), `remove(x)` O(n) |

\* amortized

## HashMap in numbers

| Fact | Value |
|---|---|
| Default capacity | 16, always a power of two |
| Load factor | 0.75 |
| Resize | Doubles when size > capacity × load factor |
| Hash spreading | `h ^ (h >>> 16)` |
| Bucket index | `hash & (capacity - 1)` |
| List → tree | Bucket grows past 8 entries and table has ≥ 64 buckets |
| `null` | One `null` key, many `null` values |
| `HashSet` | A `HashMap` with dummy values |

Lookup: `hashCode` → bucket → `equals`.

## Maps compared

| | Order | `get`/`put` | `null` key | Thread-safe |
|---|---|---|---|---|
| `HashMap` | None | O(1) | One | No |
| `LinkedHashMap` | Insertion or access | O(1) | One | No |
| `TreeMap` | Sorted | O(log n) | No | No |
| `Hashtable` (legacy) | None | O(1) | No | Yes, one lock |
| `Collections.synchronizedMap` | Of the wrapped map | Of the wrapped map | Of the wrapped map | Yes, one lock |
| `ConcurrentHashMap` | None | O(1) | No | Yes, lock per bucket |

Useful `Map` methods: `getOrDefault`, `putIfAbsent`, `computeIfAbsent(k, key -> new ArrayList<>())`, `merge(k, 1, Integer::sum)`, `entrySet()`.

## Removing while iterating

```java
list.removeIf(x -> x.isBlank());                   // best

for (Iterator<String> it = list.iterator(); it.hasNext(); ) {
    if (it.next().isBlank()) it.remove();          // also correct
}
```

- `list.remove(x)` inside a for-each → `ConcurrentModificationException` (single thread too).
- `List<Integer>`: `remove(1)` is by index, `remove(Integer.valueOf(1))` is by value.

## Sorting

```java
list.sort(Comparator.comparingInt(Employee::salary).reversed()
                    .thenComparing(Employee::name));
list.sort(Comparator.naturalOrder());
list.sort(Comparator.comparing(Employee::dept, Comparator.nullsLast(Comparator.naturalOrder())));
```

- `Comparable`: `compareTo` in the class, one natural order.
- `Comparator`: external, many orders.
- `reversed()` reverses everything before it.
- `Integer.compare(a, b)`, never `a - b`.
- `TreeSet` / `TreeMap`: compare == 0 means duplicate.

## Unmodifiable

| Call | Modify | Follows the source | `null` elements |
|---|---|---|---|
| `List.of(...)` | No | - | No |
| `List.copyOf(list)` | No | No (copy) | No |
| `Collections.unmodifiableList(list)` | No | Yes (view) | Yes |
| `Arrays.asList(...)` | `set` only | Yes (view of the array) | Yes |

`Arrays.asList(intArray)` is a `List<int[]>` of size 1.

## Stack, queue, heap

```java
Deque<Integer> stack = new ArrayDeque<>();   stack.push(1); stack.pop(); stack.peek();
Deque<Integer> queue = new ArrayDeque<>();   queue.offer(1); queue.poll(); queue.peek();
PriorityQueue<Integer> minHeap = new PriorityQueue<>();
PriorityQueue<Integer> maxHeap = new PriorityQueue<>(Comparator.reverseOrder());
```

| | Throws | Returns `null` / `false` |
|---|---|---|
| Insert | `add` | `offer` |
| Remove | `remove` | `poll` |
| Look | `element` | `peek` |

## Generics

- Checked at compile time, **erased** at runtime.
- Not possible: `new T()`, `new T[n]`, `T.class`, `instanceof List<String>`, `List<int>`, overloads that differ only in the type argument.
- Invariant: `List<String>` is not a `List<Object>`. Arrays are covariant and fail at runtime with `ArrayStoreException`.
- Raw type (`List`) = no checks. Do not use.

| Wildcard | Read as | Add |
|---|---|---|
| `List<? extends T>` | `T` | Nothing |
| `List<? super T>` | `Object` | `T` |
| `List<?>` | `Object` | Nothing |

**PECS**: Producer `extends`, Consumer `super`.

```java
static <T> void copy(List<? super T> dest, List<? extends T> src)
static <T extends Comparable<? super T>> T max(Collection<? extends T> items)
```
