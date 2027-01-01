import pytest

from ch11.offsets import format_offset

# Every expected value below is what the Java method in the docstring returns.


@pytest.mark.parametrize(
    ("minutes", "expected"),
    [
        (0, "+00:00"),
        (59, "+00:59"),
        (60, "+01:00"),
        (330, "+05:30"),
        (840, "+14:00"),
    ],
)
def test_zero_and_positive_offsets(minutes, expected):
    assert format_offset(minutes) == expected


@pytest.mark.parametrize(
    ("minutes", "expected"),
    [
        (-60, "-01:00"),
        (-480, "-08:00"),
        (-720, "-12:00"),
    ],
)
def test_negative_whole_hours(minutes, expected):
    assert format_offset(minutes) == expected


@pytest.mark.parametrize(
    ("minutes", "expected"),
    [
        (-90, "-01:30"),   # Java: -90 / 60 == -1 and -90 % 60 == -30
        (-30, "-00:30"),   # Java: -30 / 60 == 0  and -30 % 60 == -30
        (-1, "-00:01"),
        (-210, "-03:30"),
        (-599, "-09:59"),
    ],
)
def test_negative_offsets_with_minutes_match_java(minutes, expected):
    assert format_offset(minutes) == expected
