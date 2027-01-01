"""Exercise 1: an immutable value class as a frozen dataclass.

This is the Python version of the Money class of chapter 01. Compare how much code
each language needs for the same guarantees.
"""


class Money:
    """An amount of money, stored in cents to avoid floating point errors.

    Rewrite this class as a frozen dataclass with two fields, in this order:
    cents (int) and currency (str).

    - Money(1050, "EUR") == Money(1050, "EUR"), and equal objects have equal hashes,
      so Money works in a set and as a dict key.
    - Instances are immutable: `money.cents = 1` raises dataclasses.FrozenInstanceError.
    - repr(Money(1050, "EUR")) is "Money(cents=1050, currency='EUR')".
    - Validation when the object is created:
        * cents must be an int, otherwise TypeError (type hints are not checked at
          runtime, so Money(10.5, "EUR") is accepted unless you check);
        * currency must be exactly three letters, otherwise ValueError.
    - The currency is stored in upper case: Money(100, "eur").currency == "EUR".
    - plus(other) returns a NEW Money with the sum. Different currencies raise ValueError.
    - str(Money(1050, "EUR")) is "10.50 EUR", str(Money(-5, "EUR")) is "-0.05 EUR".
    """

    def __init__(self, cents: int, currency: str) -> None:
        raise NotImplementedError("TODO")

    def plus(self, other: "Money") -> "Money":
        raise NotImplementedError("TODO")
