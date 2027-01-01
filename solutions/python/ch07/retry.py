"""Solution 1: a decorator with arguments."""

import functools
from collections.abc import Callable


def retry(
    attempts: int = 3,
    exceptions: type[Exception] | tuple[type[Exception], ...] = Exception,
) -> Callable:
    """Returns a decorator that calls the function again when it raises.

    Interview points:
    - Three levels: retry(...) takes the settings and returns the decorator, the
      decorator takes the function and returns the wrapper, the wrapper runs per call.
    - functools.wraps copies __name__, __doc__ and more from the function to the wrapper.
    - Catch only what the caller asked for, and re-raise with a bare `raise` so the
      original traceback is kept.
    - Real code waits between attempts (exponential backoff with jitter) and retries
      only operations that are safe to repeat.
    """
    # This runs once, when the line `@retry(...)` is evaluated.
    if attempts < 1:
        raise ValueError("attempts must be at least 1")

    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(1, attempts + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions:  # `except` accepts one type or a tuple of types
                    if attempt == attempts:
                        raise

        return wrapper

    return decorator
