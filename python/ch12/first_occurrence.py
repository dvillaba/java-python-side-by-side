"""Problem 5: first position of a target in a sorted list with duplicates."""


def first_index(sorted_nums: list[int], target: int) -> int:
    """Returns the smallest index i such that sorted_nums[i] == target, or -1 if target is absent.

    The list is sorted in ascending order and may contain duplicates. It may be empty.

    first_index([1, 2, 2, 2, 3], 2) returns 1
    first_index([1, 2, 2, 2, 3], 4) returns -1
    first_index([], 1)              returns -1

    Target: O(log n) time. A linear scan (or list.index) passes the tests but not the
    interview. Write the loop yourself first; then say which standard-library function
    does the same job.
    """
    raise NotImplementedError("TODO")
