"""Exercise 3: merge nested dicts without touching the inputs."""


def deep_merge(base: dict, override: dict) -> dict:
    """Returns a NEW dict: `base` with the values of `override` applied on top.

    Typical use: default configuration plus the user's settings.

    - A key that is in only one of the inputs is kept.
    - When both inputs have the key and both values are dicts, the two dicts are
      merged by these same rules, at any depth.
    - In every other case the value from `override` wins. Lists are replaced, not joined.
    - Neither input is modified.
    - The result shares no mutable object with the inputs: changing the result later
      (also a nested dict or list inside it) must not change `base` or `override`.
    - Key order: the keys of `base` in their order, then the new keys of `override`.

    deep_merge({"db": {"host": "localhost", "port": 5432}, "debug": False},
               {"db": {"host": "prod"}, "debug": True})
    returns    {"db": {"host": "prod", "port": 5432}, "debug": True}
    """
    raise NotImplementedError("TODO")
