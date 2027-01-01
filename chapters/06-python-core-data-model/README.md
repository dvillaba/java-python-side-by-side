# 06 · Python core and the data model

**Time: 1.5 h** · theory 40 min · questions 15 min · AI review 10 min · practice 25 min

Python interviews open here. The questions rest on a few ideas that differ from Java: a variable is a name bound to an object, some objects can change and others cannot, and the syntax (`len(x)`, `x[0]`, `a == b`) is wired to special methods that you can implement. Interviewers use the classic traps of this chapter to see in two minutes whether you have written real Python or translated Java line by line.

## What you should be able to do after this chapter

- Explain names, objects and mutability, and predict what a function can change for its caller.
- Explain `is` vs `==` and why `is` sometimes "works" for small numbers.
- Spot and fix the mutable default argument and the late-binding closure.
- Choose between a shallow and a deep copy.
- Say what can be a dict key and give the complexity of the common list, dict and set operations.
- Make a class work with `len()`, `in`, `for`, `==`, `sorted()` and `print()` through dunder methods.
- Write exception handling that neither swallows errors nor loses the cause.

## 1. Names, objects and mutability

A variable is a **name bound to an object**. Assignment never copies; it binds one more name to the same object. Coming from Java: every variable behaves like a reference, including numbers. There are no primitives.

| Immutable | Mutable |
|---|---|
| `int`, `float`, `bool`, `str`, `bytes`, `tuple`, `frozenset`, `None` | `list`, `dict`, `set`, `bytearray`, most classes you write |

"Changing" an immutable object really creates a new object and rebinds the name:

```python
a = [1, 2]
b = a          # no copy: two names, one list
b.append(3)    # a is [1, 2, 3] too
a += [4]       # list += also changes the list in place; b sees it

s = "ab"
t = s
s += "c"       # str is immutable: s is bound to a new string, t is still "ab"
```

Trap: a tuple cannot be changed, but the objects inside it can. `t = (1, [2]); t[1].append(3)` works, and such a tuple is not hashable.

## 2. `is` vs `==`

`==` compares **values** (it calls `__eq__`). `is` compares **identity**: are the two names bound to the same object? Use `is` only for `None` and other singletons.

```python
a = [1, 2]
b = [1, 2]
a == b     # True
a is b     # False

x = int("100");    y = int("100")
x is y     # True  - CPython keeps one shared object for each small integer
x = int("100000"); y = int("100000")
x is y     # False - equal values, two objects
```

The trap: CPython caches small integers (the classic answer is -5 to 256; the exact range is an implementation detail and is larger in the newest releases) and reuses many strings ("interning"). So `is` passes a quick test with small numbers or literals and fails with real data. It is the same story as Java's `Integer` cache. Rule: `==` for values, `is None` / `is not None` for `None`.

## 3. Argument passing and the mutable default trap

Python passes arguments **by object reference** (also called "pass by assignment"): the parameter becomes a new name for the caller's object. This is the same behaviour as Java's "the reference is passed by value".

```python
def append_one(items):
    items.append(1)    # changes the caller's list

def replace(items):
    items = [1]        # rebinds the local name; the caller sees nothing
```

**The most asked Python trap.** A default value is evaluated once, when the `def` statement runs, not on every call. A mutable default is therefore shared by all calls.

```python
def add_item(item, items=[]):
    items.append(item)
    return items

add_item(1)   # [1]
add_item(2)   # [1, 2]  - the same list again

def add_item(item, items=None):   # the fix
    if items is None:
        items = []
    items.append(item)
    return items
```

The same happens with `def log(message, when=datetime.now())`: every call gets the time at which the function was defined.

## 4. Shallow vs deep copy

| Code | What is copied |
|---|---|
| `b = a` | Nothing; two names for one object |
| `a.copy()`, `list(a)`, `a[:]`, `dict(a)`, `copy.copy(a)` | The outer container only; the elements are shared (**shallow**) |
| `copy.deepcopy(a)` | The container and everything inside it, recursively (**deep**) |

```python
a = [[1, 2], [3]]
shallow = a.copy()
deep = copy.deepcopy(a)
a[0].append(99)
shallow   # [[1, 2, 99], [3]]  - the inner list is shared
deep      # [[1, 2], [3]]
```

A shallow copy is enough when the elements are immutable. Related trap: `[[0] * 3] * 2` gives two references to the **same** inner list. Write `[[0] * 3 for _ in range(2)]`.

## 5. Scope and closures

Python looks a name up in this order, **LEGB**: Local, Enclosing function, Global (module), Built-in. Blocks such as `if`, `for` and `with` do not create a scope, so a loop variable still exists after the loop.

Assigning to a name anywhere in a function makes it local to the whole function, unless you declare it `global` (module level) or `nonlocal` (variable of the enclosing function; example in chapter 07).

```python
count = 0

def increment():
    count += 1        # UnboundLocalError: count is local here and has no value yet
```

**Late binding**: a closure looks the variable up when it is *called*, not when it is defined. All functions created in a loop see the last value.

```python
callbacks = [lambda: i for i in range(3)]
[f() for f in callbacks]                       # [2, 2, 2]

callbacks = [lambda i=i: i for i in range(3)]  # a default captures the value now
[f() for f in callbacks]                       # [0, 1, 2]
```

## 6. Truthiness

Any object can be used in `if`. **Falsy**: `None`, `False`, `0`, `0.0`, `""`, and empty containers (`[]`, `()`, `{}`, `set()`, `range(0)`). Everything else is truthy, including `"0"`, `"False"` and `[0]`.

- Write `if items:` instead of `if len(items) > 0:`.
- Trap: `if value:` also rejects `0` and `""`. When those are valid, write `if value is not None:`.
- `and` and `or` return one of their operands: `name = text or "anonymous"`. The same trap applies: `timeout = timeout or 30` replaces a deliberate `0`.

## 7. Comprehensions, slicing and unpacking

```python
squares = [n * n for n in nums if n % 2 == 0]          # list
by_id   = {user.id: user for user in users}            # dict
domains = {email.split("@")[1] for email in emails}    # set
total   = sum(n * n for n in nums)                     # generator expression: lazy, builds no list
```

Slicing is `seq[start:stop:step]`. `stop` is excluded, the result is a new (shallow) copy, and a slice never raises `IndexError`.

```python
s = [0, 1, 2, 3, 4, 5]
s[1:4]     # [1, 2, 3]
s[-2:]     # [4, 5]
s[::-1]    # [5, 4, 3, 2, 1, 0]  - reversed copy
s[10:]     # []                  - no error, although s[10] raises IndexError

a, b = b, a                           # unpacking: swap
first, *rest = [1, 2, 3]              # first = 1, rest = [2, 3]
merged = {**defaults, **overrides}    # or defaults | overrides (since 3.9); later keys win
```

## 8. Function signatures: `*args`, `**kwargs`, keyword-only

```python
def connect(host, port=5432, *args, timeout=10, **kwargs): ...
```

- `*args` collects extra positional arguments in a tuple; `**kwargs` collects extra keyword arguments in a dict. The names are a convention; the stars do the work.
- Parameters after `*args`, or after a bare `*`, are **keyword-only**: with `def connect(host, *, timeout=10)` the call must be `connect("db", timeout=5)`. Use it for flags and options, so that calls stay readable.
- At the call site the stars unpack: `connect(*params, **options)`.
- Python has no overloading. A second `def` with the same name replaces the first. Use default values instead.

## 9. dict, set and hashability

- A `dict` keeps **insertion order**; this is guaranteed since Python 3.7. A `set` has no order.
- A dict key or set element must be **hashable**: it has a `__hash__` that never changes during its life and an `__eq__` that agrees with it. The immutable built-ins are hashable; `list`, `dict` and `set` are not. A tuple is hashable only if all its elements are.
- The contract is the one you know from Java: equal objects must have equal hashes. Because `1 == 1.0 == True`, the dict `{1: "a", 1.0: "b", True: "c"}` has one entry: `{1: 'c'}`.
- `d[key]` raises `KeyError` for a missing key; `d.get(key, default)` does not.

Average complexity, which you are expected to know:

| Operation | `list` | `tuple` | `dict` | `set` |
|---|---|---|---|---|
| Read by index `x[i]` / by key `d[k]` | O(1) | O(1) | O(1) | not supported |
| Search `v in x` | O(n) | O(n) | O(1) on keys | O(1) |
| Add at the end / add | O(1) amortised | immutable | O(1) | O(1) |
| Insert or remove at the front | O(n) | immutable | not applicable | not applicable |
| Remove a given key or value | O(n) | immutable | O(1) | O(1) |
| Ordered? Duplicates? | ordered, duplicates | ordered, duplicates | insertion order, unique keys | no order, unique |

Hash operations are O(1) on average and O(n) in the worst case. Sorting is O(n log n) and stable. For a queue use `collections.deque`, because `list.pop(0)` is O(n).

## 10. The data model: dunder methods

Python syntax and built-in functions call **special methods** ("dunder" = double underscore) on your objects. Implement them and your class behaves like a built-in type. Coming from Java: instead of implementing `Comparable` or `Iterable`, you define the method with the right name.

| You write | Python calls | Note |
|---|---|---|
| `repr(x)`, the REPL, items inside a printed list | `__repr__` | For developers: unambiguous, ideally valid Python |
| `str(x)`, `print(x)`, `f"{x}"` | `__str__` | For users; falls back to `__repr__` |
| `a == b` | `__eq__` | The default compares identity |
| `hash(x)`, dict key, set element | `__hash__` | Must agree with `__eq__` |
| `len(x)` | `__len__` | |
| `for v in x`, `list(x)` | `__iter__` | |
| `x[i]`, `x[a:b]` | `__getitem__` | A slice arrives as a `slice` object |
| `v in x` | `__contains__` | Falls back to iterating |
| `if x:` | `__bool__` | Falls back to `__len__() != 0` |
| `a < b`, `sorted(xs)` | `__lt__` | |

The rules interviewers ask for:

- **`__repr__` vs `__str__`**: always write `__repr__`; add `__str__` only when users need a different text.
- **`__eq__` and `__hash__`**: a class that defines `__eq__` without `__hash__` becomes **unhashable** (Python sets `__hash__ = None`). For a value object define both from the same fields, and only when those fields do not change.
- In `__eq__` and `__lt__`, return `NotImplemented` for a type you do not know. Do not raise and do not return `False`.
- `@functools.total_ordering`: you write `__eq__` and one of `__lt__`, `__le__`, `__gt__`, `__ge__`; it adds the others.

```python
@total_ordering
class Version:
    def __init__(self, major, minor):
        self.major, self.minor = major, minor

    def __repr__(self):
        return f"Version({self.major}, {self.minor})"

    def __eq__(self, other):
        if not isinstance(other, Version):
            return NotImplemented
        return (self.major, self.minor) == (other.major, other.minor)

    def __hash__(self):
        return hash((self.major, self.minor))        # the same fields as __eq__

    def __lt__(self, other):
        if not isinstance(other, Version):
            return NotImplemented
        return (self.major, self.minor) < (other.major, other.minor)

sorted([Version(1, 10), Version(1, 2)])   # [Version(1, 2), Version(1, 10)]
Version(1, 2) >= Version(1, 2)            # True; __ge__ was added by total_ordering
```

In practice a `@dataclass` writes most of this for you (chapter 08). Interviewers still ask what it generates.

## 11. Exceptions

```python
try:
    port = int(text)
except ValueError as e:              # the most specific type you can handle
    raise ConfigError(f"port is not a number: {text!r}") from e
else:
    use(port)                        # runs only when try raised nothing
finally:
    cleanup()                        # always runs, also after return or an exception
```

- Python has no checked exceptions. Your own exceptions extend `Exception`: `class ConfigError(Exception): pass`.
- `raise NewError(...) from e` keeps the original as `__cause__`, so the traceback shows both. A bare `raise` inside `except` re-raises the current exception unchanged.
- **Never write a bare `except:`**. It catches everything, including `KeyboardInterrupt` and `SystemExit`, which extend `BaseException` directly. `except Exception:` is the widest acceptable form, at the top of a program and with logging. `except ...: pass` hides bugs.
- `ValueError`: right type, bad value. `TypeError`: wrong type. `KeyError` and `IndexError`: missing key or index.
- **EAFP vs LBYL**. Python style is "easier to ask forgiveness than permission": do `value = cache[key]` inside `try` and handle `KeyError`. "Look before you leap" checks first with `if key in cache:`. EAFP avoids the gap between the check and the use: a file can disappear after `os.path.exists` said it was there.

## 12. Strings and f-strings

- `str` is immutable Unicode text. `bytes` is a different type: `text.encode("utf-8")` and `data.decode("utf-8")` convert between them.
- Build long strings with `"".join(parts)`, not with `+=` in a loop.
- Never build SQL or shell commands with f-strings from user input; that is injection (chapter 13).
- f-strings evaluate expressions inside the braces:

```python
name, price = "Ana", 1234.5
f"{name!r} owes {price:,.2f}"     # "'Ana' owes 1,234.50"   (!r uses repr)
f"{price=}"                       # "price=1234.5"          (since 3.8, for debugging)
f"{name:>6}|{0.256:.1%}"          # "   Ana|25.6%"
```

## 13. The `collections` module

| Type | Use it for | Example |
|---|---|---|
| `defaultdict(list)` | Grouping without checking whether the key exists | `groups[key].append(value)` |
| `Counter` | Counting hashable things | `Counter(words).most_common(3)` |
| `deque` | Queue or stack with O(1) at both ends; `maxlen` keeps the last n items | `queue.popleft()` |
| `namedtuple` | A tuple with field names | `Point = namedtuple("Point", "x y")` |

```python
Counter("mississippi").most_common(2)    # [('i', 4), ('s', 4)]

groups = defaultdict(list)
for word in ["apple", "avocado", "banana"]:
    groups[word[0]].append(word)         # {'a': ['apple', 'avocado'], 'b': ['banana']}
```

Trap: reading a missing key from a `defaultdict` with `d[key]` inserts it. Use `key in d` or `d.get(key)` when you only want to look.

## 14. Memory management

The short answer for CPython: **reference counting plus a cyclic garbage collector**. Every object counts the references to it; when the count reaches zero the object is freed at once. Reference counting cannot free a cycle (`a` refers to `b` and `b` refers to `a`), so a generational garbage collector (module `gc`) runs from time to time and frees unreachable cycles.

`del name` removes a name, not necessarily the object. Do not rely on `__del__` for cleanup; use `with` (chapter 07). The GIL, which protects the reference counts, is in chapter 09.

## Spot the AI mistake

Open [ai-review.md](ai-review.md). Three short snippets that an assistant could plausibly produce. Find the defects before you open the answers, and say your reasoning aloud, as you would in an interview.

## Practice (25 min)

Code is in [`python/ch06`](../../python/ch06), tests in [`python/tests/ch06`](../../python/tests/ch06).

1. **`tags.add_tag`**: a function with an optional list argument. The obvious signature has a bug.
2. **`playlist.Playlist`**: add the dunder methods that make a class behave like a built-in container.
3. **`merge.deep_merge`**: merge nested dicts without changing the inputs.

Run the tests from the repository root, or use the Testing panel in VS Code:

```bash
cd python && pytest tests/ch06
```

One-time setup, inside the `python` folder (all Python chapters share it): `python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt`.

They fail until you implement the `TODO`s. Solutions are in [`solutions/python/ch06`](../../solutions/python/ch06); to run the tests against them, use `SOLUTIONS=1 pytest tests/ch06`. Try for 25 minutes before you look.

## Summary

1. A variable is a name bound to an object. Assignment and argument passing never copy.
2. `==` compares values, `is` compares identity. Use `is` only with `None`; small-integer caching makes it "work" by accident.
3. A function can mutate the object it receives, but rebinding the parameter does not affect the caller.
4. Default values are evaluated once. Use `None` as the default for a list, dict or set.
5. `.copy()` and slicing are shallow; `copy.deepcopy` copies nested objects too.
6. Names are resolved LEGB. Closures read variables when called, which is the late-binding loop trap.
7. Empty containers, `0`, `""` and `None` are falsy. Test `is None` when `0` or `""` are valid values.
8. Dict keys and set elements must be hashable. Dicts keep insertion order (3.7+). Lookups in dict and set are O(1), in a list O(n).
9. Dunder methods connect your class to the syntax. `__eq__` without `__hash__` makes the class unhashable; always write `__repr__`.
10. Catch specific exceptions, never use a bare `except:`, keep the cause with `raise ... from e`.

Next: [07 · Decorators, generators and context managers](../07-python-decorators-generators-context-managers/README.md)
