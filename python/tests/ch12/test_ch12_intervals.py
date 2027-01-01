from ch12.intervals import merge


def test_merges_overlapping_intervals():
    assert merge([(1, 3), (2, 6), (8, 10), (15, 18)]) == [(1, 6), (8, 10), (15, 18)]


def test_touching_intervals_merge():
    assert merge([(1, 4), (4, 5)]) == [(1, 5)]


def test_input_in_any_order_gives_sorted_result():
    assert merge([(8, 10), (15, 18), (2, 6), (1, 3)]) == [(1, 6), (8, 10), (15, 18)]


def test_interval_inside_another_does_not_shorten_it():
    assert merge([(1, 10), (2, 3), (4, 5)]) == [(1, 10)]


def test_chain_of_overlaps_becomes_one_interval():
    assert merge([(1, 2), (2, 3), (3, 4), (6, 7)]) == [(1, 4), (6, 7)]


def test_duplicates_and_negative_numbers():
    assert merge([(-5, -1), (1, 2), (1, 2), (-2, 0)]) == [(-5, 0), (1, 2)]


def test_empty_and_single_input():
    assert merge([]) == []
    assert merge([(5, 7)]) == [(5, 7)]


def test_does_not_modify_the_input_and_returns_a_new_list():
    intervals = [(8, 10), (1, 3), (2, 6)]

    result = merge(intervals)

    assert intervals == [(8, 10), (1, 3), (2, 6)]
    assert result is not intervals
