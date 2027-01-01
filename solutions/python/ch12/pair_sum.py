"""Solution 1: pair with a target sum. Pattern: hash map lookup.

Time O(n): one pass, each dict operation is O(1) on average. Space O(n) for the dict.
The brute force (two nested loops) is O(n^2) time and O(1) space: say it first, then improve.
"""


def pair_sum(nums: list[int], target: int) -> tuple[int, int] | None:
    index_by_value: dict[int, int] = {}
    for j, value in enumerate(nums):
        # look up BEFORE storing the value, so a position is never paired with itself
        i = index_by_value.get(target - value)
        if i is not None:  # not "if i:" - index 0 is falsy
            return (i, j)
        index_by_value[value] = j
    return None
