package ch02;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;

/** Solution 2: count with a Map, sort with a Comparator that has a tie-break. */
public final class WordFrequency {

    // reversed() applies to everything before it, so it comes BEFORE thenComparing:
    // count descending, then word ascending. Without the tie-break the order of words with
    // equal counts would depend on HashMap iteration order.
    private static final Comparator<WordCount> MOST_FREQUENT_FIRST =
            Comparator.comparingInt(WordCount::count).reversed()
                    .thenComparing(WordCount::word);

    private WordFrequency() {
    }

    public static List<WordCount> topWords(String text, int n) {
        if (n < 0) {
            throw new IllegalArgumentException("n must not be negative but was " + n);
        }
        if (text == null || text.isBlank()) {
            return List.of();
        }

        Map<String, Integer> counts = new HashMap<>();
        // strip() first: otherwise split gives an empty first word for leading whitespace.
        // Locale.ROOT keeps toLowerCase independent of the machine's language settings.
        for (String word : text.strip().toLowerCase(Locale.ROOT).split("\\s+")) {
            // merge: insert 1 if the key is absent, otherwise combine old value and 1
            counts.merge(word, 1, Integer::sum);
        }

        List<WordCount> result = new ArrayList<>(counts.size());
        for (Map.Entry<String, Integer> entry : counts.entrySet()) {
            result.add(new WordCount(entry.getKey(), entry.getValue()));
        }
        result.sort(MOST_FREQUENT_FIRST);

        // Sorting everything is O(m log m) for m distinct words. For a huge m and a small n,
        // say that a PriorityQueue (min-heap) of size n gives O(m log n).
        // copyOf, because subList is only a view of the bigger list.
        return List.copyOf(result.subList(0, Math.min(n, result.size())));
    }
}
