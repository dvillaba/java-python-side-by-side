"""Solution 3: a thread pool for a blocking function."""

from collections.abc import Callable, Iterable
from concurrent.futures import ThreadPoolExecutor


def parallel_map[T, R](func: Callable[[T], R], items: Iterable[T], max_workers: int) -> list[R]:
    if max_workers < 1:
        raise ValueError(f"max_workers must be at least 1 but was {max_workers}")

    # Threads help here only because the function blocks on I/O (or sleeps), and a blocked
    # thread releases the GIL. For CPU-bound pure Python use ProcessPoolExecutor instead.
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        # map() yields results in input order, not in completion order, and re-raises
        # the first exception when its result is reached. list() consumes it inside the
        # `with`, although leaving the block would wait for the workers anyway.
        return list(pool.map(func, items))
