# Cheatsheet · Python core and the data model

## Names and objects

| Code | Effect |
|---|---|
| `b = a` | Two names, one object. No copy |
| `a == b` | Same value (`__eq__`) |
| `a is b` | Same object. Use only for `None` |
| `a.copy()`, `a[:]`, `list(a)`, `dict(a)` | Shallow copy: nested objects are shared |
| `copy.deepcopy(a)` | Deep copy: nothing shared |

- Immutable: `int`, `float`, `bool`, `str`, `bytes`, `tuple`, `frozenset`, `None`.
- Mutable: `list`, `dict`, `set`, `bytearray`, most classes.
- Arguments: the function gets the same object. It can mutate it; rebinding the parameter changes nothing for the caller.
- CPython caches small integers (classic answer: -5 to 256) and many strings, so `is` can be true by accident.

## Classic traps

| Trap | Fix |
|---|---|
| `def f(x, items=[])` | `items=None`, then `if items is None: items = []` |
| `[lambda: i for i in range(3)]` all return 2 | `lambda i=i: i` or `functools.partial` |
| `[[0] * 3] * 2` shares the inner list | `[[0] * 3 for _ in range(2)]` |
| `x is 1000`, `name is "ana"` | `==` |
| `if value:` when `0` or `""` is valid | `if value is not None:` |
| `count += 1` in a function on a module variable | `global count`, or `nonlocal count` in a nested function |
| `except:` / `except Exception: pass` | Catch the specific type; log or re-raise |
| `d[key]` on a `defaultdict` inserts the key | `key in d`, `d.get(key)` |
| Removing items from a list while looping over it | Build a new list with a comprehension |

## Truthiness

Falsy: `None`, `False`, `0`, `0.0`, `""`, `[]`, `()`, `{}`, `set()`, `range(0)`. Everything else is truthy (`"0"`, `[0]`).

## Scope

LEGB: Local → Enclosing → Global → Built-in. Assignment makes a name local unless `global` / `nonlocal`. `if`, `for`, `with` create no scope.

## Comprehensions, slicing, unpacking

```python
[f(x) for x in xs if ok(x)]          # list
{k: v for k, v in pairs}             # dict
{f(x) for x in xs}                   # set
sum(f(x) for x in xs)                # generator expression, lazy

s[a:b]   s[:n]   s[-n:]   s[::2]   s[::-1]   # stop excluded; never IndexError

a, b = b, a
first, *rest = items
head, *middle, last = items
{**d1, **d2}    d1 | d2              # merge, right side wins (| since 3.9)
```

## Function signatures

```python
def f(pos, default=1, *args, kw_only, kw_default=2, **kwargs): ...
def g(a, b, *, flag=False): ...      # flag must be passed by keyword
f(*a_list, **a_dict)                 # unpack at the call site
```

## Containers and complexity (average)

| | `list` | `dict` | `set` | `deque` |
|---|---|---|---|---|
| Index / key lookup | O(1) | O(1) | - | O(n) in the middle |
| `in` | O(n) | O(1) | O(1) | O(n) |
| Add at the end | O(1) amortised | O(1) | O(1) | O(1) |
| Add / remove at the front | O(n) | - | - | O(1) |
| Order | position | insertion (3.7+) | none | position |

- Hashable (can be a dict key / set element): `int`, `str`, `tuple` of hashables, `frozenset`, frozen dataclass. Not: `list`, `dict`, `set`.
- `d.get(k, default)`, `d.setdefault(k, [])`, `d.items()`, `d.pop(k, None)`.
- `sorted(xs, key=..., reverse=True)` returns a new list; `xs.sort()` sorts in place and returns `None`.

## Dunder methods

| Syntax | Method |
|---|---|
| `repr(x)` / `str(x)`, `print(x)` | `__repr__` / `__str__` (falls back to `__repr__`) |
| `a == b` / `hash(a)` | `__eq__` / `__hash__` |
| `len(x)` / `if x:` | `__len__` / `__bool__` (falls back to `__len__`) |
| `for v in x` / `v in x` | `__iter__` / `__contains__` (falls back to `__iter__`) |
| `x[i]`, `x[a:b]` | `__getitem__` |
| `a < b`, `sorted` | `__lt__` (+ `@functools.total_ordering`) |
| `a + b` / `x()` | `__add__` / `__call__` |

- `__eq__` without `__hash__` → unhashable. Define both from the same immutable fields: `hash((self.a, self.b))`.
- Return `NotImplemented` from `__eq__` / `__lt__` for unknown types.

## Exceptions

```python
try:
    ...
except (KeyError, ValueError) as e:
    raise AppError("context") from e   # keeps the cause
else:
    ...                                # no exception happened
finally:
    ...                                # always
```

| Exception | Meaning |
|---|---|
| `ValueError` | Right type, bad value |
| `TypeError` | Wrong type |
| `KeyError` / `IndexError` | Missing key / index (both are `LookupError`) |
| `AttributeError` | No such attribute |
| `FileNotFoundError` | An `OSError` |

- Own exceptions: `class AppError(Exception): pass`.
- `raise` alone re-raises. Bare `except:` also catches `KeyboardInterrupt`; never use it.
- EAFP: try, then handle. LBYL: check, then do.

## Strings

```python
f"{name!r} {price:,.2f} {ratio:.1%} {n:05d} {text:>10} {value=}"
", ".join(parts)    text.split(",")    text.strip()    text.startswith("x")
text.encode("utf-8") -> bytes         data.decode("utf-8") -> str
```

## collections

```python
Counter(words).most_common(3)                 # [(word, count), ...]
groups = defaultdict(list); groups[k].append(v)
queue = deque(maxlen=100); queue.append(x); queue.popleft()
Point = namedtuple("Point", "x y"); p = Point(1, 2); p.x
```

## Memory

Reference counting frees an object when its count reaches zero; a generational garbage collector (`gc`) frees reference cycles. Cleanup belongs in `with`, not in `__del__`.
