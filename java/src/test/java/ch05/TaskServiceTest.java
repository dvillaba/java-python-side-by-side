package ch05;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import java.util.Optional;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.ArgumentCaptor;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import org.springframework.test.util.ReflectionTestUtils;

/**
 * A plain unit test: no Spring context, so it runs in milliseconds. Mockito creates the two
 * repositories and passes them to the TaskService constructor.
 */
@ExtendWith(MockitoExtension.class)
class TaskServiceTest {

    @Mock
    ProjectRepository projectRepository;

    @Mock
    TaskRepository taskRepository;

    @InjectMocks
    TaskService taskService;

    @Test
    void createSavesTheTaskInsideTheProject() {
        Project project = projectWithId(7L);
        when(projectRepository.findById(7L)).thenReturn(Optional.of(project));
        when(taskRepository.existsByProjectIdAndTitleIgnoreCase(7L, "Write tests")).thenReturn(false);
        when(taskRepository.save(any(Task.class))).thenAnswer(invocation -> {
            Task saved = invocation.getArgument(0);
            ReflectionTestUtils.setField(saved, "id", 100L); // what the database would do
            return saved;
        });

        TaskResponse response = taskService.create(7L, new CreateTaskRequest("Write tests"));

        assertThat(response).isEqualTo(new TaskResponse(100L, "Write tests", false, 7L));
        ArgumentCaptor<Task> saved = ArgumentCaptor.forClass(Task.class);
        verify(taskRepository).save(saved.capture());
        assertThat(saved.getValue().getProject()).isSameAs(project);
        assertThat(project.getTasks()).containsExactly(saved.getValue());
    }

    @Test
    void createStripsWhitespaceAroundTheTitle() {
        when(projectRepository.findById(7L)).thenReturn(Optional.of(projectWithId(7L)));
        when(taskRepository.save(any(Task.class))).thenAnswer(invocation -> invocation.getArgument(0));

        TaskResponse response = taskService.create(7L, new CreateTaskRequest("  Write tests \n"));

        assertThat(response.title()).isEqualTo("Write tests");
        verify(taskRepository).existsByProjectIdAndTitleIgnoreCase(7L, "Write tests");
    }

    @Test
    void createFailsForAnUnknownProjectAndSavesNothing() {
        when(projectRepository.findById(42L)).thenReturn(Optional.empty());

        assertThatThrownBy(() -> taskService.create(42L, new CreateTaskRequest("Write tests")))
                .isInstanceOf(NotFoundException.class)
                .hasMessageContaining("42");

        verify(taskRepository, never()).save(any());
    }

    @Test
    void createRejectsADuplicateTitleAndSavesNothing() {
        when(projectRepository.findById(7L)).thenReturn(Optional.of(projectWithId(7L)));
        when(taskRepository.existsByProjectIdAndTitleIgnoreCase(7L, "Write tests")).thenReturn(true);

        assertThatThrownBy(() -> taskService.create(7L, new CreateTaskRequest("Write tests")))
                .isInstanceOf(DuplicateTaskException.class)
                .hasMessageContaining("Write tests");

        verify(taskRepository, never()).save(any());
    }

    @Test
    void completeMarksTheTaskAsDone() {
        Project project = projectWithId(7L);
        Task task = new Task("Write tests");
        project.addTask(task);
        ReflectionTestUtils.setField(task, "id", 100L);
        when(taskRepository.findById(100L)).thenReturn(Optional.of(task));

        TaskResponse response = taskService.complete(100L);

        assertThat(task.isDone()).isTrue();
        assertThat(response).isEqualTo(new TaskResponse(100L, "Write tests", true, 7L));
    }

    @Test
    void completeFailsForAnUnknownTask() {
        when(taskRepository.findById(99L)).thenReturn(Optional.empty());

        assertThatThrownBy(() -> taskService.complete(99L))
                .isInstanceOf(NotFoundException.class)
                .hasMessageContaining("99");
    }

    /** Entities get their id from the database, so a unit test has to set it by reflection. */
    private static Project projectWithId(long id) {
        Project project = new Project("Interview prep");
        ReflectionTestUtils.setField(project, "id", id);
        return project;
    }
}
