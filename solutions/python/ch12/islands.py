"""Solution 7: count islands in a grid. Pattern: BFS flood fill with a visited set.

Time O(rows * cols): every cell is enqueued at most once. Space O(rows * cols) for the
visited set and the queue.

Interview points: ask whether you may modify the grid (here you may not, so visited is a
separate set), and use an explicit queue instead of recursion: Python stops at about 1000
nested calls (RecursionError), and one island can be much larger than that.
"""

from collections import deque

DIRECTIONS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def count_islands(grid: list[list[int]]) -> int:
    if not grid:
        return 0
    rows, cols = len(grid), len(grid[0])
    visited: set[tuple[int, int]] = set()
    islands = 0
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == 1 and (r, c) not in visited:
                islands += 1  # a land cell nobody reached yet: a new island
                _mark_island(grid, visited, r, c)
    return islands


def _mark_island(grid: list[list[int]], visited: set[tuple[int, int]], row: int, col: int) -> None:
    rows, cols = len(grid), len(grid[0])
    queue = deque([(row, col)])  # deque.popleft() is O(1); list.pop(0) is O(n)
    visited.add((row, col))
    while queue:
        r, c = queue.popleft()
        for dr, dc in DIRECTIONS:
            nr, nc = r + dr, c + dc
            # check the bounds explicitly: grid[-1] is valid in Python and wraps around
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == 1 and (nr, nc) not in visited:
                # mark when you enqueue, not when you dequeue: otherwise the same cell
                # enters the queue several times
                visited.add((nr, nc))
                queue.append((nr, nc))
