"""An in-memory repository. In a real service this class would talk to a database."""

from ch10.models import Task, TaskCreate


class TaskRepository:
    def __init__(self) -> None:
        self._tasks: dict[int, Task] = {}
        self._next_id = 1

    def add(self, data: TaskCreate) -> Task:
        """Stores a new task and returns it with its generated id."""
        task = Task(id=self._next_id, title=data.title, priority=data.priority)
        self._tasks[task.id] = task
        self._next_id += 1
        return task

    def get(self, task_id: int) -> Task | None:
        """Returns the task, or None when the id is unknown."""
        return self._tasks.get(task_id)

    def all(self) -> list[Task]:
        """Returns every task, in creation order."""
        return list(self._tasks.values())

    def complete(self, task_id: int) -> None:
        """Marks an existing task as done."""
        self._tasks[task_id] = self._tasks[task_id].model_copy(update={"done": True})
