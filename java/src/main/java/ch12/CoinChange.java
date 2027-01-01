package ch12;

/** Problem 8: minimum number of coins for an amount. */
public final class CoinChange {

    private CoinChange() {
    }

    /**
     * Returns the smallest number of coins that add up to exactly amount, or -1 if it is
     * impossible.
     *
     * <ul>
     *   <li>coins holds the available coin values. All are positive, in any order. You can use
     *       each value as many times as you need.</li>
     *   <li>amount is between 0 and 10 000. An amount of 0 needs 0 coins.</li>
     *   <li>With no coins, every amount above 0 is impossible.</li>
     * </ul>
     *
     * <pre>
     * minCoins({1, 2, 5}, 11) returns 3    (5 + 5 + 1)
     * minCoins({1, 3, 4}, 6)  returns 2    (3 + 3; taking the largest coin first gives 3 coins)
     * minCoins({2}, 3)        returns -1
     * </pre>
     *
     * Target: O(amount * coins.length) time.
     */
    public static int minCoins(int[] coins, int amount) {
        // TODO
        throw new UnsupportedOperationException("TODO");
    }
}
