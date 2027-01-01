import pytest

from ch08.orders import InvalidTransition, Order, OrderStatus

NEW, PAID, SHIPPED, DELIVERED, CANCELLED = (
    OrderStatus.NEW,
    OrderStatus.PAID,
    OrderStatus.SHIPPED,
    OrderStatus.DELIVERED,
    OrderStatus.CANCELLED,
)


def order_in(*path):
    """An order that has been advanced through the given statuses."""
    order = Order("A-1")
    for status in path:
        order.advance(status)
    return order


def test_new_order():
    order = Order("A-1")

    assert order.order_id == "A-1"
    assert order.status is NEW
    assert order.is_final is False
    assert order.history == (NEW,)


def test_happy_path():
    order = order_in(PAID, SHIPPED, DELIVERED)

    assert order.status is DELIVERED
    assert order.is_final is True
    assert order.history == (NEW, PAID, SHIPPED, DELIVERED)


@pytest.mark.parametrize("path", [(), (PAID,)])
def test_can_cancel_before_shipping(path):
    order = order_in(*path)

    order.advance(CANCELLED)

    assert order.status is CANCELLED
    assert order.is_final is True


@pytest.mark.parametrize(
    ("path", "target"),
    [
        ((), SHIPPED),
        ((), DELIVERED),
        ((), NEW),
        ((PAID,), DELIVERED),
        ((PAID,), NEW),
        ((PAID,), PAID),
        ((PAID, SHIPPED), CANCELLED),
        ((PAID, SHIPPED), PAID),
        ((PAID, SHIPPED, DELIVERED), CANCELLED),
        ((PAID, SHIPPED, DELIVERED), NEW),
        ((CANCELLED,), PAID),
        ((CANCELLED,), CANCELLED),
    ],
)
def test_invalid_moves_raise_and_change_nothing(path, target):
    order = order_in(*path)
    status_before = order.status
    history_before = order.history

    with pytest.raises(InvalidTransition):
        order.advance(target)

    assert order.status is status_before
    assert order.history == history_before


def test_error_message_names_both_statuses():
    with pytest.raises(InvalidTransition) as error:
        Order("A-1").advance(SHIPPED)

    assert "NEW" in str(error.value)
    assert "SHIPPED" in str(error.value)


@pytest.mark.parametrize("bad", ["paid", "PAID", None, 1])
def test_only_enum_members_are_accepted(bad):
    order = Order("A-1")

    with pytest.raises(TypeError):
        order.advance(bad)

    assert order.status is NEW


def test_status_and_is_final_are_read_only():
    order = Order("A-1")

    with pytest.raises(AttributeError):
        order.status = DELIVERED
    with pytest.raises(AttributeError):
        order.is_final = True

    assert order.status is NEW


def test_history_is_a_tuple_and_cannot_be_used_to_change_the_order():
    order = order_in(PAID)

    assert isinstance(order.history, tuple)
    assert order.history == (NEW, PAID)


def test_orders_do_not_share_state():
    first = Order("A-1")
    second = Order("A-2")

    first.advance(PAID)

    assert second.status is NEW
    assert second.history == (NEW,)
