# 11 · Java and Python side by side

**Time: 0.5 h** · theory 12 min · questions 5 min · AI review 5 min · practice 8 min

A role that asks for both languages always includes a "compare them" question: it shows quickly whether you have worked in both. And people who switch between the two make the same few mistakes, as do AI assistants when they translate code.

## What you should be able to do after this chapter

- Compare Java and Python in two minutes.
- Say what `==`, `/` and `%` do in each language, and what happens when an integer gets too large.
- List the traps in each direction, and find them in a port.
- Answer "when would you choose Java, and when Python?" with reasons, not taste.

## 1. The comparison interviewers ask for

| | Java | Python |
|---|---|---|
| Typing | Static: the compiler checks types | Dynamic: checked when the code runs. Type hints are optional and checked by tools |
| Running | Compiled to bytecode; the JVM JIT-compiles the hot paths | Compiled to bytecode and interpreted by CPython |
| Memory | Tracing, generational garbage collector | Reference counting, plus a collector for cycles |
| Concurrency | Threads run in parallel on several cores | The GIL lets one thread run Python code at a time: threads for I/O, processes for CPU work |
| No value | `null`, `Optional<T>` | `None`, tested with `is None` |
| Equality | `==` is identity, `equals()` is value | `==` is value, `is` is identity |
| Integers | `int` has 32 bits; overflow wraps around silently | `int` never overflows |
| Division | `-7 / 2` is `-3` and `-7 % 2` is `-1` | `-7 // 2` is `-4` and `-7 % 2` is `1`; `/` gives a float |
| Exceptions | Checked and unchecked | All unchecked |

The [cheatsheet](cheatsheet.md) has the rest: more rows (strings, interfaces, access control, tools), the [collections that map one to one](cheatsheet.md#collections-and-types), the full [arithmetic table](cheatsheet.md#arithmetic), and [six everyday tasks in both languages](cheatsheet.md#the-same-task-in-both-languages). Read the six tasks once now.

## 2. Traps when you move from Java to Python

1. **Division.** `/` always returns a float. `//` rounds down, not towards zero, and `%` takes the sign of the right operand.
2. **No overflow.** Code that relies on `int` wrapping around (hashes, checksums) gives other numbers unless you mask.
3. **Mutable defaults.** Overloads become default arguments, and a default is created once: `def add(item, items=[])` shares one list between all calls.
4. **`is` is not `equals`.** Use `is` only with `None`. On small integers it appears to work, like `==` on small `Integer` values.
5. **Shared class attributes.** `class Cart: items = []` is one list for every cart.
6. **Truthiness.** `if count:` is false for `0`, `""` and empty collections, not only for `None`.

## 3. Traps when you move from Python to Java

1. **`==` on objects compares references.** Use `equals` for `String` and `Integer`. Values from -128 to 127 are cached, so `==` passes the small test and fails with real data.
2. **`int` overflows silently.** Use `long` for sums, `lo + (hi - lo) / 2` for a midpoint, and `Integer.compare(a, b)` instead of `a - b` in a comparator.
3. **`/` between integers truncates**, also in `double avg = sum / count;`. `%` can be negative: use `Math.floorMod` for a circular index.
4. **`null` arrives quietly.** `map.get(missing)` returns `null` where Python raises `KeyError`, and unboxing it throws.
5. **Not every `List` can grow.** `List.of(...)` and `stream.toList()` are unmodifiable. And `list.remove(1)` on a `List<Integer>` removes index 1, not the value 1.
6. **`HashMap` has no order.** A `dict` keeps insertion order; for that, use `LinkedHashMap`.

Both lists continue in the [cheatsheet](cheatsheet.md#java-developer-writing-python-check).

## 4. Two questions you will be asked

**"When would you choose Java, and when Python?"** Give reasons, not the one you like more.

> "I choose by the problem and the team. Java for a large backend that many people maintain for years: the compiler catches mistakes across a big codebase, threads run in parallel, and Spring is a mature base. Python when development speed matters more than execution speed: data and machine learning, automation, prototypes and small services. Many systems use both, and the existing code and the team's skills often decide."

**"How do you keep two languages fresh?"** Give a method.

> "I keep a one-page list of equivalents and traps and read it before I switch. I solve the same small problem in both languages regularly. I let the tools catch what I carry over: the compiler in Java, a type checker and a linter in Python. And when an assistant translates code, I check arithmetic, equality and default arguments myself: that is where behaviour changes without any error."

The cheatsheet is that list; chapter [12](../12-live-coding-patterns/README.md) is the practice in both languages.

## Spot the AI mistake

Open [ai-review.md](ai-review.md). Two ports made by an assistant, one in each direction. Both run, and both changed the behaviour of the original. Find where.

## Practice (8 min)

Two ports. In both, the line-by-line translation runs and fails the tests. The function to port is in the starter's docstring or Javadoc.

1. **Java to Python: `offsets.format_offset`** in [`python/ch11`](../../python/ch11), tests in [`python/tests/ch11`](../../python/tests/ch11).
2. **Python to Java: `Stats.floorMean`** in [`java/src/main/java/ch11`](../../java/src/main/java/ch11), tests in [`java/src/test/java/ch11`](../../java/src/test/java/ch11).

Inside the 8 minutes, do **one**: the port into your weaker language (1 if you are stronger in Java, 2 if you are stronger in Python). The other is extra practice.

```bash
cd python && pytest tests/ch11
```

```bash
cd java && mvn test -Dtest='ch11.**'
```

The tests fail until you implement the `TODO`s. Solutions are in [`solutions/python/ch11`](../../solutions/python/ch11) and [`solutions/java/src/main/java/ch11`](../../solutions/java/src/main/java/ch11); for Python, `SOLUTIONS=1 pytest tests/ch11` runs the tests against the solution.

## Summary

1. Java: static types, JIT-compiling JVM. Python: dynamic types, interpreted by CPython.
2. Java: tracing garbage collector. CPython: reference counting, plus a cycle collector.
3. Java threads run in parallel; with the GIL, threads for I/O and processes for CPU.
4. Java: `==` is identity, `equals` is value. Python: `==` is value, `is` is identity.
5. A Java `int` overflows silently; a Python `int` never overflows.
6. Java `/` and `%` truncate towards zero; Python `//` and `%` round down.
7. Java has checked exceptions and enforced access modifiers; Python has conventions.
8. In Python, watch mutable defaults, shared class attributes, truthiness and `is`.
9. In Java, watch `==`, overflow, `null` and unmodifiable lists.
10. Java for large, long-lived backends; Python for data, ML, automation and fast delivery.

Next: [12 · Live-coding patterns and Big-O, in both languages](../12-live-coding-patterns/README.md)
