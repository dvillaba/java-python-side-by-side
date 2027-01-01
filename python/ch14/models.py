"""Data classes of the order service. Amounts are integers in cents."""

from dataclasses import dataclass


@dataclass(frozen=True)
class OrderLine:
    sku: str
    quantity: int
    unit_price_cents: int


@dataclass(frozen=True)
class Order:
    id: int
    customer_id: str
    lines: tuple[OrderLine, ...]
    discount_percent: int
    total_cents: int
