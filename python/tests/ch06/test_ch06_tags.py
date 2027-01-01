import pytest

from ch06.tags import add_tag


def test_creates_a_list_when_none_is_given():
    assert add_tag("python") == ["python"]


def test_calls_without_a_list_do_not_share_state():
    first = add_tag("python")
    second = add_tag("java")

    assert first == ["python"]
    assert second == ["java"]
    assert first is not second


def test_appends_to_the_list_of_the_caller():
    mine = ["python"]

    result = add_tag("java", mine)

    assert result is mine
    assert mine == ["python", "java"]


def test_an_empty_list_of_the_caller_is_still_the_list_that_is_used():
    mine: list[str] = []

    result = add_tag("java", mine)

    assert result is mine
    assert mine == ["java"]


def test_tag_is_normalised():
    assert add_tag("  PyThon ") == ["python"]


def test_duplicates_are_not_added():
    tags = ["java"]

    add_tag("JAVA ", tags)

    assert tags == ["java"]


@pytest.mark.parametrize("bad", ["", "   ", "\t\n"])
def test_empty_tag_is_rejected_and_list_is_unchanged(bad):
    tags = ["java"]

    with pytest.raises(ValueError):
        add_tag(bad, tags)

    assert tags == ["java"]
