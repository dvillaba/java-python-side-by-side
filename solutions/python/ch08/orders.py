"""Solution 3: an Enum, a read-only property and a small state machine."""

from enum import Enum


class OrderStatus(Enum):
    NEW = "new"
    PAID = "paid"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"


class InvalidTransition(Exception):
    """Raised when an order cannot move to the requested status."""


# The whole state machine as data. Enum members are hashable singletons, so they are
# good dict keys. frozenset: nobody can add a transition by accident.
# This constant is shared by all orders on purpose; it is never mutated.
_ALLOWED: dict[OrderStatus, frozenset[OrderStatus]] = {
    OrderStatus.NEW: frozenset({OrderStatus.PAID, OrderStatus.CANCELLED}),
    OrderStatus.PAID: frozenset({OrderStatus.SHIPPED, OrderStatus.CANCELLED}),
    OrderStatus.SHIPPED: frozenset({OrderStatus.DELIVERED}),
    OrderStatus.DELIVERED: frozenset(),
    OrderStatus.CANCELLED: frozenset(),
}


class Order:
    """An order that moves through a fixed set of statuses.

    Interview points:
    - A property without a setter is read-only. The state lives in `_status`; the
      underscore says "internal", and advance() is the only method that changes it.
    - The history list is created in __init__, so it belongs to the instance. As a
      class attribute (`_history = []` in the class body) all orders would share it.
    - Compare Enum members with `is` or ==; never compare their string values.
    """

    def __init__(self, order_id: str) -> None:
        self.order_id = order_id
        self._status = OrderStatus.NEW
        self._history = [OrderStatus.NEW]

    @property
    def status(self) -> OrderStatus:
        return self._status

    @property
    def is_final(self) -> bool:
        return not _ALLOWED[self._status]  # an empty frozenset is falsy

    @property
    def history(self) -> tuple[OrderStatus, ...]:
        # A tuple, so the caller cannot change our internal list through it.
        return tuple(self._history)

    def advance(self, new_status: OrderStatus) -> None:
        # Hints are not enforced at runtime, and "paid" == OrderStatus.PAID is False,
        # so a string would otherwise fail with a confusing InvalidTransition.
        if not isinstance(new_status, OrderStatus):
            raise TypeError(f"new_status must be an OrderStatus, got {type(new_status).__name__}")
        if new_status not in _ALLOWED[self._status]:
            raise InvalidTransition(f"cannot move from {self._status.name} to {new_status.name}")
        self._status = new_status
        self._history.append(new_status)
