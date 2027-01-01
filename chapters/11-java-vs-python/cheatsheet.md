# Cheatsheet · Java and Python side by side

## The two-minute comparison

| | Java | Python |
|---|---|---|
| Typing | Static, checked by the compiler | Dynamic, checked when the code runs; optional hints checked by mypy / pyright, not by the interpreter |
| Runtime | `javac` compiles to bytecode; the JVM interprets it and JIT-compiles the hot paths | CPython compiles a module to bytecode when it loads it, then interprets it (experimental JIT since 3.13, off by default) |
| Memory | Tracing, generational GC (G1 is the default) | Reference counting + collector for cycles |
| Threads | Parallel on all cores; virtual threads (21) | GIL: threads for I/O, `multiprocessing` for CPU, `asyncio` for many connections (a build without the GIL exists since 3.13, not the default) |
| No value | `null`, `Optional<T>`; `NullPointerException` | `None`, `T \| None`, `is None`; `AttributeError` or `TypeError` |
| Strings | Immutable; UTF-16 code units; `char` is a separate type; `StringBuilder` | Immutable; Unicode code points; no char type; `"".join(...)`, f-strings |
| Exceptions | Checked + unchecked; `try / catch / finally`; try-with-resources | All unchecked; `try / except / else / finally`; `with` |
| Access | `private`, package-private, `protected`, `public`, enforced by the compiler | `_name` means "internal"; nothing is enforced |
| Functions | Methods live in classes; overloading; no default arguments | Functions are objects; default and keyword arguments; no overloading |
| Interfaces | `interface` + `implements` (nominal) | `Protocol` (structural), `ABC` (declared by inheritance) |
| Build | Maven / Gradle, `pom.xml`, Maven Central | pip + venv (or uv, Poetry), `pyproject.toml`, PyPI |
| Tests | JUnit 5, AssertJ, Mockito | pytest, `unittest.mock` |
| Web | Spring Boot | FastAPI, Django, Flask |

## Equality and identity

| | Java | Python |
|---|---|---|
| Same value | `a.equals(b)` | `a == b` |
| Same object | `a == b` | `a is b` |
| Test for "no value" | `x == null` | `x is None` |
| Small-number cache that hides the bug | `Integer` -128..127 with `==` | small `int` with `is` (CPython caches them) |

## Arithmetic

| Expression | Java | Python |
|---|---|---|
| `7 / 2` | `3` | `3.5` |
| `-7 / 2` · `-7 // 2` | `-3` (towards zero) | `-4` (towards negative infinity) |
| `-7 % 2` | `-1` (sign of the left operand) | `1` (sign of the right operand) |
| `7 % -2` | `1` | `-1` |
| max `int` + 1 | `-2147483648`: `int` has 32 bits, `long` 64, and overflow wraps silently | `2147483648`: `int` grows as needed |
| `1 / 0` | `ArithmeticException` | `ZeroDivisionError` |
| `1.0 / 0` | `Infinity` | `ZeroDivisionError` |
| `round(2.5)` | `Math.round` → `3` (ties go up) | `2` (ties go to the even number) |
| `0.1 + 0.2 == 0.3` | `false` | `False` |

| I want | In Java | In Python |
|---|---|---|
| Floor division | `Math.floorDiv(a, b)` | `a // b` |
| Non-negative remainder | `Math.floorMod(a, b)` | `a % b` |
| Truncating division | `a / b` | `int(a / b)` for values that fit in a float; or divide `abs(a)` and restore the sign |
| Truncating remainder | `a % b` | `math.fmod(a, b)` (returns a float) |
| Overflow as an error | `Math.addExact(a, b)` | not needed |
| Big integers | `BigInteger`, or `long` | `int` |
| 32-bit wrap-around | automatic | `to_int32`, below |

```python
def to_int32(x: int) -> int:             # the value a Java int would hold
    x &= 0xFFFFFFFF
    return x - 0x1_0000_0000 if x >= 0x8000_0000 else x
```

You need it when both sides must compute the same hash or checksum.

## Collections and types

| Java | Python | Note |
|---|---|---|
| `ArrayList<T>` | `list` | |
| `HashMap<K, V>` | `dict` | `dict` keeps insertion order; `HashMap` has no order (`LinkedHashMap` keeps it) |
| `HashSet<T>` | `set` | |
| `ArrayDeque<T>` | `collections.deque` | Stack and queue |
| `PriorityQueue<T>` | `heapq` functions on a `list` | Both are min-heaps |
| `TreeMap`, `TreeSet` | nothing built in | Sort when you need order, or use `bisect` on a sorted list |
| `List.of(1, 2)` | `(1, 2)` | Immutable |
| `record` | `@dataclass(frozen=True)` | Record fields are always final; a dataclass is mutable unless `frozen=True` |
| `interface` | `Protocol` or `ABC` | |
| `Optional<T>` | `T \| None` | In Python it is only a type hint; there is no wrapper object |
| `enum` | `enum.Enum` | |
| Streams | Comprehensions and generator expressions | |

## The same task in both languages

**Count words.**

```java
Map<String, Integer> counts = new HashMap<>();
for (String word : text.split("\\s+")) {
    counts.merge(word, 1, Integer::sum);
}
```

```python
counts = Counter(text.split())
```

**Filter, transform, collect.**

```java
List<String> names = users.stream()
        .filter(u -> u.age() >= 18)
        .map(u -> u.name().toUpperCase())
        .toList();
```

```python
names = [u.name.upper() for u in users if u.age >= 18]
```

**A small immutable data class.** Both give you a constructor, value equality, a hash and a readable text form.

```java
record User(String name, int age) {}
```

```python
@dataclass(frozen=True)
class User:
    name: str
    age: int
```

**Sort by two keys:** age descending, then name.

```java
List<User> sorted = users.stream()
        .sorted(Comparator.comparingInt(User::age).reversed().thenComparing(User::name))
        .toList();
```

```python
ordered = sorted(users, key=lambda u: (-u.age, u.name))
```

**A value that may be missing.**

```java
int stock = inventory.getOrDefault("apple", 0);
Optional<User> found = users.stream().filter(u -> u.name().equals("Ana")).findFirst();
String label = found.map(User::name).orElse("nobody");
```

```python
stock = inventory.get("apple", 0)
found = next((u for u in users if u.name == "Ana"), None)
label = found.name if found is not None else "nobody"
```

**Read a file, close it, handle the error.**

```java
static long countLines(Path path) {
    try (BufferedReader reader = Files.newBufferedReader(path)) {   // closed automatically
        return reader.lines().count();
    } catch (IOException e) {                                       // checked: catch or declare
        throw new UncheckedIOException("Cannot read " + path, e);
    }
}
```

```python
def count_lines(path: Path) -> int:
    try:
        with path.open(encoding="utf-8") as file:      # closed automatically
            return sum(1 for _ in file)
    except OSError as e:                               # nothing forces you to catch it
        raise RuntimeError(f"Cannot read {path}") from e
```

## Everyday code

| Task | Java | Python |
|---|---|---|
| Length | `arr.length`, `s.length()`, `list.size()` | `len(x)` |
| Last element | `list.get(list.size() - 1)`, `list.getLast()` (21) | `lst[-1]` |
| Last character | `s.charAt(s.length() - 1)` | `s[-1]` |
| Part of a string | `s.substring(a, b)` | `s[a:b]` |
| Contains | `list.contains(x)`, `map.containsKey(k)`, `s.contains(t)` | `x in lst`, `k in d`, `t in s` |
| Loop with index | `for (int i = 0; i < n; i++)` | `for i, x in enumerate(items)` |
| Loop over a map | `for (var e : map.entrySet())` | `for k, v in d.items()` |
| Sort in place | `list.sort(Comparator.comparing(User::name))` | `items.sort(key=lambda u: u.name)` |
| Join | `String.join(", ", parts)` | `", ".join(parts)` |
| Format | `"%s is %d".formatted(name, age)` | `f"{name} is {age}"` |
| Parse a number | `Integer.parseInt(s)` | `int(s)` |
| Raise | `throw new IllegalArgumentException("...")` | `raise ValueError("...")` |
| Entry point | `public static void main(String[] args)` | `if __name__ == "__main__":` |
| Lambda | `x -> x * 2` | `lambda x: x * 2` |
| Ternary | `cond ? a : b` | `a if cond else b` |

## Java developer writing Python: check

- `/` is a float; `//` and `%` round down.
- No overflow: mask if you port a hash.
- No overloading: a second `def` with the same name replaces the first. Use default arguments.
- `def f(items=[])` shares the list between calls. Use `items=None`.
- `is` only for `None`.
- `class C: items = []` is shared by all instances. Instance state goes in `__init__`.
- `if x:` is false for `0`, `""`, `[]`, `None`.
- `round(2.5) == 2`.
- No block scope: a variable assigned inside a `for` or an `if` still exists after it.
- A lambda captures the variable, not its value: `[lambda: i for i in range(3)]` gives three functions that all return 2.
- No getters and setters: attributes, and `@property` when you need logic.
- No class for everything: a module with functions is fine.
- No threads for CPU work (the GIL).

## Python developer writing Java: check

- `equals` for `String`, `Integer`, `Long`, lists. Never `==`.
- `long` for sums and products; `Math.addExact` when overflow must be an error.
- `Integer.compare(a, b)`, not `a - b`; `lo + (hi - lo) / 2`.
- `int / int` truncates, also in `double avg = sum / count;`.
- `%` can be negative: `Math.floorMod(i, n)` for a circular index and for `hashCode() % buckets`.
- `map.get(missing)` is `null`; unboxing it throws.
- `List.of`, `toList()`: unmodifiable. `Arrays.asList`: fixed size. `add` throws `UnsupportedOperationException`.
- `list.remove(1)` removes index 1 on a `List<Integer>`.
- No negative index, no slice; `substring` and `subList` throw where a Python slice stops at the end.
- `HashMap` has no order: `LinkedHashMap` for insertion order.
- Checked exceptions: catch or declare. A lambda in a stream cannot declare them, so catch inside it.
- No tuples, no keyword arguments: return a `record`; use overloads or a builder.
- `'a' + 1` is the `int` 98, not `"a1"` and not `'b'`.

## When to choose

| Java | Python |
|---|---|
| Large, long-lived backend, many developers | Data, ML and AI work (the libraries are Python-first) |
| High load, CPU parallelism | Scripts, automation, glue code |
| Transactional services (Spring) | Prototypes and small services (FastAPI) |
| Compiler as a safety net | Fast delivery, short code |

Always add: many systems use both (Python around the data, Java in the high-traffic core), and the team's skills and the existing code usually decide.
