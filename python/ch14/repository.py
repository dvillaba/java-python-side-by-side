"""Storage for orders. In production this is a database table; here it is a dict."""

from ch14.models import Order


class InMemoryOrderRepository:
    def __init__(self) -> None:
        self._orders: dict[int, Order] = {}
        self._next_id = 1

    def next_id(self) -> int:
        order_id = self._next_id
        self._next_id += 1
        return order_id

    def save(self, order: Order) -> None:
        self._orders[order.id] = order

    def get(self, order_id: int) -> Order | None:
        return self._orders.get(order_id)

    def for_customer(self, customer_id: str) -> list[Order]:
        """Orders of one customer, oldest first."""
        return [order for order in self._orders.values() if order.customer_id == customer_id]

    def count(self) -> int:
        return len(self._orders)
