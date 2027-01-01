"""Exercise 2: a class that behaves like a built-in container."""

from collections.abc import Iterable


class Playlist:
    """A named, ordered collection of song titles.

    Python syntax such as len(p), p[0], `x in p` and `for x in p` calls special
    ("dunder") methods on the object. Add the ones needed for this behaviour:

        p = Playlist("road trip", ["Hey Jude", "Yesterday"])

    - The constructor copies `songs`: changing the caller's list later does not
      change the playlist. `songs` can be any iterable and is optional.
    - p.add("Help!") appends a song.
    - len(p) is the number of songs. An empty playlist is falsy, any other is truthy.
    - `for song in p` gives the songs in order, and can be repeated.
    - p[0] and p[-1] return a song. p[5] raises IndexError when there is no such song.
    - p[0:2] returns a NEW Playlist with the same name and the selected songs.
    - "Yesterday" in p is True.
    - repr(p) is "Playlist('road trip', ['Hey Jude', 'Yesterday'])".
    - str(p) is "road trip: Hey Jude, Yesterday".
    - Two playlists are equal when they have the same name and the same songs in the
      same order. Comparing with any other type is not an error; it is just not equal.
    - A playlist is mutable, so it must not be hashable: hash(p) raises TypeError.
    """

    def __init__(self, name: str, songs: Iterable[str] = ()) -> None:
        raise NotImplementedError("TODO")

    def add(self, song: str) -> None:
        raise NotImplementedError("TODO")

    # TODO: add the special methods
