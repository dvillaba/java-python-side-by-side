package ch05;

/** The project already has a task with this title. */
public class DuplicateTaskException extends RuntimeException {

    public DuplicateTaskException(String message) {
        super(message);
    }
}
