"""Exercises 1 and 2: asyncio with a concurrency limit, and a timeout with a fallback."""

import asyncio  # noqa: F401  (you will need it)
from collections.abc import Awaitable, Callable, Iterable


async def fetch_all[T, R](
    fetch: Callable[[T], Awaitable[R]],
    items: Iterable[T],
    limit: int,
) -> list[R]:
    """Exercise 1: call ``await fetch(item)`` for every item, concurrently.

    - At most ``limit`` calls run at the same time.
    - When there are more items than ``limit``, ``limit`` calls really do run at the same time
      (a sequential loop is not a solution).
    - The result list is in the order of ``items``, not in the order the calls finish.
    - No items gives ``[]``.
    - If a call raises, ``fetch_all`` raises too: either that exception (``asyncio.gather``)
      or an ``ExceptionGroup`` that contains it (``asyncio.TaskGroup``).
    - ``limit`` below 1 raises ``ValueError`` before anything is fetched.

    Example::

        async def double(n):
            await asyncio.sleep(0.01)
            return n * 2

        asyncio.run(fetch_all(double, [1, 2, 3], limit=2))   # [2, 4, 6]
    """
    raise NotImplementedError("TODO")


async def fetch_with_fallback[T, R](
    fetch: Callable[[T], Awaitable[R]],
    item: T,
    timeout: float,
    fallback: R,
) -> R:
    """Exercise 2: return ``await fetch(item)``, or ``fallback`` if it is too slow.

    - If the call finishes within ``timeout`` seconds, return its result.
    - If it does not, cancel it and return ``fallback``. Do not wait for the slow call.
    - Any other exception raised by ``fetch`` propagates. Do not hide it behind the fallback.
    """
    raise NotImplementedError("TODO")
