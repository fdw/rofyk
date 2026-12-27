from rofyk.models.entry import Entry


def test_entries_on_different_devices_hash_differently():
    assert Entry("Example", "alice", "12345678").hashed != Entry("Example", "alice", "87654321").hashed


def test_name_and_username_do_not_collide():
    assert Entry("ab").hashed != Entry("a", "b").hashed


def test_account_display_name():
    assert Entry("Example", "alice").account_name == "Example:alice"
    assert Entry("Example").account_name == "Example"
