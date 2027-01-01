package ch05;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.FetchType;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.Id;
import jakarta.persistence.ManyToOne;
import jakarta.persistence.Version;

/** A task inside a project. Provided: you do not need to change this class. */
@Entity
public class Task {

    @Id
    @GeneratedValue
    private Long id;

    @Column(nullable = false, length = 100)
    private String title;

    private boolean done;

    // Optimistic locking: Hibernate adds "where version = ?" to every UPDATE and increments it.
    @Version
    private long version;

    // @ManyToOne is EAGER by default. LAZY is the usual choice: load the project only when needed.
    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    private Project project;

    protected Task() {
    }

    public Task(String title) {
        this.title = title;
    }

    public void markDone() {
        this.done = true;
    }

    void setProject(Project project) {
        this.project = project;
    }

    public Long getId() {
        return id;
    }

    public String getTitle() {
        return title;
    }

    public boolean isDone() {
        return done;
    }

    public Project getProject() {
        return project;
    }
}
