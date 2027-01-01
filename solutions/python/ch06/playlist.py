"""Solution 2: a class that behaves like a built-in container."""

from collections.abc import Iterable, Iterator


class Playlist:
    """A named, ordered collection of song titles.

    Interview points: which syntax calls which special method, return NotImplemented
    (not False) for foreign types in __eq__, and why a mutable class is not hashable.
    """

    def __init__(self, name: str, songs: Iterable[str] = ()) -> None:
        self.name = name
        # list(...) copies, so the caller's list and ours are independent.
        # The default is an immutable tuple, so there is no mutable default trap.
        self._songs = list(songs)

    def add(self, song: str) -> None:
        self._songs.append(song)

    def __len__(self) -> int:
        # Also gives truthiness: without __bool__, bool(p) is len(p) != 0.
        return len(self._songs)

    def __iter__(self) -> Iterator[str]:
        # A fresh iterator per call, so the playlist can be looped over many times.
        return iter(self._songs)

    def __getitem__(self, index: int | slice) -> "str | Playlist":
        # p[0:2] arrives here as a slice object, p[0] as an int.
        if isinstance(index, slice):
            return Playlist(self.name, self._songs[index])
        return self._songs[index]  # the list raises IndexError for us

    def __contains__(self, song: object) -> bool:
        # Optional: without it, `in` falls back to iterating with __iter__.
        return song in self._songs

    def __repr__(self) -> str:
        # For developers: unambiguous, ideally valid Python. !r adds the quotes.
        return f"Playlist({self.name!r}, {self._songs!r})"

    def __str__(self) -> str:
        # For users. Without __str__, str(p) falls back to __repr__.
        return f"{self.name}: {', '.join(self._songs)}"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Playlist):
            # NotImplemented lets Python try the other operand; the final result is False.
            return NotImplemented
        return self.name == other.name and self._songs == other._songs

    # Defining __eq__ without __hash__ sets __hash__ to None, so instances are
    # unhashable. That is what we want: a hash must not change while the object is
    # in a set or dict, and this object can change. The line below only makes it explicit.
    __hash__ = None  # type: ignore[assignment]
