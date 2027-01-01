# Cheatsheet · Decorators, generators and context managers

## Decorator templates

```python
import functools

def decorator(func):                       # plain: @decorator
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        # before
        result = func(*args, **kwargs)
        # after
        return result
    return wrapper

def decorator_with_args(setting):          # with arguments: @decorator_with_args(3)
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            return func(*args, **kwargs)
        return wrapper
    return decorator
```

- `@d` above `def f` is `f = d(f)`. `@d(x)` is `f = d(x)(f)`.
- Checklist: `*args, **kwargs` · `return` the result · `functools.wraps`.
- Stacking: `@a` over `@b` is `a(b(f))`. `b` wraps first, `a` runs first.
- The decorator runs once at definition; the wrapper runs on every call.
- Class-based: `__init__(self, func)` + `__call__`; does not work on methods without `__get__`.

## Standard decorators

| Decorator | Use |
|---|---|
| `functools.lru_cache(maxsize=128)`, `functools.cache` (3.9+) | Memoise; arguments must be hashable |
| `functools.wraps` | Keep `__name__`, `__doc__`; adds `__wrapped__` |
| `functools.total_ordering` | Fill in comparison methods |
| `property`, `staticmethod`, `classmethod` | Chapter 08 |
| `dataclasses.dataclass` | Chapter 08 |
| `contextlib.contextmanager` | Generator → context manager |

## Iterable vs iterator

| | Iterable | Iterator |
|---|---|---|
| Methods | `__iter__` | `__iter__` (returns itself) and `__next__` |
| Examples | `list`, `str`, `dict`, `set`, `range` | generator, file, `map`, `filter`, `zip`, `enumerate` |
| Loop twice? | Yes | No, it is consumed |
| `len()`, indexing | Usually | No |

`for x in xs` = `it = iter(xs)`, then `next(it)` until `StopIteration`.

## Generators

```python
def numbers():                 # generator function: body runs on next(), not on call
    yield 1
    yield from [2, 3]          # delegate to another iterable

gen = (x * x for x in xs)      # generator expression
next(gen, None)                # next value, or the default when exhausted
```

- Lazy: constant memory, can be infinite, stops early.
- Single use. No `len()`, no index, always truthy.
- `list(gen)` materialises; do it only when you need the data twice.
- `send(value)` passes a value into the paused `yield`; rarely needed.

## itertools

| Call | Result |
|---|---|
| `chain([1, 2], [3])` | 1, 2, 3 |
| `chain.from_iterable([[1], [2, 3]])` | 1, 2, 3 |
| `islice(count(1), 5)` | 1, 2, 3, 4, 5 |
| `batched("ABCDEFG", 3)` (3.12+) | `('A','B','C')`, `('D','E','F')`, `('G',)` |
| `pairwise([1, 2, 4, 7])` (3.10+) | `(1, 2)`, `(2, 4)`, `(4, 7)` |
| `accumulate([1, 2, 3, 4])` | 1, 3, 6, 10 |
| `groupby(sorted(xs, key=k), key=k)` | `(key, group)`; **sort first** |
| `zip_longest("ab", [1, 2, 3])` | `('a', 1)`, `('b', 2)`, `(None, 3)` |
| `product`, `permutations`, `combinations` | Combinatorics |

Built-ins that are lazy too: `map`, `filter`, `zip`, `enumerate`, `reversed`.

## Context managers

```python
class Managed:                              # class form
    def __enter__(self):
        return self                         # value for "as"
    def __exit__(self, exc_type, exc, tb):
        ...                                 # always runs
        return False                        # True would swallow the exception

@contextmanager                             # generator form
def managed():
    resource = acquire()
    try:
        yield resource                      # value for "as"
    finally:
        release(resource)                   # runs also when the block raises
```

| Tool | Use |
|---|---|
| `with a() as x, b() as y:` | Several at once; exit in reverse order |
| `contextlib.suppress(SomeError)` | Ignore one exception type on purpose |
| `contextlib.ExitStack()` | A dynamic number of context managers |
| `contextlib.closing(obj)` | Call `obj.close()` on exit |

## Functional tools

| Tool | Example | Note |
|---|---|---|
| `lambda` | `sorted(users, key=lambda u: u.age)` | One expression only |
| `map` / `filter` | `map(int, fields)` | Lazy; a comprehension is usually clearer |
| `functools.partial` | `partial(int, base=2)("101")` → 5 | Fix some arguments |
| `functools.reduce` | `reduce(lambda a, x: a * x, nums, 1)` | Prefer `sum`, `min`, `max`, `any`, `all` |
| `sorted`, `min`, `max` | `key=len`, `key=str.lower` | `key` takes any callable |

## Traps

| Trap | Fix |
|---|---|
| Wrapper does not return the result | `return func(*args, **kwargs)` |
| No `functools.wraps` | Add it |
| `@lru_cache` with a list argument | Pass a tuple |
| Looping twice over a generator | `list(...)` once, or create it again |
| `groupby` on unsorted data | Sort by the same key |
| `yield` without `try`/`finally` in `@contextmanager` | Wrap it |
| `__exit__` returns `True` | Return `False` unless you mean to swallow |
| Returning a generator that reads a file opened in a `with` outside it | Put the `with` inside the generator function |
