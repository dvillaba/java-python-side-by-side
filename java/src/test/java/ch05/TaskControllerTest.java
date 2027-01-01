package ch05;

import static org.hamcrest.Matchers.endsWith;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.verifyNoInteractions;
import static org.mockito.Mockito.when;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.content;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.header;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.webmvc.test.autoconfigure.WebMvcTest;
import org.springframework.http.MediaType;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;

/**
 * A web slice test: Spring starts only the MVC layer (this controller, the exception handler,
 * JSON conversion, validation). No database and no real TaskService: it is replaced by a mock.
 * MockMvc calls the controller through Spring MVC without opening a network port.
 */
@WebMvcTest(TaskController.class)
class TaskControllerTest {

    private static final MediaType PROBLEM_JSON = MediaType.APPLICATION_PROBLEM_JSON;

    @Autowired
    MockMvc mockMvc;

    @MockitoBean
    TaskService taskService;

    @Test
    void createReturns201WithLocationHeaderAndBody() throws Exception {
        when(taskService.create(eq(7L), eq(new CreateTaskRequest("Write tests"))))
                .thenReturn(new TaskResponse(100L, "Write tests", false, 7L));

        mockMvc.perform(post("/api/projects/7/tasks")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content("""
                                {"title": "Write tests"}
                                """))
                .andExpect(status().isCreated())
                .andExpect(header().string("Location", endsWith("/api/tasks/100")))
                .andExpect(content().contentTypeCompatibleWith(MediaType.APPLICATION_JSON))
                .andExpect(jsonPath("$.id").value(100))
                .andExpect(jsonPath("$.title").value("Write tests"))
                .andExpect(jsonPath("$.done").value(false))
                .andExpect(jsonPath("$.projectId").value(7));
    }

    @Test
    void createRejectsABlankTitleWith400AndNeverCallsTheService() throws Exception {
        mockMvc.perform(post("/api/projects/7/tasks")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content("""
                                {"title": "   "}
                                """))
                .andExpect(status().isBadRequest());

        verifyNoInteractions(taskService);
    }

    @Test
    void createForAnUnknownProjectReturns404() throws Exception {
        when(taskService.create(eq(42L), any(CreateTaskRequest.class)))
                .thenThrow(new NotFoundException("Project 42 not found"));

        mockMvc.perform(post("/api/projects/42/tasks")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content("""
                                {"title": "Write tests"}
                                """))
                .andExpect(status().isNotFound())
                .andExpect(jsonPath("$.detail").value("Project 42 not found"));
    }

    @Test
    void getReturnsTheTaskWith200() throws Exception {
        when(taskService.get(100L)).thenReturn(new TaskResponse(100L, "Write tests", true, 7L));

        mockMvc.perform(get("/api/tasks/100"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.id").value(100))
                .andExpect(jsonPath("$.title").value("Write tests"))
                .andExpect(jsonPath("$.done").value(true));
    }

    @Test
    void getForAnUnknownTaskReturns404AsProblemDetail() throws Exception {
        when(taskService.get(99L)).thenThrow(new NotFoundException("Task 99 not found"));

        mockMvc.perform(get("/api/tasks/99"))
                .andExpect(status().isNotFound())
                .andExpect(content().contentTypeCompatibleWith(PROBLEM_JSON))
                .andExpect(jsonPath("$.status").value(404))
                .andExpect(jsonPath("$.detail").value("Task 99 not found"));
    }
}
