"""Tests for exercise 2: GET /tasks/{task_id}."""

import pytest

from ch10.models import TaskCreate


def test_returns_the_task(client, repository):
    repository.add(TaskCreate(title="First"))
    repository.add(TaskCreate(title="Second", priority=5))

    response = client.get("/tasks/2")

    assert response.status_code == 200
    assert response.json() == {"id": 2, "title": "Second", "priority": 5, "done": False}


@pytest.mark.parametrize("task_id", [0, 2, 999])
def test_unknown_id_is_404_with_a_detail_message(client, repository, task_id):
    repository.add(TaskCreate(title="The only task"))

    response = client.get(f"/tasks/{task_id}")

    assert response.status_code == 404
    assert response.json() == {"detail": "Task not found"}


def test_an_id_that_is_not_an_integer_is_422(client):
    response = client.get("/tasks/abc")

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["path", "task_id"]
