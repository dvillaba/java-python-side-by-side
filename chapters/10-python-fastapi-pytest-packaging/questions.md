# Interview questions · FastAPI, pytest and packaging

Cover the answer, say yours aloud, then compare. A good answer is two or three sentences plus one example. The "Follow-up" lines are what interviewers usually ask next.

### 1. What is a virtual environment and why do you use one?

It is an isolated folder with its own Python interpreter and installed packages. Each project gets its own, so projects can depend on different versions of the same library and nothing is installed into the system Python. I create it with `python -m venv .venv`, or let a tool such as uv or Poetry manage it.

### 2. `requirements.txt` or `pyproject.toml`? And what is a lock file?

`requirements.txt` is a list of packages for `pip install -r`. `pyproject.toml` is the standard project file: metadata, dependencies and tool configuration in one place. A lock file is generated from it and records the exact version and hash of every direct and indirect dependency, so the build is the same on every machine. I declare ranges in `pyproject.toml` and commit the lock file.

**Follow-up:** What is wrong with unpinned requirements? A new release of any indirect dependency can break a build that nobody changed.

### 3. What is the difference between a module and a package, and what does `if __name__ == "__main__":` do?

A module is a single `.py` file; a package is a folder of modules. When a file is run directly its `__name__` is `"__main__"`, and when it is imported it is the module's name. The guard lets a file work both as a script and as an importable module without running the script part on import.

### 4. How do you get a circular import, and how do you fix it?

Module A imports B at the top, and B imports A. The second import receives a module whose top-level code has not finished, so the name is missing and Python reports a "partially initialized module". I fix the design first: move the shared code into a third module. If that is not possible, I import inside the function that needs it, or under `if TYPE_CHECKING:` when it is only for type hints.

### 5. What is the difference between WSGI and ASGI?

WSGI is the synchronous interface between a web server and a Python application: the server calls the application once per request and waits for the result. ASGI is the asynchronous version, where the application is a coroutine, so one process can serve many slow connections and WebSockets. Flask and classic Django are WSGI; FastAPI runs on ASGI with a server such as uvicorn.

### 6. Django, Flask or FastAPI?

Django is full-stack: ORM, migrations, admin and authentication are included, so it suits a classic database-backed application. Flask is a small core where I choose every other part. FastAPI is built for APIs: type hints drive validation with Pydantic, the OpenAPI documentation is generated, and it is asynchronous. For a new JSON service I would pick FastAPI.

### 7. How does FastAPI validate a request?

From the type hints of the endpoint function. A parameter that appears in the path is a path parameter, a Pydantic model is the JSON body, and other simple parameters are query parameters. FastAPI converts and validates them with Pydantic before calling my function. If anything is invalid the client gets a 422 with a list of errors, and my code does not run.

**Follow-up:** How do you add a rule such as "1 to 100 characters"? `Field(min_length=1, max_length=100)` in the model, or `Query(ge=1, le=100)` for a query parameter.

### 8. What is `response_model` for?

It declares the shape of the response. FastAPI validates and filters what I return, so only the declared fields are sent, and it documents the response in OpenAPI. Its most important use is security: with an output model that has no password field, the hash cannot leak even if my function returns the whole database object.

### 9. How does dependency injection work in FastAPI?

An endpoint declares a parameter as `Annotated[Type, Depends(provider)]`. For each request FastAPI calls the provider and passes its result in; providers can depend on other providers and can `yield` to clean up afterwards. I use it for database sessions, the current user and configuration. In tests I replace a provider through `app.dependency_overrides`.

**Follow-up:** How does that compare with Spring? The idea is the same, but Spring wires singletons once at start-up from the container, and FastAPI resolves function dependencies per request.

### 10. When do you write `async def` and when `def` for an endpoint?

`async def` runs on the event loop, so I use it only when everything slow inside is awaited, for example with an async HTTP client or database driver. A plain `def` endpoint is executed in a thread pool, so it is the safe choice with blocking libraries. The bug to avoid is a blocking call inside `async def`: it freezes every other request.

### 11. What are pytest fixtures, and what is fixture scope?

A fixture is a function that prepares something a test needs; the test asks for it by naming it as a parameter. With `yield` the fixture can also clean up. The scope (function, class, module, package or session) says how often it is created. The default is once per test, which keeps tests independent; I widen it only for expensive resources.

**Follow-up:** Where do shared fixtures go? In `conftest.py`; pytest finds it without an import.

### 12. How do you test the same logic with many inputs, and how do you test an exception?

`@pytest.mark.parametrize` runs one test function once per row of arguments and reports each case separately. For exceptions I use `with pytest.raises(ValueError, match="...")`, which fails if nothing is raised or if the type is different.

### 13. How do you mock an external call? Where do you patch?

I prefer to inject the collaborator and pass a fake in the test. When I must patch, I use `unittest.mock.patch` or `monkeypatch.setattr` on the name **where it is looked up**. If `pricing.py` does `from rates import fetch_rate`, I patch `pricing.fetch_rate`, because patching `rates.fetch_rate` does not change the reference that `pricing` already holds.

**Follow-up:** What is the risk with `Mock`? It accepts any attribute and any arguments, so a test can pass against an API that does not exist. `autospec=True` makes the mock follow the real signature.

### 14. How do you test a FastAPI endpoint?

With `TestClient(app)`, which calls the application in-process without a server. I override dependencies such as the repository or the current user with `app.dependency_overrides`, send a request, and assert on the status code and the JSON. I test the error paths too: 404, 422, and unauthorised access.

### 15. What is the N+1 problem in an ORM such as SQLAlchemy?

One query loads N parent rows, and then touching a lazy relationship on each of them runs one more query per row. It is invisible in the code and slow in production. In SQLAlchemy I ask for eager loading in the query with `selectinload` or `joinedload`, and I check the SQL log to confirm the number of queries.
