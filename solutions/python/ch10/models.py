"""Pydantic models: the contract of the API."""

from pydantic import BaseModel, Field


class TaskCreate(BaseModel):
    """What the client sends to create a task.

    There is no ``id`` and no ``done`` here on purpose: the server decides those.
    A separate input model is how you stop clients from setting fields they must not set.
    """

    # Field(...) constraints are checked by Pydantic before the endpoint runs;
    # a violation becomes a 422 response without any code in the endpoint.
    title: str = Field(min_length=1, max_length=100)
    priority: int = Field(default=3, ge=1, le=5)


class Task(BaseModel):
    """What the API returns."""

    id: int
    title: str
    priority: int
    done: bool = False
