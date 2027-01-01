import itertools

import pytest

from ch07.pipeline import batch, large_batches, parse_amounts


class Counting:
    """Iterator wrapper that counts how many items were read from it."""

    def __init__(self, iterable):
        self._iterator = iter(iterable)
        self.consumed = 0

    def __iter__(self):
        return self

    def __next__(self):
        item = next(self._iterator)
        self.consumed += 1
        return item


def many_numbers():
    """0, 1, 2, ... A lazy consumer reads only the first few.

    Code that tries to read the whole input first (list(...), sorted(...)) reaches the
    end and fails here at once, instead of filling the memory of your machine.
    """
    yield from range(100_000)
    raise AssertionError("the whole input was read: the code is not lazy")


def many_lines():
    """'0', '1', '2', ... as text lines."""
    return (str(n) for n in many_numbers())


def collect(iterator, limit=1_000):
    """list(iterator), but fails instead of looping forever if the iterator never ends."""
    items = list(itertools.islice(iterator, limit + 1))
    assert len(items) <= limit, "the iterator does not stop"
    return items


# parse_amounts

def test_parse_skips_blank_lines_and_comments():
    lines = [" 42\n", "", "   ", "# a comment", "  # indented comment", "-7", "0\n"]

    assert collect(parse_amounts(lines)) == [42, -7, 0]


def test_parse_returns_an_iterator():
    result = parse_amounts(["1"])

    assert iter(result) is result


def test_parse_is_lazy():
    source = Counting(many_lines())

    amounts = parse_amounts(source)
    assert source.consumed == 0

    assert next(amounts) == 0
    assert next(amounts) == 1
    assert source.consumed == 2


def test_parse_fails_only_when_the_bad_line_is_reached():
    amounts = parse_amounts(["1", "oops", "3"])

    assert next(amounts) == 1
    with pytest.raises(ValueError):
        next(amounts)


# batch

def test_batch_groups_items():
    assert collect(batch([1, 2, 3, 4, 5], 2)) == [[1, 2], [3, 4], [5]]


def test_batch_exact_multiple_has_no_empty_tail():
    assert collect(batch("abcd", 2)) == [["a", "b"], ["c", "d"]]


def test_batch_of_nothing_yields_nothing():
    assert collect(batch([], 3)) == []


def test_batch_size_larger_than_input():
    assert collect(batch([1, 2], 10)) == [[1, 2]]


def test_batch_yields_lists():
    assert all(type(chunk) is list for chunk in collect(batch(range(5), 2)))


@pytest.mark.parametrize("size", [0, -1])
def test_batch_rejects_invalid_size(size):
    with pytest.raises(ValueError):
        next(batch([1, 2, 3], size))


def test_batch_reads_only_what_it_needs():
    source = Counting(many_numbers())

    batches = batch(source, 3)
    assert source.consumed == 0

    assert next(batches) == [0, 1, 2]
    assert source.consumed == 3
    assert next(batches) == [3, 4, 5]
    assert source.consumed == 6


# large_batches

def test_pipeline_example():
    lines = ["5", "# note", "50", "70", "", "3", "90"]

    assert collect(large_batches(lines, minimum=10, size=2)) == [[50, 70], [90]]


def test_pipeline_minimum_is_inclusive():
    assert collect(large_batches(["9", "10", "11"], minimum=10, size=5)) == [[10, 11]]


def test_pipeline_is_lazy_from_end_to_end():
    source = Counting(many_lines())

    batches = large_batches(source, minimum=100, size=3)
    assert source.consumed == 0

    assert next(batches) == [100, 101, 102]
    assert source.consumed == 103
    assert list(itertools.islice(batches, 2)) == [[103, 104, 105], [106, 107, 108]]
