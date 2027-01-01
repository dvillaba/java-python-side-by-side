package ch05;

import static org.assertj.core.api.Assertions.assertThat;

import java.util.List;
import org.hibernate.Hibernate;
import org.hibernate.SessionFactory;
import org.hibernate.stat.Statistics;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.data.jpa.test.autoconfigure.DataJpaTest;
import org.springframework.boot.jpa.test.autoconfigure.TestEntityManager;

/**
 * A JPA slice test: Spring starts only the entities, the repositories and an in-memory H2
 * database. Each test runs in a transaction that is rolled back at the end.
 *
 * <p>To watch the SQL, change {@code showSql} to {@code true} and run the test again.
 */
@DataJpaTest(showSql = false, properties = "spring.jpa.properties.hibernate.generate_statistics=true")
class ProjectRepositoryTest {

    @Autowired
    TestEntityManager entityManager;

    @Autowired
    ProjectRepository projectRepository;

    @Autowired
    TaskRepository taskRepository;

    Statistics statistics;

    @BeforeEach
    void insertThreeProjects() {
        Project alpha = new Project("Alpha");
        alpha.addTask(new Task("Design"));
        alpha.addTask(new Task("Build"));
        Project beta = new Project("Beta");
        beta.addTask(new Task("Plan"));
        Project gamma = new Project("Gamma"); // no tasks
        entityManager.persist(alpha);
        entityManager.persist(beta);
        entityManager.persist(gamma);

        // Write the INSERTs and empty the persistence context. Without clear() the next query
        // would return the objects created above from the first-level cache, already complete.
        entityManager.flush();
        entityManager.clear();

        statistics = entityManager.getEntityManager().getEntityManagerFactory()
                .unwrap(SessionFactory.class).getStatistics();
        statistics.clear();
    }

    @Test
    void findAllWithTasksLoadsEverythingInOneSelect() {
        List<Project> projects = projectRepository.findAllWithTasks();

        assertThat(projects).extracting(Project::getName).containsExactly("Alpha", "Beta", "Gamma");
        assertThat(projects)
                .as("tasks must be loaded by the query, not later one project at a time")
                .allMatch(project -> Hibernate.isInitialized(project.getTasks()));

        // Reading the tasks must not go back to the database.
        assertThat(projects.get(0).getTasks()).extracting(Task::getTitle)
                .containsExactlyInAnyOrder("Design", "Build");
        assertThat(projects.get(1).getTasks()).extracting(Task::getTitle).containsExactly("Plan");
        assertThat(projects.get(2).getTasks()).isEmpty();
        assertThat(statistics.getPrepareStatementCount())
                .as("number of SQL statements sent to the database")
                .isEqualTo(1);
    }

    @Test
    void derivedQueryFindsATitleIgnoringCase() {
        Long alphaId = projectRepository.findAllWithTasks().get(0).getId();

        assertThat(taskRepository.existsByProjectIdAndTitleIgnoreCase(alphaId, "DESIGN")).isTrue();
        assertThat(taskRepository.existsByProjectIdAndTitleIgnoreCase(alphaId, "Plan")).isFalse();
    }
}
