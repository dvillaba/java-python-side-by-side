# Spot the AI mistake · FastAPI, pytest and packaging

Each snippet is the kind of code an AI assistant produces when asked for an endpoint or for tests. Both run, and the tests are green. Your job is the job you will have in an AI-assisted interview: read it, find what is wrong, explain the consequence, and say how you would fix it.

Set a timer for 5 minutes for both snippets. Write your findings down before you open the answer.

## Snippet 1 · "Add endpoints to register a user and to fetch a user by email. Reject disposable email addresses."

```python
import httpx
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()
users = {}


class User(BaseModel):
    email: str
    password: str
    is_admin: bool = False


@app.post("/users")
async def create_user(user: User):
    # reject disposable email addresses
    check = httpx.get(f"https://mailcheck.example.com/api/{user.email}")
    if check.json()["disposable"]:
        return {"error": "Disposable email addresses are not allowed"}
    users[user.email] = user
    return user


@app.get("/users/{email}")
async def get_user(email: str):
    try:
        return users[email]
    except KeyError:
        return {"error": "User not found"}
```

<details>
<summary>Answer</summary>

1. **The password leaves the server.** There is no output model, so both endpoints return the whole `User`, password included. It is also stored in plain text. Use a separate response model without the password, and store only a salted hash.
2. **The client can make itself an administrator.** `is_admin` is part of the input model, so `{"email": ..., "password": ..., "is_admin": true}` is accepted. Fields that the server decides must not be in the input model.
3. **Errors are returned with status 200.** "User not found" and "disposable email" come back as a normal success with an `error` key. Clients, monitoring and retries all look at the status code. Raise `HTTPException` with 404 and 422, and return 201 for a successful create.
4. **A blocking call inside `async def`.** `httpx.get` is the synchronous API. Inside an `async def` endpoint it blocks the event loop, so every other request waits for the mail-check service. Measured with a check that takes 0.2 s: three concurrent requests take 0.6 s, and 0.2 s once the endpoint is a plain `def`. Its result is also used without checking the HTTP status.
5. **Almost no validation.** An empty password and `"not an email"` are accepted, and the raw email is pasted into a URL path. Registering an existing email silently replaces that user (this should be 409).

Fix:

```python
class UserCreate(BaseModel):                  # input: no is_admin
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+$")
    password: str = Field(min_length=12)


class UserOut(BaseModel):                     # output: no password
    email: str
    is_admin: bool


@app.post("/users", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def create_user(data: UserCreate):            # plain def: the blocking call runs in the thread pool
    if data.email in users:
        raise HTTPException(status_code=409, detail="Email already registered")
    check = httpx.get("https://mailcheck.example.com/api/check", params={"email": data.email})
    check.raise_for_status()
    if check.json()["disposable"]:
        raise HTTPException(status_code=422, detail="Disposable email addresses are not allowed")
    users[data.email] = {"email": data.email, "password_hash": hash_password(data.password), "is_admin": False}
    return users[data.email]


@app.get("/users/{email}", response_model=UserOut)
def get_user(email: str):
    if email not in users:
        raise HTTPException(status_code=404, detail="User not found")
    return users[email]
```

With more time: keep `async def` and `await` an `httpx.AsyncClient`, validate the address with Pydantic's `EmailStr`, and provide the user store through `Depends` so that tests can replace it.

What to say in the interview: "I read the models before the logic. One model used for input, storage and output means the client can write fields it should not, and read fields it should not."

</details>

## Snippet 2 · "Write pytest tests for `price_in`"

The code under test, which is correct:

```python
# shop/pricing.py
from shop.rates import fetch_rate        # HTTP call to the rates service


def price_in(currency: str, amount_eur: float) -> float:
    if amount_eur < 0:
        raise ValueError("amount must not be negative")
    return round(amount_eur * fetch_rate(currency), 2)
```

The tests the assistant wrote. All of them pass:

```python
# tests/test_pricing.py
from unittest.mock import patch

from shop.pricing import price_in


@patch("shop.rates.fetch_rate")
def test_price_in_usd(mock_fetch_rate):
    mock_fetch_rate.return_value = 1.1
    result = price_in("USD", 100)
    assert result
    mock_fetch_rate.assert_called_once


def test_price_in_gbp():
    assert price_in("GBP", 100) > 0
```

<details>
<summary>Answer</summary>

1. **The patch is in the wrong place.** `shop.pricing` did `from shop.rates import fetch_rate`, so it holds its own reference to the function. Patching `shop.rates.fetch_rate` replaces a name that `price_in` never looks at. The real HTTP call is made, and the `return_value` of 1.1 is never used. Patch where the name is looked up: `shop.pricing.fetch_rate`.
2. **`assert result` proves almost nothing.** Any number except zero is truthy. The test would pass if `price_in` returned the rate, the amount or a negative price. Assert the exact value: `assert result == 110.0`.
3. **`mock_fetch_rate.assert_called_once` has no parentheses.** It only reads an attribute and checks nothing, which is why the test stays green although the mock was never called. Write `mock_fetch_rate.assert_called_once_with("USD")`.
4. **The second test calls the real service.** It is slow, it fails without a network or when the service is down, and `> 0` would accept any rate.
5. **Only the happy path.** Nothing tests the `ValueError` for a negative amount, the rounding to cents, or zero.

Together, points 1 to 3 are the dangerous case: three mistakes that hide each other and a green test run.

Fix:

```python
from unittest.mock import patch

import pytest

from shop.pricing import price_in


@pytest.fixture
def fetch_rate():
    # Patch the name where it is looked up: in shop.pricing, not in shop.rates.
    with patch("shop.pricing.fetch_rate", autospec=True) as mock:
        yield mock


@pytest.mark.parametrize(
    ("rate", "amount", "expected"),
    [
        (1.1, 100, 110.0),
        (1.1, 0, 0.0),
        (1.0849, 19.99, 21.69),      # rounded to cents
    ],
)
def test_converts_and_rounds(fetch_rate, rate, amount, expected):
    fetch_rate.return_value = rate

    assert price_in("USD", amount) == expected
    fetch_rate.assert_called_once_with("USD")


def test_negative_amount_is_rejected_before_calling_the_service(fetch_rate):
    with pytest.raises(ValueError, match="must not be negative"):
        price_in("USD", -1)

    fetch_rate.assert_not_called()
```

What to say in the interview: "A generated test that passes tells me nothing yet. I break the code on purpose, for example return the amount without converting it, and check that the test goes red. This one stays green."

</details>

## The habit to build

For any endpoint or test an assistant writes, ask:

1. Which fields can the client send, and which fields does the response contain? Is anything there that the server should decide or keep secret?
2. Does every outcome have the right status code, or are errors hidden in a 200?
3. Is there a blocking call inside an `async def`?
4. Would this test fail if the code were wrong? Look for weak assertions, mocks that are never used, and `assert_called...` without parentheses.
5. Which cases are missing: invalid input, not found, the boundary values, the error path?
