from ch12.coin_change import min_coins


def test_classic_example():
    assert min_coins([1, 2, 5], 11) == 3


def test_taking_the_largest_coin_first_is_not_always_best():
    assert min_coins([1, 3, 4], 6) == 2
    assert min_coins([1, 5, 10, 21, 25], 63) == 3


def test_returns_minus_one_when_the_amount_cannot_be_reached():
    assert min_coins([2], 3) == -1
    assert min_coins([5, 10], 3) == -1
    assert min_coins([4, 6], 9) == -1


def test_amount_zero_needs_no_coins():
    assert min_coins([1, 2, 5], 0) == 0
    assert min_coins([], 0) == 0


def test_no_coins_means_impossible():
    assert min_coins([], 7) == -1


def test_single_coin_value():
    assert min_coins([7], 28) == 4
    assert min_coins([7], 7) == 1


def test_coins_in_any_order():
    assert min_coins([5, 1, 2], 11) == 3


def test_large_amount_is_still_fast():
    assert min_coins([1, 5, 10, 25], 10_000) == 400
    assert min_coins([2, 4], 9_999) == -1
