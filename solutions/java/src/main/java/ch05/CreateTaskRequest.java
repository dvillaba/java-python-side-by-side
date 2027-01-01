package ch05;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

/**
 * Request body of "create task". Provided.
 *
 * <p>The constraints are only checked when the controller parameter is annotated with
 * {@code @Valid}.
 */
public record CreateTaskRequest(@NotBlank @Size(max = 100) String title) {
}
