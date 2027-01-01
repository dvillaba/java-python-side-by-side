"""Solution 8: minimum number of coins for an amount. Pattern: 1-D dynamic programming,
bottom-up.

State: dp[a] = fewest coins that add up to a. Recurrence: dp[a] = 1 + min(dp[a - coin])
over every coin that fits. Base case: dp[0] = 0.

Time O(amount * len(coins)). Space O(amount).

Greedy (largest coin first) is wrong in general: [1, 3, 4] and 6 gives 4 + 1 + 1.
Top-down recursion with functools.cache has the same complexity, but with a coin of 1 it
recurses `amount` levels deep and hits Python's recursion limit (about 1000) long before
10 000. Bottom-up has no such limit.
"""


def min_coins(coins: list[int], amount: int) -> int:
    unreachable = amount + 1  # no real answer uses more than `amount` coins
    dp = [0] + [unreachable] * amount
    for a in range(1, amount + 1):
        for coin in coins:
            if coin <= a:
                dp[a] = min(dp[a], dp[a - coin] + 1)
    return -1 if dp[amount] == unreachable else dp[amount]
