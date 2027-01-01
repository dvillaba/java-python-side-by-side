"""Solution 3: valid brackets. Pattern: stack.

Time O(n). Space O(n) in the worst case (all opening brackets).
"""

CLOSING = {"(": ")", "[": "]", "{": "}"}


def is_valid(s: str) -> bool:
    expected: list[str] = []  # a list is the Python stack: append and pop are O(1)
    for ch in s:
        if ch in CLOSING:
            # push the closing bracket we expect, so the check below is a plain comparison
            expected.append(CLOSING[ch])
        # check for the empty stack first: pop() on an empty list raises IndexError
        elif not expected or expected.pop() != ch:
            return False
    # the most forgotten line: "((" leaves brackets open
    return not expected
