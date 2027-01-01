"""Fixtures shared by the chapter 10 tests. pytest finds conftest.py by itself.

Read this file: it is the standard way to test a FastAPI application.
"""

import pytest
from fastapi.testclient import TestClient

from ch10.app import app, get_repository
from ch10.repository import TaskRepository


@pytest.fixture
def repository() -> TaskRepository:
    """A new, empty repository for every test, so tests cannot affect each other."""
    return TaskRepository()


@pytest.fixture
def client(repository: TaskRepository):
    """A test client whose requests use the repository above instead of the real one."""
    app.dependency_overrides[get_repository] = lambda: repository
    yield TestClient(app)
    app.dependency_overrides.clear()  # runs after the test, also when it fails
