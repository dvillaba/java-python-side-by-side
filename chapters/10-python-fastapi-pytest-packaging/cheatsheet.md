# Cheatsheet · FastAPI, pytest and packaging

## Environments and dependencies

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pip freeze                       # exact versions of everything installed
```

| File | Role |
|---|---|
| `requirements.txt` | List for `pip install -r`; pin versions or it is not reproducible |
| `pyproject.toml` | Project metadata, dependencies, build backend, tool settings |
| Lock file (`uv.lock`, `poetry.lock`, `pylock.toml`) | Exact versions and hashes of all dependencies; generated; committed |

uv: `uv add pkg`, `uv sync`, `uv run pytest`.

## Imports

- Module = file. Package = folder (with `__init__.py`).
- Absolute: `from shop.pricing import price_in`. Relative: `from .pricing import price_in`.
- Run a module inside a package: `python -m shop.script`.
- `if __name__ == "__main__":` runs only when the file is executed, not imported.
- Circular import: move shared code to a third module, or import inside the function, or `if TYPE_CHECKING:` for hints.

## Web stack

| | Django | Flask | FastAPI |
|---|---|---|---|
| Style | Full-stack | Micro | API-first |
| Interface | WSGI or ASGI | WSGI | ASGI |
| Built in | ORM, admin, auth | Routing | Validation, DI, OpenAPI |

WSGI: synchronous. ASGI: async, WebSockets. Server: `uvicorn main:app`.

## FastAPI

```python
Repo = Annotated[BookRepository, Depends(get_repository)]

@app.post("/books", response_model=BookOut, status_code=status.HTTP_201_CREATED)
def create_book(book: BookIn, repo: Repo):
    return repo.add(book)

@app.get("/books/{book_id}", response_model=BookOut)
def get_book(book_id: int, repo: Repo):
    book = repo.get(book_id)
    if book is None:
        raise HTTPException(status_code=404, detail="Book not found")
    return book

@app.get("/books")
def list_books(repo: Repo, year: int | None = None,
               limit: Annotated[int, Query(ge=1, le=100)] = 20) -> list[BookOut]: ...
```

| Parameter | Where it comes from |
|---|---|
| Name appears in the path | Path |
| Pydantic model | JSON body |
| Other simple types | Query string |
| `Annotated[T, Depends(f)]` | Result of calling `f` |

| Situation | Status |
|---|---|
| Created | 201 (set `status_code`) |
| Invalid path, query or body | 422 (automatic) |
| Not found | 404 (`raise HTTPException`) |
| Return value does not fit `response_model` | 500 |

- Input model without server fields (`id`); output model without secrets.
- `def` endpoint: thread pool. `async def` endpoint: event loop, never block.
- Docs: `/docs`, `/redoc`, `/openapi.json`.
- Pydantic v2: `Field(min_length=1, ge=1)`, `model_dump()`, `model_validate()`, `@field_validator`.

## pytest

```python
@pytest.fixture                       # scope="function" | "class" | "module" | "package" | "session"
def repo():
    repo = Repo()
    yield repo                        # tear-down after yield
    repo.close()

@pytest.mark.parametrize(("value", "expected"), [(1, 2), (2, 4)])
def test_double(value, expected):
    assert double(value) == expected

def test_error():
    with pytest.raises(ValueError, match="negative"):
        price(-1)

def test_env(monkeypatch):
    monkeypatch.setenv("TIMEOUT", "5")
    monkeypatch.setattr(module, "now", lambda: FIXED)
```

- Discovery: `test_*.py` / `*_test.py`, `test_*` functions, `Test*` classes.
- Shared fixtures: `conftest.py`. Built in: `tmp_path`, `capsys`, `caplog`, `monkeypatch`.
- Floats: `pytest.approx(0.3)`.
- Useful flags: `-k name`, `-x` (stop at first failure), `-q`, `--lf` (last failed).

## Mocks

```python
m = Mock()
m.charge.return_value = "tx-1"
m.charge.side_effect = TimeoutError("down")
m.charge.assert_called_once_with(100)

with patch("shop.pricing.fetch_rate", autospec=True) as fetch_rate: ...
```

- Patch where the name is **used** (`shop.pricing.fetch_rate`), not where it is defined.
- `assert_called_once` without `()` checks nothing.
- `autospec=True` keeps the real signature.

## Testing FastAPI

```python
@pytest.fixture
def client():
    app.dependency_overrides[get_repository] = lambda: FakeRepository()
    yield TestClient(app)
    app.dependency_overrides.clear()

def test_create(client):
    response = client.post("/books", json={"title": "Dune", "year": 1965})
    assert response.status_code == 201
```

## Also asked

- SQLAlchemy 2.0 N+1: `select(Order).options(selectinload(Order.items))` or `joinedload`.
- Logging: `logger = logging.getLogger(__name__)`; `logger.info("Order %s", id)`; `logger.exception(...)` inside `except`; configure once at start-up.
