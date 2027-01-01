package ch05;

import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.RestController;

/**
 * Exercise 2: a thin REST controller.
 *
 * <p>The two methods have no mapping yet, so Spring MVC does not know them. Add the annotations
 * (on the methods and on their parameters) and the bodies. No business rules and no try/catch
 * here: the controller calls the service, and {@link ApiExceptionHandler} maps the exceptions.
 */
@RestController
public class TaskController {

    private final TaskService taskService;

    public TaskController(TaskService taskService) {
        this.taskService = taskService;
    }

    /**
     * {@code POST /api/projects/{projectId}/tasks} with a JSON body such as
     * {@code {"title": "Write tests"}}.
     *
     * <ul>
     *   <li>The body is validated with Jakarta Validation. An invalid body (for example a blank
     *       title) gives 400 and the service is not called.</li>
     *   <li>On success: status 201 Created, a {@code Location} header that ends with
     *       {@code /api/tasks/{id of the new task}}, and the created task as JSON body.</li>
     * </ul>
     */
    // TODO: mapping and parameter annotations
    public ResponseEntity<TaskResponse> create(long projectId, CreateTaskRequest request) {
        // TODO
        throw new UnsupportedOperationException("TODO");
    }

    /** {@code GET /api/tasks/{id}}: status 200 with the task as JSON body. */
    // TODO: mapping and parameter annotations
    public TaskResponse get(long id) {
        // TODO
        throw new UnsupportedOperationException("TODO");
    }
}
