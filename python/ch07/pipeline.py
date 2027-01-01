"""Exercise 2: a lazy pipeline of generators.

Every function here must be lazy: it returns an iterator, and it reads an item from
its input only when the consumer asks for the next output. The tests pass very long
inputs and count what you read: any list(...) or sorted(...) of the input fails.
"""

from collections.abc import Iterable, Iterator


def parse_amounts(lines: Iterable[str]) -> Iterator[int]:
    """Yields the integer written on each line.

    - Whitespace around the number is ignored (" 42\\n" gives 42).
    - Blank lines and lines whose first non-space character is "#" are skipped.
    - A line that is not an integer raises ValueError when that line is reached,
      not earlier.
    """
    raise NotImplementedError("TODO")


def batch[T](items: Iterable[T], size: int) -> Iterator[list[T]]:
    """Yields lists of `size` consecutive items. The last list may be shorter.

    - batch([1, 2, 3, 4, 5], 2) yields [1, 2], then [3, 4], then [5].
    - An empty list is never yielded.
    - size < 1 raises ValueError.
    - Producing one batch reads exactly `size` items from the input, not more.
    """
    raise NotImplementedError("TODO")


def large_batches(lines: Iterable[str], minimum: int, size: int) -> Iterator[list[int]]:
    """The whole pipeline: parse the lines, keep the amounts >= minimum, batch them.

    large_batches(["5", "# note", "50", "70", "", "3", "90"], minimum=10, size=2)
    yields [50, 70], then [90].
    """
    raise NotImplementedError("TODO")
