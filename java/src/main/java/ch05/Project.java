package ch05;

import jakarta.persistence.CascadeType;
import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.Id;
import jakarta.persistence.OneToMany;
import java.util.ArrayList;
import java.util.List;

/** A project owns its tasks. Provided: you do not need to change this class. */
@Entity
public class Project {

    @Id
    @GeneratedValue
    private Long id;

    @Column(nullable = false)
    private String name;

    // Collections are LAZY by default: the tasks are loaded on first access, with one more SELECT.
    // mappedBy: the foreign key lives in Task.project, which is the owning side.
    @OneToMany(mappedBy = "project", cascade = CascadeType.ALL, orphanRemoval = true)
    private List<Task> tasks = new ArrayList<>();

    /** JPA needs a no-argument constructor; protected keeps it out of application code. */
    protected Project() {
    }

    public Project(String name) {
        this.name = name;
    }

    /** Keeps both sides of the relationship in sync. */
    public void addTask(Task task) {
        tasks.add(task);
        task.setProject(this);
    }

    public Long getId() {
        return id;
    }

    public String getName() {
        return name;
    }

    public List<Task> getTasks() {
        return tasks;
    }
}
