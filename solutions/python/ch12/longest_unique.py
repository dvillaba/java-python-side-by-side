"""Solution 2: longest substring without repeated characters. Pattern: sliding window.

Time O(n): right moves forward n times and left only ever moves forward.
Space O(k), where k is the number of different characters (at most n).
"""


def longest_unique_length(s: str) -> int:
    last_seen: dict[str, int] = {}
    best = 0
    left = 0  # the window is s[left..right], always without repeats
    for right, ch in enumerate(s):
        # ">= left" is the classic trap: an old position outside the window
        # must not move left backwards ("abba")
        if ch in last_seen and last_seen[ch] >= left:
            left = last_seen[ch] + 1
        last_seen[ch] = right
        best = max(best, right - left + 1)
    return best
