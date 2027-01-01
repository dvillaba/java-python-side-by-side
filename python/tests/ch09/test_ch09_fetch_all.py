"""Tests for exercise 1, fetch_all.

pytest-asyncio is not needed: each test starts its own event loop with asyncio.run().
The "network" is a fake coroutine, so the tests are fast and need no connection.
"""

import asyncio

import pytest

from ch09.fetching import fetch_all


class FakeApi:
    """A fake remote call that records how many calls are in flight at the same time."""

    def __init__(self) -> None:
        self.calls: list[int] = []
        self.running = 0
        self.peak = 0

    async def fetch(self, item: int) -> str:
        self.calls.append(item)
        self.running += 1
        self.peak = max(self.peak, self.running)
        try:
            await asyncio.sleep(0.01)
        finally:
            self.running -= 1
        return f"result {item}"


def test_returns_one_result_per_item():
    api = FakeApi()

    results = asyncio.run(fetch_all(api.fetch, [1, 2, 3, 4], limit=2))

    assert results == ["result 1", "result 2", "result 3", "result 4"]
    assert sorted(api.calls) == [1, 2, 3, 4]


def test_results_are_in_input_order_even_when_later_calls_finish_first():
    async def slower_for_small_numbers(item: int) -> int:
        await asyncio.sleep(0.01 * (4 - item))  # item 1 sleeps longest, item 3 shortest
        return item * 10

    results = asyncio.run(fetch_all(slower_for_small_numbers, [1, 2, 3], limit=3))

    assert results == [10, 20, 30]


@pytest.mark.parametrize(
    ("item_count", "limit", "expected_peak"),
    [
        (6, 3, 3),   # more items than the limit: exactly `limit` calls in flight
        (10, 2, 2),
        (5, 1, 1),   # limit 1 means one at a time
        (3, 10, 3),  # fewer items than the limit: all of them at once
    ],
)
def test_runs_concurrently_but_never_above_the_limit(item_count, limit, expected_peak):
    api = FakeApi()

    results = asyncio.run(fetch_all(api.fetch, range(item_count), limit=limit))

    assert len(results) == item_count
    assert api.peak == expected_peak


def test_no_items_gives_empty_list():
    api = FakeApi()

    assert asyncio.run(fetch_all(api.fetch, [], limit=5)) == []
    assert api.calls == []


def test_a_failing_call_makes_fetch_all_fail():
    async def fails_on_two(item: int) -> int:
        await asyncio.sleep(0.001)
        if item == 2:
            raise LookupError("item 2 not found")
        return item

    # asyncio.gather raises the LookupError itself; a TaskGroup wraps it in an ExceptionGroup.
    with pytest.raises((LookupError, ExceptionGroup)) as info:
        asyncio.run(fetch_all(fails_on_two, [1, 2, 3], limit=3))

    error = info.value
    if isinstance(error, ExceptionGroup):
        assert [type(inner) for inner in error.exceptions] == [LookupError]


@pytest.mark.parametrize("limit", [0, -1])
def test_limit_below_one_is_rejected_before_any_call(limit):
    api = FakeApi()

    async def scenario() -> list[str]:
        # Without the check, Semaphore(0) waits for ever. Fail after a second instead of hanging.
        async with asyncio.timeout(1.0):
            return await fetch_all(api.fetch, [1, 2, 3], limit=limit)

    with pytest.raises(ValueError):
        asyncio.run(scenario())

    assert api.calls == []
