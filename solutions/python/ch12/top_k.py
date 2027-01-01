"""Solution 6: the k most frequent words. Pattern: count with a hash map, then sort or heap.

Time O(n + m log m), where n is the number of words and m the number of different words.
Space O(m) for the counts.

With a heap the second part drops to O(m log k):
    heapq.nsmallest(k, counts, key=lambda word: (-counts[word], word))
The Java solution builds that heap by hand.
"""

from collections import Counter


def top_k(words: list[str], k: int) -> list[str]:
    counts = Counter(words)
    # One tuple key gives both rules: higher count first (negated), then alphabetical.
    # Counter.most_common(k) is not enough here: it leaves ties in insertion order.
    ranked = sorted(counts, key=lambda word: (-counts[word], word))
    return ranked[:k]  # a slice past the end is not an error, so k > m needs no special case
