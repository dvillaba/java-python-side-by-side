# Spot the AI mistake · OOP, dataclasses and typing

Each snippet is the kind of code an AI assistant produces when asked for something simple. It runs, and a test with one object passes. Your job is the job you will have in an AI-assisted interview: read it, find what is wrong, explain the consequence, and say how you would fix it.

Set a timer for 3 minutes per snippet. Write your findings down before you open the answer.

## Snippet 1 · "Write a class that stores the readings of a temperature sensor and gives the average"

```python
class Sensor:
    readings = []
    count = 0

    def __init__(self, name):
        self.name = name

    def record(self, value):
        self.readings.append(value)
        self.count += 1

    def average(self):
        return sum(self.readings) / len(self.readings)
```

<details>
<summary>Answer</summary>

1. **Shared mutable class attribute.** `readings = []` in the class body is one list for all sensors. After `kitchen.record(21.0)` and `freezer.record(-18.0)`, both sensors hold `[21.0, -18.0]` and `kitchen.average()` is `1.5`. A test with a single sensor passes.
2. **`count` hides the bug.** `self.count += 1` reads the class attribute and then assigns an *instance* attribute, so `count` is correct for each sensor while `readings` is not. Two attributes declared side by side behave differently, and a reviewer who checks only `count` concludes that the class works.
3. **No readings, no answer.** `average()` on a new sensor raises `ZeroDivisionError`. The behaviour for the empty case must be decided and written: return `None`, or raise an error that says what is wrong.

Fix: create the state in `__init__`, and drop `count`, which only repeats `len(self.readings)`.

```python
class Sensor:
    def __init__(self, name: str) -> None:
        self.name = name
        self.readings: list[float] = []

    def record(self, value: float) -> None:
        self.readings.append(value)

    def average(self) -> float | None:
        if not self.readings:
            return None
        return sum(self.readings) / len(self.readings)
```

What to say in the interview: "Every test for a class like this needs two instances. With one instance you cannot see shared state."

</details>

## Snippet 2 · "Create a Product dataclass with type hints that I can use as a dict key. The price must not be negative"

```python
from dataclasses import dataclass


@dataclass
class Product:
    sku: str
    price: float
    tags: list[str] = None
    quantity: int = 0

    def __post_init__(self):
        if self.price < 0:
            raise ValueError("price must not be negative")

    def total(self) -> float:
        return self.price * self.quantity
```

<details>
<summary>Answer</summary>

1. **Not hashable.** A plain `@dataclass` generates `__eq__` and therefore sets `__hash__` to `None`. `{Product("A1", 9.99): "shelf 3"}` raises `TypeError` (unhashable type: 'Product'). The main requirement of the prompt fails on first use. It needs `frozen=True`.
2. **The validation does not hold.** The class is mutable, and `__post_init__` runs only at construction. `product.price = -5` is accepted afterwards. `frozen=True` fixes this too.
3. **`tags: list[str] = None`.** The hint is false (it should be `list[str] | None`), and every user of `tags` must now check for `None`; `product.tags.append("new")` raises `AttributeError`. The assistant used `None` to avoid the mutable default. The dataclass answer is `field(default_factory=list)`, or, because a hashable object cannot contain a list, an immutable `tuple[str, ...] = ()`.
4. **The hints promise checks that do not exist.** Nothing validates the types. `Product("A1", 2, quantity="3")` is created without complaint and `total()` returns the string `"33"`. `Product("A1", "9.99")` fails, but with a confusing `TypeError` about `<` between `str` and `int`. Data from outside needs real validation: explicit checks in `__post_init__`, or Pydantic at the boundary.
5. **Money as `float`.** `Product("C", 0.1, quantity=3).total()` is `0.30000000000000004`. Use integer cents or `decimal.Decimal`.

Fix:

```python
@dataclass(frozen=True)
class Product:
    sku: str
    price_cents: int
    tags: tuple[str, ...] = ()
    quantity: int = 0

    def __post_init__(self) -> None:
        if not isinstance(self.price_cents, int) or self.price_cents < 0:
            raise ValueError("price_cents must be a non-negative int")

    def total_cents(self) -> int:
        return self.price_cents * self.quantity
```

One more question to raise: should two products with the same `sku` and different `quantity` be different keys? If the key is really the SKU, use `sku` as the dict key and keep the product as the value.

</details>

## The habit to build

For any class an assistant writes, ask these five questions:

1. Is any mutable object created in the class body instead of in `__init__` (or `default_factory`)?
2. What happens with two instances? Do they share anything?
3. Is the object used in a set or as a dict key? Then is it immutable and hashable?
4. Do the type hints say the truth, and is anything actually checking them?
5. Can the object be put into an invalid state after construction?
