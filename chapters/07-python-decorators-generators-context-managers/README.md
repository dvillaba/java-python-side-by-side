# 07 · Decorators, generators and context managers

**Time: 1.5 h** · theory 40 min · questions 15 min · AI review 10 min · practice 25 min

These three features separate "I can read Python" from "I write Python". Interviewers like them because each one has a short definition, a live-coding task that fits in ten minutes ("write a retry decorator", "write a timer context manager") and a trap that shows whether you have used it. They are also everywhere in the frameworks you will be asked about: `@app.get`, `@pytest.fixture`, `with session:`.

## What you should be able to do after this chapter

- Write a decorator from memory, with and without arguments, and explain `functools.wraps`.
- Explain the difference between an iterable and an iterator, and what `for` does with them.
- Write a generator, explain why it saves memory, and say why it can be consumed only once.
- Use `itertools` to slice, chain and group lazy data, and know the `groupby` trap.
- Write a context manager as a class and as a generator, and say what `__exit__` returning `True` does.
- Choose between `lambda`, `map`/`filter` and a comprehension.

## 1. Functions are objects, and closures

A function is an object like any other: you can bind it to a name, put it in a dict, pass it as an argument and return it. It has attributes such as `__name__` and `__doc__`.

```python
def shout(text):
    return text.upper()

handlers = {"loud": shout, "quiet": str.lower}
handlers["loud"]("hi")          # 'HI'
```

A **closure** is an inner function that remembers the variables of the function that created it, also after that function has returned.

```python
def make_counter():
    count = 0
    def increment():
        nonlocal count          # rebind the variable of make_counter
        count += 1
        return count
    return increment

counter = make_counter()
counter(), counter()            # (1, 2); each make_counter() call has its own count
```

Reading an outer variable needs no declaration; rebinding it needs `nonlocal`. Decorators are built from these two ideas.

## 2. Decorators step by step

A decorator is a callable that takes a function and returns a replacement for it. The `@` line is only syntax: writing `@logged` above `def add` means `add = logged(add)`.

```python
import functools

def logged(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):             # accept any arguments
        print(f"calling {func.__name__}")
        return func(*args, **kwargs)          # return the result
    return wrapper

@logged
def add(a, b):
    """Adds two numbers."""
    return a + b

add(1, 2)          # prints "calling add", returns 3
```

The three things an interviewer checks in your decorator:

1. The wrapper takes `*args, **kwargs` and passes them on.
2. The wrapper **returns** the result of the function.
3. The wrapper is decorated with **`functools.wraps(func)`**. Without it the decorated function reports `__name__ == "wrapper"` and `__doc__ is None`, which breaks logs, documentation, debugging and every tool that inspects functions. `wraps` copies the metadata and adds `__wrapped__`, a reference to the original.

The decorator body runs **once**, when the function is defined (at import). The wrapper runs on every call.

## 3. Arguments, stacking, classes and methods

**A decorator with arguments** needs one more level: `@repeat(times=3)` first calls `repeat(times=3)`, and the result is the real decorator.

```python
def repeat(times):                 # 1. takes the settings
    def decorator(func):           # 2. takes the function
        @functools.wraps(func)
        def wrapper(*args, **kwargs):   # 3. runs on every call
            result = None
            for _ in range(times):
                result = func(*args, **kwargs)
            return result
        return wrapper
    return decorator

@repeat(times=3)
def ping(): ...
```

**Stacking.** Decorators are applied from the bottom up; the one closest to `def` wraps first. At call time the top one therefore runs first.

```python
@bold
@italic
def hello():
    return "hi"
# hello = bold(italic(hello));  hello() returns "<b><i>hi</i></b>"
```

**Class-based decorators.** Any callable can be a decorator. A class with `__call__` is useful when the decorator keeps state.

```python
class CountCalls:
    def __init__(self, func):
        functools.update_wrapper(self, func)   # the class version of wraps
        self.func = func
        self.calls = 0

    def __call__(self, *args, **kwargs):
        self.calls += 1
        return self.func(*args, **kwargs)

@CountCalls
def greet(name):
    return f"hi {name}"

greet("Ana"); greet("Ben")
greet.calls        # 2
```

**Decorating methods.** A function-based decorator works on a method without changes, because `self` arrives as the first item of `*args`. A class-based one like `CountCalls` does not: its instance is not a function, so Python does not bind `self`, and the call fails with "missing 1 required positional argument: 'self'". Prefer function-based decorators.

## 4. Decorators from the standard library

| Decorator | What it does |
|---|---|
| `@functools.lru_cache(maxsize=128)` | Caches results by arguments; evicts the least recently used entry when full |
| `@functools.cache` | The same without a limit (since 3.9) |
| `@functools.wraps(func)` | Copies metadata to a wrapper |
| `@property` | A method that is read like an attribute (chapter 08) |
| `@staticmethod`, `@classmethod` | Methods without `self` (chapter 08) |
| `@dataclass` | Generates `__init__`, `__repr__`, `__eq__` (chapter 08) |
| `@contextlib.contextmanager` | Turns a generator into a context manager (section 8) |

```python
@functools.lru_cache(maxsize=None)
def fib(n):
    return n if n < 2 else fib(n - 1) + fib(n - 2)

fib(80)             # immediate; without the cache it would not finish during the interview
fib.cache_info()    # CacheInfo(hits=78, misses=81, maxsize=None, currsize=81)
```

Cache traps: the arguments must be hashable (a list raises `TypeError`); on a method the cache keeps every `self` alive; never cache a function whose answer changes over time; a cached mutable result is shared by all callers.

## 5. Iterables and iterators

- An **iterable** is anything you can loop over: it has `__iter__`, which returns an iterator. Lists, strings, dicts, sets, files and ranges are iterables.
- An **iterator** produces the values: it has `__next__`, which returns the next value or raises `StopIteration`, and an `__iter__` that returns itself.

This is what a `for` loop does:

```python
iterator = iter(items)            # calls items.__iter__()
while True:
    try:
        item = next(iterator)     # calls iterator.__next__()
    except StopIteration:
        break
    print(item)
```

The point interviewers want: **a list is iterable but is not an iterator**. Every `iter(a_list)` gives a fresh iterator, so you can loop over a list many times. An iterator is consumed as you read it and cannot be restarted; files, generators, `map`, `filter`, `zip` and `enumerate` objects are iterators. Coming from Java: the same split as `Iterable` and `Iterator`, with `StopIteration` in place of `hasNext()`.

The easiest way to make your own class iterable is to write `__iter__` as a generator.

## 6. Generators

A function that contains `yield` is a generator function. Calling it runs **none** of its body; it returns a generator, which is an iterator. Each `next()` runs the body until the next `yield`, hands over that value and pauses with all local variables kept.

```python
def countdown(n):
    print("start")
    while n > 0:
        yield n
        n -= 1

gen = countdown(3)     # nothing is printed yet
next(gen)              # prints "start", returns 3
list(gen)              # [2, 1]
list(gen)              # []  - exhausted: a generator is single use
```

Why it matters: **laziness**. Values are produced one at a time, so memory use is constant, the source can be infinite, and work stops as soon as the consumer stops.

```python
sum([n * n for n in range(1_000_000)])    # builds a list of a million numbers first (tens of MB)
sum(n * n for n in range(1_000_000))      # generator expression: one item at a time
```

Generators compose into pipelines. Nothing below reads the file until something asks for a value, and then it reads only as far as needed:

```python
def read_lines(path):
    with open(path, encoding="utf-8") as f:
        for line in f:                     # a file yields its lines lazily
            yield line.rstrip("\n")

errors = (line for line in read_lines("app.log") if "ERROR" in line)
first_ten = list(itertools.islice(errors, 10))
```

- `yield from iterable` yields every value of another iterable; use it to delegate to a sub-generator or to recurse: `yield from walk(child)`.
- `gen.send(value)` resumes the generator and makes the paused `yield` expression evaluate to `value`; this two-way channel is what coroutines grew from, and today you use `async`/`await` instead (chapter 09).
- `return` inside a generator ends the iteration.
- Traps: a generator has no `len()`, cannot be indexed, is always truthy, and is empty the second time you loop over it. If you need the data twice, make a list.

## 7. `itertools` highlights

| Function | What it gives | Note |
|---|---|---|
| `chain(a, b)` | All items of `a`, then all of `b` | `chain.from_iterable(lists)` flattens one level |
| `islice(it, n)` | The first `n` items | Slicing for iterators, which do not support `it[:n]` |
| `groupby(it, key)` | `(key, group)` pairs | Groups **consecutive** items only |
| `batched(it, n)` | Tuples of `n` items, the last one may be shorter | Since 3.12 |
| `pairwise(it)` | `(a, b), (b, c), (c, d)` | Since 3.10 |
| `count()`, `cycle(it)`, `repeat(x)` | Infinite iterators | Combine with `islice` |
| `product`, `permutations`, `combinations` | Combinatorics | Common in coding puzzles |

The `groupby` trap: it starts a new group every time the key changes. On unsorted input you get the same key several times. Sort by the same key first.

```python
rows = [("fruit", "apple"), ("veg", "leek"), ("fruit", "pear")]
[(k, [name for _, name in g]) for k, g in groupby(rows, key=lambda r: r[0])]
# [('fruit', ['apple']), ('veg', ['leek']), ('fruit', ['pear'])]

rows.sort(key=lambda r: r[0])
# now: [('fruit', ['apple', 'pear']), ('veg', ['leek'])]
```

## 8. Context managers

`with` guarantees cleanup: the exit code runs when the block finishes, returns or raises. It is Python's try-with-resources.

```python
with open(path, encoding="utf-8") as f:
    data = f.read()
# f is closed here, also if read() raised
```

The protocol has two methods. `__enter__` runs at the start, and its return value is what `as` binds. `__exit__(exc_type, exc, tb)` always runs at the end; the three arguments are `None` when the block succeeded. **If `__exit__` returns a true value, the exception is swallowed.** Return `False` (or nothing) unless swallowing is the purpose.

```python
class Timer:
    def __enter__(self):
        self.start = time.perf_counter()
        return self                            # bound by "as"

    def __exit__(self, exc_type, exc, tb):
        self.elapsed = time.perf_counter() - self.start
        return False                           # let exceptions propagate

with Timer() as timer:
    work()
print(timer.elapsed)
```

The shorter form is a generator with `@contextmanager`: the code before `yield` is the enter part, the yielded value goes to `as`, the code after `yield` is the exit part.

```python
from contextlib import contextmanager

@contextmanager
def timer(label):
    start = time.perf_counter()
    try:
        yield                                  # the with block runs here
    finally:
        print(f"{label}: {time.perf_counter() - start:.3f}s")
```

The trap: an exception in the `with` block is re-raised at the `yield`. Without `try`/`finally` the cleanup after `yield` is skipped exactly when it is needed.

- `with open(a) as src, open(b, "w") as dst:` enters left to right and exits in reverse order.
- `contextlib.suppress(FileNotFoundError)` is the explicit way to ignore one exception type.
- `contextlib.ExitStack` manages a number of context managers that is only known at run time.
- Typical uses: files, locks (`with lock:`), database transactions and sessions, temporary changes in tests, timing.

## 9. `lambda`, `map`/`filter`, `partial` and `reduce`

- `lambda args: expression` is an anonymous function limited to one expression. Its main use is a short `key`: `sorted(users, key=lambda u: u.age)`, `max(words, key=len)`.
- `map(f, items)` and `filter(pred, items)` return lazy iterators, not lists. A comprehension is usually clearer: `[f(x) for x in items if pred(x)]`. `map` reads well with an existing function: `map(int, fields)`.
- `functools.partial(func, ...)` fixes some arguments and returns a new callable: `parse_binary = partial(int, base=2)`, then `parse_binary("101")` is `5`. It also avoids the late-binding lambda trap of chapter 06.
- `functools.reduce(f, items, initial)` folds a sequence into one value: `reduce(lambda acc, x: acc * x, nums, 1)`. Prefer the built-ins when one fits: `sum`, `min`, `max`, `any`, `all`, `"".join`.

## Spot the AI mistake

Open [ai-review.md](ai-review.md). Three snippets that an assistant could plausibly produce. Find the defects before you open the answers, and say your reasoning aloud, as you would in an interview.

## Practice (25 min)

Code is in [`python/ch07`](../../python/ch07), tests in [`python/tests/ch07`](../../python/tests/ch07).

1. **`retry.retry`**: a decorator with arguments (`attempts`, `exceptions`) that keeps the metadata of the function.
2. **`pipeline`**: three lazy generator functions (`parse_amounts`, `batch`, `large_batches`). The tests count how much of the input you read.
3. **`context`**: `temporary_value` with `@contextmanager` and `Transaction` as a class, both restoring state when the block raises.

Run the tests from the repository root, or use the Testing panel in VS Code:

```bash
cd python && pytest tests/ch07
```

One-time setup, inside the `python` folder, if you have not done it yet: `python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt`.

They fail until you implement the `TODO`s. Solutions are in [`solutions/python/ch07`](../../solutions/python/ch07); to run the tests against them, use `SOLUTIONS=1 pytest tests/ch07`. Try for 25 minutes before you look.

## Summary

1. Functions are objects; a closure remembers the variables of the function that created it.
2. `@decorator` above `def f` means `f = decorator(f)`. The wrapper takes `*args, **kwargs` and returns the result.
3. Always use `functools.wraps`, or the function loses its name and docstring.
4. A decorator with arguments has three levels. Stacked decorators are applied bottom-up.
5. `lru_cache` memoises by arguments: they must be hashable, and the result must not change over time.
6. An iterable gives iterators; an iterator gives values once. `for` calls `iter()` and then `next()` until `StopIteration`.
7. A generator runs only when asked for the next value. It uses constant memory and is single use.
8. `groupby` groups consecutive items: sort first. `islice` slices a lazy iterator.
9. `with` runs `__enter__` and always `__exit__`. Returning `True` from `__exit__` swallows the exception.
10. With `@contextmanager`, put `yield` inside `try`/`finally`.

Next: [08 · OOP, dataclasses and typing](../08-python-oop-dataclasses-typing/README.md)
