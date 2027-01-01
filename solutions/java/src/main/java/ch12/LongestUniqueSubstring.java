package ch12;

import java.util.HashMap;
import java.util.Map;

/**
 * Solution 2: longest substring without repeated characters. Pattern: sliding window.
 *
 * <p>Time O(n): right moves forward n times and left only ever moves forward.
 * Space O(k), where k is the number of different characters (at most n).
 */
public final class LongestUniqueSubstring {

    private LongestUniqueSubstring() {
    }

    public static int length(String s) {
        Map<Character, Integer> lastSeen = new HashMap<>();
        int best = 0;
        int left = 0; // the window is s[left..right], always without repeats
        for (int right = 0; right < s.length(); right++) {
            char c = s.charAt(right);
            Integer previous = lastSeen.get(c);
            // "previous >= left" is the classic trap: an old position outside the window
            // must not move left backwards ("abba")
            if (previous != null && previous >= left) {
                left = previous + 1;
            }
            lastSeen.put(c, right);
            best = Math.max(best, right - left + 1);
        }
        return best;
    }
}
