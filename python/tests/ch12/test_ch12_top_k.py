from ch12.top_k import top_k


def test_returns_most_frequent_first():
    words = ["b", "a", "b", "c", "a", "b"]
    assert top_k(words, 2) == ["b", "a"]
    assert top_k(words, 1) == ["b"]


def test_frequency_wins_over_alphabet():
    assert top_k(["zebra", "ant", "zebra"], 1) == ["zebra"]


def test_ties_are_ordered_alphabetically():
    words = ["pear", "apple", "fig", "pear", "apple", "kiwi"]
    assert top_k(words, 4) == ["apple", "pear", "fig", "kiwi"]


def test_tie_at_the_cut_is_decided_alphabetically():
    assert top_k(["pear", "fig", "apple"], 2) == ["apple", "fig"]
    assert top_k(["d", "c", "b", "a", "d"], 3) == ["d", "a", "b"]


def test_k_larger_than_the_number_of_different_words_returns_all():
    assert top_k(["x", "y", "x"], 10) == ["x", "y"]


def test_k_zero_and_empty_input_give_empty_list():
    assert top_k(["a", "b"], 0) == []
    assert top_k([], 3) == []


def test_single_word():
    assert top_k(["only"], 1) == ["only"]


def test_does_not_modify_the_input():
    words = ["b", "a", "b"]

    top_k(words, 1)

    assert words == ["b", "a", "b"]
