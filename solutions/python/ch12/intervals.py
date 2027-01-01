"""Solution 4: merge overlapping intervals. Pattern: sort, then one pass.

Time O(n log n) for the sort; the merge pass is O(n). Space O(n) for the copy and the result.
"""


def merge(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:
    merged: list[tuple[int, int]] = []
    # sorted() returns a new list; intervals.sort() would reorder the caller's list.
    # Tuples compare element by element, so this sorts by start.
    for start, end in sorted(intervals):
        if merged and start <= merged[-1][1]:
            # max, not assignment: (1, 10) followed by (2, 3) must stay (1, 10)
            last_start, last_end = merged[-1]
            merged[-1] = (last_start, max(last_end, end))
        else:
            merged.append((start, end))
    return merged
