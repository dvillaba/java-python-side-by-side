"""Tests for exercise 3: GET /tasks with an optional ?done= filter."""

import pytest

from ch10.models import TaskCreate


@pytest.fixture
def three_tasks(repository):
    """Three tasks; the second one is done. A fixture can build on another fixture."""
    for title in ("Plan", "Build", "Ship"):
        repository.add(TaskCreate(title=title))
    repository.complete(2)


def titles(response) -> list[str]:
    return [task["title"] for task in response.json()]


def test_an_empty_repository_gives_an_empty_list(client):
    response = client.get("/tasks")

    assert response.status_code == 200
    assert response.json() == []


def test_without_a_filter_returns_every_task_in_creation_order(client, three_tasks):
    response = client.get("/tasks")

    assert response.status_code == 200
    assert titles(response) == ["Plan", "Build", "Ship"]
    assert response.json()[1] == {"id": 2, "title": "Build", "priority": 3, "done": True}


@pytest.mark.parametrize(
    ("query", "expected"),
    [
        ("done=true", ["Build"]),
        ("done=false", ["Plan", "Ship"]),
    ],
)
def test_the_done_filter(client, three_tasks, query, expected):
    response = client.get(f"/tasks?{query}")

    assert response.status_code == 200
    assert titles(response) == expected


def test_a_filter_value_that_is_not_a_boolean_is_422(client, three_tasks):
    response = client.get("/tasks", params={"done": "maybe"})

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["query", "done"]
