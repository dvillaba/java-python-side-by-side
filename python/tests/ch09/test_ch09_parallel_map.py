"""Tests for exercise 3, parallel_map."""

import threading
import time

import pytest

from ch09.threads import parallel_map


def test_applies_the_function_to_every_item():
    assert parallel_map(str.upper, ["a", "b", "c"], max_workers=2) == ["A", "B", "C"]


def test_results_are_in_input_order_even_when_later_calls_finish_first():
    def slower_for_small_numbers(n: int) -> int:
        time.sleep(0.01 * (4 - n))  # 1 sleeps longest, 3 shortest
        return n * n

    assert parallel_map(slower_for_small_numbers, [1, 2, 3], max_workers=3) == [1, 4, 9]


def test_calls_really_run_at_the_same_time():
    # Each call blocks until four calls are inside the function together.
    # A sequential loop never gets there: the barrier times out and raises BrokenBarrierError.
    barrier = threading.Barrier(4, timeout=1.0)

    def wait_for_the_others(n: int) -> int:
        barrier.wait()
        return n

    assert parallel_map(wait_for_the_others, range(4), max_workers=4) == [0, 1, 2, 3]


def test_never_runs_more_calls_than_max_workers():
    lock = threading.Lock()
    state = {"running": 0, "peak": 0}

    def tracked(n: int) -> int:
        with lock:
            state["running"] += 1
            state["peak"] = max(state["peak"], state["running"])
        time.sleep(0.01)
        with lock:
            state["running"] -= 1
        return n

    assert parallel_map(tracked, range(8), max_workers=2) == list(range(8))
    assert state["peak"] == 2


def test_no_items_gives_empty_list():
    assert parallel_map(str.upper, [], max_workers=4) == []


def test_an_exception_in_a_worker_reaches_the_caller():
    def fails_on_two(n: int) -> int:
        if n == 2:
            raise LookupError("item 2 not found")
        return n

    with pytest.raises(LookupError, match="item 2 not found"):
        parallel_map(fails_on_two, [1, 2, 3], max_workers=3)


@pytest.mark.parametrize("max_workers", [0, -1])
def test_max_workers_below_one_is_rejected(max_workers):
    with pytest.raises(ValueError):
        parallel_map(str.upper, ["a"], max_workers=max_workers)


def test_no_worker_thread_is_left_behind():
    before = set(threading.enumerate())

    parallel_map(str.upper, ["a", "b", "c"], max_workers=3)

    leaked = set(threading.enumerate()) - before
    assert not leaked, "shut the pool down (use it as a context manager)"
