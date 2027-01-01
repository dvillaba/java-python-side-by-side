# 01 · Java core and OOP

**Time: 1.5 h** · theory 45 min · questions 15 min · AI review 10 min · practice 20 min

Almost every Java interview opens here. The questions are old, but they work: they show in two minutes whether you have written real Java or only read about it. The goal of this chapter is that you can answer each of them in three sentences and back the answer with code.

## What you should be able to do after this chapter

- Explain `==` vs `equals`, and the `equals`/`hashCode` contract, with an example of what breaks.
- Explain why `String` is immutable and what the string pool is.
- Say "Java is always pass-by-value" and defend it.
- Choose between an abstract class and an interface and give a reason.
- Write an immutable class from memory.
- Explain checked vs unchecked exceptions and use try-with-resources.

## 1. Types: primitives, wrappers and references

Java has eight primitives (`byte`, `short`, `int`, `long`, `float`, `double`, `char`, `boolean`). Everything else is an object accessed through a reference.

Each primitive has a wrapper class (`Integer`, `Long`, ...). The compiler converts between them automatically: **autoboxing** (`int` → `Integer`) and **unboxing** (`Integer` → `int`).

Three traps interviewers like:

```java
Integer a = 127, b = 127;
Integer c = 128, d = 128;
System.out.println(a == b);      // true  - both come from the Integer cache (-128..127)
System.out.println(c == d);      // false - two different objects
System.out.println(c.equals(d)); // true  - always compare wrappers with equals

Integer count = null;
int n = count;                   // NullPointerException: unboxing null

long total = 0;
for (Integer x : list) total += x; // fine, but boxing in hot loops costs memory and time
```

Also know: integer overflow is silent (`Integer.MAX_VALUE + 1` is negative), and `0.1 + 0.2 != 0.3` with `double`, so money uses `BigDecimal` or integer cents.

## 2. Pass-by-value, always

Java copies the value of the argument. For an object, that value is the **reference**, so the method can change the object the caller sees, but it cannot make the caller's variable point to a different object.

```java
static void rename(Person p) { p.setName("Ana"); }       // caller sees the change
static void replace(Person p) { p = new Person("Ana"); } // caller sees nothing
```

The one-sentence answer: "Java is pass-by-value; for objects the value passed is a copy of the reference."

## 3. String

- `String` is **immutable**: every "modification" creates a new object. This makes strings safe as map keys, safe to share between threads, and lets the JVM reuse them.
- String literals live in the **string pool**. Two equal literals are the same object; `new String("hi")` always creates a new one.
- Compare content with `equals`, never with `==`.
- Concatenating in a loop creates a new string each time (O(n²) copying). Use `StringBuilder`. `StringBuffer` is the old synchronized version; you rarely need it.

```java
String a = "hi", b = "hi", c = new String("hi");
a == b;          // true  (same pooled literal)
a == c;          // false (different objects)
a.equals(c);     // true
a == c.intern(); // true  (intern returns the pooled copy)

StringBuilder sb = new StringBuilder();
for (String word : words) sb.append(word).append(' ');
```

## 4. `equals` and `hashCode`

`==` compares references (or primitive values). `equals` compares what the class defines as equality. The default `Object.equals` is just `==`.

**The contract**: if `a.equals(b)` then `a.hashCode() == b.hashCode()`. The reverse is not required (different objects may share a hash code: a collision).

What breaks if you override `equals` but not `hashCode`: hash-based collections look in the wrong bucket.

```java
Set<Point> set = new HashSet<>();
set.add(new Point(1, 2));
set.contains(new Point(1, 2)); // false if Point has equals but no hashCode
```

The standard implementation:

```java
@Override
public boolean equals(Object o) {
    if (this == o) return true;
    if (!(o instanceof Point other)) return false; // also handles null
    return x == other.x && y == other.y;
}

@Override
public int hashCode() {
    return Objects.hash(x, y);
}
```

Second trap: if a field used in `hashCode` changes while the object is a key in a `HashMap`, the entry becomes unreachable. Keys should be immutable.

## 5. The four OOP ideas, in interview form

- **Encapsulation**: keep fields private and expose behaviour, so the class controls its own invariants.
- **Inheritance**: `extends` reuses and specialises a class. Java has single inheritance of classes, multiple inheritance of interfaces.
- **Polymorphism**: the method that runs is chosen by the runtime type of the object (`Shape s = new Circle(); s.area()` calls `Circle.area`).
- **Abstraction**: callers depend on what something does (an interface), not how.

Be ready to add: "prefer composition over inheritance", because inheritance couples the subclass to the parent's implementation details.

### Overloading vs overriding

- **Overloading**: same name, different parameters, same class. Resolved at **compile time** from the declared types.
- **Overriding**: subclass replaces an inherited method with the same signature. Resolved at **runtime** from the actual object. Use `@Override` so the compiler catches mistakes.

Static methods and fields are not overridden, only hidden. `private` and `final` methods cannot be overridden.

### Abstract class vs interface

| | Abstract class | Interface |
|---|---|---|
| State (instance fields) | Yes | No (only constants) |
| Constructors | Yes | No |
| How many can a class use | One | Many |
| Methods with a body | Yes | Yes, `default` and `static` (since Java 8), `private` (since 9) |
| Use it when | Subclasses share state or code and form a real "is-a" family | You describe a capability that unrelated classes can have |

Default answer: start with an interface; move to an abstract class only when implementations need to share state.

## 6. Keywords you will be asked about

- `final`: variable cannot be reassigned; method cannot be overridden; class cannot be extended. A `final` reference to a list does **not** make the list immutable.
- `static`: belongs to the class, not to an instance. Static methods cannot use `this`.
- `finally`: block that runs after `try`, whether or not an exception was thrown.
- `finalize`: deprecated cleanup hook called by the garbage collector. The answer is "do not use it; use try-with-resources".
- Access, from narrowest to widest: `private` → package-private (no keyword) → `protected` (package + subclasses) → `public`.

## 7. Immutability

Recipe for an immutable class:

1. Make the class `final` (or all constructors private).
2. Make every field `private final`.
3. No setters; "changes" return a new object.
4. Copy mutable inputs in the constructor and never return the internal mutable object (`List.copyOf(items)`).

```java
public final class Order {
    private final String id;
    private final List<String> items;

    public Order(String id, List<String> items) {
        this.id = id;
        this.items = List.copyOf(items); // defensive copy, also unmodifiable
    }

    public List<String> items() { return items; }
}
```

Why it matters: immutable objects are thread-safe without locks, safe as map keys, and easy to reason about.

A **record** gives you most of this in one line: `record Point(int x, int y) {}` generates the constructor, accessors, `equals`, `hashCode` and `toString`. Records are covered in chapter 03. Note that a record holding a mutable list is only shallowly immutable.

## 8. Exceptions

```
Throwable
├── Error                  (JVM problems: OutOfMemoryError, StackOverflowError - do not catch)
└── Exception              (checked: the compiler forces you to catch or declare)
    ├── IOException, SQLException ...
    └── RuntimeException   (unchecked: no compiler check)
        └── NullPointerException, IllegalArgumentException, IllegalStateException ...
```

- **Checked**: recoverable conditions outside your control (file missing). Must be caught or declared with `throws`.
- **Unchecked**: programming errors or broken preconditions. Most modern code, and Spring, uses unchecked exceptions.

Rules that interviewers and reviewers look for:

- Never swallow an exception with an empty `catch`.
- Catch the most specific type you can handle; do not `catch (Exception e)` by default.
- When you wrap, keep the cause: `throw new OrderException("Cannot load order " + id, e);`
- Close resources with **try-with-resources**; it works with anything that implements `AutoCloseable`.

```java
try (BufferedReader reader = Files.newBufferedReader(path)) {
    return reader.readLine();
} // reader is closed here, even if readLine throws
```

Classic question: does `finally` run if `try` returns? Yes. And a `return` inside `finally` overrides the earlier one and hides exceptions, so never return from `finally`.

## Spot the AI mistake

Open [ai-review.md](ai-review.md). Two snippets that an assistant could plausibly produce. Find the defects before you open the answers, and say your reasoning aloud, as you would in an interview.

## Practice (20 min)

Code is in [`java/src/main/java/ch01`](../../java/src/main/java/ch01), tests in [`java/src/test/java/ch01`](../../java/src/test/java/ch01).

1. **`Money`**: finish an immutable value class with correct `equals` and `hashCode`.
2. **`TextUtils.reverseWords`**: string handling with `StringBuilder`.
3. **`PortParser.parse`**: validate input and throw a custom unchecked exception that keeps its cause.

Run the tests from the `java` folder, or use the Testing panel in VS Code:

```bash
cd java
mvn test -Dtest='ch01.**'
```

They fail until you implement the `TODO`s. Solutions are in [`solutions/java/src/main/java/ch01`](../../solutions/java/src/main/java/ch01). Try for 20 minutes before you look.

## Summary

1. Primitives hold values; everything else is a reference. Compare wrappers and strings with `equals`.
2. `Integer` caches -128 to 127, which is why `==` sometimes "works". Unboxing `null` throws.
3. Java is pass-by-value; for objects the value is a copy of the reference.
4. `String` is immutable and literals are pooled. Use `StringBuilder` in loops.
5. Equal objects must have equal hash codes. Override both or neither.
6. Do not mutate an object while it is a key in a hash-based collection.
7. Overloading is chosen at compile time, overriding at runtime.
8. Interface = capability, many per class. Abstract class = shared state, one per class.
9. Immutable class: `final` class, `private final` fields, no setters, defensive copies.
10. Checked exceptions must be handled or declared; unchecked need not. Keep the cause, never swallow, use try-with-resources.

Next: [02 · Collections and generics](../02-java-collections-generics/README.md)
