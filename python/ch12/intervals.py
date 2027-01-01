"""Problem 4: merge overlapping intervals."""


def merge(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:
    """Merges all overlapping intervals.

    - Each interval is a tuple (start, end) with start <= end. Both ends are included.
    - The input can be in any order.
    - Intervals that only touch also merge: (1, 4) and (4, 5) become (1, 5).
    - The result is a new list of tuples, sorted by start, in which no two intervals
      overlap or touch.
    - Empty input gives an empty list.
    - The input list must not be modified.

    merge([(1, 3), (2, 6), (8, 10), (15, 18)]) returns [(1, 6), (8, 10), (15, 18)]

    Target: O(n log n) time.
    """
    raise NotImplementedError("TODO")
