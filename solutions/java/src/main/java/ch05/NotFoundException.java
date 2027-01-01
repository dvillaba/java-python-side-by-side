package ch05;

/** The requested project or task does not exist. Unchecked, so a transaction rolls back on it. */
public class NotFoundException extends RuntimeException {

    public NotFoundException(String message) {
        super(message);
    }
}
