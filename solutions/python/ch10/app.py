"""Solution: the Tasks API.

Interview points: the input model does the validation, the status codes are explicit,
"not found" is an HTTPException and not a 200 with an error body, and the repository
arrives through Depends so that tests can replace it.
"""

from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, status

from ch10.models import Task, TaskCreate
from ch10.repository import TaskRepository

app = FastAPI(title="Tasks API")

_repository = TaskRepository()


def get_repository() -> TaskRepository:
    """Dependency: the repository of the running application.

    Tests replace it with ``app.dependency_overrides[get_repository] = ...``.
    """
    return _repository


RepositoryDep = Annotated[TaskRepository, Depends(get_repository)]


# The endpoints are plain `def`: FastAPI runs them in a thread pool, so blocking code
# (a synchronous database driver, for example) would not block the event loop.
# Use `async def` only when everything the endpoint calls is awaited.


@app.post("/tasks", response_model=Task, status_code=status.HTTP_201_CREATED)
def create_task(data: TaskCreate, repository: RepositoryDep) -> Task:
    # A Pydantic model parameter is read from the JSON body. Invalid input never gets here:
    # FastAPI has already answered 422 with the list of errors.
    return repository.add(data)


@app.get("/tasks/{task_id}", response_model=Task)
def get_task(task_id: int, repository: RepositoryDep) -> Task:
    # `task_id: int` converts and validates the path parameter: /tasks/abc is a 422.
    task = repository.get(task_id)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return task


@app.get("/tasks", response_model=list[Task])
def list_tasks(repository: RepositoryDep, done: bool | None = None) -> list[Task]:
    # A parameter that is not in the path and is not a model is a query parameter.
    # The default None makes it optional; `is None` matters because False is a valid filter.
    tasks = repository.all()
    if done is None:
        return tasks
    return [task for task in tasks if task.done == done]
