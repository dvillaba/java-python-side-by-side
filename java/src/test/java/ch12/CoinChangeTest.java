package ch12;

import static org.assertj.core.api.Assertions.assertThat;

import org.junit.jupiter.api.Test;

class CoinChangeTest {

    @Test
    void classicExample() {
        assertThat(CoinChange.minCoins(new int[] {1, 2, 5}, 11)).isEqualTo(3);
    }

    @Test
    void takingTheLargestCoinFirstIsNotAlwaysBest() {
        assertThat(CoinChange.minCoins(new int[] {1, 3, 4}, 6)).isEqualTo(2);
        assertThat(CoinChange.minCoins(new int[] {1, 5, 10, 21, 25}, 63)).isEqualTo(3);
    }

    @Test
    void returnsMinusOneWhenTheAmountCannotBeReached() {
        assertThat(CoinChange.minCoins(new int[] {2}, 3)).isEqualTo(-1);
        assertThat(CoinChange.minCoins(new int[] {5, 10}, 3)).isEqualTo(-1);
        assertThat(CoinChange.minCoins(new int[] {4, 6}, 9)).isEqualTo(-1);
    }

    @Test
    void amountZeroNeedsNoCoins() {
        assertThat(CoinChange.minCoins(new int[] {1, 2, 5}, 0)).isZero();
        assertThat(CoinChange.minCoins(new int[] {}, 0)).isZero();
    }

    @Test
    void noCoinsMeansImpossible() {
        assertThat(CoinChange.minCoins(new int[] {}, 7)).isEqualTo(-1);
    }

    @Test
    void singleCoinValue() {
        assertThat(CoinChange.minCoins(new int[] {7}, 28)).isEqualTo(4);
        assertThat(CoinChange.minCoins(new int[] {7}, 7)).isEqualTo(1);
    }

    @Test
    void coinsInAnyOrder() {
        assertThat(CoinChange.minCoins(new int[] {5, 1, 2}, 11)).isEqualTo(3);
    }

    @Test
    void largeAmountIsStillFast() {
        assertThat(CoinChange.minCoins(new int[] {1, 5, 10, 25}, 10_000)).isEqualTo(400);
        assertThat(CoinChange.minCoins(new int[] {2, 4}, 9_999)).isEqualTo(-1);
    }
}
