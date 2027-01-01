# Interview questions · Streams, lambdas and modern Java

Cover the answer, say yours aloud, then compare. A good answer is two or three sentences plus one example. The "Follow-up" lines are what interviewers usually ask next.

### 1. What is a functional interface?

An interface with exactly one abstract method, so it can be implemented with a lambda or a method reference. The main ones in `java.util.function` are `Function` (T to R), `Predicate` (T to boolean), `Supplier` (no argument, returns T) and `Consumer` (takes T, returns nothing). `@FunctionalInterface` is optional; it makes the compiler check the rule.

**Follow-up:** Can it have default methods? Yes, any number. Only abstract methods count.

### 2. What does "effectively final" mean?

A local variable that is never reassigned after its first assignment, even without the `final` keyword. Lambdas can capture only such variables, because they capture the value, not the variable, and may run later or on another thread.

### 3. What is the difference between intermediate and terminal operations?

Intermediate operations such as `filter` and `map` return a new stream and are lazy: they only describe the pipeline. A terminal operation such as `collect`, `toList` or `count` starts the processing and produces the result. Without a terminal operation nothing runs.

**Follow-up:** Can you reuse a stream? No. After a terminal operation, using it again throws `IllegalStateException`.

### 4. `map` vs `flatMap`?

`map` transforms each element into exactly one element. `flatMap` transforms each element into a stream and merges those streams into one. For a list of orders that each have a list of lines, `map(Order::lines)` gives a `Stream<List<OrderLine>>` and `flatMap(o -> o.lines().stream())` gives a `Stream<OrderLine>`.

### 5. How do you group elements with streams?

With `collect(Collectors.groupingBy(classifier))`, which gives a map from the key to the list of elements. A second argument, the downstream collector, reduces each group: `groupingBy(Employee::dept, Collectors.counting())` gives the number of employees per department.

**Follow-up:** `groupingBy` vs `partitioningBy`? `partitioningBy` takes a predicate and always returns a map with the two keys `true` and `false`.

### 6. What happens when `Collectors.toMap` finds a duplicate key?

It throws `IllegalStateException`. If duplicates are possible I pass a merge function as third argument, for example `(first, second) -> first` or `Integer::sum`.

### 7. `Stream.toList()` vs `Collectors.toList()`?

`Stream.toList()`, added in Java 16, returns an unmodifiable list. `Collectors.toList()` gives no guarantee about the type or mutability of the list; in practice it is an `ArrayList`. If I need a mutable list I say so with `Collectors.toCollection(ArrayList::new)`.

### 8. When would you use a parallel stream?

Rarely: for a large amount of data with CPU-bound work per element, no shared mutable state, and after measuring that it is faster. Parallel streams use the common `ForkJoinPool` shared by the whole JVM, so blocking I/O inside them can starve other code, and for small collections the overhead is bigger than the gain.

**Follow-up:** What is wrong with `forEach(list::add)` in a parallel stream? `ArrayList` is not thread-safe, so elements get lost or an exception is thrown. Let the stream collect: `toList()`.

### 9. How should `Optional` be used?

As a return type for a method that may have no result, consumed with `map`, `filter`, `orElse`, `orElseGet` or `orElseThrow`. I do not use it for fields or parameters, and I do not call `get()` without a check.

**Follow-up:** `orElse` vs `orElseGet`? The argument of `orElse` is always evaluated, even when the value is present. `orElseGet` takes a supplier that runs only when needed.

### 10. Which Java versions are LTS, and what did the latest ones bring?

8, 11, 17, 21 and 25. Java 17 completed sealed classes, on top of records and pattern matching for `instanceof` from 16. Java 21 added pattern matching for `switch`, record patterns, sequenced collections and virtual threads. Java 25 added flexible constructor bodies, scoped values, compact source files with instance main methods, and module import declarations.

**Follow-up:** What is `var`? Local variable type inference, since Java 10. The compiler infers the static type from the initializer; it is not dynamic typing, and it works only for local variables.

### 11. What is a record?

A concise class for immutable data. From `record Point(int x, int y) {}` the compiler generates final fields, a constructor, accessors `x()` and `y()`, `equals`, `hashCode` and `toString`. A record is final and cannot extend another class, but it can implement interfaces.

**Follow-up:** Is a record always immutable? Only shallowly. A record with a `List` field can still be changed through that list, unless the compact constructor copies it with `List.copyOf`.

**Follow-up:** What is a compact constructor? A constructor without a parameter list that validates or normalises the arguments before the fields are assigned.

### 12. What are sealed classes for?

A sealed class or interface lists the types that may extend it with `permits`. The hierarchy is closed, so the compiler can check that a `switch` over it covers every case without a `default`. When someone adds a subtype, every switch that does not handle it fails to compile.

**Follow-up:** What must a permitted subclass declare? `final`, `sealed` or `non-sealed`. Records are implicitly final.

### 13. What is pattern matching in Java?

Testing a value against a type and binding it to a variable in one step. `if (o instanceof String s)` replaces the test plus cast (Java 16). In a `switch` (Java 21) each `case` can be a type pattern, a record pattern such as `case Point(int x, int y)`, and can have a guard with `when`.
