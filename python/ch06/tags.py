"""Exercise 1: a function with an optional list argument."""


def add_tag(tag: str, tags: list[str] | None = None) -> list[str]:
    """Adds a tag to a list of tags and returns that list.

    - The tag is normalised first: surrounding whitespace removed, lower case.
    - A tag that is already in the list is not added again.
    - When the caller passes a list, that SAME list object is changed and returned,
      also when the list is empty.
    - When the caller passes no list, a NEW list is created on every call.
    - A tag that is empty after stripping raises ValueError, and the list is not changed.

    add_tag(" Python ")          returns ["python"]
    add_tag("java")              returns ["java"]            (not ["python", "java"])
    add_tag("Java", ["python"])  returns ["python", "java"]
    add_tag("JAVA", ["java"])    returns ["java"]
    """
    raise NotImplementedError("TODO")
