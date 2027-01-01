package ch05;

import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;

/** Solution 3: a query that avoids the N+1 problem. */
public interface ProjectRepository extends JpaRepository<Project, Long> {

    /**
     * Returns every project with its tasks already loaded, using a single SELECT.
     *
     * <p>JOIN FETCH loads the association in the same query. LEFT keeps projects without tasks.
     * Since Hibernate 6 the duplicate parent rows are removed for you, so DISTINCT is not needed.
     * An alternative with the same effect: {@code @EntityGraph(attributePaths = "tasks")} on a
     * plain {@code select p from Project p}.
     */
    @Query("select p from Project p left join fetch p.tasks order by p.name")
    List<Project> findAllWithTasks();
}
