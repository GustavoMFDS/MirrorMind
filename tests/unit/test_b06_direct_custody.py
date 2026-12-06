"""Conservative ACL screen: no Windows permission modification."""
import pytest

from scripts import prepare_b06_direct_custody as custody

PATH = "D:/fixture"
EXPECTED = {PATH: True}
DIGEST = "a"*64
ADMIN = "S-1-5-32-544"
AUTH = "S-1-5-11"


def row(**changes):
    return {"path": PATH, "directory": True, "owner": ADMIN, "protected": True,
            "canonical": True, "dacl_present": True, "aces": [],
            "descriptor_sha256": "b"*64, **changes}


def ace(mask, *, sid=AUTH, kind=0, flags=0):
    return {"type": kind, "sid": sid, "mask": mask, "flags": flags}


def classify(*rows):
    return custody.classify(list(rows), EXPECTED, DIGEST)


@pytest.mark.parametrize("mask", [2, 4, 16, 64, 256, 65536, 262144, 524288, 0x40000000, 0x10000000, 0x02000000])
def test_unreviewed_mutating_grants_refused(mask):
    result = classify(row(aces=[ace(mask)]))
    assert result["descriptor_screen"] == "REFUSED"
    assert "unreviewed_mutating_grant" in result["findings"][0]["reasons"]


def test_delete_child_grant_and_deny_not_subtracted():
    result = classify(row(aces=[ace(64, kind=1), ace(64)]))
    assert "unreviewed_delete_child_grant" in result["findings"][0]["reasons"]


def test_read_only_and_inherit_only_do_not_create_current_grant():
    result = classify(row(aces=[ace(0x1200a9), ace(0x40000000, flags=8), ace(0x10000000, sid=ADMIN)]))
    assert result["descriptor_screen"] == "NO_LISTED_FINDINGS"
    assert not result["protected_custody_verified"] and not result["effective_access_verified"]
    assert not result["execution_authorized"]


@pytest.mark.parametrize("changes,reason", [
    ({"owner": AUTH}, "owner_not_in_fixed_review_set"),
    ({"dacl_present": False}, "null_or_absent_dacl"),
    ({"canonical": False}, "noncanonical_dacl"),
    ({"aces": [ace(0, kind=5)]}, "unsupported_ace"),
])
def test_uncertain_descriptors_refused(changes, reason):
    assert reason in classify(row(**changes))["findings"][0]["reasons"]


def test_missing_duplicate_and_wrong_inventory():
    assert classify()["missing"] == [PATH]
    with pytest.raises(ValueError):
        classify(row(), row())
    with pytest.raises(ValueError):
        classify(row(path="D:/wrong"))
    with pytest.raises(ValueError):
        classify(row(directory=False))
