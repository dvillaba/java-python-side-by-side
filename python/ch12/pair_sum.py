"""Problem 1: pair with a target sum."""


def pair_sum(nums: list[int], target: int) -> tuple[int, int] | None:
    """Finds two different positions in `nums` whose values add up to `target`.

    - Returns the two indices as a tuple (i, j) with i < j.
    - The same position cannot be used twice: in [3, 2, 4] with target 6 the answer is
      (1, 2), not (0, 0).
    - Returns None when no pair exists (this includes empty and one-element input).
    - The list is not sorted and may contain duplicates and negative numbers.
    - You may assume that at most one pair of positions is valid.

    pair_sum([2, 7, 11, 15], 9) returns (0, 1)
    pair_sum([1, 2, 3], 7)      returns None

    Target: one pass over the list.
    """
    raise NotImplementedError("TODO")
