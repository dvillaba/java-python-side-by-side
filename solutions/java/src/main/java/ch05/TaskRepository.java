package ch05;

import org.springframework.data.jpa.repository.JpaRepository;

/** Provided. Spring Data generates the implementation at startup. */
public interface TaskRepository extends JpaRepository<Task, Long> {

    /**
     * A derived query: Spring Data builds the JPQL from the method name
     * ({@code project.id = ?1 and lower(title) = lower(?2)}).
     */
    boolean existsByProjectIdAndTitleIgnoreCase(Long projectId, String title);
}
