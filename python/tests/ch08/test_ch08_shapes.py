import pytest

from ch08.shapes import HasArea, largest, total_area


# None of these classes inherits from HasArea. They match it by having area().

class Square:
    def __init__(self, side):
        self.side = side

    def area(self):
        return float(self.side * self.side)


class Rectangle:
    def __init__(self, width, height):
        self.width = width
        self.height = height

    def area(self):
        return float(self.width * self.height)


class Point:
    """Has no area() method."""


def test_classes_match_the_protocol_without_inheriting():
    assert HasArea not in Square.__mro__
    assert isinstance(Square(2), HasArea)
    assert isinstance(Rectangle(2, 3), HasArea)


def test_objects_without_area_do_not_match():
    assert not isinstance(Point(), HasArea)
    assert not isinstance("text", HasArea)


def test_total_area_sums_mixed_shapes():
    assert total_area([Square(2), Rectangle(2, 3)]) == 10.0


def test_total_area_of_nothing_is_zero():
    assert total_area([]) == 0.0


def test_total_area_accepts_a_generator():
    assert total_area(Square(side) for side in (1, 2, 3)) == 14.0


def test_total_area_rejects_items_without_area_and_names_the_class():
    with pytest.raises(TypeError, match="Point"):
        total_area([Square(1), Point()])


def test_largest_returns_the_shape_itself():
    small, big = Square(1), Rectangle(5, 5)

    assert largest([small, big]) is big


def test_largest_returns_the_first_on_a_tie():
    first, second = Square(2), Rectangle(1, 4)

    assert largest([Square(1), first, second]) is first


def test_largest_of_nothing_is_none():
    assert largest([]) is None
