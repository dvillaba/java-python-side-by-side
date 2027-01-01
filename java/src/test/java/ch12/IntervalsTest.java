package ch12;

import static org.assertj.core.api.Assertions.assertThat;

import org.junit.jupiter.api.Test;

class IntervalsTest {

    @Test
    void mergesOverlappingIntervals() {
        int[][] input = {{1, 3}, {2, 6}, {8, 10}, {15, 18}};
        assertThat(Intervals.merge(input)).isDeepEqualTo(new int[][] {{1, 6}, {8, 10}, {15, 18}});
    }

    @Test
    void touchingIntervalsMerge() {
        assertThat(Intervals.merge(new int[][] {{1, 4}, {4, 5}})).isDeepEqualTo(new int[][] {{1, 5}});
    }

    @Test
    void inputInAnyOrderGivesSortedResult() {
        int[][] input = {{8, 10}, {15, 18}, {2, 6}, {1, 3}};
        assertThat(Intervals.merge(input)).isDeepEqualTo(new int[][] {{1, 6}, {8, 10}, {15, 18}});
    }

    @Test
    void intervalInsideAnotherDoesNotShortenIt() {
        assertThat(Intervals.merge(new int[][] {{1, 10}, {2, 3}, {4, 5}})).isDeepEqualTo(new int[][] {{1, 10}});
    }

    @Test
    void chainOfOverlapsBecomesOneInterval() {
        assertThat(Intervals.merge(new int[][] {{1, 2}, {2, 3}, {3, 4}, {6, 7}}))
                .isDeepEqualTo(new int[][] {{1, 4}, {6, 7}});
    }

    @Test
    void duplicatesAndNegativeNumbers() {
        assertThat(Intervals.merge(new int[][] {{-5, -1}, {1, 2}, {1, 2}, {-2, 0}}))
                .isDeepEqualTo(new int[][] {{-5, 0}, {1, 2}});
    }

    @Test
    void emptyAndSingleInput() {
        assertThat(Intervals.merge(new int[][] {})).isEmpty();
        assertThat(Intervals.merge(new int[][] {{5, 7}})).isDeepEqualTo(new int[][] {{5, 7}});
    }

    @Test
    void doesNotModifyTheInput() {
        int[][] input = {{8, 10}, {1, 3}, {2, 6}};

        Intervals.merge(input);

        assertThat(input).isDeepEqualTo(new int[][] {{8, 10}, {1, 3}, {2, 6}});
    }
}
