"""Solution 3: two context managers, one as a generator and one as a class."""

import copy
from collections.abc import Iterator, MutableMapping
from contextlib import contextmanager
from typing import Any

# A unique object that means "the key was not there". None cannot be used for this,
# because None may be the real previous value.
_MISSING = object()


@contextmanager
def temporary_value[M: MutableMapping](mapping: M, key: Any, value: Any) -> Iterator[M]:
    """Context manager: mapping[key] is `value` inside the with block only.

    Interview points:
    - Code before `yield` is __enter__, code after it is __exit__, the yielded value is
      what `as` receives.
    - An exception raised in the with block is re-raised at the `yield`. Without
      try/finally the clean-up would be skipped exactly when it matters most.
    """
    previous = mapping.get(key, _MISSING)
    mapping[key] = value
    try:
        yield mapping
    finally:
        if previous is _MISSING:
            mapping.pop(key, None)  # pop with a default: fine if the block deleted it
        else:
            mapping[key] = previous


class Transaction:
    """Context manager: all-or-nothing changes to a dict.

    Interview points:
    - __exit__ receives (None, None, None) when the block succeeded, otherwise the
      exception type, the exception and the traceback.
    - Returning a true value from __exit__ swallows the exception. Return False or
      None unless swallowing is the purpose of the class.
    - The snapshot must be a deep copy, or nested lists would be shared with the live data.
    - Roll back IN PLACE (clear + update). `self._data = self._snapshot` would only
      rebind our own name; the caller's dict would keep the broken content.
    """

    def __init__(self, data: dict) -> None:
        self._data = data
        self._snapshot: dict | None = None

    def __enter__(self) -> dict:
        self._snapshot = copy.deepcopy(self._data)
        return self._data

    def __exit__(self, exc_type, exc, traceback) -> bool:
        if exc_type is not None and self._snapshot is not None:
            self._data.clear()
            self._data.update(self._snapshot)
        return False  # do not swallow the exception
