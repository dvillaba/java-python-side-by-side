import pytest

from ch07.context import Transaction, temporary_value


# temporary_value

def test_value_is_set_inside_and_restored_after():
    config = {"debug": False, "level": 1}

    with temporary_value(config, "debug", True):
        assert config == {"debug": True, "level": 1}

    assert config == {"debug": False, "level": 1}


def test_key_that_did_not_exist_is_removed():
    config = {"level": 1}

    with temporary_value(config, "debug", True):
        assert config["debug"] is True

    assert config == {"level": 1}


def test_previous_value_none_is_restored_as_none():
    config = {"proxy": None}

    with temporary_value(config, "proxy", "http://localhost:3128"):
        pass

    assert config == {"proxy": None}


def test_restores_when_the_block_raises_and_does_not_swallow():
    config = {"debug": False}

    with pytest.raises(RuntimeError, match="boom"):
        with temporary_value(config, "debug", True):
            raise RuntimeError("boom")

    assert config == {"debug": False}


def test_new_key_is_removed_when_the_block_raises():
    config = {}

    with pytest.raises(KeyError):
        with temporary_value(config, "debug", True):
            raise KeyError("missing")

    assert config == {}


def test_as_gives_the_mapping():
    config = {"debug": False}

    with temporary_value(config, "debug", True) as inside:
        assert inside is config


def test_nested_use_restores_in_reverse_order():
    config = {"level": 1}

    with temporary_value(config, "level", 2):
        with temporary_value(config, "level", 3):
            assert config["level"] == 3
        assert config["level"] == 2

    assert config["level"] == 1


# Transaction

def test_changes_stay_when_the_block_succeeds():
    stock = {"apples": 5}

    with Transaction(stock):
        stock["apples"] -= 2
        stock["pears"] = 1

    assert stock == {"apples": 3, "pears": 1}


def test_changes_are_rolled_back_when_the_block_raises():
    stock = {"apples": 5}

    with pytest.raises(RuntimeError, match="payment failed"):
        with Transaction(stock):
            stock["apples"] -= 2
            stock["pears"] = 1
            del stock["apples"]
            raise RuntimeError("payment failed")

    assert stock == {"apples": 5}


def test_nested_values_are_rolled_back_too():
    stock = {"reserved": ["ana"], "prices": {"apples": 2}}

    with pytest.raises(ValueError):
        with Transaction(stock):
            stock["reserved"].append("ben")
            stock["prices"]["apples"] = 99
            raise ValueError("bad price")

    assert stock == {"reserved": ["ana"], "prices": {"apples": 2}}


def test_as_gives_the_same_dict_and_rollback_keeps_the_object():
    stock = {"apples": 5}
    other_reference = stock

    with pytest.raises(RuntimeError):
        with Transaction(stock) as inside:
            assert inside is stock
            inside["apples"] = 0
            raise RuntimeError("boom")

    assert other_reference is stock
    assert other_reference == {"apples": 5}


def test_exception_is_not_swallowed_and_keeps_its_type():
    class PaymentError(Exception):
        pass

    with pytest.raises(PaymentError):
        with Transaction({}):
            raise PaymentError("declined")
