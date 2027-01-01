"""Solution 1: a function with an optional list argument."""


def add_tag(tag: str, tags: list[str] | None = None) -> list[str]:
    """Adds a normalised tag to a list of tags and returns that list.

    Interview points:
    - A default value is evaluated ONCE, when `def` runs. With `tags=[]` every call
      without a list would share (and grow) the same list. The idiom is a None default.
    - `tags = tags or []` looks shorter but is wrong here: an empty list is falsy, so a
      caller who passes their own empty list would get a different list back.
    """
    if tags is None:
        tags = []

    # Validate before touching the list, so a failed call leaves no trace.
    normalised = tag.strip().lower()
    if not normalised:
        raise ValueError("tag must not be empty")

    if normalised not in tags:
        tags.append(normalised)
    return tags
