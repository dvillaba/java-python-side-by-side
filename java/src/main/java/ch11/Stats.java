package ch11;

/** Exercise 2: port a Python function to Java without changing its behaviour. */
public final class Stats {

    private Stats() {
    }

    /**
     * Java port of this Python function:
     *
     * <pre>
     * def floor_mean(values: list[int]) -> int:
     *     """Mean of the values, rounded down to a whole number."""
     *     if not values:
     *         raise ValueError("values must not be empty")
     *     return sum(values) // len(values)
     * </pre>
     *
     * The port must return what Python returns for every int[]:
     *
     * <ul>
     *   <li>floorMean({1, 2, 3, 4}) returns 2 (the mean is 2.5).</li>
     *   <li>floorMean({-3, -4}) returns -4 (the mean is -3.5, and "down" means towards
     *       negative infinity).</li>
     *   <li>floorMean({2_000_000_000, 2_000_000_000}) returns 2_000_000_000.</li>
     *   <li>An empty array throws IllegalArgumentException (the Java equivalent of ValueError).</li>
     * </ul>
     *
     * A line-by-line translation compiles and is wrong in two of these cases.
     */
    public static int floorMean(int[] values) {
        // TODO
        throw new UnsupportedOperationException("TODO");
    }
}
