package ch05;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

/**
 * Exercise 1: business rules and transaction boundaries live in the service.
 *
 * <p>The repositories arrive through the constructor, so the unit test can pass mocks and needs
 * no Spring context. {@link #get} is finished and shows the style; implement the other two.
 */
@Service
public class TaskService {

    private final ProjectRepository projectRepository;
    private final TaskRepository taskRepository;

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

    /**
     * Adds a task to a project.
     *
     * <ul>
     *   <li>The project is loaded with {@code projectRepository.findById}. If it does not exist,
     *       throw {@link NotFoundException} with a message that contains the project id.</li>
     *   <li>The title is stored without leading and trailing whitespace ({@code strip}).</li>
     *   <li>If the project already has a task with that (stripped) title, ignoring case, throw
     *       {@link DuplicateTaskException} with a message that contains the title. Use
     *       {@code taskRepository.existsByProjectIdAndTitleIgnoreCase}.</li>
     *   <li>Otherwise create the {@link Task}, attach it with {@code project.addTask}, save it
     *       with {@code taskRepository.save} and return {@code TaskResponse.from} the saved task.</li>
     *   <li>Nothing is saved when an exception is thrown.</li>
     * </ul>
     */
    @Transactional
    public TaskResponse create(long projectId, CreateTaskRequest request) {
        // TODO
        throw new UnsupportedOperationException("TODO");
    }

    /**
     * Marks a task as done and returns it.
     *
     * <ul>
     *   <li>If the task does not exist, throw {@link NotFoundException} with a message that
     *       contains the task id.</li>
     *   <li>Think about it: inside a transaction, do you need to call {@code save}?</li>
     * </ul>
     */
    @Transactional
    public TaskResponse complete(long id) {
        // TODO
        throw new UnsupportedOperationException("TODO");
    }
}
