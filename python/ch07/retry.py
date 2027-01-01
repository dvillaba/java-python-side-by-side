"""Exercise 1: a decorator with arguments."""

from collections.abc import Callable


def retry(
    attempts: int = 3,
    exceptions: type[Exception] | tuple[type[Exception], ...] = Exception,
) -> Callable:
    """Returns a decorator that calls the function again when it raises.

        @retry(attempts=3, exceptions=(ConnectionError, TimeoutError))
        def fetch(url): ...

    - The function is called at most `attempts` times in total.
    - The first result that is returned without an exception is the result of the
      call. No more attempts are made after it.
    - Only the exception types in `exceptions` (one type or a tuple of types) cause
      another attempt. Any other exception propagates at once.
    - When every attempt fails, the exception of the LAST attempt propagates.
    - Positional and keyword arguments are passed unchanged on every attempt.
    - The decorated function keeps its __name__ and __doc__.
    - attempts < 1 raises ValueError when `retry(...)` itself is evaluated (at
      decoration time), not later when the decorated function is called.

    There is no waiting between attempts, so the tests stay fast.
    """
    raise NotImplementedError("TODO")
