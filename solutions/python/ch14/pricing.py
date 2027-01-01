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
    # TICKET 3. Two separate problems in the old line `int(subtotal * (1 - discount / 100))`:
    #   1. int() truncates, it does not round: 31.5 became 31.
    #   2. floating point: 1005 * (1 - 30 / 100) is 703.4999999999999, not 703.5.
    # The tempting fix round(...) is also wrong: Python rounds halves to the even number
    # (round(30.5) == 30), and it still depends on floating point.
    # Integer arithmetic has neither problem: add half of the divisor, then floor-divide.
    return (subtotal * (100 - discount_percent) + 50) // 100
