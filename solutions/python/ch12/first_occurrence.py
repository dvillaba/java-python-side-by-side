"""Solution 5: first position of a target in a sorted list. Pattern: binary search for a
boundary (lower bound).

Time O(log n). Space O(1).
"""


def first_index(sorted_nums: list[int], target: int) -> int:
    # Find the first index whose value is >= target. The answer is in [lo, hi],
    # and hi starts at len because "no such index" is a possible answer.
    lo, hi = 0, len(sorted_nums)
    while lo < hi:
        mid = (lo + hi) // 2  # no overflow in Python; in Java write lo + (hi - lo) / 2
        if sorted_nums[mid] < target:
            lo = mid + 1  # mid is too small, and so is everything before it
        else:
            hi = mid      # mid may be the answer: keep it
    # lo == len when every value is smaller than target (this also covers the empty list)
    if lo < len(sorted_nums) and sorted_nums[lo] == target:
        return lo
    return -1


# The loop above is exactly bisect.bisect_left(sorted_nums, target). In an interview, write
# the loop unless the interviewer says the library is fine, and mention bisect either way.
