package ch01;

/** Exercise 3: input validation and exceptions. */
public final class PortParser {

    private PortParser() {
    }

    /**
     * Parses a TCP port number.
     *
     * <ul>
     *   <li>Leading and trailing whitespace is ignored: " 8080 " is 8080.</li>
     *   <li>Valid ports are 1 to 65535.</li>
     *   <li>Anything else (null, blank, not a number, out of range) throws InvalidPortException.</li>
     *   <li>The exception message contains the original input, so the log is useful.</li>
     *   <li>When the text is not a number, the NumberFormatException is kept as the cause.</li>
     * </ul>
     */
    public static int parse(String text) {
        // TODO
        throw new UnsupportedOperationException("TODO");
    }
}
