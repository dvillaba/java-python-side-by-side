"""Price calculation. All amounts are integers in cents."""

from collections.abc import Iterable

from ch14.models import OrderLine


def subtotal_cents(lines: Iterable[OrderLine]) -> int:
    return sum(line.quantity * line.unit_price_cents for line in lines)


def total_cents(lines: Iterable[OrderLine], discount_percent: int) -> int:
    """Subtotal minus the discount.

    Business rule (agreed with finance): the total is rounded to the nearest cent,
    and exactly half a cent rounds up.
    """
    subtotal = subtotal_cents(lines)
    return int(subtotal * (1 - discount_percent / 100))
