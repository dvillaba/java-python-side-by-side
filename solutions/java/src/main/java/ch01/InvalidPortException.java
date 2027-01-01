package ch01;

/** Thrown by {@link PortParser} when the input is not a valid port. Unchecked on purpose. */
public class InvalidPortException extends RuntimeException {

    public InvalidPortException(String message) {
        super(message);
    }

    public InvalidPortException(String message, Throwable cause) {
        super(message, cause);
    }
}
