package ch12;

/** Problem 5: first position of a target in a sorted array with duplicates. */
public final class FirstOccurrence {

    private FirstOccurrence() {
    }

    /**
     * Returns the smallest index i such that sorted[i] == target, or -1 if target is absent.
     *
     * <p>The array is sorted in ascending order and may contain duplicates. It may be empty.
     *
     * <pre>
     * indexOf({1, 2, 2, 2, 3}, 2) returns 1
     * indexOf({1, 2, 2, 2, 3}, 4) returns -1
     * indexOf({}, 1)              returns -1
     * </pre>
     *
     * Target: O(log n) time. A linear scan passes the tests but not the interview.
     */
    public static int indexOf(int[] sorted, int target) {
        // TODO
        throw new UnsupportedOperationException("TODO");
    }
}
