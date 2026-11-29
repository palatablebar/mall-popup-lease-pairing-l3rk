from copy import deepcopy
from leasehub.cases import load_case
from leasehub.lease_calendar.service import (
    visible_lease_calendar,
    replay_lease_calendar,
)


def view(records, at=120, reader="desk"):
    return replay_lease_calendar(
        records, as_of=at, window=(at, at + 6), principal=reader
    )


def test_future_facts_are_invisible():
    # TRAP-42
    rows = load_case("baseline")["records"]
    code = rows[0]["code"]
    changed = [
        {**item, "grade": 4} if item["recorded"] > 120 else item for item in rows
    ]
    before = view(rows)
    assert view(changed) == before
    assert (
        next(
            row for row in before.lease_calendar_visible if row.lease_code == code
        ).offer_revision
        == 2
    )
    assert all(row.lease_code != code for row in view(rows, 144).lease_calendar_visible)


def test_bad_records_are_quarantined():
    rows = load_case("baseline")["records"]
    ledger = view(rows)
    assert ledger.inspected == len(rows)
    assert sum(reason.startswith("BAD_RECORD/") for _, reason in ledger.exclusions) == 1
    assert all(row.lease_code != "INCOMPLETE" for row in ledger.lease_calendar_visible)


def test_latest_conflict_fails_closed():
    raw = load_case("baseline")["records"][1]
    ledger = view([raw, {**raw, "grade": raw["grade"] - 1}])
    assert ledger.lease_calendar_visible == ()
    assert ledger.exclusions == ((raw["code"], "REVISION_COLLISION"),)


def test_identity_is_not_published_for_read_restriction():
    raw = deepcopy(load_case("baseline")["records"][0])
    raw["readers"] = ["internal-only"]
    ledger = view([raw])
    assert ledger.exclusions == ((raw["code"], "RESTRICTED_READER"),)
    assert visible_lease_calendar(ledger) == ([], [])


def test_same_version_try_again_deduplicates():
    preferred = load_case("baseline")["records"][0]
    replay = view([preferred, deepcopy(preferred)])
    assert len(replay.lease_calendar_visible) == 1 and not replay.exclusions


def test_upper_expiry_blocks_entire_shift():
    raw = load_case("baseline")["records"][0]
    expired = {**raw, "effective": [10, 120]}
    assert not view([expired]).lease_calendar_visible
