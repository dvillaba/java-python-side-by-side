package ch05;

/** What the API returns for a task. A DTO, so the JPA entity never leaves the service. Provided. */
public record TaskResponse(Long id, String title, boolean done, Long projectId) {

    public static TaskResponse from(Task task) {
        return new TaskResponse(task.getId(), task.getTitle(), task.isDone(), task.getProject().getId());
    }
}
