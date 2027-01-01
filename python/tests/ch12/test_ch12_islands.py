import copy

from ch12.islands import count_islands


def test_counts_separate_islands():
    grid = [
        [1, 1, 0, 0],
        [0, 1, 0, 0],
        [0, 0, 1, 0],
        [0, 0, 0, 1],
    ]
    assert count_islands(grid) == 3


def test_diagonal_cells_are_not_connected():
    grid = [
        [1, 0, 1],
        [0, 1, 0],
        [1, 0, 1],
    ]
    assert count_islands(grid) == 5


def test_one_island_with_an_irregular_shape():
    grid = [
        [1, 1, 1, 1],
        [1, 0, 0, 1],
        [1, 0, 1, 1],
        [1, 0, 0, 0],
    ]
    assert count_islands(grid) == 1


def test_lake_inside_an_island_does_not_split_it():
    grid = [
        [1, 1, 1],
        [1, 0, 1],
        [1, 1, 1],
    ]
    assert count_islands(grid) == 1


def test_all_water_and_all_land():
    assert count_islands([[0, 0], [0, 0]]) == 0
    assert count_islands([[1, 1], [1, 1]]) == 1


def test_empty_grid_and_single_cells():
    assert count_islands([]) == 0
    assert count_islands([[0]]) == 0
    assert count_islands([[1]]) == 1


def test_grids_that_are_not_square():
    assert count_islands([[1, 0, 1, 1, 0, 1]]) == 3
    assert count_islands([[1], [1], [0], [1]]) == 2


def test_land_on_opposite_edges_is_not_connected():
    # a negative index wraps around in Python: grid[r][-1] is the last column
    grid = [
        [1, 0, 1],
        [0, 0, 0],
        [1, 0, 1],
    ]
    assert count_islands(grid) == 4


def test_does_not_modify_the_grid():
    grid = [[1, 1, 0], [0, 0, 1]]
    before = copy.deepcopy(grid)

    count_islands(grid)

    assert grid == before


def test_one_very_long_island_does_not_hit_the_recursion_limit():
    assert count_islands([[1] * 5000]) == 1
    assert count_islands([[1] for _ in range(5000)]) == 1
