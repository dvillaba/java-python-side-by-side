"""Tests for exercise 2, fetch_with_fallback."""

import asyncio
import time

import pytest

from ch09.fetching import fetch_with_fallback


def test_returns_the_result_when_the_call_is_fast_enough():
    async def fast(item: str) -> str:
        await asyncio.sleep(0.001)
        return f"price of {item}"

    result = asyncio.run(fetch_with_fallback(fast, "book", timeout=1.0, fallback="unknown"))

    assert result == "price of book"


@pytest.mark.parametrize("fallback", ["unknown", None, 0])
def test_returns_the_fallback_when_the_call_is_too_slow(fallback):
    async def slow(item: str) -> str:
        await asyncio.sleep(1.5)
        return "too late"

    started = time.perf_counter()
    result = asyncio.run(fetch_with_fallback(slow, "book", timeout=0.02, fallback=fallback))
    elapsed = time.perf_counter() - started

    assert result == fallback
    assert elapsed < 1.0, "the function waited for the slow call instead of giving up"


def test_the_slow_call_is_cancelled_not_left_running():
    events: list[str] = []

    async def slow(item: str) -> str:
        try:
            await asyncio.sleep(1.5)
        except asyncio.CancelledError:
            events.append("cancelled")
            raise
        return "too late"

    async def scenario() -> tuple[str, list[str]]:
        result = await fetch_with_fallback(slow, "book", timeout=0.02, fallback="unknown")
        # Copy now: asyncio.run() cancels leftover tasks on exit, which would hide a leak.
        return result, list(events)

    result, events_at_return = asyncio.run(scenario())

    assert result == "unknown"
    assert events_at_return == ["cancelled"]


def test_other_errors_are_not_hidden_behind_the_fallback():
    async def broken(item: str) -> str:
        await asyncio.sleep(0.001)
        raise ValueError(f"no such item: {item}")

    with pytest.raises(ValueError, match="no such item: book"):
        asyncio.run(fetch_with_fallback(broken, "book", timeout=1.0, fallback="unknown"))
