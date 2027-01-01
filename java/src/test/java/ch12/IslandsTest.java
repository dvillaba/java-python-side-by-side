package ch12;

import static org.assertj.core.api.Assertions.assertThat;

import org.junit.jupiter.api.Test;

class IslandsTest {

    @Test
    void countsSeparateIslands() {
        int[][] grid = {
            {1, 1, 0, 0},
            {0, 1, 0, 0},
            {0, 0, 1, 0},
            {0, 0, 0, 1},
        };
        assertThat(Islands.count(grid)).isEqualTo(3);
    }

    @Test
    void diagonalCellsAreNotConnected() {
        int[][] grid = {
            {1, 0, 1},
            {0, 1, 0},
            {1, 0, 1},
        };
        assertThat(Islands.count(grid)).isEqualTo(5);
    }

    @Test
    void oneIslandWithAnIrregularShape() {
        int[][] grid = {
            {1, 1, 1, 1},
            {1, 0, 0, 1},
            {1, 0, 1, 1},
            {1, 0, 0, 0},
        };
        assertThat(Islands.count(grid)).isEqualTo(1);
    }

    @Test
    void lakeInsideAnIslandDoesNotSplitIt() {
        int[][] grid = {
            {1, 1, 1},
            {1, 0, 1},
            {1, 1, 1},
        };
        assertThat(Islands.count(grid)).isEqualTo(1);
    }

    @Test
    void allWaterAndAllLand() {
        assertThat(Islands.count(new int[][] {{0, 0}, {0, 0}})).isZero();
        assertThat(Islands.count(new int[][] {{1, 1}, {1, 1}})).isEqualTo(1);
    }

    @Test
    void emptyGridAndSingleCells() {
        assertThat(Islands.count(new int[][] {})).isZero();
        assertThat(Islands.count(new int[][] {{0}})).isZero();
        assertThat(Islands.count(new int[][] {{1}})).isEqualTo(1);
    }

    @Test
    void gridsThatAreNotSquare() {
        assertThat(Islands.count(new int[][] {{1, 0, 1, 1, 0, 1}})).isEqualTo(3);
        assertThat(Islands.count(new int[][] {{1}, {1}, {0}, {1}})).isEqualTo(2);
    }

    @Test
    void doesNotModifyTheGrid() {
        int[][] grid = {{1, 1, 0}, {0, 0, 1}};

        Islands.count(grid);

        assertThat(grid).isDeepEqualTo(new int[][] {{1, 1, 0}, {0, 0, 1}});
    }
}
