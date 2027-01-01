package ch12;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

/**
 * Solution 4: merge overlapping intervals. Pattern: sort, then one pass.
 *
 * <p>Time O(n log n) for the sort; the merge pass is O(n). Space O(n) for the copy and the result.
 */
public final class Intervals {

    private Intervals() {
    }

    public static int[][] merge(int[][] intervals) {
        // Copy the rows too: sorting the input would reorder the caller's array, and extending
        // an interval in place would change the caller's rows.
        int[][] sorted = new int[intervals.length][];
        for (int i = 0; i < intervals.length; i++) {
            sorted[i] = intervals[i].clone();
        }
        // Integer.compare, not a[0] - b[0]: subtraction overflows for large values
        Arrays.sort(sorted, (a, b) -> Integer.compare(a[0], b[0]));

        List<int[]> merged = new ArrayList<>();
        for (int[] current : sorted) {
            if (merged.isEmpty() || merged.getLast()[1] < current[0]) {
                merged.add(current);
            } else {
                // max, not assignment: {1, 10} followed by {2, 3} must stay {1, 10}
                int[] last = merged.getLast();
                last[1] = Math.max(last[1], current[1]);
            }
        }
        return merged.toArray(new int[0][]);
    }
}
