from ch12.brackets import is_valid


def test_accepts_nested_and_sequential_brackets():
    assert is_valid("()") is True
    assert is_valid("()[]{}") is True
    assert is_valid("{[()]}") is True
    assert is_valid("([]{})[()]") is True


def test_empty_string_is_valid():
    assert is_valid("") is True


def test_rejects_wrong_kind():
    assert is_valid("(]") is False


def test_rejects_wrong_order():
    assert is_valid("([)]") is False


def test_rejects_brackets_that_are_never_closed():
    assert is_valid("(") is False
    assert is_valid("(([]") is False


def test_rejects_closing_bracket_with_nothing_open():
    assert is_valid("]") is False
    assert is_valid("())") is False
    assert is_valid(")(") is False
