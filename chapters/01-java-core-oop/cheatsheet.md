# Cheatsheet · Java core and OOP

## Comparing things

| Expression | Compares |
|---|---|
| `a == b` on primitives | Values |
| `a == b` on objects | References (same object?) |
| `a.equals(b)` | Whatever the class defines; default is `==` |
| `Objects.equals(a, b)` | Same as `equals`, but safe when `a` is null |

- `Integer` cache: -128 to 127. Outside it `==` is false for equal values.
- Unboxing `null` → `NullPointerException`.

## equals / hashCode

```java
@Override public boolean equals(Object o) {
    if (this == o) return true;
    if (!(o instanceof Point p)) return false;
    return x == p.x && y == p.y;
}
@Override public int hashCode() { return Objects.hash(x, y); }
```

- Equal objects → equal hash codes. Not the reverse.
- Override both or neither. Use the same fields in both.
- Keys in `HashMap`/`HashSet` should be immutable.

## String

- Immutable; literals are pooled; `new String("x")` is a new object.
- `intern()` returns the pooled copy.
- Loops: `StringBuilder` (not thread-safe, fast). `StringBuffer` is synchronized and rarely needed.
- Useful: `isBlank()`, `strip()`, `split("\\s+")`, `String.join(" ", parts)`, `chars()`, `repeat(n)`.

## Pass-by-value

A method gets a copy of the reference. It can mutate the object. It cannot reassign the caller's variable.

## OOP

| Term | One line |
|---|---|
| Encapsulation | Private state, public behaviour |
| Inheritance | `extends`: one class; `implements`: many interfaces |
| Polymorphism | Runtime type decides which override runs |
| Abstraction | Depend on the interface, not the implementation |
| Overloading | Same name, different parameters, compile time |
| Overriding | Same signature in subclass, runtime |

**Interface**: no state, many per class, `default` methods allowed.
**Abstract class**: state and constructors, one per class.

## Keywords

| Keyword | Meaning |
|---|---|
| `final` variable | Cannot be reassigned (the object can still change) |
| `final` method / class | Cannot be overridden / extended |
| `static` | Belongs to the class |
| `finally` | Runs after `try`, exception or not |
| `finalize` | Deprecated; do not use |

Access: `private` < package-private < `protected` < `public`.

## Immutable class recipe

1. `final` class
2. `private final` fields
3. No setters; return new objects
4. `List.copyOf(...)` for mutable inputs and outputs

Or: `record Point(int x, int y) {}`.

## Exceptions

- `Error`: do not catch. `Exception`: checked. `RuntimeException`: unchecked.
- Checked → catch or declare with `throws`.
- Wrap with cause: `new MyException("message", e)`.
- `try (var r = open()) { ... }` closes automatically (`AutoCloseable`).
- `finally` runs even after `return`. Never `return` from `finally`.

Common unchecked exceptions and when to throw them:

| Exception | Throw when |
|---|---|
| `IllegalArgumentException` | A caller passed a bad argument |
| `IllegalStateException` | The object is in the wrong state for this call |
| `NullPointerException` | `Objects.requireNonNull(x, "x")` |
| `UnsupportedOperationException` | The operation is not implemented / allowed |
