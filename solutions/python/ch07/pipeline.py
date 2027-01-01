"""Solution 2: a lazy pipeline of generators.

Interview points:
- A function with `yield` returns a generator at once; its body runs only while
  someone calls next() on it. Items flow through the pipeline one at a time, so memory
  use does not depend on the size of the input.
- Nothing here calls list(), sorted() or len() on the input.
"""

from collections.abc import Iterable, Iterator
from itertools import islice


def parse_amounts(lines: Iterable[str]) -> Iterator[int]:
    """Yields the integer written on each line, skipping blank lines and # comments."""
    for line in lines:
        text = line.strip()
        if not text or text.startswith("#"):
            continue
        yield int(text)  # int() raises ValueError for us, only when this line is reached


def batch[T](items: Iterable[T], size: int) -> Iterator[list[T]]:
    """Yields lists of `size` consecutive items. The last list may be shorter.

    Since Python 3.12 the standard library has itertools.batched, which yields tuples.
    """
    # Because this is a generator function, this check runs on the first next(),
    # not when batch(...) is called. Say so if the interviewer asks.
    if size < 1:
        raise ValueError("size must be at least 1")

    # iter() is the key line: islice must continue on ONE shared iterator. If `items`
    # were a list, islice(items, size) would return the first `size` items every time.
    iterator = iter(items)
    while chunk := list(islice(iterator, size)):  # an empty list ends the loop
        yield chunk


def large_batches(lines: Iterable[str], minimum: int, size: int) -> Iterator[list[int]]:
    """The whole pipeline: parse the lines, keep the amounts >= minimum, batch them."""
    amounts = parse_amounts(lines)
    large = (amount for amount in amounts if amount >= minimum)  # generator expression: lazy
    return batch(large, size)
