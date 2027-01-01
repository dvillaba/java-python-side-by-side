package ch11;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import org.junit.jupiter.api.Test;

class StatsTest {

    @Test
    void exactMean() {
        assertThat(Stats.floorMean(new int[] {2, 4, 6})).isEqualTo(4);
        assertThat(Stats.floorMean(new int[] {7})).isEqualTo(7);
    }

    @Test
    void positiveMeanIsRoundedDown() {
        assertThat(Stats.floorMean(new int[] {1, 2, 3, 4})).isEqualTo(2);
    }

    @Test
    void negativeMeanIsRoundedTowardsNegativeInfinityLikePython() {
        assertThat(Stats.floorMean(new int[] {-3, -4})).isEqualTo(-4); // Python: -7 // 2 == -4
        assertThat(Stats.floorMean(new int[] {-1, 0})).isEqualTo(-1);  // Python: -1 // 2 == -1
        assertThat(Stats.floorMean(new int[] {-7, 2, 0})).isEqualTo(-2); // Python: -5 // 3 == -2
    }

    @Test
    void exactNegativeMean() {
        assertThat(Stats.floorMean(new int[] {-4, -6})).isEqualTo(-5);
    }

    @Test
    void largeValuesDoNotOverflow() {
        assertThat(Stats.floorMean(new int[] {2_000_000_000, 2_000_000_000})).isEqualTo(2_000_000_000);
        assertThat(Stats.floorMean(new int[] {Integer.MAX_VALUE, Integer.MAX_VALUE, Integer.MAX_VALUE}))
                .isEqualTo(Integer.MAX_VALUE);
        assertThat(Stats.floorMean(new int[] {Integer.MIN_VALUE, Integer.MIN_VALUE}))
                .isEqualTo(Integer.MIN_VALUE);
    }

    @Test
    void emptyInputIsRejected() {
        assertThatThrownBy(() -> Stats.floorMean(new int[] {}))
                .isInstanceOf(IllegalArgumentException.class);
    }
}
