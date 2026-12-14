import pytest

from workspace_inventory.filters import matches_user, normalize_user


@pytest.mark.parametrize("user", [None, "", "   "])
def test_blank_matches_everything(user):
    assert normalize_user(user) is None
    assert matches_user(user, None)


def test_partial_case_insensitive_match():
    assert matches_user(" ALICE ", "Alice.Example@company.com")
    assert matches_user("service", None, "SERVICE-123")
    assert not matches_user("alice", "bob", None)
    assert not matches_user("%", "alice")
