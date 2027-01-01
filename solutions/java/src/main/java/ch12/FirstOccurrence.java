package ch12;

/**
 * Solution 5: first position of a target in a sorted array. Pattern: binary search for a
 * boundary (lower bound).
 *
 * <p>Time O(log n). Space O(1).
 */
public final class FirstOccurrence {

    private FirstOccurrence() {
    }

    public static int indexOf(int[] sorted, int target) {
        // Find the first index whose value is >= target. The answer is in [lo, hi],
        // and hi starts at length because "no such index" is a possible answer.
        int lo = 0;
        int hi = sorted.length;
        while (lo < hi) {
            int mid = lo + (hi - lo) / 2; // (lo + hi) / 2 can overflow int
            if (sorted[mid] < target) {
                lo = mid + 1; // mid is too small, and so is everything before it
            } else {
                hi = mid;     // mid may be the answer: keep it
            }
        }
        // lo == length when every value is smaller than target (this also covers the empty array)
        return lo < sorted.length && sorted[lo] == target ? lo : -1;
    }
}
