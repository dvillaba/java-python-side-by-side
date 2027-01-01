"""Exercise 3: two context managers, one as a generator and one as a class."""

from collections.abc import MutableMapping
from typing import Any


def temporary_value(mapping: MutableMapping, key: Any, value: Any):
    """Context manager: mapping[key] is `value` inside the with block only.

        config = {"debug": False}
        with temporary_value(config, "debug", True):
            ...                        # config["debug"] is True here
        # config["debug"] is False again

    Write it as a generator with contextlib.contextmanager.

    - On exit the key gets its previous value back.
    - If the key did not exist before, it is removed on exit. Careful: None is a
      legal previous value and must be restored as None.
    - The previous state is restored also when the block raises. The exception
      propagates to the caller; it is not swallowed.
    - `with temporary_value(...) as m` binds the mapping itself to m.
    """
    raise NotImplementedError("TODO")


class Transaction:
    """Context manager: all-or-nothing changes to a dict.

        stock = {"apples": 5, "reserved": ["ana"]}
        with Transaction(stock):
            stock["apples"] -= 2
            stock["reserved"].append("ben")
            raise RuntimeError("payment failed")
        # stock is {"apples": 5, "reserved": ["ana"]} again, and RuntimeError propagates

    Write it as a class with __enter__ and __exit__.

    - Inside the block the caller changes the dict directly. `as` gives that same dict.
    - When the block ends without an exception, the changes stay.
    - When the block raises, the dict gets the content it had on entry, including
      nested lists and dicts, and the exception propagates (it is not swallowed).
    - The dict must stay the same object: other code may hold a reference to it.
    """

    def __init__(self, data: dict) -> None:
        raise NotImplementedError("TODO")
