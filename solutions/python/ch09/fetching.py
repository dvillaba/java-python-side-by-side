"""Solutions 1 and 2: asyncio with a concurrency limit, and a timeout with a fallback."""

import asyncio
from collections.abc import Awaitable, Callable, Iterable


async def fetch_all[T, R](
    fetch: Callable[[T], Awaitable[R]],
    items: Iterable[T],
    limit: int,
) -> list[R]:
    if limit < 1:
        raise ValueError(f"limit must be at least 1 but was {limit}")

    # The semaphore is the limit: at most `limit` coroutines are inside the block at once.
    # Create it inside the coroutine, so it belongs to the running event loop.
    semaphore = asyncio.Semaphore(limit)

    async def bounded(item: T) -> R:
        async with semaphore:
            return await fetch(item)

    # TaskGroup (3.11+) waits for every task and, if one fails, cancels the others,
    # so nothing is left running in the background.
    async with asyncio.TaskGroup() as group:
        tasks = [group.create_task(bounded(item)) for item in items]

    # The tasks list is in input order, so the results are too,
    # whatever order the calls finished in.
    return [task.result() for task in tasks]

    # The short alternative, also in input order:
    #     return await asyncio.gather(*(bounded(item) for item in items))
    # Difference: on the first failure gather raises that exception but does NOT cancel the rest.


async def fetch_with_fallback[T, R](
    fetch: Callable[[T], Awaitable[R]],
    item: T,
    timeout: float,
    fallback: R,
) -> R:
    try:
        # asyncio.timeout (3.11+) cancels the code inside the block when the time is up
        # and turns that cancellation into TimeoutError.
        async with asyncio.timeout(timeout):
            return await fetch(item)
    except TimeoutError:
        # Catch only the timeout. A bare `except Exception` would also hide real failures
        # (bad input, connection refused) behind the fallback value.
        return fallback

    # Before 3.11: `return await asyncio.wait_for(fetch(item), timeout)` in the same try block.
