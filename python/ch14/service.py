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
        """
        if not lines:
            raise OrderError("an order needs at least one line")
        if any(line.quantity <= 0 for line in lines):
            raise OrderError("quantity must be positive")
        if not 0 <= discount_percent <= 100:
            raise OrderError("discount must be between 0 and 100")

        order = Order(
            id=self._repository.next_id(),
            customer_id=customer_id,
            lines=tuple(lines),
            discount_percent=discount_percent,
            total_cents=total_cents(lines, discount_percent),
        )
        self._repository.save(order)
        return order

    def list_orders(self, customer_id: str, page: int = 1, page_size: int = 10) -> list[Order]:
        """One page of a customer's orders, oldest first. Pages start at 1."""
        if page < 1 or page_size < 1:
            raise OrderError("page and page_size must be at least 1")
        orders = self._repository.for_customer(customer_id)
        start = (page - 1) * page_size
        end = start + page_size
        return orders[start:end + 1]
