import pytest

from ch06.playlist import Playlist


@pytest.fixture
def playlist():
    return Playlist("road trip", ["Hey Jude", "Yesterday", "Help!"])


def test_len(playlist):
    assert len(playlist) == 3
    assert len(Playlist("empty")) == 0


def test_add_appends(playlist):
    playlist.add("Let It Be")

    assert len(playlist) == 4
    assert playlist[-1] == "Let It Be"


def test_constructor_copies_the_songs():
    songs = ["Hey Jude"]
    playlist = Playlist("mine", songs)

    songs.append("Yesterday")

    assert len(playlist) == 1


def test_constructor_accepts_any_iterable():
    playlist = Playlist("gen", (title.upper() for title in ["a", "b"]))

    assert list(playlist) == ["A", "B"]


def test_playlists_do_not_share_songs():
    first = Playlist("first")
    second = Playlist("second")

    first.add("Hey Jude")

    assert len(second) == 0


def test_truthiness(playlist):
    assert playlist
    assert not Playlist("empty")


def test_iteration_can_be_repeated(playlist):
    assert list(playlist) == ["Hey Jude", "Yesterday", "Help!"]
    assert [song for song in playlist] == ["Hey Jude", "Yesterday", "Help!"]


def test_indexing(playlist):
    assert playlist[0] == "Hey Jude"
    assert playlist[-1] == "Help!"
    with pytest.raises(IndexError):
        playlist[3]


def test_slicing_returns_a_new_playlist(playlist):
    part = playlist[0:2]

    assert isinstance(part, Playlist)
    assert part.name == "road trip"
    assert list(part) == ["Hey Jude", "Yesterday"]

    part.add("Let It Be")
    assert len(playlist) == 3


def test_contains(playlist):
    assert "Yesterday" in playlist
    assert "Let It Be" not in playlist


def test_repr_and_str(playlist):
    assert repr(Playlist("road trip", ["Hey Jude", "Yesterday"])) == "Playlist('road trip', ['Hey Jude', 'Yesterday'])"
    assert str(Playlist("road trip", ["Hey Jude", "Yesterday"])) == "road trip: Hey Jude, Yesterday"
    assert repr(Playlist("empty")) == "Playlist('empty', [])"


def test_equality():
    assert Playlist("a", ["x", "y"]) == Playlist("a", ["x", "y"])
    assert Playlist("a", ["x", "y"]) != Playlist("b", ["x", "y"])
    assert Playlist("a", ["x", "y"]) != Playlist("a", ["y", "x"])


def test_equality_with_other_types_is_false_not_an_error():
    playlist = Playlist("a", ["x"])

    assert playlist != ["x"]
    assert playlist != "a"
    assert (playlist == None) is False  # noqa: E711 - the test is about __eq__


def test_mutable_container_is_not_hashable(playlist):
    with pytest.raises(TypeError):
        hash(playlist)
