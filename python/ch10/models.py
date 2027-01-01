"""Pydantic models: the contract of the API."""

from pydantic import BaseModel, Field  # noqa: F401  (you will need Field)


class TaskCreate(BaseModel):
    """What the client sends to create a task.

    Part of exercise 1: add the validation rules.

    - ``title`` must have 1 to 100 characters.
    - ``priority`` must be 1 to 5. It is optional and defaults to 3.
    """

    # TODO: add the constraints with Field(...)
    title: str
    priority: int = 3


class Task(BaseModel):
    """What the API returns."""

    id: int
    title: str
    priority: int
    done: bool = False
