package ch12;

import java.util.Arrays;

/**
 * Solution 8: minimum number of coins for an amount. Pattern: 1-D dynamic programming,
 * bottom-up.
 *
 * <p>State: dp[a] = fewest coins that add up to a. Recurrence: dp[a] = 1 + min(dp[a - coin])
 * over every coin that fits. Base case: dp[0] = 0.
 *
 * <p>Time O(amount * coins.length). Space O(amount).
 *
 * <p>Greedy (largest coin first) is wrong in general: {1, 3, 4} and 6 gives 4 + 1 + 1.
 */
public final class CoinChange {

    private CoinChange() {
    }

    public static int minCoins(int[] coins, int amount) {
        // "amount + 1" means "unreachable": no real answer uses more than amount coins.
        // Do not use Integer.MAX_VALUE here: MAX_VALUE + 1 overflows to a negative number,
        // which then wins every Math.min.
        int unreachable = amount + 1;
        int[] dp = new int[amount + 1];
        Arrays.fill(dp, unreachable);
        dp[0] = 0;
        for (int a = 1; a <= amount; a++) {
            for (int coin : coins) {
                if (coin <= a) {
                    dp[a] = Math.min(dp[a], dp[a - coin] + 1);
                }
            }
        }
        return dp[amount] == unreachable ? -1 : dp[amount];
    }
}
