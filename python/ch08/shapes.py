"""Exercise 2: structural typing with a Protocol."""

from collections.abc import Iterable


class HasArea:
    """Anything that has an `area()` method returning a float.

    TODO: make this a typing.Protocol that declares that one method. Classes must
    match it WITHOUT inheriting from it, and isinstance(obj, HasArea) must work.
    """


def total_area(shapes: Iterable[HasArea]) -> float:
    """Returns the sum of area() of all shapes, 0.0 when there are none.

    - Any object with an area() method is accepted; no common base class is needed.
    - `shapes` can be any iterable, including a generator.
    - An item without an area() method raises TypeError, and the message contains
      the name of the item's class.
    """
    raise NotImplementedError("TODO")


def largest[T: HasArea](shapes: Iterable[T]) -> T | None:
    """Returns the shape with the largest area, or None when there are no shapes.

    When several shapes share the largest area, the first of them is returned.
    The type parameter says: whatever type goes in is the type that comes out.
    """
    raise NotImplementedError("TODO")
