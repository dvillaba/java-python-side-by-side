"""Problem 3: valid brackets."""


def is_valid(s: str) -> bool:
    """Tells whether every bracket in `s` is closed by the same kind of bracket, in the right order.

    The input contains only the six characters ( ) [ ] { }.

    is_valid("{[()]}") returns True
    is_valid("()[]{}") returns True
    is_valid("(]")     returns False  (wrong kind)
    is_valid("([)]")   returns False  (wrong order)
    is_valid("((")     returns False  (never closed)
    is_valid("")       returns True

    Target: O(n) time.
    """
    raise NotImplementedError("TODO")
