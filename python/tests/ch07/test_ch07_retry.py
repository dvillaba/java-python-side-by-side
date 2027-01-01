import pytest

from ch07.retry import retry


class Flaky:
    """Callable that fails a given number of times and then succeeds."""

    def __init__(self, failures, error=ConnectionError):
        self.failures = failures
        self.error = error
        self.calls = 0

    def __call__(self):
        self.calls += 1
        if self.calls <= self.failures:
            raise self.error(f"failure {self.calls}")
        return "ok"


def test_success_on_first_attempt_calls_once():
    flaky = Flaky(failures=0)

    assert retry(attempts=3)(flaky)() == "ok"
    assert flaky.calls == 1


def test_retries_until_success():
    flaky = Flaky(failures=2)

    assert retry(attempts=3)(flaky)() == "ok"
    assert flaky.calls == 3


def test_last_exception_propagates_when_all_attempts_fail():
    flaky = Flaky(failures=10)

    with pytest.raises(ConnectionError, match="failure 3"):
        retry(attempts=3)(flaky)()

    assert flaky.calls == 3


def test_single_attempt_means_no_retry():
    flaky = Flaky(failures=1)

    with pytest.raises(ConnectionError):
        retry(attempts=1)(flaky)()

    assert flaky.calls == 1


def test_other_exception_types_are_not_retried():
    flaky = Flaky(failures=2, error=KeyError)

    with pytest.raises(KeyError):
        retry(attempts=5, exceptions=ConnectionError)(flaky)()

    assert flaky.calls == 1


def test_accepts_a_tuple_of_exception_types():
    flaky = Flaky(failures=2, error=TimeoutError)

    assert retry(attempts=3, exceptions=(ConnectionError, TimeoutError))(flaky)() == "ok"
    assert flaky.calls == 3


def test_subclasses_of_the_given_type_are_retried():
    flaky = Flaky(failures=1, error=ConnectionResetError)  # subclass of ConnectionError

    assert retry(attempts=2, exceptions=ConnectionError)(flaky)() == "ok"


def test_arguments_are_passed_on_every_attempt():
    seen = []

    @retry(attempts=2, exceptions=ValueError)
    def divide(a, b, *, ndigits=2):
        seen.append((a, b, ndigits))
        if len(seen) == 1:
            raise ValueError("first call fails")
        return round(a / b, ndigits)

    assert divide(1, 3, ndigits=3) == 0.333
    assert seen == [(1, 3, 3), (1, 3, 3)]


def test_metadata_is_preserved():
    @retry(attempts=2)
    def fetch_user(user_id):
        """Loads one user."""
        return user_id

    assert fetch_user.__name__ == "fetch_user"
    assert fetch_user.__doc__ == "Loads one user."


def test_default_is_three_attempts_for_any_exception():
    flaky = Flaky(failures=10, error=RuntimeError)

    @retry()
    def call():
        return flaky()

    with pytest.raises(RuntimeError):
        call()

    assert flaky.calls == 3


@pytest.mark.parametrize("attempts", [0, -1])
def test_invalid_attempts_fail_at_decoration_time(attempts):
    with pytest.raises(ValueError):
        retry(attempts=attempts)
