from dataclasses import replace
from math import fsum
import pytest
from leasehub.cases import load_case
from leasehub.pop_brief.service import parse_pop_brief
from leasehub.lease_calendar.service import replay_lease_calendar
from leasehub.frontage_recall.contracts import Signal
from leasehub.frontage_recall.frontage_bm25 import frontage_recall_merge_ranks
from leasehub.frontage_recall.service import find_frontage_recall


def samples():
    case = load_case("baseline")
    request = parse_pop_brief(case["request"])
    catalogue = replay_lease_calendar(
        case["records"],
        as_of=request.as_of,
        window=request.window,
        principal=request.principal,
    )
    return request, catalogue


def test_channel_magnitude_invariance():
    # TRAP-50
    channel = [Signal("a", 0.102), Signal("b", 0.1), Signal("c", 0.1)]
    balanced = frontage_recall_merge_ranks(
        {"origin": channel, "alternate": [Signal("b", 12)]}
    )
    changed = [Signal(row.id, row.score * 10**8) for row in channel]
    assert (
        frontage_recall_merge_ranks({"origin": changed, "alternate": [Signal("b", 12)]})
        == balanced
    )
    naive = lambda scales: max(
        {"a": 0.102 * scales, "b": 0.1 * scales + 12},
        key={"a": 0.102 * scales, "b": 0.1 * scales + 12}.get,
    )
    assert naive(1) == "b" and naive(10**7) == "a"


def test_ties_keep_shared_rank_and_reference_score():
    fused = frontage_recall_merge_ranks(
        {
            "title": [Signal("a", 2), Signal("b", 2), Signal("c", 1)],
            "body": [Signal("b", 4)],
        }
    )
    assert fused["b"][0] == pytest.approx(fsum([1 / 13, 1 / 13]))
    assert fused["c"][1] == (("title", 3),)


def test_duplicate_candidate_in_channel_is_invalid():
    with pytest.raises(ValueError, match="重复"):
        frontage_recall_merge_ranks({"body": [Signal("dup", 2), Signal("dup", 1)]})


def test_index_replays_without_input_order_effect():
    request, catalogue = samples()
    before = find_frontage_recall(request, catalogue)
    assert len(before) >= 5
    assert (
        find_frontage_recall(
            request,
            replace(
                catalogue, lease_calendar_visible=catalogue.lease_calendar_visible[::-1]
            ),
        )
        == before
    )


def test_absent_terms_give_no_matches():
    _, catalogue = samples()
    assert (
        find_frontage_recall(
            parse_pop_brief({"query": "zx__unmatchable__963"}), catalogue
        )
        == ()
    )


def test_hidden_ids_cannot_enter_the_hits():
    request, catalogue = samples()
    assert all(
        not frontage_recall_item.row.lease_code.startswith("RES-")
        for frontage_recall_item in find_frontage_recall(request, catalogue)
    )
