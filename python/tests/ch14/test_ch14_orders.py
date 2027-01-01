"""Lab 2. The first block describes behaviour that already works.
The three TICKET blocks describe the bugs you have to fix."""

import pytest

from ch14.models import OrderLine
from ch14.repository import InMemoryOrderRepository
from ch14.service import IdempotencyConflict, OrderError, OrderService


@pytest.fixture
def repository():
    return InMemoryOrderRepository()


@pytest.fixture
def service(repository):
    return OrderService(repository)


def line(price_cents, quantity=1, sku="SKU-1"):
    return OrderLine(sku=sku, quantity=quantity, unit_price_cents=price_cents)


# --- Existing behaviour: these pass before you start and must still pass when you finish ---

def test_creates_order_with_total(service, repository):
    order = service.create_order("ana", [line(1000, quantity=2), line(250)])
    assert order.total_cents == 2250
    assert repository.get(order.id) == order


def test_rejects_invalid_orders(service):
    with pytest.raises(OrderError):
        service.create_order("ana", [])
    with pytest.raises(OrderError):
        service.create_order("ana", [line(100, quantity=0)])
    with pytest.raises(OrderError):
        service.create_order("ana", [line(100)], discount_percent=101)


def test_whole_cent_discount(service):
    assert service.create_order("ana", [line(2000)], discount_percent=25).total_cents == 1500


def test_orders_without_key_are_always_new(service, repository):
    service.create_order("ana", [line(100)])
    service.create_order("ana", [line(100)])
    assert repository.count() == 2


# --- TICKET 1: retried requests create duplicate orders ---

def test_same_key_returns_the_original_order(service, repository):
    first = service.create_order("ana", [line(1000)], idempotency_key="retry-1")
    second = service.create_order("ana", [line(1000)], idempotency_key="retry-1")
    assert second == first
    assert repository.count() == 1


def test_keys_are_scoped_to_the_customer(service, repository):
    ana = service.create_order("ana", [line(1000)], idempotency_key="k1")
    ben = service.create_order("ben", [line(1000)], idempotency_key="k1")
    assert ana.id != ben.id
    assert repository.count() == 2


def test_same_key_with_different_request_is_a_conflict(service, repository):
    service.create_order("ana", [line(1000)], idempotency_key="retry-1")
    with pytest.raises(IdempotencyConflict):
        service.create_order("ana", [line(9999)], idempotency_key="retry-1")
    with pytest.raises(IdempotencyConflict):
        service.create_order("ana", [line(1000)], discount_percent=10, idempotency_key="retry-1")
    assert repository.count() == 1


def test_invalid_request_does_not_reserve_the_key(service, repository):
    with pytest.raises(OrderError):
        service.create_order("ana", [], idempotency_key="retry-2")
    order = service.create_order("ana", [line(500)], idempotency_key="retry-2")
    assert order.total_cents == 500
    assert repository.count() == 1


# --- TICKET 2: a page of 10 shows 11 orders ---

def test_pages_have_the_requested_size_and_do_not_overlap(service):
    created = [service.create_order("ana", [line(100 + i)]) for i in range(25)]
    page1 = service.list_orders("ana", page=1, page_size=10)
    page2 = service.list_orders("ana", page=2, page_size=10)
    page3 = service.list_orders("ana", page=3, page_size=10)
    assert page1 == created[0:10]
    assert page2 == created[10:20]
    assert page3 == created[20:25]
    assert service.list_orders("ana", page=4, page_size=10) == []


# --- TICKET 3: some discounted totals are one cent too low ---

@pytest.mark.parametrize(
    "subtotal, discount, expected",
    [
        (35, 10, 32),      # 31.5  -> half a cent rounds up
        (61, 50, 31),      # 30.5  -> rounds up (not to the even number 30)
        (1999, 15, 1699),  # 1699.15 -> down
        (999, 33, 669),    # 669.33  -> down
        (1005, 30, 704),   # 703.5 exactly, but 1005 * 0.7 is 703.4999... in floating point
        (100, 100, 0),
        (12345, 0, 12345),
    ],
)
def test_total_is_rounded_half_up(service, subtotal, discount, expected):
    order = service.create_order("ana", [line(subtotal)], discount_percent=discount)
    assert order.total_cents == expected
