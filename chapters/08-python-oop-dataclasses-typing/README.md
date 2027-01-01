# 08 · OOP, dataclasses and typing

**Time: 1 h** · theory 25 min · questions 8 min · AI review 7 min · practice 20 min

If you come from Java, this is where your habits hurt most: Python has classes, but no `private`, no interfaces, no overloading, and types that nothing checks at run time. Interviewers ask about the differences (class attributes, the MRO, duck typing) and expect modern code: dataclasses and type hints instead of hand-written boilerplate.

## What you should be able to do after this chapter

- Explain instance vs class attributes and spot the shared mutable class attribute.
- Choose between an instance method, a class method, a static method and a property.
- Explain `super()` and the method resolution order in a diamond.
- Choose between an abstract base class and a `Protocol`, and define duck typing.
- Write a dataclass with a safe default, validation, immutability and ordering.
- Read and write modern type hints, and say clearly that they are not enforced at run time.

## 1. Classes and attributes

```python
class Team:
    sport = "football"                # class attribute: one object shared by all instances
    members = []                      # TRAP: one list for every team

    def __init__(self, name):         # initialiser; `self` is explicit in Python
        self.name = name              # instance attribute: one per object

    def add(self, player):
        self.members.append(player)   # mutates the shared list

a, b = Team("A"), Team("B")
a.add("Ana")
b.members                             # ['Ana']
```

Reading `a.sport` looks in the instance first, then in the class, then in the base classes. **Assigning** through an instance (`a.sport = "rugby"`) always creates an attribute on that instance and leaves the class alone.

The trap is the mutable class attribute. Coming from Java: an assignment in the class body is like a `static` field, not a field declaration.

Fix: create the list in `__init__` (`self.members = []`). Class attributes are for constants and defaults that are immutable.

## 2. Methods and properties

| Kind | Decorator | First parameter | Use it for |
|---|---|---|---|
| Instance method | none | `self` | Behaviour that uses the object's state |
| Class method | `@classmethod` | `cls` | Alternative constructors; respects subclasses |
| Static method | `@staticmethod` | none | A helper that belongs to the class by topic only |

```python
class Date:
    def __init__(self, year, month, day):
        self.year, self.month, self.day = year, month, day

    @classmethod
    def from_iso(cls, text):                      # Date.from_iso("2025-03-01")
        return cls(*map(int, text.split("-")))    # cls, not Date: works for subclasses

    @staticmethod
    def is_leap(year):
        return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
```

Python has no overloading, so class methods are how you offer several constructors.

A **property** is a method that is used like an attribute. This is why Python code has no getters and setters: start with a public attribute, and turn it into a property later without changing any caller.

```python
class Account:
    def __init__(self, balance):
        self.balance = balance                # goes through the setter too

    @property
    def balance(self):
        return self._balance

    @balance.setter
    def balance(self, value):
        if value < 0:
            raise ValueError("balance cannot be negative")
        self._balance = value
```

A property without a setter is read-only: assignment raises `AttributeError`.

## 3. Privacy is a convention

Python has no access modifiers. The saying is "we are all consenting adults here".

- `_name`: internal by convention. Nothing stops access; linters and colleagues do.
- `__name` (two leading underscores): **name mangling**. Inside class `Base` it is rewritten to `_Base__name`. The purpose is to avoid accidental clashes with subclasses, not security: `obj._Base__name` still works.
- `__name__`: reserved for Python's special methods. Do not invent your own.

## 4. Inheritance, `super()` and the MRO

Python allows multiple inheritance. Which method runs is decided by the **method resolution order (MRO)**, a list computed with the C3 algorithm: a class comes before its parents, parents keep the order in which they are listed, and every class appears once.

```python
class A:
    def hi(self): print("A")

class B(A):
    def hi(self): print("B"); super().hi()

class C(A):
    def hi(self): print("C"); super().hi()

class D(B, C):
    def hi(self): print("D"); super().hi()

D().hi()       # D B C A   (A runs once: this is the "diamond")
D.__mro__      # D, B, C, A, object
```

The interview point: **`super()` does not mean "my parent"; it means "the next class in the MRO of the object"**. In `B.hi` called on a `D`, `super().hi()` runs `C.hi`, although `B` knows nothing about `C`. This works only if every class in the chain calls `super()`.

A **mixin** is a small class that adds one behaviour, holds no state of its own and is not used alone: `class Order(JsonMixin, Base)`. As in Java, prefer composition to deep hierarchies.

## 5. Abstract base classes vs Protocol

**Duck typing** is the run-time idea behind both: code calls `shape.area()` and does not care about the class, only that the method exists.

| | ABC (`abc.ABC`) | `Protocol` (`typing`, since 3.8) |
|---|---|---|
| Typing | **Nominal**: a class must inherit from it | **Structural**: a class must have the methods |
| Who checks | Python, at instantiation: `TypeError` if an abstract method is missing | The type checker; `isinstance` only with `@runtime_checkable` |
| Shared code | Yes, it is a normal base class | Not its purpose |
| Use it when | You own the hierarchy and want shared code or forced overrides | You accept "anything with these methods", also classes you do not own |

```python
class Shape(ABC):
    @abstractmethod
    def area(self) -> float: ...

Shape()                               # TypeError: Can't instantiate abstract class Shape ...

class HasArea(Protocol):
    def area(self) -> float: ...

class Circle:                         # no inheritance at all
    def area(self) -> float:
        return 3.14

def describe(shape: HasArea) -> str:  # a type checker accepts a Circle here
    return f"{shape.area():.1f}"
```

Coming from Java: an ABC is close to an abstract class or interface. A Protocol has no Java equivalent; it is "static duck typing".

## 6. Dataclasses, NamedTuple, Enum and `__slots__`

`@dataclass` reads the annotated fields and writes `__init__`, `__repr__` and `__eq__` for you. It is the closest thing to a Java record, but mutable by default.

```python
@dataclass(frozen=True, order=True)
class Version:
    major: int
    minor: int = 0
    tags: tuple[str, ...] = ()

    def __post_init__(self):                  # runs after the generated __init__
        if self.major < 0 or self.minor < 0:
            raise ValueError("version numbers cannot be negative")

Version(1, 2) < Version(1, 10)                # True: fields are compared in order, like a tuple
{Version(1, 2): "stable"}                     # works: frozen + eq makes it hashable
```

| Feature | What to know |
|---|---|
| `field(default_factory=list)` | The safe mutable default. Writing `items: list = []` raises `ValueError` at class definition |
| `frozen=True` | Assignment raises `FrozenInstanceError`. Shallow: a list inside can still change |
| `order=True` | Generates `<`, `<=`, `>`, `>=` |
| `slots=True` (since 3.10) | Generates `__slots__` |
| `__post_init__` | Validation and derived values. In a frozen class assign with `object.__setattr__(self, "name", value)` |

**Equality and hashing**: by default (`eq=True`, not frozen) a dataclass compares by fields and is **unhashable**. With `frozen=True` it gets a hash from its fields. With `eq=False` it keeps identity equality and the identity hash.

- `typing.NamedTuple`: an immutable class that **is a tuple**, so it unpacks and compares equal to a plain tuple. Prefer a dataclass unless you need that.
- `Enum`: a fixed set of named constants. Members are singletons: compare with `is`. `Color.RED` by attribute, `Color(1)` by value, `Color["RED"]` by name. `StrEnum` (since 3.11) members are also strings, which is convenient for JSON.
- `__slots__ = ("x", "y")`: instances get no `__dict__`. They use less memory and cannot receive new attributes. Worth it for millions of small objects.

## 7. Type hints

The sentence to say first: **type hints are not enforced at run time**. Python stores them and ignores them. A static checker (mypy, pyright) reads them in the editor and in CI.

```python
def double(x: int) -> int:
    return x * 2

double("ab")       # 'abab' at run time; mypy reports an error before you run it
```

| Hint | Meaning | Since |
|---|---|---|
| `list[int]`, `dict[str, int]`, `tuple[int, ...]` | Built-in generics, no `typing.List` needed | 3.9 |
| `int \| None` | Optional value; `Optional[int]` is the older spelling | 3.10 |
| `Callable[[int, str], bool]` | A function taking `int` and `str`, returning `bool` (import from `collections.abc`) | |
| `Literal["r", "w"]` | Only these exact values | 3.8 |
| `TypedDict` | A dict with fixed keys and typed values, for JSON-like data | 3.8 |
| `Self` | "An instance of this class", for fluent methods and factories | 3.11 |
| `def f[T](...)`, `class Stack[T]` | Generic function or class; replaces the older `T = TypeVar("T")` | 3.12 |
| `Any` | Switches checking off for that value | |

```python
def first[T](items: list[T]) -> T:            # before 3.12: T = TypeVar("T")
    return items[0]

class Stack[T]:
    def push(self, item: T) -> Self: ...      # Self: the same type comes back, also in subclasses
```

Good practice in parameters: accept the most general type that works (`Iterable[str]`, `Mapping[str, int]` from `collections.abc`) and return a concrete one.

## 8. Pydantic in three sentences

Pydantic is a third-party library that turns type hints into run-time validation: a class that extends `BaseModel` parses and converts incoming data and raises a `ValidationError` that lists every wrong field. Use it at the boundary of the system, where untrusted data arrives (request bodies, configuration, messages), and plain dataclasses inside, where the data is already trusted. FastAPI builds its request validation on Pydantic; you use both in [chapter 10](../10-python-fastapi-pytest-packaging/README.md).

## Spot the AI mistake

Open [ai-review.md](ai-review.md). Two snippets that an assistant could plausibly produce. Find the defects before you open the answers, and say your reasoning aloud, as you would in an interview.

## Practice (20 min)

Code is in [`python/ch08`](../../python/ch08), tests in [`python/tests/ch08`](../../python/tests/ch08).

1. **`money.Money`**: the value class of chapter 01 as a frozen dataclass, with validation in `__post_init__`.
2. **`shapes`**: a `Protocol` and two functions that accept any object matching it.
3. **`orders.Order`**: a state machine driven by an `Enum`, with read-only properties.

Run the tests from the repository root, or use the Testing panel in VS Code:

```bash
cd python && pytest tests/ch08
```

One-time setup, inside the `python` folder, if you have not done it yet: `python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt`.

They fail until you implement the `TODO`s. Solutions are in [`solutions/python/ch08`](../../solutions/python/ch08); to run the tests against them, use `SOLUTIONS=1 pytest tests/ch08`. Try for 20 minutes before you look.

## Summary

1. Class attributes are shared by all instances. Never put a mutable object there; create it in `__init__`.
2. `@classmethod` gets `cls` and is used for alternative constructors; `@staticmethod` gets nothing.
3. Use plain attributes, and `@property` when you need validation or a computed value. No getters and setters.
4. `_name` is private by convention; `__name` is name-mangled to `_Class__name`. Neither is enforced.
5. Method lookup follows the MRO (C3). `super()` calls the next class in the MRO, not "the parent".
6. ABC is nominal and checked at instantiation; `Protocol` is structural and checked by the type checker.
7. `@dataclass` generates `__init__`, `__repr__` and `__eq__`. Mutable defaults need `field(default_factory=...)`.
8. A dataclass is unhashable unless it is `frozen=True`. Validate in `__post_init__`.
9. Type hints are not enforced at run time; mypy or pyright check them.
10. Know the modern syntax: `list[int]`, `X | None`, `Self`, `def f[T]`. Pydantic validates at the boundary.

Next: [09 · Concurrency: the GIL, threads and asyncio](../09-python-concurrency-gil-asyncio/README.md)
