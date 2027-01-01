package ch05;

import jakarta.validation.Valid;
import java.net.URI;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

/**
 * Solution 2: a thin controller. It translates HTTP to a service call and back; no business
 * rules and no try/catch here. Errors are mapped in {@link ApiExceptionHandler}.
 */
@RestController
@RequestMapping("/api")
public class TaskController {

    private final TaskService taskService;

    public TaskController(TaskService taskService) {
        this.taskService = taskService;
    }

    // @Valid triggers Jakarta Validation on the body; a violation becomes a 400 before this
    // method runs. Without @Valid the constraints on the record are ignored.
    @PostMapping("/projects/{projectId}/tasks")
    public ResponseEntity<TaskResponse> create(
            @PathVariable long projectId, @Valid @RequestBody CreateTaskRequest request) {
        TaskResponse created = taskService.create(projectId, request);
        // 201 Created + Location of the new resource is the REST convention for POST.
        return ResponseEntity.created(URI.create("/api/tasks/" + created.id())).body(created);
    }

    // Returning the object directly means 200 OK with a JSON body.
    @GetMapping("/tasks/{id}")
    public TaskResponse get(@PathVariable long id) {
        return taskService.get(id);
    }
}
