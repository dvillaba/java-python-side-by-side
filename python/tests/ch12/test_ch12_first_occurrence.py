from ch12.first_occurrence import first_index


def test_finds_the_first_of_several_duplicates():
    assert first_index([1, 2, 2, 2, 3], 2) == 1


def test_finds_values_without_duplicates():
    nums = [1, 3, 5, 7, 9]
    assert first_index(nums, 1) == 0
    assert first_index(nums, 5) == 2
    assert first_index(nums, 9) == 4


def test_all_elements_equal_to_target():
    assert first_index([4, 4, 4, 4], 4) == 0


def test_duplicates_at_the_end():
    assert first_index([1, 2, 6, 6], 6) == 2


def test_returns_minus_one_when_target_is_absent():
    nums = [1, 3, 5, 7]
    assert first_index(nums, 0) == -1  # smaller than all
    assert first_index(nums, 4) == -1  # between two values
    assert first_index(nums, 8) == -1  # larger than all


def test_empty_list():
    assert first_index([], 1) == -1


def test_single_element():
    assert first_index([5], 5) == 0
    assert first_index([5], 4) == -1
    assert first_index([5], 6) == -1


def test_large_list():
    # 0, 0, 1, 1, 2, 2, ... : value v first appears at index 2 * v
    nums = [i // 2 for i in range(1_000_000)]
    assert first_index(nums, 0) == 0
    assert first_index(nums, 123_456) == 246_912
    assert first_index(nums, 499_999) == 999_998
    assert first_index(nums, 500_000) == -1
