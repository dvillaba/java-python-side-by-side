"""Solution 1: an immutable value class as a frozen dataclass."""

from dataclasses import dataclass
from typing import Self


@dataclass(frozen=True)
class Money:
    """An amount of money, stored in cents to avoid floating point errors.

    Interview points:
    - @dataclass writes __init__, __repr__ and __eq__ from the annotated fields.
    - eq=True (the default) plus frozen=True also gives a field-based __hash__.
      A dataclass that is not frozen has eq but is unhashable.
    - frozen blocks normal assignment, also inside the class. Normalising a field in
      __post_init__ therefore needs object.__setattr__.
    """

    cents: int
    currency: str

    def __post_init__(self) -> None:
        # The generated __init__ has already assigned the fields; this runs right after.
        # bool is a subclass of int, so it is rejected by name.
        if not isinstance(self.cents, int) or isinstance(self.cents, bool):
            raise TypeError(f"cents must be an int, got {type(self.cents).__name__}")
        if not isinstance(self.currency, str) or len(self.currency) != 3 or not self.currency.isalpha():
            raise ValueError(f"currency must be three letters, got {self.currency!r}")
        object.__setattr__(self, "currency", self.currency.upper())

    def plus(self, other: Self) -> Self:
        if self.currency != other.currency:
            raise ValueError(f"cannot add {other.currency} to {self.currency}")
        # type(self)(...) instead of Money(...) so that a subclass gets its own type back.
        return type(self)(self.cents + other.cents, self.currency)

    def __str__(self) -> str:
        # Do not use self.cents // 100 on a negative number: // rounds towards minus
        # infinity in Python (-5 // 100 is -1), while Java's / truncates towards zero.
        sign = "-" if self.cents < 0 else ""
        units, cents = divmod(abs(self.cents), 100)
        return f"{sign}{units}.{cents:02d} {self.currency}"
