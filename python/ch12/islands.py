"""Problem 7: count islands in a grid."""


def count_islands(grid: list[list[int]]) -> int:
    """Counts the islands in a grid where 1 is land and 0 is water.

    - An island is a group of land cells connected up, down, left or right.
    - Cells that touch only diagonally belong to different islands.
    - All rows have the same length. The grid may be empty (no rows).
    - The grid must not be modified.
    - One island can have thousands of cells, so a recursive solution is not safe here.

        1 1 0 0
        0 1 0 0
        0 0 1 0     count_islands returns 3
        0 0 0 1

    Target: O(rows * cols) time.
    """
    raise NotImplementedError("TODO")
