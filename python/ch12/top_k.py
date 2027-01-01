"""Problem 6: the k most frequent words."""


def top_k(words: list[str], k: int) -> list[str]:
    """Returns the `k` words that appear most often in `words`.

    - The result is ordered from most frequent to least frequent.
    - Words with the same count are ordered alphabetically (normal str comparison), and
      the same rule decides which of them make it into the result.
    - If there are fewer than k different words, all of them are returned.
    - k is never negative. k == 0 or an empty input gives an empty list.
    - The input list must not be modified.

    top_k(["b", "a", "b", "c", "a", "b"], 2) returns ["b", "a"]
    top_k(["pear", "fig", "apple"], 2)       returns ["apple", "fig"]   (all tied: alphabetical)
    """
    raise NotImplementedError("TODO")
