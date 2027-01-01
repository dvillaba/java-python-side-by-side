package ch12;

import static org.assertj.core.api.Assertions.assertThat;

import org.junit.jupiter.api.Test;

class PairSumTest {

    @Test
    void findsThePair() {
        assertThat(PairSum.find(new int[] {2, 7, 11, 15}, 9)).containsExactly(0, 1);
    }

    @Test
    void pairCanBeAnywhereInUnsortedInput() {
        assertThat(PairSum.find(new int[] {10, 4, 1, 7, 5}, 9)).containsExactly(1, 4);
    }

    @Test
    void doesNotUseTheSamePositionTwice() {
        assertThat(PairSum.find(new int[] {3, 2, 4}, 6)).containsExactly(1, 2);
        assertThat(PairSum.find(new int[] {5}, 10)).isEmpty();
    }

    @Test
    void twoEqualValuesCanFormThePair() {
        assertThat(PairSum.find(new int[] {3, 3}, 6)).containsExactly(0, 1);
    }

    @Test
    void handlesNegativeNumbersAndZero() {
        assertThat(PairSum.find(new int[] {-3, 4, 3, 90}, 0)).containsExactly(0, 2);
        assertThat(PairSum.find(new int[] {0, 7, 0}, 0)).containsExactly(0, 2);
    }

    @Test
    void returnsEmptyArrayWhenThereIsNoPair() {
        assertThat(PairSum.find(new int[] {1, 2, 3}, 7)).isEmpty();
    }

    @Test
    void emptyInputGivesEmptyArray() {
        assertThat(PairSum.find(new int[] {}, 0)).isEmpty();
    }
}
