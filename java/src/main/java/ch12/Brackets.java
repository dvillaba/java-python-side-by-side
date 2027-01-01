package ch12;

/** Problem 3: valid brackets. */
public final class Brackets {

    private Brackets() {
    }

    /**
     * Tells whether every bracket in s is closed by the same kind of bracket, in the right order.
     *
     * <p>The input contains only the six characters ( ) [ ] { }.
     *
     * <pre>
     * isValid("{[()]}") returns true
     * isValid("()[]{}") returns true
     * isValid("(]")     returns false  (wrong kind)
     * isValid("([)]")   returns false  (wrong order)
     * isValid("((")     returns false  (never closed)
     * isValid("")       returns true
     * </pre>
     *
     * Target: O(n) time.
     */
    public static boolean isValid(String s) {
        // TODO
        throw new UnsupportedOperationException("TODO");
    }
}
