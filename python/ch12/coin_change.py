"""Problem 8: minimum number of coins for an amount."""


def min_coins(coins: list[int], amount: int) -> int:
    """Returns the smallest number of coins that add up to exactly `amount`, or -1 if it is impossible.

    - `coins` holds the available coin values. All are positive, in any order. You can use
      each value as many times as you need.
    - `amount` is between 0 and 10 000. An amount of 0 needs 0 coins.
    - With no coins, every amount above 0 is impossible.

    min_coins([1, 2, 5], 11) returns 3    (5 + 5 + 1)
    min_coins([1, 3, 4], 6)  returns 2    (3 + 3; taking the largest coin first gives 3 coins)
    min_coins([2], 3)        returns -1

    Target: O(amount * len(coins)) time.
    """
    raise NotImplementedError("TODO")
