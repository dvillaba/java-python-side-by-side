package ch12;

import java.util.ArrayDeque;
import java.util.Deque;

/**
 * Solution 7: count islands in a grid. Pattern: BFS flood fill with a visited matrix.
 *
 * <p>Time O(rows * cols): every cell is enqueued at most once. Space O(rows * cols) for the
 * visited matrix and the queue.
 *
 * <p>Interview points: ask whether you may modify the grid (here you may not, so visited is a
 * separate matrix), and prefer an explicit queue to recursion: one large island in a recursive
 * DFS can overflow the stack.
 */
public final class Islands {

    private static final int[][] DIRECTIONS = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};

    private Islands() {
    }

    public static int count(int[][] grid) {
        if (grid.length == 0) {
            return 0;
        }
        int rows = grid.length;
        int cols = grid[0].length;
        boolean[][] visited = new boolean[rows][cols];
        int islands = 0;
        for (int r = 0; r < rows; r++) {
            for (int c = 0; c < cols; c++) {
                if (grid[r][c] == 1 && !visited[r][c]) {
                    islands++; // a land cell nobody reached yet: a new island
                    markIsland(grid, visited, r, c);
                }
            }
        }
        return islands;
    }

    private static void markIsland(int[][] grid, boolean[][] visited, int startRow, int startCol) {
        Deque<int[]> queue = new ArrayDeque<>();
        queue.add(new int[] {startRow, startCol});
        visited[startRow][startCol] = true;
        while (!queue.isEmpty()) {
            int[] cell = queue.poll();
            for (int[] d : DIRECTIONS) {
                int r = cell[0] + d[0];
                int c = cell[1] + d[1];
                boolean inside = r >= 0 && r < grid.length && c >= 0 && c < grid[0].length;
                if (inside && grid[r][c] == 1 && !visited[r][c]) {
                    // mark when you enqueue, not when you dequeue: otherwise the same cell
                    // enters the queue several times
                    visited[r][c] = true;
                    queue.add(new int[] {r, c});
                }
            }
        }
    }
}
