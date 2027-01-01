package ch05;

import org.springframework.http.HttpStatus;
import org.springframework.http.ProblemDetail;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;

/**
 * Exercise 2 (second half): one place that maps exceptions to HTTP responses for all controllers.
 *
 * <p>Returning a {@link ProblemDetail} gives the standard error body of RFC 9457
 * ({@code application/problem+json}) and sets the response status from it.
 */
@RestControllerAdvice
public class ApiExceptionHandler {

    @ExceptionHandler(DuplicateTaskException.class)
    ProblemDetail handleDuplicate(DuplicateTaskException e) {
        return ProblemDetail.forStatusAndDetail(HttpStatus.CONFLICT, e.getMessage());
    }

    // TODO: add a handler that turns NotFoundException into 404 Not Found.
    //       The "detail" field of the response is the exception message.
}
