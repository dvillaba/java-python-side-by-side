"""Exercise 3: an Enum, a read-only property and a small state machine."""

from enum import Enum


class OrderStatus(Enum):
    NEW = "new"
    PAID = "paid"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"


class InvalidTransition(Exception):
    """Raised when an order cannot move to the requested status."""


class Order:
    """An order that moves through a fixed set of statuses.

    Allowed moves:

        NEW      -> PAID or CANCELLED
        PAID     -> SHIPPED or CANCELLED
        SHIPPED  -> DELIVERED
        DELIVERED and CANCELLED are final: no move is allowed.

    - Order("A-1") has order_id "A-1" and starts with status OrderStatus.NEW.
    - order.status is a read-only property: `order.status = ...` raises AttributeError.
    - order.advance(new_status) changes the status when the move is allowed.
      Otherwise it raises InvalidTransition, the status does not change, and the
      message contains the names of both statuses (for example "NEW" and "SHIPPED").
    - order.advance("paid") raises TypeError: only OrderStatus members are accepted.
    - order.is_final is a read-only property: True for DELIVERED and CANCELLED.
    - order.history is a tuple with every status the order has had, oldest first,
      starting with NEW.
    - Two orders never share state.

    Keep the allowed moves in ONE data structure, not in a chain of if statements.
    """

    def __init__(self, order_id: str) -> None:
        raise NotImplementedError("TODO")

    def advance(self, new_status: OrderStatus) -> None:
        raise NotImplementedError("TODO")
