package ch12;

import java.util.List;

/** Problem 6: the k most frequent words. */
public final class TopKFrequent {

    private TopKFrequent() {
    }

    /**
     * Returns the k words that appear most often in words.
     *
     * <ul>
     *   <li>The result is ordered from most frequent to least frequent.</li>
     *   <li>Words with the same count are ordered alphabetically (String natural order), and the
     *       same rule decides which of them make it into the result.</li>
     *   <li>If there are fewer than k different words, all of them are returned.</li>
     *   <li>k is never negative. k == 0 or an empty input gives an empty list.</li>
     *   <li>The input list must not be modified.</li>
     * </ul>
     *
     * <pre>
     * topK(["b", "a", "b", "c", "a", "b"], 2) returns ["b", "a"]
     * topK(["pear", "fig", "apple"], 2)       returns ["apple", "fig"]   (all tied: alphabetical)
     * </pre>
     */
    public static List<String> topK(List<String> words, int k) {
        // TODO
        throw new UnsupportedOperationException("TODO");
    }
}
