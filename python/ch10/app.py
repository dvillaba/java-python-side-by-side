"""Exercises: finish the three endpoints of the Tasks API.

The application object, the dependency and the paths are given. For each endpoint you
decide the parameters (body, path, query, dependency), the status code and the body.
The repository is complete: read ch10/repository.py first.
"""

from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, status  # noqa: F401  (you will need them)

from ch10.models import Task, TaskCreate  # noqa: F401
from ch10.repository import TaskRepository

app = FastAPI(title="Tasks API")

_repository = TaskRepository()


def get_repository() -> TaskRepository:
    """Dependency: the repository of the running application.

    Tests replace it with ``app.dependency_overrides[get_repository] = ...``.
    """
    return _repository


# Use this type for a parameter to receive the repository: `repository: RepositoryDep`.
RepositoryDep = Annotated[TaskRepository, Depends(get_repository)]


@app.post("/tasks")
def create_task():
    """Exercise 1: create a task.

    - The JSON body is a ``TaskCreate``.
    - Store it with ``repository.add`` and return the stored ``Task``.
    - Success is **201 Created**, not 200.
    - An invalid body is answered with 422 by FastAPI. You write no code for that here,
      but you must add the rules to ``TaskCreate`` in models.py.
    """
    raise NotImplementedError("TODO")


@app.get("/tasks/{task_id}")
def get_task():
    """Exercise 2: return one task.

    - ``task_id`` is an integer path parameter. ``/tasks/abc`` must be a 422.
    - Unknown id: **404** with the body ``{"detail": "Task not found"}``.
    """
    raise NotImplementedError("TODO")


@app.get("/tasks")
def list_tasks():
    """Exercise 3: list tasks, with an optional filter.

    - ``GET /tasks`` returns every task in creation order.
    - ``GET /tasks?done=true`` returns only finished tasks, ``?done=false`` only open ones.
    - A value that is not a boolean (``?done=maybe``) must be a 422.
    """
    raise NotImplementedError("TODO")
