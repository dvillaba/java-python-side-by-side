from ch12.pair_sum import pair_sum


def test_finds_the_pair():
    assert pair_sum([2, 7, 11, 15], 9) == (0, 1)


def test_pair_can_be_anywhere_in_unsorted_input():
    assert pair_sum([10, 4, 1, 7, 5], 9) == (1, 4)


def test_does_not_use_the_same_position_twice():
    assert pair_sum([3, 2, 4], 6) == (1, 2)
    assert pair_sum([5], 10) is None


def test_two_equal_values_can_form_the_pair():
    assert pair_sum([3, 3], 6) == (0, 1)


def test_handles_negative_numbers_and_zero():
    assert pair_sum([-3, 4, 3, 90], 0) == (0, 2)
    assert pair_sum([0, 7, 0], 0) == (0, 2)


def test_returns_none_when_there_is_no_pair():
    assert pair_sum([1, 2, 3], 7) is None


def test_empty_input_gives_none():
    assert pair_sum([], 0) is None
