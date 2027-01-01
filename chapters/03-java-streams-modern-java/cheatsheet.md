# Cheatsheet · Streams, lambdas and modern Java

## Functional interfaces

| Interface | Method | Shape |
|---|---|---|
| `Function<T, R>` | `apply` | T → R |
| `BiFunction<T, U, R>` | `apply` | (T, U) → R |
| `UnaryOperator<T>` | `apply` | T → T |
| `BinaryOperator<T>` | `apply` | (T, T) → T |
| `Predicate<T>` | `test` | T → boolean |
| `Supplier<T>` | `get` | () → T |
| `Consumer<T>` | `accept` | T → nothing |

- Method references: `Integer::parseInt`, `String::length`, `System.out::println`, `ArrayList::new`.
- Lambdas capture only effectively final local variables.

## Stream pipeline

Source → intermediate operations (lazy) → one terminal operation (runs everything). Single use.

| Intermediate | Terminal |
|---|---|
| `filter`, `map`, `flatMap` | `toList`, `collect` |
| `distinct`, `sorted` | `forEach`, `count` |
| `limit`, `skip`, `peek` | `reduce`, `min`, `max` |
| `mapToInt`, `mapToLong`, `boxed` | `findFirst`, `anyMatch`, `allMatch`, `noneMatch` |

```java
orders.stream().flatMap(o -> o.lines().stream())       // Stream<List<X>> → Stream<X>
numbers.stream().reduce(0, Integer::sum)
orders.stream().mapToLong(Order::totalCents).sum()
IntStream.range(0, n)                                   // 0 .. n-1
people.stream().sorted(Comparator.comparing(Person::name)).limit(3).toList()
```

## Collectors

| Collector | Result |
|---|---|
| `toList()`, `toSet()` | Collection, mutability not guaranteed |
| `groupingBy(f)` | `Map<K, List<T>>` |
| `groupingBy(f, counting())` | `Map<K, Long>` |
| `groupingBy(f, summingInt(g))` | `Map<K, Integer>` |
| `groupingBy(f, mapping(g, toList()))` | `Map<K, List<U>>` |
| `partitioningBy(p)` | `Map<Boolean, List<T>>`, both keys always present |
| `toMap(k, v)` | `Map<K, V>`; duplicate key → `IllegalStateException` |
| `toMap(k, v, merge)` | `merge` combines the values of a duplicate key |
| `joining(", ")` | `String` |

- `stream.toList()` (16): unmodifiable.
- Map results are unordered: sort `entrySet().stream()` or pass `TreeMap::new`.

## Parallel streams

Only when: large data, CPU-bound, no shared state, splittable source, measured.
Not for: I/O, small collections, lambdas with side effects.

## Optional

```java
Optional.ofNullable(x).map(X::y).filter(y -> y.ok()).orElse(fallback);
```

| Do | Do not |
|---|---|
| Return type for "maybe nothing" | Field, parameter, collection element |
| `map`, `flatMap`, `filter`, `ifPresent` | `isPresent()` + `get()` |
| `orElse`, `orElseGet`, `orElseThrow` | Bare `get()` |
| `ofNullable` | `of(null)`, returning `null` |

## Java versions

LTS: **8, 11, 17, 21, 25**. A release every six months.

| Version | Final features |
|---|---|
| 8 | Lambdas, streams, `Optional`, default methods, `java.time` |
| 9 | `List.of` / `Set.of` / `Map.of`, modules |
| 10 | `var` |
| 11 | `String.isBlank`, `strip`, `repeat` |
| 14 | Switch expressions |
| 15 | Text blocks |
| 16 | Records, pattern matching for `instanceof`, `Stream.toList()` |
| 17 | Sealed classes |
| 21 | Record patterns, pattern matching for `switch`, sequenced collections, virtual threads |
| 22 | Unnamed variables and patterns `_` |
| 24 | Stream gatherers |
| 25 | Flexible constructor bodies, scoped values, compact source files and instance main methods, module import declarations |

## Syntax reminders

```java
var list = new ArrayList<String>();

String kind = switch (day) {
    case SATURDAY, SUNDAY -> "weekend";
    default -> "weekday";
};

String text = """
        Hello,
        world
        """;

if (obj instanceof String s && !s.isBlank()) { use(s); }
```

## Records

```java
public record Point(int x, int y) {
    public Point {                       // compact constructor: validate, normalise
        if (x < 0) throw new IllegalArgumentException("x");
    }
}
```

- Generated: final fields, constructor, `x()` accessors, `equals`, `hashCode`, `toString`.
- Final class, no extra instance fields, can implement interfaces.
- Shallowly immutable: copy collections with `List.copyOf` in the compact constructor.

## Sealed types and switch patterns

```java
sealed interface Shape permits Circle, Rectangle {}
record Circle(double radius) implements Shape {}
record Rectangle(double width, double height) implements Shape {}

double area = switch (shape) {
    case Circle c -> Math.PI * c.radius() * c.radius();
    case Rectangle(double w, double h) -> w * h;
};
```

- Permitted subtypes: `final`, `sealed` or `non-sealed`.
- No `default` → the compiler reports every switch that misses a new subtype.
- Guard: `case Rectangle r when r.width() == r.height() ->`. Guarded case first.
- `case null ->` handles null; otherwise `NullPointerException`.
