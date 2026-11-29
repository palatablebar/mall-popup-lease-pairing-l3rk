from dataclasses import replace
from pytest import approx
from leasehub.cases import load_case
from leasehub.pop_brief.service import parse_pop_brief
from leasehub.lease_calendar.service import replay_lease_calendar
from leasehub.frontage_recall.service import find_frontage_recall
from leasehub.utility_clearance.service import run_utility_clearance
from leasehub.lease_shortlist.service import (
    build_lease_shortlist,
    explain_lease_shortlist,
    project_lease_shortlist,
)


def slate():
    case = load_case("baseline")
    need = parse_pop_brief(case["request"])
    book = replay_lease_calendar(
        case["records"], as_of=need.as_of, window=need.window, principal=need.principal
    )
    return need, run_utility_clearance(find_frontage_recall(need, book), need)


def test_rejected_candidate_does_not_change_admitted_rank():
    # TRAP-53
    request, verdicts = slate()
    survivors = tuple(result for result in verdicts if result.passes)
    assert build_lease_shortlist(survivors, request) == build_lease_shortlist(
        verdicts, request
    )


def test_zero_eligible_reports_empty_order():
    request, _ = slate()
    empty = build_lease_shortlist([], request)
    assert not empty.shown and not empty.remaining and empty.eligible == 0


def test_money_and_time_weight_components_reconcile():
    request, verdicts = slate()
    out = project_lease_shortlist(build_lease_shortlist(verdicts, request))
    assert len(out) >= 2
    assert all(
        sum(row["components"].values()) == approx(row["score"], abs=4e-6) for row in out
    )


def test_limit_caps_verified_order_and_reports_waitlist():
    request, verdicts = slate()
    ordered = build_lease_shortlist(verdicts, replace(request, limit=1))
    assert len(ordered.shown) == 1 and len(ordered.remaining) == ordered.eligible - 1
    assert explain_lease_shortlist(ordered)["展示数量"] == 1


def test_same_batch_permutation_keeps_order():
    request, verdicts = slate()
    assert build_lease_shortlist(verdicts, request) == build_lease_shortlist(
        verdicts[::-1], request
    )
