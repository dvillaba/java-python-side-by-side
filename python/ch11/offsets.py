"""Exercise 1: port a Java method to Python without changing its behaviour."""


def format_offset(minutes: int) -> str:
    """Python port of this Java method, which formats a UTC offset given in minutes:

        static String formatOffset(int minutes) {
            int hours = minutes / 60;
            int rest = minutes % 60;
            String sign = minutes < 0 ? "-" : "+";
            return "%s%02d:%02d".formatted(sign, Math.abs(hours), Math.abs(rest));
        }

    The port must return what Java returns for every int:

    - format_offset(330)  returns "+05:30"
    - format_offset(0)    returns "+00:00"
    - format_offset(-480) returns "-08:00"
    - format_offset(-90)  returns "-01:30"
    - format_offset(-30)  returns "-00:30"

    A line-by-line translation runs and is wrong for the last two.
    """
    raise NotImplementedError("TODO")
