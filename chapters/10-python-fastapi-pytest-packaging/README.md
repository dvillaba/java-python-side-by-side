# 10 · FastAPI, pytest and packaging

**Time: 1 h** · theory 25 min · questions 10 min · AI review 5 min · practice 20 min

Chapters 06 to 09 were about the language. This one is about the job: almost every Python backend posting names FastAPI (or Flask or Django) and pytest, and the first practical task in many interviews is "add an endpoint and test it". Interviewers also use small questions about virtual environments and imports to see whether you have worked in a real Python project or only in notebooks.

## What you should be able to do after this chapter

- Explain virtual environments, `requirements.txt`, `pyproject.toml` and lock files.
- Explain modules, packages, absolute and relative imports, and how to break a circular import.
- Say what WSGI and ASGI are and compare Django, Flask and FastAPI in one sentence each.
- Write a FastAPI endpoint with validation, correct status codes and an injected dependency.
- Explain what FastAPI does with `def` and with `async def` endpoints.
- Write pytest tests with fixtures, `parametrize`, `pytest.raises`, `monkeypatch` and mocks, and test an API with `TestClient`.

## 1. Environments and dependencies

A **virtual environment** is a folder with its own Python and its own installed packages, so two projects can use different versions of the same library.

```bash
python3 -m venv .venv            # create
source .venv/bin/activate        # use it in this shell (Windows: .venv\Scripts\activate)
pip install -r requirements.txt  # install what the project needs
```

| File | What it is |
|---|---|
| `requirements.txt` | A plain list for `pip install -r`. No project metadata. It is reproducible only if every version is pinned (`fastapi==0.115.0`), including indirect dependencies |
| `pyproject.toml` | The standard project file: name, version, Python version and dependencies in `[project]`, the build backend in `[build-system]`, tool settings in `[tool.pytest.ini_options]` and similar |
| Lock file | Generated, never edited by hand: the exact version and hash of every direct and indirect dependency, so every machine installs the same thing. Examples: `uv.lock`, `poetry.lock`, and the standard `pylock.toml` format (PEP 751) |

The answer interviewers want: "`pyproject.toml` says what I need (`fastapi>=0.115`), the lock file says exactly what I got, and both are committed."

**uv** is a fast package and project manager written in Rust that replaces `pip`, `venv`, `pip-tools` and more. `uv add fastapi` updates `pyproject.toml` and `uv.lock`, and `uv run pytest` runs a command inside the project environment.

## 2. Modules, packages and imports

A **module** is one `.py` file. A **package** is a folder of modules, normally with an `__init__.py`. `import` runs the module's top-level code **once** and caches the module in `sys.modules`.

```python
from shop.pricing import price_in   # absolute: from the top-level package; the default choice
from .pricing import price_in       # relative: "from this package"; only works inside a package
```

A relative import in a file that you run directly (`python shop/script.py`) fails with `ImportError: attempted relative import with no known parent package`. Run it as a module instead: `python -m shop.script`.

**`if __name__ == "__main__":`** is true only when the file is the program that was started, not when another module imports it. Put script code such as `main()` under it, so that importing the module has no side effects.

**Circular imports.** `orders.py` imports `customers.py`, which imports `orders.py`. The second import finds a module that has not finished running: `ImportError: cannot import name 'Order' from partially initialized module 'shop.orders' (most likely due to a circular import)`. Fixes, best first: move the shared code to a third module that both import; import inside the function that needs it; for type hints only, import under `if TYPE_CHECKING:`.

## 3. WSGI, ASGI and the three frameworks

**WSGI** is the classic interface between a Python web server and an application: one synchronous call per request. **ASGI** is its asynchronous successor: the application is a coroutine, so one process can hold many open connections, and WebSockets are possible. **uvicorn** is the usual ASGI server: `uvicorn main:app --reload` in development, several worker processes in production.

| | Django | Flask | FastAPI |
|---|---|---|---|
| Style | Full-stack, "batteries included" | Microframework | API framework |
| Comes with | ORM, migrations, admin, auth, templates | Routing and templates; the rest is extensions | Validation with Pydantic, dependency injection, OpenAPI docs |
| Interface | WSGI or ASGI | WSGI | ASGI |
| Choose it for | A classic web application with a database and an admin site | A small service where you pick every part | JSON APIs and microservices, async I/O |

## 4. FastAPI in one example

```python
from typing import Annotated
from fastapi import Depends, FastAPI, HTTPException, Query, status
from pydantic import BaseModel, Field

app = FastAPI()

class BookIn(BaseModel):                       # what the client may send
    title: str = Field(min_length=1, max_length=200)
    year: int = Field(ge=1450)
    internal_note: str = ""

class BookOut(BaseModel):                      # what the client may see
    id: int
    title: str
    year: int

repository = BookRepository()                  # your storage class: add, get, search

def get_repository() -> BookRepository:        # a dependency is just a callable
    return repository

Repo = Annotated[BookRepository, Depends(get_repository)]

@app.post("/books", response_model=BookOut, status_code=status.HTTP_201_CREATED)
def create_book(book: BookIn, repo: Repo):     # a model parameter = the JSON body
    return repo.add(book)                      # response_model drops internal_note

@app.get("/books/{book_id}", response_model=BookOut)
def get_book(book_id: int, repo: Repo):        # named in the path = path parameter
    book = repo.get(book_id)
    if book is None:
        raise HTTPException(status_code=404, detail="Book not found")
    return book

@app.get("/books", response_model=list[BookOut])
def list_books(
    repo: Repo,
    year: int | None = None,                   # anything else = query parameter: /books?year=1965
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
):
    return repo.search(year=year, limit=limit)
```

- **Type hints are the contract.** FastAPI reads them to parse, convert and validate. `/books/abc`, `?limit=0` and a body with an empty title are all answered with **422** and a JSON list of errors before your function runs.
- **Status codes are explicit.** The default is 200. Set 201 for a create, and raise `HTTPException` for 404 and similar. Never return `{"error": ...}` with status 200.
- **Separate input and output models.** `BookIn` has no `id`, so the client cannot choose it. `response_model=BookOut` filters the response, so a field such as `internal_note` or a password hash cannot leak. A return value that does not fit the response model is a 500: the bug is yours, not the client's.
- **`Depends` is dependency injection.** FastAPI calls `get_repository` for each request and passes the result in. Use it for database sessions, the current user and settings. A dependency with `yield` can clean up when the request is over, for example close the session. Tests can replace any dependency (section 7).
- **Documentation is generated.** `/docs` (Swagger UI), `/redoc` and `/openapi.json` come from the same type hints.

Pydantic is at version 2. The v1 names that assistants still produce are deprecated: use `model_dump()` (not `.dict()`), `model_validate()` (not `.parse_obj()`), `@field_validator` (not `@validator`).

## 5. `def` or `async def` endpoints

- An **`async def`** endpoint runs on the event loop. It must never block: everything slow inside it must be awaited.
- A plain **`def`** endpoint is run by FastAPI in a **thread pool**, so blocking code does not stop the loop.

The trap from [chapter 09](../09-python-concurrency-gil-asyncio/README.md) in its most common form: `requests.get(url)` inside an `async def` endpoint. It blocks the event loop, so every other request waits.

Rule: if the libraries you call are synchronous (`requests`, a classic database driver), write `def`. If they are async (`httpx.AsyncClient`, an async driver), write `async def` and `await` them. Dependencies follow the same rule.

## 6. pytest

pytest collects files named `test_*.py` or `*_test.py`, functions named `test_*` and methods of classes named `Test*`. A test is a function with a plain `assert`; on failure pytest shows the values (`assert (3 + 1) == 5`).

```python
import pytest

@pytest.fixture
def repository():                    # set-up; the test receives the return value by name
    repo = BookRepository()
    yield repo                       # code after yield is tear-down, and runs even if the test fails
    repo.close()

@pytest.mark.parametrize(("a", "b", "expected"), [(6, 3, 2), (1, 4, 0.25), (-9, 3, -3)])
def test_divide(a, b, expected):     # one test per row, each reported separately
    assert divide(a, b) == expected

def test_divide_by_zero():
    with pytest.raises(ZeroDivisionError, match="division by zero"):
        divide(1, 0)

def test_timeout_comes_from_the_environment(monkeypatch):
    monkeypatch.setenv("TIMEOUT", "5")           # undone automatically after the test
    assert read_timeout() == 5
```

- **Fixtures** replace `setUp`/`tearDown`. A fixture can use other fixtures. Shared ones live in `conftest.py`, which pytest loads without an import.
- **Scope** says how often a fixture is created: `function` (default), `class`, `module`, `package`, `session`. Use a wider scope for expensive things such as a database container, and keep the data per test.
- **`monkeypatch`** replaces an attribute, dictionary item or environment variable for one test: `monkeypatch.setattr(module, "name", fake)`.
- Other built-in fixtures worth naming: `tmp_path`, `capsys`, `caplog`. Compare floats with `pytest.approx`.

### Mocks and where to patch

```python
from unittest.mock import Mock, patch

gateway = Mock()
gateway.charge.return_value = "tx-1"                      # or .side_effect = TimeoutError("down")
assert gateway.charge(100) == "tx-1"
gateway.charge.assert_called_once_with(100)

with patch("shop.pricing.fetch_rate", autospec=True) as fetch_rate:   # the name as shop.pricing sees it
    fetch_rate.return_value = 1.1
    assert price_in("USD", 100) == 110.0
```

**Patch where the name is looked up, not where it is defined.** If `shop/pricing.py` says `from shop.rates import fetch_rate`, then `patch("shop.rates.fetch_rate")` changes nothing for `pricing`: it already holds its own reference. Two more traps: a `Mock` accepts any call, so use `autospec=True` to keep the real signature; and `mock.assert_called_once` without parentheses checks nothing.

Prefer a hand-written fake passed in through a parameter or `Depends` to a patch. It survives refactoring.

## 7. Testing a FastAPI application

```python
from fastapi.testclient import TestClient

def test_unknown_book_is_404():
    app.dependency_overrides[get_repository] = lambda: BookRepository()   # an empty fake
    client = TestClient(app)                   # calls the app in-process: no server, no network

    response = client.get("/books/1")

    assert response.status_code == 404
    assert response.json() == {"detail": "Book not found"}
    app.dependency_overrides.clear()           # better: do both steps in a fixture with yield
```

`TestClient` needs an HTTP client package: `httpx`, or its successor `httpx2` on recent Starlette versions, which warn when only `httpx` is installed. Both are in `requirements.txt`. Test functions stay plain `def`, even when the endpoints are `async def`. `app.dependency_overrides` is a dict from the real dependency to its replacement, and it is the reason to inject the repository instead of importing a global.

## 8. Two more things job postings name

**SQLAlchemy 2.0** is the usual ORM. You build queries with `select()` and run them through a `Session`. Relationships load lazily by default: a loop over 100 orders that touches `order.items` runs 1 + 100 queries. This is the N+1 problem, the same one as in JPA ([chapter 05](../05-java-spring-boot-jpa-testing/README.md)). The fix is eager loading in the query: `select(Order).options(selectinload(Order.items))` loads all the items with one extra `IN` query, and `joinedload` does it with a JOIN. [Chapter 13](../13-sql-rest-system-design/README.md) shows the SQL underneath.

**Logging, not `print`.**

```python
import logging
logger = logging.getLogger(__name__)           # one logger per module, named after it

logger.info("Order %s created", order_id)      # arguments are formatted only if the level is enabled
try:
    charge(order)
except PaymentError:
    logger.exception("Payment failed for order %s", order_id)   # ERROR level plus the traceback
    raise
```

Logs have levels (`DEBUG` < `INFO` < `WARNING` < `ERROR` < `CRITICAL`), timestamps and a destination that you change in one place. Configure logging once, at the entry point of the application; a library never configures it. Without any configuration only `WARNING` and above are shown.

## Spot the AI mistake

Open [ai-review.md](ai-review.md). Two snippets: a FastAPI endpoint and a pytest file. Both "work". Find the defects before you open the answers, and say your reasoning aloud.

## Practice (20 min)

Code is in [`python/ch10`](../../python/ch10), tests in [`python/tests/ch10`](../../python/tests/ch10). It is a small Tasks API. The models, the in-memory repository and the `get_repository` dependency are given; you finish the three endpoints in `app.py`.

1. **`POST /tasks`**: create a task, answer 201, and add the validation rules to `TaskCreate` in `models.py` so that bad input is a 422.
2. **`GET /tasks/{task_id}`**: return one task, or 404.
3. **`GET /tasks`**: list tasks with an optional `?done=` filter.

Read [`tests/ch10/conftest.py`](../../python/tests/ch10/conftest.py) first: its two fixtures show `TestClient` and `app.dependency_overrides`. Then run the tests from the `python` folder:

```bash
cd python
python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt   # once
pytest tests/ch10
```

They fail until you implement the `TODO`s. To check the reference solutions, run `SOLUTIONS=1 pytest tests/ch10`. They are in [`solutions/python/ch10`](../../solutions/python/ch10). Try for 20 minutes before you look.

## Summary

1. A virtual environment isolates a project's packages. `pyproject.toml` declares dependencies; a lock file pins exact versions for reproducible installs.
2. A module is a file, a package is a folder. Prefer absolute imports; `if __name__ == "__main__":` guards script code.
3. A circular import fails with "partially initialized module". Move shared code out or import inside the function.
4. WSGI is synchronous, ASGI is asynchronous. Django is full-stack, Flask is minimal, FastAPI is API-first on ASGI.
5. In FastAPI the type hints are the contract: path, query and body are parsed and validated, and invalid input is a 422.
6. Set status codes on purpose (201 for create) and raise `HTTPException` for errors. Use separate input and output models.
7. `Depends` injects dependencies, and `app.dependency_overrides` replaces them in tests with `TestClient`.
8. `def` endpoints run in a thread pool; `async def` endpoints run on the event loop and must not block.
9. pytest: plain `assert`, fixtures with `yield` and scopes, `parametrize`, `pytest.raises`, `monkeypatch`.
10. Patch where the name is looked up. Watch for N+1 queries with an ORM, and log with `logging`, not `print`.

Next: [11 · Java and Python side by side](../11-java-vs-python/README.md)
