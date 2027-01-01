package ch12;

import java.util.ArrayDeque;
import java.util.Deque;

/**
 * Solution 3: valid brackets. Pattern: stack.
 *
 * <p>Time O(n). Space O(n) in the worst case (all opening brackets).
 */
public final class Brackets {

    private Brackets() {
    }

    public static boolean isValid(String s) {
        // ArrayDeque is the stack to use in Java; java.util.Stack is a legacy synchronized class
        Deque<Character> expected = new ArrayDeque<>();
        for (char c : s.toCharArray()) {
            switch (c) {
                // push the closing bracket we expect, so the check below is a plain comparison
                case '(' -> expected.push(')');
                case '[' -> expected.push(']');
                case '{' -> expected.push('}');
                default -> {
                    // check isEmpty first: pop() on an empty deque throws NoSuchElementException
                    if (expected.isEmpty() || expected.pop() != c) {
                        return false;
                    }
                }
            }
        }
        // the most forgotten line: "((" leaves brackets open
        return expected.isEmpty();
    }
}
