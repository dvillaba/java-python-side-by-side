"""Use cases of the order service."""

from collections.abc import Sequence

from ch14.models import Order, OrderLine
from ch14.pricing import total_cents
from ch14.repository import InMemoryOrderRepository


class OrderError(Exception):
    """The request is invalid."""


class IdempotencyConflict(OrderError):
    """The same idempotency key was sent again with a different request."""


class OrderService:
    def __init__(self, repository: InMemoryOrderRepository) -> None:
        self._repository = repository

    def create_order(
        self,
        customer_id: str,
        lines: Sequence[OrderLine],
        discount_percent: int = 0,
        idempotency_key: str | None = None,
    ) -> Order:
        """Creates and stores an order.

        Clients that retry after a timeout send the same idempotency_key again.
        The same key from the same customer returns the original order; the same key
        with a different request raises IdempotencyConflict.
        """
        # Validate first, so that an invalid request never reserves a key.
        if not lines:
            raise OrderError("an order needs at least one line")
        if any(line.quantity <= 0 for line in lines):
            raise OrderError("quantity must be positive")
        if not 0 <= discount_percent <= 100:
            raise OrderError("discount must be between 0 and 100")

        # TICKET 1: the key was accepted and silently ignored.
        if idempotency_key is not None:
            existing = self._repository.find_by_idempotency_key(customer_id, idempotency_key)
            if existing is not None:
                same_request = (
                    existing.lines == tuple(lines)
                    and existing.discount_percent == discount_percent
                )
                if not same_request:
                    raise IdempotencyConflict(
                        f"key {idempotency_key!r} was already used for a different order"
                    )
                return existing
        # Note for the discussion: "look up, then save" is a check-then-act race when two
        # retries arrive at the same time. A real implementation lets the database decide
        # with a unique constraint and handles the constraint violation.

        order = Order(
            id=self._repository.next_id(),
            customer_id=customer_id,
            lines=tuple(lines),
            discount_percent=discount_percent,
            total_cents=total_cents(lines, discount_percent),
        )
        self._repository.save(order, idempotency_key)
        return order

    def list_orders(self, customer_id: str, page: int = 1, page_size: int = 10) -> list[Order]:
        """One page of a customer's orders, oldest first. Pages start at 1."""
        if page < 1 or page_size < 1:
            raise OrderError("page and page_size must be at least 1")
        orders = self._repository.for_customer(customer_id)
        start = (page - 1) * page_size
        end = start + page_size
        # TICKET 2: the slice end is already exclusive; `end + 1` returned one extra order.
        return orders[start:end]
