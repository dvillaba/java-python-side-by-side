"""Storage for orders. In production this is a database table; here it is a dict."""

from ch14.models import Order


class InMemoryOrderRepository:
    def __init__(self) -> None:
        self._orders: dict[int, Order] = {}
        self._next_id = 1
        # TICKET 1: (customer_id, idempotency_key) -> order id.
        # In a real database this is a UNIQUE constraint on (customer_id, idempotency_key),
        # which is what makes the check safe with several instances and concurrent retries.
        self._order_id_by_key: dict[tuple[str, str], int] = {}

    def next_id(self) -> int:
        order_id = self._next_id
        self._next_id += 1
        return order_id

    def save(self, order: Order, idempotency_key: str | None = None) -> None:
        self._orders[order.id] = order
        if idempotency_key is not None:
            self._order_id_by_key[(order.customer_id, idempotency_key)] = order.id

    def get(self, order_id: int) -> Order | None:
        return self._orders.get(order_id)

    def find_by_idempotency_key(self, customer_id: str, idempotency_key: str) -> Order | None:
        order_id = self._order_id_by_key.get((customer_id, idempotency_key))
        return None if order_id is None else self._orders[order_id]

    def for_customer(self, customer_id: str) -> list[Order]:
        """Orders of one customer, oldest first."""
        return [order for order in self._orders.values() if order.customer_id == customer_id]

    def count(self) -> int:
        return len(self._orders)
