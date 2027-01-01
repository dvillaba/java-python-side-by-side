# Interview questions · Python core and the data model

Cover the answer, say yours aloud, then compare. A good answer is two or three sentences plus one example. The "Follow-up" lines are what interviewers usually ask next.

### 1. What is the difference between mutable and immutable types?

A mutable object can change after it is created: `list`, `dict`, `set` and most classes. An immutable one cannot: `int`, `str`, `tuple`, `frozenset`. It matters because names share objects: if two names are bound to the same list, a change through one is visible through the other, and only immutable (hashable) objects can be dict keys.

**Follow-up:** Is a tuple always immutable? The tuple itself is, but it can contain a mutable object such as a list, and that list can still change.

### 2. What is the difference between `is` and `==`?

`==` compares values by calling `__eq__`. `is` compares identity, that is, whether both names refer to the same object. I use `is` only for `None`.

**Follow-up:** Why is `a is b` true for two variables holding 100 but false for 100000? CPython caches small integers, so both names get the same object. It is an implementation detail and must not be relied on.

### 3. Is Python pass-by-value or pass-by-reference?

Neither name fits well; it is pass by object reference. The parameter is a new name for the object the caller passed. The function can mutate that object, and the caller sees it, but assigning a new object to the parameter does not affect the caller.

**Follow-up:** How does that compare to Java? It is the same as Java passing object references by value. The difference is that in Python it applies to every type, because there are no primitives.

### 4. What is wrong with `def add(item, items=[])`?

The default list is created once, when the function is defined, and every call without the argument reuses it. So values from earlier calls stay in the list. The fix is `items=None` and creating the list inside the function.

**Follow-up:** Why not `items = items or []`? It also replaces an empty list that the caller passed on purpose, so the caller's list is not updated.

### 5. Shallow copy vs deep copy?

A shallow copy (`list.copy()`, slicing, `dict(d)`, `copy.copy`) creates a new container that holds the same element objects. A deep copy (`copy.deepcopy`) also copies the elements, recursively. With nested lists or dicts, a change to an inner object shows through a shallow copy but not through a deep one.

### 6. List vs tuple vs set: when do you use each?

A list is an ordered, mutable sequence for items of the same kind. A tuple is immutable and usually a fixed record, such as `(x, y)`; it is hashable if its elements are, so it can be a dict key. A set holds unique hashable items without order and gives O(1) membership tests.

**Follow-up:** How do you remove duplicates from a list and keep the order? `list(dict.fromkeys(items))`, because dicts keep insertion order.

### 7. What can be a dictionary key, and how does a dict find it?

Any hashable object: one with a stable `__hash__` and a matching `__eq__`. The dict uses the hash to find the slot and then `==` to confirm the key, which gives O(1) lookups on average. Lists, dicts and sets are not hashable because they can change.

**Follow-up:** Are dicts ordered? Yes, they keep insertion order; this is guaranteed by the language since Python 3.7.

**Follow-up:** What does `{1: "a", True: "b"}` contain? One entry, `{1: 'b'}`, because `1 == True` and their hashes are equal.

### 8. What are `*args` and `**kwargs`?

In a function definition `*args` collects the extra positional arguments in a tuple and `**kwargs` collects the extra keyword arguments in a dict. At a call site the same stars unpack a sequence or a dict into arguments. They are used mostly in wrappers, such as decorators, that pass everything on.

**Follow-up:** How do you force callers to use keyword arguments? Put the parameters after a bare `*`: `def f(a, *, flag=False)`.

### 9. What is the difference between `__repr__` and `__str__`?

`__repr__` is for developers: unambiguous, ideally the code that recreates the object, and it is what you see in the debugger and inside containers. `__str__` is for users and is used by `print` and `str()`. If only `__repr__` exists, `str()` uses it, so I always write `__repr__` first.

### 10. How are `__eq__` and `__hash__` related?

Objects that compare equal must have the same hash, otherwise sets and dicts cannot find them. If a class defines `__eq__` and not `__hash__`, Python makes it unhashable. So a value object defines both from the same fields, and those fields should not change while the object is in a set or dict.

**Follow-up:** What should `__eq__` do with an object of another type? Return `NotImplemented`, so Python can try the other operand and otherwise answer `False`.

### 11. What are dunder methods? How do you make `len(obj)` or `for x in obj` work?

They are the special methods, with double underscores, that Python calls for built-in syntax. `len(obj)` calls `__len__`, iteration calls `__iter__`, `obj[i]` calls `__getitem__`, `in` calls `__contains__`, `<` calls `__lt__`. Implementing them lets my class work with the language and the standard library without inheriting from anything.

### 12. How does Python resolve variable names? What do `global` and `nonlocal` do?

It searches the local scope, then enclosing functions, then the module, then the built-ins: LEGB. Assigning to a name inside a function makes it local, so to rebind a module variable you declare it `global`, and to rebind a variable of an enclosing function you declare it `nonlocal`.

**Follow-up:** What does `[f() for f in [lambda: i for i in range(3)]]` return? `[2, 2, 2]`. Closures look `i` up when they are called, and by then the loop has finished. Binding the value with a default, `lambda i=i: i`, fixes it.

### 13. List comprehension vs generator expression?

A list comprehension, with square brackets, builds the whole list in memory at once. A generator expression, with parentheses, produces the items one at a time when something consumes it. I use the generator when I only iterate once or pass it to `sum`, `any` or `max`, and a list when I need to index it, measure it or go over it again.

### 14. How does exception handling work? What are `else` and `finally` for?

`except` handles the listed exception types, `else` runs only if the `try` block raised nothing, and `finally` always runs and is for cleanup. I catch the most specific type I can handle and use `raise NewError(...) from e` to add context and keep the cause.

**Follow-up:** What is wrong with a bare `except:`? It catches everything, including `KeyboardInterrupt` and `SystemExit`, and usually hides bugs. Catch a specific type, or `Exception` at the top level with logging.

**Follow-up:** What is EAFP? "Easier to ask forgiveness than permission": try the operation and handle the exception, instead of checking first. It is the usual Python style and avoids races between the check and the action.

### 15. How does Python manage memory?

CPython counts the references to each object and frees the object as soon as the count is zero. Reference counting alone cannot free objects that refer to each other in a cycle, so there is also a generational garbage collector that finds and frees unreachable cycles.

**Follow-up:** When is `__del__` called? When the object is about to be destroyed, which you do not control. For resources such as files and connections use a context manager (`with`).
