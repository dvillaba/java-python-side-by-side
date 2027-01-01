"""Tests for exercise 1: POST /tasks."""

import pytest


def test_create_returns_201_and_the_stored_task(client):
    response = client.post("/tasks", json={"title": "Write tests", "priority": 2})

    assert response.status_code == 201
    assert response.json() == {"id": 1, "title": "Write tests", "priority": 2, "done": False}


def test_priority_is_optional_and_defaults_to_3(client):
    response = client.post("/tasks", json={"title": "Write tests"})

    assert response.status_code == 201
    assert response.json()["priority"] == 3


def test_the_task_is_stored_in_the_injected_repository(client, repository):
    first = client.post("/tasks", json={"title": "First"}).json()
    second = client.post("/tasks", json={"title": "Second"}).json()

    assert (first["id"], second["id"]) == (1, 2)
    assert [task.title for task in repository.all()] == ["First", "Second"]


def test_the_client_cannot_choose_id_or_done(client):
    response = client.post("/tasks", json={"title": "Sneaky", "id": 99, "done": True})

    assert response.status_code == 201
    assert response.json() == {"id": 1, "title": "Sneaky", "priority": 3, "done": False}


@pytest.mark.parametrize(
    "payload",
    [
        {},                                   # title is required
        {"priority": 2},
        {"title": ""},                        # too short
        {"title": "x" * 101},                 # too long
        {"title": "Valid", "priority": 0},    # below the range
        {"title": "Valid", "priority": 6},    # above the range
        {"title": "Valid", "priority": "high"},
    ],
)
def test_an_invalid_body_is_rejected_with_422_and_nothing_is_stored(client, repository, payload):
    response = client.post("/tasks", json=payload)

    assert response.status_code == 422
    assert repository.all() == []


def test_the_error_body_says_which_field_is_wrong(client):
    response = client.post("/tasks", json={"title": "Valid", "priority": 6})

    errors = response.json()["detail"]
    assert [error["loc"] for error in errors] == [["body", "priority"]]


def test_the_longest_allowed_title_is_accepted(client):
    response = client.post("/tasks", json={"title": "x" * 100, "priority": 5})

    assert response.status_code == 201
