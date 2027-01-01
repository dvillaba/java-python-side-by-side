package ch01;

/** Solution 3: input validation and exceptions. */
public final class PortParser {

    private static final int MIN_PORT = 1;
    private static final int MAX_PORT = 65535;

    private PortParser() {
    }

    public static int parse(String text) {
        if (text == null || text.isBlank()) {
            throw new InvalidPortException("Port is required but was: " + text);
        }
        int port;
        try {
            port = Integer.parseInt(text.strip());
        } catch (NumberFormatException e) {
            // keep the cause: the stack trace then shows both what we wanted and what failed
            throw new InvalidPortException("Port is not a number: " + text, e);
        }
        if (port < MIN_PORT || port > MAX_PORT) {
            throw new InvalidPortException(
                    "Port must be between %d and %d but was: %s".formatted(MIN_PORT, MAX_PORT, text));
        }
        return port;
    }
}
