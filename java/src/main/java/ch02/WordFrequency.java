package ch02;

import java.util.List;

/** Exercise 2: count with a Map, sort with a Comparator that has a tie-break. */
public final class WordFrequency {

    private WordFrequency() {
    }

    /**
     * Returns the n most frequent words of the text, most frequent first.
     *
     * <ul>
     *   <li>Words are separated by one or more whitespace characters.</li>
     *   <li>Case is ignored: "The" and "the" are the same word. Results are in lower case.</li>
     *   <li>Words with the same count are ordered alphabetically, so the result is deterministic.</li>
     *   <li>If the text has fewer than n distinct words, all of them are returned.</li>
     *   <li>A null or blank text gives an empty list.</li>
     * </ul>
     *
     * <pre>
     * topWords("b a B c a b", 2) returns [WordCount("b", 3), WordCount("a", 2)]
     * topWords("b a", 5)         returns [WordCount("a", 1), WordCount("b", 1)]
     * </pre>
     *
     * Use loops and collections here, not streams (streams are chapter 03).
     *
     * @throws IllegalArgumentException if n is negative
     */
    public static List<WordCount> topWords(String text, int n) {
        // TODO
        throw new UnsupportedOperationException("TODO");
    }
}
