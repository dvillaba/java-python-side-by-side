# 02 · Collections and generics

**Time: 1.5 h** · theory 40 min · questions 15 min · AI review 10 min · practice 25 min

"How does a `HashMap` work?" is one of the most asked Java questions, and collections are the tools of every live-coding round. Interviewers use this topic to see whether you choose a data structure for a reason and whether you know what each operation costs.

## What you should be able to do after this chapter

- Pick the right collection for a task and give the Big-O of its main operations.
- Explain how `HashMap` stores and finds an entry, including resize, tree buckets and the effect of a bad `hashCode`.
- Choose between `HashMap`, `LinkedHashMap`, `TreeMap` and `ConcurrentHashMap`.
- Remove elements while iterating without a `ConcurrentModificationException`.
- Sort with `Comparable` and `Comparator`, including a tie-break.
- Explain unmodifiable vs immutable and the `Arrays.asList` trap.
- Explain type erasure, wildcards and PECS, and why a `List<String>` is not a `List<Object>`.

## 1. The hierarchy

```
Iterable
└── Collection
    ├── List    ordered, index access, duplicates allowed    ArrayList, LinkedList
    ├── Set     no duplicates                                 HashSet, LinkedHashSet, TreeSet
    └── Queue   elements waiting to be processed              PriorityQueue
        └── Deque   add and remove at both ends               ArrayDeque, LinkedList

Map (not a Collection)   key → value, unique keys             HashMap, LinkedHashMap, TreeMap
```

`Map` does not extend `Collection`. You iterate it through its views: `keySet()`, `values()` and `entrySet()`.

Declare variables with the interface, so the implementation can change in one place: `List<String> names = new ArrayList<>();`

## 2. `ArrayList` vs `LinkedList`

| | `ArrayList` | `LinkedList` |
|---|---|---|
| Backed by | A resizable array | A doubly linked list of nodes |
| `get(i)` | O(1) | O(n) |
| Add at the end | O(1) amortized | O(1) |
| Add or remove at the start | O(n), shifts every element | O(1) |
| Add or remove in the middle | O(n), shifts the rest | O(n) to walk there, then O(1) |
| Memory | Compact, cache-friendly | One node object with two extra references per element |

The answer to give: "`ArrayList` by default. `LinkedList` almost never: when I need a queue or a stack I use `ArrayDeque`." When the array is full, `ArrayList` allocates a new one about 50% bigger and copies; that is why adding at the end is O(1) *amortized*.

Trap with `List<Integer>`: `list.remove(1)` removes the element at **index** 1; `list.remove(Integer.valueOf(1))` removes the **value** 1.

## 3. How `HashMap` works

Learn this as a story you can tell in one minute:

1. A `HashMap` is an array of **buckets**. The default capacity is 16 and it is always a power of two.
2. `put(key, value)` calls `key.hashCode()` and **spreads** it: `hash = h ^ (h >>> 16)`. The bucket index is `hash & (capacity - 1)`, which uses only the low bits, so the XOR mixes the high bits in.
3. If the bucket is empty, the entry goes there. If not (a **collision**), the map walks the entries of that bucket and compares the hash and then `equals`. A match replaces the value; otherwise the new entry is added to the bucket's linked list.
4. When the number of entries passes `capacity × load factor` (0.75 by default, so 12 for 16 buckets), the array **doubles** and the entries are redistributed. This resize is O(n), which is why `put` is O(1) amortized.
5. Since Java 8, a bucket that grows past **8** entries is converted from a list to a red-black tree, but only once the table has at least **64** buckets (before that, the map resizes instead). A lookup in a crowded bucket then costs O(log n) instead of O(n).

`get(key)` repeats steps 2 and 3: hash, bucket, then `equals`.

Facts that come as follow-ups:

- One `null` key is allowed (its hash is 0) and any number of `null` values.
- No ordering guarantee, and the order can change after a resize. Not thread-safe.
- Load factor 0.75 is a trade-off: lower wastes memory, higher gives more collisions.
- **Bad `hashCode`**: `return 1;` is legal and the map still gives correct results, but every entry lands in one bucket and the map becomes a slow list or tree. A `hashCode` that disagrees with `equals`, or a key that is mutated after insertion, makes entries impossible to find (chapter [01](../01-java-core-oop/README.md)).
- **`HashSet` is a `HashMap`** inside: the elements are the keys and every value is the same dummy object. `LinkedHashSet` and `TreeSet` wrap `LinkedHashMap` and `TreeMap` in the same way.
- The constructor argument is the table capacity, not the number of entries. `new HashMap<>(100)` still resizes before it holds 100 entries. Since Java 19, `HashMap.newHashMap(100)` does the calculation for you.

## 4. `HashMap` vs `LinkedHashMap` vs `TreeMap`

| | `HashMap` | `LinkedHashMap` | `TreeMap` |
|---|---|---|---|
| Iteration order | None guaranteed | Insertion order (or access order) | Sorted by key |
| `get` / `put` | O(1) | O(1) | O(log n) |
| Structure | Hash table | Hash table + doubly linked list through the entries | Red-black tree |
| `null` key | One | One | No (`NullPointerException` with natural ordering) |
| Extra | | `removeEldestEntry` + access order = LRU cache | `firstKey`, `floorKey`, `ceilingKey`, `headMap`, `tailMap` |

`TreeMap` never calls `hashCode` or `equals` on keys. Two keys are "the same" when `compareTo` (or the comparator) returns 0.

## 5. Thread-safe maps, the short version

| | Thread-safe | `null` key / value | How |
|---|---|---|---|
| `HashMap` | No | Yes / yes | |
| `Hashtable` | Yes | No / no | Every method is `synchronized`. Legacy, do not use. |
| `Collections.synchronizedMap(m)` | Yes | Same as `m` | Wrapper with one lock for everything. You must still lock it yourself to iterate. |
| `ConcurrentHashMap` | Yes | No / no | Reads do not lock; a write locks at most one bucket. Atomic `putIfAbsent`, `computeIfAbsent`, `merge`. |

The answer is "`ConcurrentHashMap`". Add the trap: even with a thread-safe map, "check then act" is a race.

```java
if (!map.containsKey(key)) map.put(key, 1);   // two threads can both pass the check
map.merge(key, 1, Integer::sum);              // one atomic operation
```

The internals are in chapter [04](../04-java-concurrency-jvm/README.md).

## 6. Fail-fast iterators and removing while iterating

```java
for (String name : names) {
    if (name.isBlank()) names.remove(name);   // ConcurrentModificationException
}
```

The collections in `java.util` count their structural modifications. An iterator remembers the count and checks it on every `next()`; if the collection changed behind its back, it throws `ConcurrentModificationException`. This is called **fail-fast**. Despite the name it has nothing to do with threads: the loop above is single-threaded.

The correct ways:

```java
names.removeIf(String::isBlank);              // the best answer

Iterator<String> it = names.iterator();
while (it.hasNext()) {
    if (it.next().isBlank()) it.remove();     // removal through the iterator is allowed
}
```

Or build a new list and leave the original alone.

Traps: the check is best effort. If you remove the second-to-last element of an `ArrayList` inside a for-each, the loop ends without an exception and silently skips the last element. The concurrent collections (`ConcurrentHashMap`, `CopyOnWriteArrayList`) never throw this exception; their iterators are weakly consistent or work on a snapshot.

## 7. `Comparable` vs `Comparator`

- **`Comparable<T>`**: the class itself implements `compareTo`. This is its one *natural order* (`String`, `Integer`, `LocalDate`).
- **`Comparator<T>`**: a separate object with `compare(a, b)`. You can have as many orders as you like and sort classes you do not own.

```java
record Employee(String name, String dept, int salary) {}

Comparator<Employee> bySalaryDescThenName =
        Comparator.comparingInt(Employee::salary).reversed()
                  .thenComparing(Employee::name);

employees.sort(bySalaryDescThenName);
```

Traps:

- `reversed()` reverses **everything before it**. Put it before `thenComparing` when only the first key is descending.
- Never write `(a, b) -> a.salary() - b.salary()`. The subtraction can overflow and give the wrong sign. Use `Integer.compare` or `comparingInt`.
- `TreeSet` and `TreeMap` treat "compare returns 0" as "same element". A `TreeSet` ordered by salary alone silently drops employees with equal salaries.
- Always add a tie-break when the order of equal elements matters. `List.sort` is stable (equal elements keep their input order), but that order is often an accident.
- For nulls: `Comparator.nullsFirst(...)` and `nullsLast(...)`.

## 8. Unmodifiable, immutable and the `Arrays.asList` trap

| Call | What you get |
|---|---|
| `List.of(a, b)` | Unmodifiable list. Rejects `null` elements. |
| `List.copyOf(list)` | Unmodifiable **copy**: later changes to `list` do not show. Rejects `null`. |
| `Collections.unmodifiableList(list)` | Read-only **view**: later changes to `list` do show. |
| `Arrays.asList(a, b)` | **Fixed-size view of an array**: `set` works and writes through to the array; `add` and `remove` throw. |

```java
List<String> source = new ArrayList<>(List.of("a"));
List<String> view = Collections.unmodifiableList(source);
List<String> copy = List.copyOf(source);
source.add("b");
view.size();   // 2 - the view follows the source
copy.size();   // 1

List<Integer> fixed = Arrays.asList(1, 2);
fixed.add(3);  // UnsupportedOperationException
```

The first three throw `UnsupportedOperationException` on every attempt to modify them. **Unmodifiable** means only that: *you* cannot change it through this reference. **Immutable** means nobody can change it and its elements do not change either. A `List.of(...)` of mutable objects is unmodifiable but not deeply immutable.

A second `Arrays.asList` trap: `Arrays.asList(new int[]{1, 2, 3})` is a `List<int[]>` with one element, because generics do not work with primitives.

## 9. Stack, queue and priority queue

```java
Deque<Integer> stack = new ArrayDeque<>();   // LIFO: push, pop, peek
Deque<Integer> queue = new ArrayDeque<>();   // FIFO: offer, poll, peek

PriorityQueue<Integer> smallestFirst = new PriorityQueue<>();
PriorityQueue<Integer> largestFirst = new PriorityQueue<>(Comparator.reverseOrder());
```

- Use `ArrayDeque` for both stacks and queues. The old `Stack` class is synchronized and extends `Vector`; do not use it. `ArrayDeque` does not accept `null`.
- Queue methods come in pairs: `offer` / `poll` / `peek` return `false` or `null` when they cannot do the job; `add` / `remove` / `element` throw.
- `PriorityQueue` is a binary heap. `poll` always returns the smallest element by natural order or comparator. `offer` and `poll` are O(log n), `peek` is O(1). **Iterating it does not give sorted order.**
- Top-k pattern: keep a min-heap of size k and drop the smallest when it grows past k. That is O(n log k) instead of O(n log n) for a full sort.

## 10. Big-O you should know by heart

| Structure | Read | Add | Remove |
|---|---|---|---|
| `ArrayList` | `get(i)` O(1), `contains` O(n) | End O(1)*, elsewhere O(n) | O(n) |
| `LinkedList` | `get(i)` O(n), `contains` O(n) | Ends O(1) | Ends O(1), by value O(n) |
| `ArrayDeque` | `peek` O(1), `contains` O(n) | Ends O(1)* | Ends O(1) |
| `HashMap` / `HashSet` | O(1) | O(1)* | O(1) |
| `LinkedHashMap` / `LinkedHashSet` | O(1) | O(1)* | O(1) |
| `TreeMap` / `TreeSet` | O(log n) | O(log n) | O(log n) |
| `PriorityQueue` | `peek` O(1), `contains` O(n) | O(log n) | `poll` O(log n), `remove(x)` O(n) |

\* amortized. The hash-based numbers are averages and assume a reasonable `hashCode`.

## 11. Generics and type erasure

Generics give **compile-time type safety**. With `List<String>` the compiler rejects `list.add(42)` and you need no cast on `get`. Errors move from runtime to compile time.

**Type erasure**: generics exist only for the compiler. After the checks it removes the type arguments and inserts casts. At runtime an `ArrayList<String>` and an `ArrayList<Integer>` are the same class, and `T` is `Object` (or its bound).

Consequences you should be able to list:

- No `new T()`, no `new T[n]`, no `T.class`.
- No `x instanceof List<String>`; only `List<?>`.
- `void f(List<String> l)` and `void f(List<Integer> l)` cannot be overloads: the erasure is the same.
- No primitives as type arguments: `List<int>` does not exist, `List<Integer>` boxes.

**Raw types** (`List` without `<...>`) switch the checks off. They exist only for compatibility with code from before Java 5. Never write them in new code.

```java
List raw = new ArrayList<String>();
raw.add(42);                   // compiles, with an "unchecked" warning
List<String> strings = raw;
String s = strings.get(0);     // ClassCastException here, far from the real mistake
```

## 12. Wildcards, PECS and bounded types

Generic types are **invariant**: a `List<String>` is not a `List<Object>`, although a `String` is an `Object`. If it were allowed, this would break type safety:

```java
List<String> strings = new ArrayList<>();
List<Object> objects = strings;   // does not compile, and this is why:
objects.add(42);                  // it would put an Integer into a list of strings
```

Arrays made the other choice: `Object[] a = new String[1]; a[0] = 42;` compiles and throws `ArrayStoreException` at runtime.

Wildcards give the flexibility back in a safe way:

| Type | Means | You can | You cannot |
|---|---|---|---|
| `List<? extends Number>` | A list of some subtype of `Number` | Read elements as `Number` | Add anything (except `null`) |
| `List<? super Integer>` | A list of some supertype of `Integer` | Add an `Integer` | Read as more than `Object` |
| `List<?>` | A list of something unknown | Read as `Object`, call `size()` | Add anything (except `null`) |

**PECS: Producer Extends, Consumer Super.** If the parameter gives you values, use `extends`. If you put values into it, use `super`. If you do both, use no wildcard.

```java
// from java.util.Collections
public static <T> void copy(List<? super T> dest, List<? extends T> src)
```

A **generic method** declares its own type parameter before the return type, and the compiler infers it at the call. A **bounded type** restricts it:

```java
public static <T extends Comparable<? super T>> T max(Collection<? extends T> items) { ... }
```

Read it as: "T is a type that can be compared with itself; the `compareTo` may be inherited from a supertype". Use a named type parameter when the type appears twice (two parameters, or a parameter and the return type). Use a wildcard when you never need the name.

## Spot the AI mistake

Open [ai-review.md](ai-review.md). Three short snippets that an assistant could plausibly produce. Find the defects before you open the answers, and say your reasoning aloud, as you would in an interview.

## Practice (25 min)

Code is in [`java/src/main/java/ch02`](../../java/src/main/java/ch02), tests in [`java/src/test/java/ch02`](../../java/src/test/java/ch02).

1. **`LruCache`**: a cache with a capacity that evicts the least recently used entry, with O(1) `get` and `put`. A classic interview task.
2. **`WordFrequency.topWords`**: count words with a map, then sort with a comparator that has a tie-break.
3. **`Generics.max` and `Generics.copyIf`**: generic methods whose signatures use PECS. Explain each wildcard before you write the body.

Run the tests from the `java` folder, or use the Testing panel in VS Code:

```bash
cd java
mvn test -Dtest='ch02.**'
```

They fail until you implement the `TODO`s. Solutions are in [`solutions/java/src/main/java/ch02`](../../solutions/java/src/main/java/ch02), including a second LRU cache written without `LinkedHashMap`, which is the usual follow-up. Try for 25 minutes before you look.

## Summary

1. `ArrayList` is the default list; `ArrayDeque` is the default stack and queue; `LinkedList` is almost never the answer.
2. `HashMap`: array of buckets, index from the spread hash, `equals` inside the bucket, O(1) on average.
3. It doubles when entries exceed capacity × 0.75; a bucket past 8 entries becomes a tree once the table has 64 buckets.
4. A constant `hashCode` is legal but slow; a `hashCode` that disagrees with `equals`, or a mutated key, loses entries.
5. `LinkedHashMap` keeps insertion or access order; `TreeMap` keeps keys sorted at O(log n); `HashSet` is a `HashMap` inside.
6. For threads use `ConcurrentHashMap` and its atomic methods, not `Hashtable`; neither accepts `null`.
7. Modifying a collection during a for-each throws `ConcurrentModificationException`; use `removeIf` or `Iterator.remove`.
8. `Comparable` is the natural order inside the class; `Comparator` is an external order. Use `comparing`, `reversed`, `thenComparing`, and never subtraction.
9. `List.of` and `List.copyOf` are unmodifiable, `Collections.unmodifiableList` is a view, `Arrays.asList` is a fixed-size view of an array.
10. Generics are erased at runtime and invariant; PECS: producer `extends`, consumer `super`; never use raw types.

Next: [03 · Streams, lambdas and modern Java (17-25)](../03-java-streams-modern-java/README.md)
