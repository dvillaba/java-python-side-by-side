package ch11;

/**
 * Solution 2: port a Python function to Java without changing its behaviour.
 *
 * <p>The naive port is {@code int sum = 0; ... return sum / values.length;}. It has two
 * translation bugs, and both are silent:
 *
 * <ul>
 *   <li>Python's int never overflows; a Java int sum wraps around after about 2.1 billion.</li>
 *   <li>Python's // rounds towards negative infinity; Java's / truncates towards zero.</li>
 * </ul>
 */
public final class Stats {

    private Stats() {
    }

    public static int floorMean(int[] values) {
        if (values.length == 0) {
            throw new IllegalArgumentException("values must not be empty");
        }
        // long: the sum of int values cannot overflow a long (2^31 values of at most 2^31)
        long sum = 0;
        for (int value : values) {
            sum += value;
        }
        // Math.floorDiv is Java's name for Python's //.
        // The cast is safe: a mean always lies between the smallest and the largest value.
        return (int) Math.floorDiv(sum, (long) values.length);
    }
}
