"""Solution 3: merge nested dicts without touching the inputs."""

import copy


def deep_merge(base: dict, override: dict) -> dict:
    """Returns a NEW dict: `base` with the values of `override` applied on top.

    Interview points:
    - `base.copy()` or `{**base, **override}` is a SHALLOW copy: the nested dicts would
      still be shared with the inputs, so a later change to the result would leak back.
    - copy.deepcopy copies the whole object graph (and handles cycles).
    - dicts keep insertion order (guaranteed since Python 3.7), which gives the key
      order for free: existing keys keep their position, new keys go to the end.
    """
    merged = copy.deepcopy(base)
    for key, value in override.items():
        current = merged.get(key)
        if isinstance(current, dict) and isinstance(value, dict):
            merged[key] = deep_merge(current, value)
        else:
            merged[key] = copy.deepcopy(value)
    return merged
