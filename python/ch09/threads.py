"""Exercise 3: a thread pool for a blocking function."""

from collections.abc import Callable, Iterable


def parallel_map[T, R](func: Callable[[T], R], items: Iterable[T], max_workers: int) -> list[R]:
    """Exercise 3: call the blocking function ``func`` on every item, using threads.

    ``func`` is ordinary blocking code (think ``requests.get`` or a database driver),
    so ``await`` is not an option.

    - Up to ``max_workers`` calls run at the same time, never more.
    - The result list is in the order of ``items``, not in the order the calls finish.
    - No items gives ``[]``.
    - If a call raises, that exception propagates to the caller.
    - ``max_workers`` below 1 raises ``ValueError``.
    - All worker threads have finished when the function returns.

    Use ``concurrent.futures.ThreadPoolExecutor``.
    """
    raise NotImplementedError("TODO")
