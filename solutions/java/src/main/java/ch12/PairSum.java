package ch12;

import java.util.HashMap;
import java.util.Map;

/**
 * Solution 1: pair with a target sum. Pattern: hash map lookup.
 *
 * <p>Time O(n): one pass, each map operation is O(1) on average. Space O(n) for the map.
 * The brute force (two nested loops) is O(n^2) time and O(1) space: say it first, then improve.
 */
public final class PairSum {

    private PairSum() {
    }

    public static int[] find(int[] nums, int target) {
        Map<Integer, Integer> indexByValue = new HashMap<>();
        for (int j = 0; j < nums.length; j++) {
            // look up BEFORE storing nums[j], so a position is never paired with itself
            Integer i = indexByValue.get(target - nums[j]);
            if (i != null) {
                return new int[] {i, j};
            }
            indexByValue.put(nums[j], j);
        }
        return new int[0];
    }
}
