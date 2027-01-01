# 03 · Streams, lambdas and modern Java (17-25)

**Time: 1 h** · theory 25 min · questions 10 min · AI review 5 min · practice 20 min

Streams and lambdas are how Java has been written since version 8, so live-coding rounds expect them. "What is new in Java 17, 21, 25?" is the quick test of whether you kept up. This chapter gives you the stream operations that are really asked, and a version table you can recite.

## What you should be able to do after this chapter

- Name the core functional interfaces and write lambdas and method references.
- Explain lazy evaluation and intermediate vs terminal operations.
- Write pipelines with `map`, `flatMap`, `filter`, `sorted` and `collect` (`groupingBy`, `partitioningBy`, `toMap`).
- Say when not to use a parallel stream and why side effects in a stream are a bug.
- Use `Optional` without `isPresent()` and `get()`.
- Recite which feature arrived in which Java version, and the LTS releases.
- Write a record with validation and a sealed hierarchy with an exhaustive `switch`.

## 1. Lambdas and functional interfaces

A **functional interface** has exactly one abstract method. A lambda or a method reference is a short way to implement it.

| Interface | Method | Shape | Example |
|---|---|---|---|
| `Function<T, R>` | `apply` | T → R | `s -> s.length()` |
| `BiFunction<T, U, R>` | `apply` | (T, U) → R | `(a, b) -> a + b` |
| `UnaryOperator<T>` | `apply` | T → T | `String::strip` |
| `Predicate<T>` | `test` | T → boolean | `String::isBlank` |
| `Supplier<T>` | `get` | () → T | `ArrayList::new` |
| `Consumer<T>` | `accept` | T → nothing | `System.out::println` |

`Runnable`, `Callable` and `Comparator` are functional interfaces too. Primitive versions such as `IntPredicate` and `ToIntFunction` avoid boxing.

Method references come in four kinds: static (`Integer::parseInt`), instance method of the parameter (`String::length`), instance method of one given object (`System.out::println`) and constructor (`ArrayList::new`).

**Effectively final**: a lambda can use a local variable only if it is never reassigned.

```java
int count = 0;
names.forEach(n -> count++);   // does not compile
```

The lambda captures a copy of the value and may run later or on another thread, so Java forbids the reassignment. It can still mutate an object that the variable points to, and that is how side-effect bugs get in (section 4).

## 2. The stream pipeline

A pipeline is a source, zero or more **intermediate** operations, and one **terminal** operation.

```java
List<String> names = employees.stream()       // source
        .filter(e -> e.salary() > 50_000)     // intermediate
        .map(Employee::name)                  // intermediate
        .sorted()                             // intermediate
        .toList();                            // terminal
```

- **Lazy**: intermediate operations only describe the work. Nothing runs until the terminal operation, and then the elements go through the pipeline one by one. So `filter(...).findFirst()` stops at the first match.
- **Single use**: a second terminal operation on the same stream throws `IllegalStateException`.
- A stream stores no data and never modifies its source.
- Intermediate: `filter`, `map`, `flatMap`, `distinct`, `sorted`, `limit`, `skip`, `peek`. Terminal: `collect`, `toList`, `forEach`, `reduce`, `count`, `min`, `max`, `findFirst`, `anyMatch`, `allMatch`, `noneMatch`.

**`map` vs `flatMap`**: `map` turns each element into one result. `flatMap` turns each element into a stream and joins them all into one stream.

```java
orders.stream().map(Order::lines)                    // Stream<List<OrderLine>>
orders.stream().flatMap(o -> o.lines().stream())     // Stream<OrderLine>
```

**`reduce`** combines all elements into one value: `reduce(0, Integer::sum)`. Without the start value it returns an `Optional`, because the stream may be empty.

**Primitive streams** (`IntStream`, `LongStream`, `DoubleStream`) avoid boxing and have `sum()`, `average()` and `max()` built in: `orders.stream().mapToLong(Order::totalCents).sum()`. `IntStream.range(0, n)` replaces an index loop; `boxed()` goes back to `Stream<Integer>`.

## 3. Collectors

```java
Map<String, List<Employee>> byDept  = stream.collect(groupingBy(Employee::dept));
Map<String, Long> headcount         = stream.collect(groupingBy(Employee::dept, counting()));
Map<String, Integer> payroll        = stream.collect(groupingBy(Employee::dept, summingInt(Employee::salary)));
Map<Boolean, List<Employee>> split  = stream.collect(partitioningBy(e -> e.salary() > 50_000));
Map<String, Employee> byName        = stream.collect(toMap(Employee::name, e -> e));
Map<String, Integer> topSalary      = stream.collect(toMap(Employee::dept, Employee::salary, Integer::max));
String csv                          = names.stream().collect(joining(", "));
```

(All static imports from `java.util.stream.Collectors`. Each line needs a fresh stream.)

- `groupingBy(classifier, downstream)`: the **downstream** collector reduces each group (`counting`, `summingInt`, `mapping`, `toSet`...).
- `partitioningBy` always returns both keys, `true` and `false`. `groupingBy` has no key for an empty group.
- **`toMap` without a merge function throws `IllegalStateException` on a duplicate key.** The third argument decides what to do with two values for one key.
- `Stream.toList()` (Java 16) returns an unmodifiable list. `collect(Collectors.toList())` returns a list with no guarantee about its type or mutability; today it is an `ArrayList`.
- `groupingBy` and `toMap` give you a `HashMap` in practice, so the keys have no order. Sort the entries afterwards or pass `TreeMap::new` as the map factory.

## 4. Parallel streams and side effects

`parallelStream()` splits the work over the common `ForkJoinPool`, which is shared by the whole JVM. It pays off only with a lot of data, CPU-bound work per element, a source that splits well (`ArrayList`, arrays) and no shared mutable state, and only after you measured it. Do not use it for blocking I/O (it blocks the shared pool), for small collections, or by default in server code where every request already has a thread.

Lambdas in a stream must not modify outside state:

```java
List<String> result = new ArrayList<>();
names.stream().filter(n -> !n.isBlank()).forEach(result::add);   // wrong: breaks as soon as the stream is parallel

List<String> clean = names.stream().filter(n -> !n.isBlank()).toList();   // right: the stream builds the result
```

## 5. `Optional`

`Optional<T>` is a return type that says "there may be no result". Use it as a chain:

```java
String city = findUser(id)               // Optional<User>
        .map(User::address)              // a null address becomes an empty Optional
        .map(Address::city)
        .filter(c -> !c.isBlank())
        .orElse("unknown");
```

| Do | Do not |
|---|---|
| Return it from lookups that may find nothing | Use it for fields, parameters or collection elements |
| `map`, `filter`, `flatMap`, `ifPresent` | `isPresent()` followed by `get()`: a null check with more words |
| `orElse(value)`, `orElseGet(supplier)`, `orElseThrow()` | Call `get()` without a check: `NoSuchElementException` |
| `Optional.ofNullable(x)` when `x` may be null | `Optional.of(null)`: `NullPointerException` |
| `orElseGet(() -> load())` for an expensive fallback | `orElse(load())`: `load()` always runs |

And never return `null` from a method whose return type is `Optional`.

## 6. Modern Java by version

A release comes every six months. The **LTS** (long-term support) releases, which most companies run, are **8, 11, 17, 21 and 25** (25 was released in September 2025). The table gives the version in which each feature became final; most of them were preview features in earlier releases.

| Version | Feature | One line |
|---|---|---|
| 8 (LTS) | Lambdas, streams, `Optional`, default methods, `java.time` | The big change |
| 9 | `List.of`, `Set.of`, `Map.of`; modules | Unmodifiable collection factories |
| 10 | `var` | Type inference for local variables; the variable is still statically typed |
| 11 (LTS) | `isBlank`, `strip`, `repeat` on `String` | |
| 14 | Switch expressions | `switch` returns a value, `->` arms, no fall-through |
| 15 | Text blocks | Multi-line strings between `"""` |
| 16 | Records; pattern matching for `instanceof`; `Stream.toList()` | `if (o instanceof String s)` |
| 17 (LTS) | Sealed classes | A type lists its permitted subtypes |
| 21 (LTS) | Record patterns; pattern matching for `switch`; sequenced collections; virtual threads | `getFirst()`, `getLast()`, `reversed()`; threads in chapter [04](../04-java-concurrency-jvm/README.md) |
| 22 | Unnamed variables and patterns | `_` for a variable you do not use |
| 24 | Stream gatherers | Custom intermediate operations: `stream.gather(...)` |
| 25 (LTS) | Flexible constructor bodies; scoped values; compact source files and instance main methods; module import declarations | See below |

```java
var names = new ArrayList<String>();                  // 10

String kind = switch (day) {                          // 14
    case SATURDAY, SUNDAY -> "weekend";
    default -> "weekday";
};

String json = """
        {"name": "Ana"}
        """;                                          // 15

if (obj instanceof String s && !s.isBlank()) { ... }  // 16: test, cast and declare in one step
```

After 21 (the exercises in this course compile with 21, so this part is theory only):

```java
try { parse(text); } catch (NumberFormatException _) { return 0; }   // 22: unnamed variable

Stream.of(1, 2, 3, 4, 5).gather(Gatherers.windowFixed(2)).toList();  // 24: [[1, 2], [3, 4], [5]]

Employee(String name, int age) {                                     // 25: flexible constructor bodies
    if (age < 18) throw new IllegalArgumentException("too young");   //     statements before super(...)
    super(name);
}

void main() {                                                        // 25: compact source file, no class,
    IO.println("Hello");                                             //     instance main method
}

import module java.base;                                             // 25: imports every package the module exports
```

**Scoped values** (25) share an immutable value with all the code called inside a scope: `ScopedValue.where(USER, user).run(() -> handle())`, read with `USER.get()`. They are the modern alternative to `ThreadLocal` and work well with virtual threads.

## 7. Records

```java
public record Order(String id, List<String> items) {
    public Order {                               // compact constructor
        Objects.requireNonNull(id, "id");
        items = List.copyOf(items);              // without this copy the record is only shallowly immutable
    }
}
```

- The compiler generates private final fields, the canonical constructor, accessors named `id()` and `items()` (not `getId()`), `equals`, `hashCode` and `toString`.
- A **compact constructor** has no parameter list. It validates or normalises the parameters; the fields are assigned after it.
- A record is final and cannot extend a class. It can implement interfaces and have static members and extra methods, but no extra instance fields.
- **Shallow immutability**: the fields are final, but a mutable object inside a record can still change.
- Use records for DTOs, value objects and map keys. Do not use them for JPA entities (chapter [05](../05-java-spring-boot-jpa-testing/README.md)).

## 8. Sealed types and pattern matching for `switch`

```java
public sealed interface Shape permits Circle, Rectangle {}
public record Circle(double radius) implements Shape {}
public record Rectangle(double width, double height) implements Shape {}

static double area(Shape shape) {
    return switch (shape) {                                    // no default needed
        case Circle c -> Math.PI * c.radius() * c.radius();    // type pattern
        case Rectangle(double w, double h) -> w * h;           // record pattern: takes the record apart
    };
}
```

- `sealed` + `permits`: only the listed types can implement the interface. Each of them must be `final`, `sealed` or `non-sealed` (records are final).
- The compiler knows all subtypes, so the `switch` is **exhaustive** without `default`. Add a `Triangle` and every such `switch` stops compiling until you handle it. A `default` branch throws that safety away.
- A **guard** adds a condition: `case Rectangle r when r.width() == r.height() -> "square";`. Cases are tried from top to bottom, so put the guarded case first.
- A `switch` on `null` throws `NullPointerException` unless you write `case null ->`.

## Spot the AI mistake

Open [ai-review.md](ai-review.md). Two snippets that an assistant could plausibly produce. Find the defects before you open the answers, and say your reasoning aloud, as you would in an interview.

## Practice (20 min)

Code is in [`java/src/main/java/ch03`](../../java/src/main/java/ch03), tests in [`java/src/test/java/ch03`](../../java/src/test/java/ch03).

1. **`OrderQueries`**: four stream queries over a list of `Order` records: `groupingBy` with a downstream collector, sorting map entries with a tie-break, `flatMap`, and `partitioningBy`.
2. **`Shape` and `Shapes`**: add compact constructors that validate the records, then write `area` and `name` as exhaustive pattern-matching switches.
3. **`UserDirectory`**: three `Optional` chains without `isPresent()` and `get()`.

Run the tests from the `java` folder, or use the Testing panel in VS Code:

```bash
cd java
mvn test -Dtest='ch03.**'
```

They fail until you implement the `TODO`s. Solutions are in [`solutions/java/src/main/java/ch03`](../../solutions/java/src/main/java/ch03). Try for 20 minutes before you look.

## Summary

1. A functional interface has one abstract method: `Function`, `Predicate`, `Supplier`, `Consumer` and their variants.
2. Lambdas capture only effectively final local variables.
3. Streams are lazy, run only on a terminal operation, can be used once, and do not modify their source.
4. `map` is one-to-one; `flatMap` flattens a stream of collections.
5. `groupingBy` takes a downstream collector; `partitioningBy` always has both keys; `toMap` needs a merge function when keys can repeat.
6. `Stream.toList()` (16) is unmodifiable; do not modify outside state from a stream; parallel streams only for large CPU-bound work, after measuring.
7. `Optional` is a return type: chain `map`/`filter`/`orElse`, never a bare `get()`.
8. LTS releases: 8, 11, 17, 21, 25. `var` 10, switch expressions 14, text blocks 15, records and `instanceof` patterns 16, sealed 17.
9. Java 21: pattern matching for `switch`, record patterns, sequenced collections, virtual threads. 22: `_`. 24: gatherers. 25: flexible constructor bodies, scoped values, compact source files, module imports.
10. Records are shallowly immutable data carriers; a sealed type plus a `switch` without `default` lets the compiler check that every case is handled.

Next: [04 · Concurrency and the JVM](../04-java-concurrency-jvm/README.md)
