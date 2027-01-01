# Interview questions · Decorators, generators and context managers

Cover the answer, say yours aloud, then compare. A good answer is two or three sentences plus one example. The "Follow-up" lines are what interviewers usually ask next.

### 1. What is a decorator?

A callable that takes a function and returns a new function, usually a wrapper that adds behaviour before or after the call: logging, timing, caching, retries, access checks. The `@name` line above a `def` is shorthand for `func = name(func)`.

**Follow-up:** When does the decorator code run? The decorator itself runs once, when the function is defined. The wrapper it returns runs on every call.

### 2. Why do you need `functools.wraps`?

Without it the decorated function is really the wrapper, so its `__name__` is "wrapper" and its docstring is gone. That breaks log messages, generated documentation, debugging and tools that inspect functions. `wraps` copies the metadata from the original function to the wrapper and stores the original in `__wrapped__`.

### 3. How do you write a decorator that takes arguments?

With three nested functions. The outer one receives the arguments and returns the decorator; the decorator receives the function and returns the wrapper; the wrapper runs on each call. So `@retry(attempts=3)` means `func = retry(attempts=3)(func)`.

### 4. In what order are stacked decorators applied?

From the bottom up: the decorator closest to the function wraps it first, and the top one wraps the result. When the function is called, the top wrapper therefore runs first.

### 5. What is a closure?

A function that keeps access to the variables of the enclosing function in which it was defined, also after that function has returned. A decorator's wrapper is a closure over `func`. To rebind such a variable the inner function must declare it `nonlocal`.

### 6. What is the difference between an iterable and an iterator?

An iterable can give you an iterator through `__iter__`; an iterator gives the values one by one through `__next__` and raises `StopIteration` at the end. A list is an iterable: each loop gets a new iterator. An iterator, such as a generator or a file, is consumed once.

**Follow-up:** What does a `for` loop do internally? It calls `iter()` on the object, then `next()` repeatedly, and stops when `StopIteration` is raised.

### 7. What is a generator, and how is `yield` different from `return`?

A generator is a function that produces a sequence of values lazily. `return` ends the function; `yield` hands one value to the caller and pauses the function with its local state, and the next `next()` call continues from there. Calling the function does not run it; it returns a generator object.

**Follow-up:** Can you iterate over a generator twice? No. After the first pass it is exhausted and gives nothing.

### 8. When would you use a generator instead of a list?

When the data is large or unbounded, or when I may not need all of it: reading a big file line by line, streaming rows from a database, paginated API results. Memory stays constant because only one item exists at a time. I use a list when I need the length, an index, or more than one pass.

**Follow-up:** How would you process a file that is larger than memory? Iterate over the file object, which yields lines lazily, and pass each line through generator steps. Never call `read()` or `readlines()` on it.

### 9. What does `yield from` do?

It delegates to another iterable: `yield from items` yields each of its values in turn, like a loop with `yield` inside. It is useful for flattening and for recursive generators, for example walking a tree.

**Follow-up:** What is `send`? `gen.send(value)` resumes the generator and makes the paused `yield` expression return that value. It is how old-style coroutines worked; today `async`/`await` covers that need.

### 10. What is a context manager, and how does `with` work?

An object that sets something up and guarantees that it is cleaned up. `with` calls `__enter__` at the start and binds its return value to the name after `as`, and it always calls `__exit__` at the end, whether the block finished normally or raised. Files, locks and database transactions are the common examples.

**Follow-up:** How is it different from `try`/`finally`? It does the same job, but the cleanup is written once, inside the object, instead of at every place that uses the resource.

### 11. How do you write your own context manager?

Two ways. A class with `__enter__` and `__exit__`, or a generator function decorated with `contextlib.contextmanager`, where the code before `yield` is the setup and the code after it is the cleanup. In the generator form the `yield` must be inside `try`/`finally`, because an exception from the block is raised at the `yield`.

**Follow-up:** What happens if `__exit__` returns `True`? The exception raised in the block is suppressed, and execution continues after the `with` statement. Returning `False` or `None` lets it propagate.

### 12. How does `lru_cache` work, and when is it unsafe?

It stores results in a dict keyed by the call arguments and returns the stored result for a repeated call; with a `maxsize` it evicts the least recently used entry. The arguments must be hashable. It is unsafe for functions with side effects or results that change over time, and on methods it keeps the instances alive.

### 13. What is a lambda, and when do you use one?

An anonymous function that consists of a single expression. I use it for short throwaway callables, mostly as the `key` of `sorted`, `min` or `max`. Anything longer or reused gets a `def`, because a named function is easier to read, test and debug.

**Follow-up:** `map` and `filter` or a comprehension? Usually a comprehension, which reads more clearly and needs no lambda. `map` is fine with an existing function, such as `map(int, fields)`. Remember that both return lazy iterators, not lists.

### 14. What is the trap with `itertools.groupby`?

It only groups consecutive items with the same key. If the input is not sorted by that key, the same key appears in several groups. Sort with the same key function first, or group with a `defaultdict(list)` instead.
