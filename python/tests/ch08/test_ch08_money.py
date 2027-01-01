import dataclasses

import pytest

from ch08.money import Money


def test_is_a_dataclass_with_two_fields():
    assert dataclasses.is_dataclass(Money)
    assert [field.name for field in dataclasses.fields(Money)] == ["cents", "currency"]


def test_fields_and_repr():
    money = Money(1050, "EUR")

    assert money.cents == 1050
    assert money.currency == "EUR"
    assert repr(money) == "Money(cents=1050, currency='EUR')"


def test_keyword_arguments():
    assert Money(currency="EUR", cents=5) == Money(5, "EUR")


def test_equality():
    assert Money(1050, "EUR") == Money(1050, "EUR")
    assert Money(1050, "EUR") != Money(1051, "EUR")
    assert Money(1050, "EUR") != Money(1050, "USD")
    assert Money(1050, "EUR") != (1050, "EUR")


def test_hashable_and_usable_in_sets_and_dicts():
    assert hash(Money(500, "EUR")) == hash(Money(500, "EUR"))
    assert len({Money(500, "EUR"), Money(500, "EUR")}) == 1

    labels = {Money(500, "EUR"): "five euros"}
    assert labels[Money(500, "EUR")] == "five euros"


def test_is_immutable():
    money = Money(100, "EUR")

    with pytest.raises(dataclasses.FrozenInstanceError):
        money.cents = 1
    with pytest.raises(dataclasses.FrozenInstanceError):
        money.currency = "USD"


def test_currency_is_stored_in_upper_case():
    assert Money(100, "eur").currency == "EUR"
    assert Money(100, "eur") == Money(100, "EUR")
    assert hash(Money(100, "eur")) == hash(Money(100, "EUR"))


@pytest.mark.parametrize("currency", ["", "EU", "EURO", "E1R", "  €"])
def test_invalid_currency_is_rejected(currency):
    with pytest.raises(ValueError):
        Money(100, currency)


@pytest.mark.parametrize("cents", [10.5, "100", None])
def test_cents_must_be_an_int(cents):
    with pytest.raises(TypeError):
        Money(cents, "EUR")


def test_plus_returns_a_new_object_and_leaves_operands_unchanged():
    a = Money(1050, "EUR")
    b = Money(250, "EUR")

    total = a.plus(b)

    assert total == Money(1300, "EUR")
    assert total is not a
    assert a == Money(1050, "EUR")
    assert b == Money(250, "EUR")


def test_plus_rejects_different_currencies():
    with pytest.raises(ValueError):
        Money(100, "EUR").plus(Money(100, "USD"))


@pytest.mark.parametrize(
    ("cents", "text"),
    [(1050, "10.50 EUR"), (5, "0.05 EUR"), (0, "0.00 EUR"), (123456, "1234.56 EUR"), (-5, "-0.05 EUR"), (-1050, "-10.50 EUR")],
)
def test_str(cents, text):
    assert str(Money(cents, "EUR")) == text
