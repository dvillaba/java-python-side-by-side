# Interview questions · Collections and generics

Cover the answer, say yours aloud, then compare. A good answer is two or three sentences plus one example. The "Follow-up" lines are what interviewers usually ask next.

### 1. How does a `HashMap` work internally?

It is an array of buckets. `put` takes the key's `hashCode`, mixes the high bits into the low bits, and uses the low bits as the bucket index. Inside the bucket it compares with `equals`: a match replaces the value, otherwise the entry is added to the bucket's list. `get` does the same walk. On average both are O(1).

**Follow-up:** What happens when the map fills up? When the size passes capacity × load factor (0.75), the array doubles and the entries are redistributed.

**Follow-up:** What changed in Java 8? A bucket that grows past 8 entries becomes a red-black tree once the table has at least 64 buckets, so a crowded bucket costs O(log n) instead of O(n).

### 2. What happens if two keys have the same hash code?

That is a collision. Both entries live in the same bucket and the map uses `equals` to tell them apart, so the result is still correct, only slower. If every key returns the same hash code, the map degrades to one long bucket.

**Follow-up:** And if `equals` is true but the hash codes differ? Then the contract is broken: the map looks in the wrong bucket, `get` returns `null` and a `HashSet` stores duplicates.

### 3. Can a `HashMap` have `null` keys and values?

Yes: one `null` key and any number of `null` values. `Hashtable` and `ConcurrentHashMap` accept neither, and `TreeMap` with natural ordering rejects a `null` key.

**Follow-up:** Why does `ConcurrentHashMap` forbid `null`? Because `get` returning `null` would be ambiguous: you could not tell "absent" from "mapped to null", and you cannot check with `containsKey` atomically.

### 4. `ArrayList` or `LinkedList`?

`ArrayList` nearly always. It is backed by an array, so index access is O(1), appending is amortized O(1) and the memory is compact. `LinkedList` has O(1) insertion and removal only at the ends or through an iterator, O(n) index access, and a node object per element. For queues and stacks I use `ArrayDeque`.

### 5. `HashMap`, `LinkedHashMap` or `TreeMap`?

`HashMap` when order does not matter. `LinkedHashMap` when I need insertion order, or access order for an LRU cache. `TreeMap` when I need the keys sorted or range queries such as `floorKey` and `headMap`, at the price of O(log n) operations.

**Follow-up:** How does `HashSet` work? It wraps a `HashMap`: the elements are the keys and the value is a shared dummy object.

### 6. `HashMap` vs `Hashtable` vs `ConcurrentHashMap`?

`HashMap` is not thread-safe. `Hashtable` is a legacy class that synchronizes every method on one lock. `ConcurrentHashMap` is the modern choice: reads do not block, writes lock only one bucket, and it has atomic methods such as `computeIfAbsent` and `merge`.

**Follow-up:** Is `if (!map.containsKey(k)) map.put(k, v)` safe on a `ConcurrentHashMap`? No. Each call is thread-safe but the pair is not atomic. Use `putIfAbsent`.

### 7. What is a `ConcurrentModificationException` and how do you avoid it?

Iterators of the standard collections are fail-fast: if the collection is structurally modified during iteration, other than through the iterator, the next call to `next()` throws. It happens in single-threaded code, typically `list.remove(x)` inside a for-each. I use `removeIf`, or `Iterator.remove`, or I collect into a new list.

**Follow-up:** Fail-fast vs fail-safe? Concurrent collections such as `ConcurrentHashMap` and `CopyOnWriteArrayList` do not throw; their iterators are weakly consistent or iterate over a snapshot.

### 8. `Comparable` vs `Comparator`?

`Comparable` is implemented by the class itself and defines its single natural order through `compareTo`. A `Comparator` is a separate object, so I can define several orders and sort classes I cannot change. I build comparators with `Comparator.comparing(...).thenComparing(...)`.

**Follow-up:** What is wrong with `(a, b) -> a.getAge() - b.getAge()`? Subtraction can overflow for large or negative values and return the wrong sign. Use `Integer.compare` or `Comparator.comparingInt`.

**Follow-up:** Must `compareTo` be consistent with `equals`? It should. `TreeSet` and `TreeMap` use only the comparison, so two objects that compare as 0 count as the same element even when `equals` says they differ.

### 9. How do you make a collection read-only?

`List.of` for a fixed set of values, `List.copyOf` for an unmodifiable copy of an existing collection, and `Collections.unmodifiableList` for a read-only view. The view still changes when the underlying list changes, so for defensive copies I use `List.copyOf`.

**Follow-up:** What does `Arrays.asList` return? A fixed-size list backed by the array: `set` works and changes the array, `add` and `remove` throw `UnsupportedOperationException`.

**Follow-up:** Is an unmodifiable list immutable? Only if its elements are immutable too.

### 10. How would you implement a stack and a queue in Java?

Both with `ArrayDeque`: `push`, `pop` and `peek` for a stack; `offer`, `poll` and `peek` for a queue. I avoid the old `Stack` class, which is synchronized and extends `Vector`.

**Follow-up:** And a priority queue? `PriorityQueue` is a binary heap: `offer` and `poll` are O(log n) and `peek` is O(1). Its iterator does not return the elements in sorted order.

### 11. What is type erasure?

Generics are checked by the compiler and then removed: type parameters are replaced by their bound, usually `Object`, and casts are inserted. At runtime a `List<String>` and a `List<Integer>` cannot be told apart. That is why you cannot write `new T()`, create a generic array, use `instanceof List<String>`, or overload on `List<String>` and `List<Integer>`.

**Follow-up:** Why was it designed like this? For backward compatibility: generic code from Java 5 had to work with existing non-generic libraries and class files.

### 12. Why is a `List<String>` not a `List<Object>`?

Because generics are invariant. If the assignment were allowed, I could add an `Integer` through the `List<Object>` reference and break the list of strings. When a method should accept lists of any subtype, I declare the parameter as `List<? extends Object>` or simply `List<?>`.

**Follow-up:** Arrays allow it. What happens there? `Object[] a = new String[1]; a[0] = 1;` compiles and throws `ArrayStoreException` at runtime.

### 13. What is PECS? Explain `? extends T` and `? super T`.

Producer Extends, Consumer Super. A `List<? extends Number>` is a list of some unknown subtype of `Number`: I can read numbers from it but not add to it. A `List<? super Integer>` is a list of some supertype of `Integer`: I can add integers but I read only `Object`. Example: `Collections.copy(List<? super T> dest, List<? extends T> src)`.

### 14. What is a raw type and why is it a problem?

A generic type used without type arguments, such as `List`. It disables the compile-time checks, so a wrong element can be added and the `ClassCastException` appears later, at a line far from the mistake. Raw types exist only for compatibility with code older than Java 5.

### 15. How would you implement an LRU cache?

The short way is a `LinkedHashMap` created with `accessOrder = true` and an overridden `removeEldestEntry` that returns `size() > capacity`. By hand it is a `HashMap` from key to node plus a doubly linked list in usage order: the map finds the node in O(1), and the list moves it to the end or removes the oldest in O(1).

**Follow-up:** Is it thread-safe? No. I would guard it with a lock, or use a library cache such as Caffeine in production.
