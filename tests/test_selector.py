import pytest

from rofyk.models.entry import Entry
from rofyk.selector.selector import Selector


def test_resolves_the_displayed_string_back_to_its_entry():
    entries = [Entry("Example", "alice", "12345678")]

    assert Selector._find_entry_from_list(entries, ["Example  alice"], "Example  alice\n") == Entry(
        "Example", "alice", "12345678"
    )


def test_duplicate_rows_resolve_to_the_first_entry():
    entries = [Entry("Example", "alice", "12345678"), Entry("Example", "alice", "87654321")]
    formatted = ["Example  alice", "Example  alice"]

    assert Selector._find_entry_from_list(entries, formatted, "Example  alice") == Entry("Example", "alice", "12345678")


def test_trailing_whitespace_is_tolerated():
    entries = [Entry("Example", "", "12345678")]

    assert Selector._find_entry_from_list(entries, ["Example    "], "Example\n") == Entry("Example", "", "12345678")


def test_unknown_selection_raises():
    with pytest.raises(ValueError):
        Selector._find_entry_from_list([Entry("Example", "alice")], ["Example  alice"], "Something else")
