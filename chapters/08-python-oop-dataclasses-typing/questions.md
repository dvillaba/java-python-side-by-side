# Interview questions · OOP, dataclasses and typing

Cover the answer, say yours aloud, then compare. A good answer is two or three sentences plus one example. The "Follow-up" lines are what interviewers usually ask next.

### 1. What is the difference between a class attribute and an instance attribute?

A class attribute is defined in the class body and is one object shared by all instances. An instance attribute is set on `self`, normally in `__init__`, and belongs to one object. Reading falls back from the instance to the class, but assigning through an instance creates an instance attribute.

**Follow-up:** What happens with `items = []` in the class body? Every instance appends to the same list. Mutable state must be created in `__init__`.

### 2. Instance method, class method, static method: what is the difference?

An instance method receives the object as `self`. A class method, with `@classmethod`, receives the class as `cls` and is mostly used for alternative constructors such as `from_json`. A static method, with `@staticmethod`, receives neither; it is a plain function kept in the class for organisation.

**Follow-up:** Why `cls(...)` and not the class name in a factory? So that calling it on a subclass creates an instance of the subclass.

### 3. What is `@property` and why does Python not use getters and setters?

A property lets a method be used with attribute syntax, so I can add validation or compute a value without changing the callers. That is why Python starts with plain public attributes: if logic is needed later, the attribute becomes a property and the interface stays the same.

### 4. Does Python have private attributes?

Not enforced ones. A single leading underscore marks an attribute as internal by convention. Two leading underscores trigger name mangling: `__x` inside class `A` becomes `_A__x`, which protects against accidental overrides in subclasses but can still be accessed.

### 5. What is `__init__`, and how is it different from `__new__`?

`__new__` creates and returns the new object; `__init__` receives that object as `self` and initialises it. I write `__init__` almost always and `__new__` rarely, for example when subclassing an immutable type such as `tuple` or when controlling instance creation.

### 6. What is the MRO, and what does `super()` do?

The method resolution order is the list of classes Python searches for an attribute, computed with the C3 algorithm: subclasses before their parents, parents in the order listed. `super()` calls the next class in that list for the actual object, which in multiple inheritance may be a sibling, not the parent.

**Follow-up:** What is printed for the diamond `D(B, C)` when every `hi` calls `super().hi()`? D, B, C, A. The shared base `A` runs once, at the end.

**Follow-up:** What is a mixin? A small class that adds one behaviour through multiple inheritance, has no state of its own and is not instantiated alone.

### 7. Abstract base class or Protocol?

An ABC is nominal: classes must inherit from it, and Python refuses to instantiate a subclass that misses an abstract method. A Protocol is structural: any class with the right methods matches, with no inheritance, and a type checker verifies it. I use an ABC when I own the hierarchy and share code, and a Protocol to describe what a function needs from its arguments.

**Follow-up:** What is duck typing? Using an object because of the methods it has, not because of its declared type. A Protocol is the way to describe a duck type to the type checker.

### 8. What does `@dataclass` give you?

It generates `__init__`, `__repr__` and `__eq__` from the annotated fields, and optionally ordering, immutability and slots. It removes boilerplate from classes that mainly hold data, like a Java record, but it is mutable by default.

**Follow-up:** How do you give a field a list as default? `field(default_factory=list)`. A literal `[]` is rejected with a `ValueError` when the class is defined, exactly to prevent the shared mutable default.

**Follow-up:** Dataclass or NamedTuple? A NamedTuple is a tuple: immutable, unpackable, comparable with plain tuples. I use a dataclass unless I need tuple behaviour.

### 9. How do you make a dataclass immutable and usable as a dict key?

`@dataclass(frozen=True)`. Assignments then raise `FrozenInstanceError`, and because it is frozen and has `eq`, it gets a `__hash__` based on its fields. A normal dataclass has `__eq__` but is unhashable.

**Follow-up:** Where does validation go? In `__post_init__`, which runs after the generated `__init__`. In a frozen dataclass you must use `object.__setattr__` there to change a field.

### 10. What is `__slots__`?

A class-level declaration of the allowed attribute names. Instances then have no `__dict__`, so they use less memory and cannot get new attributes by accident. It pays off when there are very many small objects; `@dataclass(slots=True)` generates it.

### 11. Are type hints enforced?

No. The interpreter stores them and does nothing with them, so `def f(x: int)` accepts a string at run time. They are checked by static tools such as mypy or pyright, and they help editors and readers. Some libraries, such as Pydantic and FastAPI, read them at run time to validate data.

**Follow-up:** How do you write "a string or None"? `str | None` since Python 3.10; before that `Optional[str]`.

**Follow-up:** What is `Any`? It turns checking off for that value; everything is accepted. It is different from `object`, which accepts everything but allows almost no operation.

### 12. How do you write a generic function or class?

With a type parameter. Since Python 3.12 the syntax is `def first[T](items: list[T]) -> T` and `class Stack[T]`; before that you declared `T = TypeVar("T")` and inherited from `Generic[T]`. The checker then knows that `first(["a"])` returns a `str`.

### 13. When would you use Pydantic instead of a dataclass?

When the data comes from outside and cannot be trusted: request bodies, configuration files, messages. Pydantic validates and converts the values at run time and reports all errors. Inside the application, where the data is already valid, a dataclass is lighter and has no dependency.
