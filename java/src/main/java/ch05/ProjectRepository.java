package ch05;

import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;

/** Exercise 3: a query that avoids the N+1 problem. */
public interface ProjectRepository extends JpaRepository<Project, Long> {

    /**
     * Returns every project with its tasks already loaded, ordered by project name.
     *
     * <ul>
     *   <li>Exactly one SELECT is sent to the database, however many projects there are.</li>
     *   <li>Projects without tasks are part of the result.</li>
     *   <li>Each project appears once.</li>
     * </ul>
     *
     * <p>The query below returns the right projects, but {@code Project.tasks} is lazy: code that
     * then reads the tasks of each project sends one more SELECT per project (1 + N queries).
     */
    // TODO: change this so that the tasks are loaded by the same SELECT
    @Query("select p from Project p order by p.name")
    List<Project> findAllWithTasks();
}
