from ch12.longest_unique import longest_unique_length


def test_classic_examples():
    assert longest_unique_length("abcabcbb") == 3
    assert longest_unique_length("pwwkew") == 3


def test_empty_string_gives_zero():
    assert longest_unique_length("") == 0


def test_single_character():
    assert longest_unique_length("a") == 1


def test_all_characters_equal():
    assert longest_unique_length("bbbbb") == 1


def test_all_characters_different():
    assert longest_unique_length("abcdef") == 6


def test_window_start_never_moves_backwards():
    # the second "a" was last seen before the current window: it must not pull the start back
    assert longest_unique_length("abba") == 2


def test_window_shrinks_only_as_far_as_needed():
    # after the second "d" the window is "vdf", not "df"
    assert longest_unique_length("dvdf") == 3


def test_spaces_and_case_count_as_characters():
    assert longest_unique_length("a b c") == 3
    assert longest_unique_length("aA") == 2
