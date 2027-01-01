"""Solution 1: port a Java method to Python without changing its behaviour."""


def format_offset(minutes: int) -> str:
    """Formats a UTC offset given in minutes, for example -90 as "-01:30".

    The naive port is `hours = minutes // 60` and `rest = minutes % 60`. It is wrong for
    negative input, and it fails silently:

    - Java's `/` truncates towards zero (-90 / 60 == -1); Python's `//` rounds towards
      negative infinity (-90 // 60 == -2).
    - Java's `%` takes the sign of the left operand (-90 % 60 == -30); Python's takes the
      sign of the right operand (-90 % 60 == 30).

    Taking the sign out first makes the arithmetic identical in both languages.
    """
    sign = "-" if minutes < 0 else "+"
    hours, rest = divmod(abs(minutes), 60)
    return f"{sign}{hours:02d}:{rest:02d}"
