import pytest

from engines.wordlist_manager import WordlistManager


@pytest.fixture
def manager():

    return WordlistManager()


def test_load_wordlist(manager, tmp_path):

    file = tmp_path / "test.txt"

    file.write_text(
        "apple\nbanana\norange\n",
        encoding="utf-8"
    )

    count = manager.load_wordlist(file)

    assert count == 3


def test_remove_duplicates(manager):

    manager.entries = [
        "apple",
        "banana",
        "APPLE",
        "orange"
    ]

    removed = manager.remove_duplicates()

    assert removed == 1

    assert len(manager.entries) == 3


def test_remove_empty_entries(manager):

    manager.entries = [
        "apple",
        "",
        "banana",
        "   "
    ]

    removed = manager.remove_empty_entries()

    assert removed == 2

    assert len(manager.entries) == 2


def test_statistics(manager):

    manager.entries = [
        "apple",
        "banana",
        "orange"
    ]

    stats = manager.get_statistics()

    assert stats["total_entries"] == 3

    assert stats["minimum_length"] == 5

    assert stats["maximum_length"] == 6


def test_export_wordlist(manager, tmp_path):

    manager.entries = [
        "apple",
        "banana"
    ]

    output = tmp_path / "output.txt"

    manager.export_wordlist(output)

    assert output.exists()

    assert output.read_text(
        encoding="utf-8"
    ) == "apple\nbanana\n"


def test_missing_file(manager, tmp_path):

    with pytest.raises(FileNotFoundError):

        manager.load_wordlist(
            tmp_path / "missing.txt"
        )
