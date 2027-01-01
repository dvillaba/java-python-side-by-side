package ch05;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

/**
 * Solution 1: business rules and transaction boundaries live in the service.
 *
 * <p>Interview points: constructor injection (final fields, no Spring needed to test),
 * {@code @Transactional} on public methods called from outside, unchecked exceptions so the
 * transaction rolls back, DTOs returned instead of entities.
 */
@Service
public class TaskService {

    private final ProjectRepository projectRepository;
    private final TaskRepository taskRepository;

    // One constructor: Spring uses it without @Autowired.
    public TaskService(ProjectRepository projectRepository, TaskRepository taskRepository) {
        this.projectRepository = projectRepository;
        this.taskRepository = taskRepository;
    }

    @Transactional(readOnly = true)
    public TaskResponse get(long id) {
        return taskRepository.findById(id)
                .map(TaskResponse::from)
                .orElseThrow(() -> new NotFoundException("Task %d not found".formatted(id)));
    }

    @Transactional
    public TaskResponse create(long projectId, CreateTaskRequest request) {
        Project project = projectRepository.findById(projectId)
                .orElseThrow(() -> new NotFoundException("Project %d not found".formatted(projectId)));

        String title = request.title().strip();
        // Check-then-act: two concurrent requests can both pass this check. It gives a friendly
        // error message; the real guard in production is a unique constraint in the database.
        if (taskRepository.existsByProjectIdAndTitleIgnoreCase(projectId, title)) {
            throw new DuplicateTaskException(
                    "Project %d already has a task called '%s'".formatted(projectId, title));
        }

        Task task = new Task(title);
        project.addTask(task); // sets both sides of the relationship
        return TaskResponse.from(taskRepository.save(task));
    }

    @Transactional
    public TaskResponse complete(long id) {
        Task task = taskRepository.findById(id)
                .orElseThrow(() -> new NotFoundException("Task %d not found".formatted(id)));
        // No save(): the entity is managed, so dirty checking writes the UPDATE at commit.
        task.markDone();
        return TaskResponse.from(task);
    }
}
