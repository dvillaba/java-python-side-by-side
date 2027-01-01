package ch12;

/** Problem 4: merge overlapping intervals. */
public final class Intervals {

    private Intervals() {
    }

    /**
     * Merges all overlapping intervals.
     *
     * <ul>
     *   <li>Each interval is {start, end} with start &lt;= end. Both ends are included.</li>
     *   <li>The input can be in any order.</li>
     *   <li>Intervals that only touch also merge: {1, 4} and {4, 5} become {1, 5}.</li>
     *   <li>The result is sorted by start and no two intervals in it overlap or touch.</li>
     *   <li>Empty input gives an empty result.</li>
     *   <li>The input array and its rows must not be modified.</li>
     * </ul>
     *
     * <pre>
     * merge({{1, 3}, {2, 6}, {8, 10}, {15, 18}}) returns {{1, 6}, {8, 10}, {15, 18}}
     * </pre>
     *
     * Target: O(n log n) time.
     */
    public static int[][] merge(int[][] intervals) {
        // TODO
        throw new UnsupportedOperationException("TODO");
    }
}
