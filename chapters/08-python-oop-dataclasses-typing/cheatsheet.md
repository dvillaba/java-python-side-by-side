# Cheatsheet · OOP, dataclasses and typing

## Attributes

| | Defined | Shared? |
|---|---|---|
| Class attribute | In the class body | One object for all instances |
| Instance attribute | `self.x = ...` in `__init__` | One per object |

- Lookup: instance → class → base classes (MRO). Assignment through `self` writes to the instance.
- Never `items = []` in the class body. Create mutable state in `__init__`.

## Methods

| Kind | Syntax | Gets | Typical use |
|---|---|---|---|
| Instance | `def m(self)` | the object | Normal behaviour |
| Class | `@classmethod def m(cls)` | the class | `from_json`, `from_iso`: alternative constructors |
| Static | `@staticmethod def m()` | nothing | Helper grouped with the class |
| Property | `@property def x(self)` | the object | Computed or validated attribute |

```python
@property
def price(self): return self._price

@price.setter
def price(self, value):
    if value < 0: raise ValueError("negative price")
    self._price = value
```

No setter → read-only (`AttributeError` on assignment). `functools.cached_property` computes once per instance.

## Naming

| Name | Meaning |
|---|---|
| `_x` | Internal by convention |
| `__x` | Name-mangled to `_ClassName__x`; avoids clashes in subclasses |
| `__x__` | Special method, reserved for Python |

## Inheritance

- `class D(B, C)`: multiple inheritance. `D.__mro__` shows the lookup order (C3 linearisation).
- `super().method()` calls the **next class in the MRO**, not necessarily the parent.
- Diamond `D(B, C)`, `B(A)`, `C(A)`: order is D, B, C, A, object. `A` runs once.
- Mixin: small, stateless, one behaviour, listed before the main base class.
- `isinstance(obj, Cls)`, `issubclass(Sub, Cls)`.

## ABC vs Protocol

| | ABC | Protocol |
|---|---|---|
| Import | `from abc import ABC, abstractmethod` | `from typing import Protocol` |
| Match by | Inheritance (nominal) | Shape (structural) |
| Enforced | At instantiation (`TypeError`) | By mypy/pyright |
| `isinstance` | Yes | Only with `@runtime_checkable`; checks method names only |

Duck typing: use the object if it has the method; no declared type needed.

## Dataclasses

```python
from dataclasses import dataclass, field

@dataclass(frozen=True, order=True, slots=True)
class Item:
    name: str
    price_cents: int = 0
    tags: tuple[str, ...] = ()

    def __post_init__(self):
        if self.price_cents < 0:
            raise ValueError("negative price")
```

| Option | Effect |
|---|---|
| default | `__init__`, `__repr__`, `__eq__`; mutable; **unhashable** |
| `frozen=True` | Immutable (shallow) and hashable |
| `order=True` | Comparison operators, field by field |
| `slots=True` (3.10+) | `__slots__`: less memory, no new attributes |
| `kw_only=True` (3.10+) | All fields keyword-only in `__init__` |
| `eq=False` | Identity equality and hash, like a plain class |
| `field(default_factory=list)` | Fresh mutable default per instance |
| `field(repr=False)`, `field(compare=False)` | Leave a field out of `repr` / comparisons |

Helpers: `dataclasses.replace(obj, name="x")`, `asdict(obj)`, `fields(obj)`. In a frozen class, set a field in `__post_init__` with `object.__setattr__(self, "name", value)`.

## NamedTuple, Enum, slots

```python
class Point(NamedTuple):        # immutable, is a tuple: x, y = point
    x: int
    y: int = 0

class Color(Enum):
    RED = 1
    GREEN = 2

Color.RED is Color(1) is Color["RED"]    # True: members are singletons
Color.RED.name, Color.RED.value          # ('RED', 1)
list(Color)                              # all members, in definition order
```

- `Color.RED == 1` is `False`. `StrEnum` (3.11+) members compare equal to their string.
- `__slots__ = ("x", "y")`: no per-instance `__dict__`.

## Type hints

| Hint | Meaning |
|---|---|
| `x: int = 0`, `def f(a: str) -> bool` | Variable, parameter, return |
| `list[str]`, `dict[str, int]`, `set[int]`, `tuple[int, ...]` | Built-in generics (3.9+) |
| `tuple[int, str]` | Exactly two items |
| `int \| None` | Optional (3.10+) |
| `Callable[[int], str]` | Function from `int` to `str` |
| `Iterable[T]`, `Sequence[T]`, `Mapping[K, V]` | Abstract inputs, from `collections.abc` |
| `Literal["asc", "desc"]` | Exact values |
| `class Movie(TypedDict): title: str` | Typed dict shape |
| `Self` | The current class (3.11+) |
| `def f[T](x: T) -> T`, `class Box[T]` | Generics (3.12+) |
| `def f[T: Base](x: T) -> T` | Generic with an upper bound (3.12+) |
| `Any` | No checking |

- Not enforced at run time. Checked by `mypy` or `pyright`.
- Pydantic (`BaseModel`) validates at run time: use it at the boundary (chapter 10).

## Java → Python

| Java | Python |
|---|---|
| `private` field + getter/setter | Public attribute, or `@property` |
| `static` field | Class attribute |
| `static` factory method | `@classmethod` |
| Constructor overloading | Default arguments, class methods |
| `interface` | `Protocol` (structural) or ABC (nominal) |
| `record` | `@dataclass(frozen=True)` |
| `enum` | `Enum` |
| `toString` / `equals` / `hashCode` | `__repr__` / `__eq__` / `__hash__` |
