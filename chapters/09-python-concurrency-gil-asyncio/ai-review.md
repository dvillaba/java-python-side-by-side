# Spot the AI mistake · Concurrency: the GIL, threads and asyncio

Each snippet is the kind of code an AI assistant produces when asked for "something concurrent". It looks reasonable and it returns an answer. Concurrency bugs rarely crash: they make the code slow or quietly wrong. Your job is to read it, find what is wrong, explain the consequence, and say how you would fix it.

Set a timer for 5 minutes for both snippets. Write your findings down before you open the answer.

## Snippet 1 · "Check the HTTP status of a list of URLs concurrently with asyncio"

```python
import asyncio
import urllib.request


async def fetch_status(url: str) -> int | None:
    try:
        with urllib.request.urlopen(url) as response:
            return response.status
    except Exception:
        return None


async def fetch_statuses(urls: list[str]) -> list[int | None]:
    tasks = [fetch_status(url) for url in urls]
    return await asyncio.gather(*tasks)


if __name__ == "__main__":
    loop = asyncio.get_event_loop()
    statuses = loop.run_until_complete(fetch_statuses(["https://example.com"] * 20))
    print(statuses)
```

<details>
<summary>Answer</summary>

1. **It is not concurrent.** `urlopen` is a blocking call and `fetch_status` contains no `await`. Each coroutine blocks the event loop until its request finishes, so the requests run one after another. Against a server that answers in 0.1 s, six URLs take 0.6 s instead of 0.1 s. `async def` and `gather` alone do not make code concurrent.
2. **Errors are swallowed.** `except Exception: return None` turns a timeout, a DNS failure and a typo in the URL into the same `None`. Worse, `urlopen` raises `HTTPError` for 4xx and 5xx responses, so a status checker that can never report 404 or 500 has lost its purpose.
3. **No timeout.** `urlopen` without `timeout=` can wait for ever on a server that accepts the connection and never answers, and here that freezes the whole loop.
4. **No concurrency limit.** Once point 1 is fixed, 10,000 URLs mean 10,000 requests at the same moment. Use a `Semaphore`.
5. **Outdated entry point.** `asyncio.get_event_loop()` outside a running loop was deprecated for years and raises `RuntimeError: There is no current event loop` on Python 3.14 and later. Use `asyncio.run(...)`.

Fix with the standard library only: move the blocking call to a thread, give it a timeout, treat HTTP error codes as answers, and limit concurrency. With an async client such as `httpx.AsyncClient` the structure is the same without `to_thread`.

```python
def read_status(url: str) -> int:
    try:
        with urllib.request.urlopen(url, timeout=5) as response:
            return response.status
    except urllib.error.HTTPError as error:
        return error.code                       # 404 and 500 are answers, not failures


async def fetch_statuses(urls: list[str], limit: int = 10) -> list[int]:
    semaphore = asyncio.Semaphore(limit)

    async def one(url: str) -> int:
        async with semaphore:
            return await asyncio.to_thread(read_status, url)

    return await asyncio.gather(*(one(url) for url in urls))


if __name__ == "__main__":
    print(asyncio.run(fetch_statuses(["https://example.com"] * 20)))
```

Network failures now propagate. If one bad host must not fail the whole batch, use `gather(..., return_exceptions=True)` and report each error.

What to say in the interview: "Before I read the details I look for the `await` inside the coroutine. There is none, so this is sequential code with extra syntax."

</details>

## Snippet 2 · "Score these records in parallel so we use all the cores"

```python
from concurrent.futures import ThreadPoolExecutor

totals: dict[str, int] = {}


def score(record: dict) -> int:
    # CPU-heavy: pure Python arithmetic over the text
    return sum(ord(ch) * i for i, ch in enumerate(record["text"] * 200))


def process(record: dict) -> None:
    team = record["team"]
    totals[team] = totals.get(team, 0) + score(record)


def score_all(records: list[dict]) -> dict[str, int]:
    pool = ThreadPoolExecutor(max_workers=16)
    for record in records:
        pool.submit(process, record)
    pool.shutdown()
    return totals
```

<details>
<summary>Answer</summary>

1. **Threads do not use all the cores here.** `score` is CPU-bound pure Python, so the GIL lets one thread run at a time. Measured on 400 records: 0.67 s in a plain loop, 0.71 s with 16 threads. The prompt's goal is not met.
2. **Lost updates.** `totals[team] = totals.get(team, 0) + score(record)` reads the old total, then runs `score` for a long time, then writes. Other threads update the same key in between and their work is overwritten. In the same runs the totals came out at less than half of the correct values, and different on every run.
3. **Exceptions disappear.** `submit` returns a future and nobody calls `result()`. A record without `"text"` raises `KeyError` inside the worker, and `score_all` returns normally with that record missing.
4. **Global state.** `totals` is a module-level dict that is never cleared, so a second call to `score_all` adds to the results of the first. It also makes the function impossible to call from two places at once.
5. **No `with`.** If `submit` or anything before `shutdown()` raises, the pool is never shut down. Minor here, but it is the idiom reviewers expect.

Fix: use processes for CPU-bound work, make workers return values instead of writing to shared state, and combine the results in one place. `pool.map` re-raises a worker's exception, so failures are visible.

```python
from collections import Counter
from concurrent.futures import ProcessPoolExecutor


def score_one(record: dict) -> tuple[str, int]:
    return record["team"], score(record)


def score_all(records: list[dict]) -> dict[str, int]:
    totals: Counter[str] = Counter()
    with ProcessPoolExecutor() as pool:
        for team, points in pool.map(score_one, records, chunksize=50):
            totals[team] += points              # only this process touches totals
    return dict(totals)
```

The caller needs the `if __name__ == "__main__":` guard, and each record is pickled on its way to a worker, which is why `chunksize` sends them in batches.

What to say in the interview: "Two questions. Is the work waiting or computing? It is computing, so threads are the wrong tool. And who writes to `totals`? Sixteen threads without a lock."

</details>

## The habit to build

For any concurrent code an assistant writes, ask:

1. Is the work waiting or computing, and does the tool match (threads or asyncio for I/O, processes for CPU)?
2. Inside every `async def`: is there an `await`, and is any call blocking (`requests`, `urlopen`, `time.sleep`, a synchronous driver)?
3. Which state is shared, and is every read-modify-write under a lock, or better, replaced by returned values?
4. Where do errors go? Look for futures and tasks whose result nobody reads, and for `except Exception` around network calls.
5. What bounds it: a timeout on every wait and a limit on how much runs at once?
