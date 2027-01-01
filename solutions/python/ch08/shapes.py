"""Solution 2: structural typing with a Protocol."""

from collections.abc import Iterable
from typing import Protocol, runtime_checkable


@runtime_checkable
class HasArea(Protocol):
    """Anything that has an `area()` method returning a float.

    Interview points:
    - A Protocol is structural ("static duck typing"): a class matches because it has
      the right methods, not because it inherits from something. An ABC is nominal:
      a class must inherit from it (or be registered).
    - Protocols are for the type checker. @runtime_checkable additionally allows
      isinstance(), but that check only looks for the method NAME; it does not check
      the signature or the return type.
    """

    def area(self) -> float: ...


def total_area(shapes: Iterable[HasArea]) -> float:
    """Returns the sum of area() of all shapes, 0.0 when there are none."""
    total = 0.0
    for shape in shapes:
        # A deliberate check at the boundary, with a message that names the culprit.
        # Without it the caller would get an AttributeError from deep inside the loop.
        if not isinstance(shape, HasArea):
            raise TypeError(f"{type(shape).__name__} has no area() method")
        total += shape.area()
    return total


def largest[T: HasArea](shapes: Iterable[T]) -> T | None:
    """Returns the shape with the largest area, or None when there are no shapes.

    `[T: HasArea]` (Python 3.12 syntax) declares a type variable with an upper bound:
    largest(list_of_circles) is known to return a Circle, not just "some HasArea".
    """
    # max() returns the first maximal item, and default= covers the empty case.
    return max(shapes, key=lambda shape: shape.area(), default=None)
