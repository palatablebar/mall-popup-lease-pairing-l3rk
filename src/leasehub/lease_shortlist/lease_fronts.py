from collections import Counter
from dataclasses import replace
from math import fsum, sqrt
from .contracts import LeaseOptions, Option
from .work_packet import decision_packet, lease_shortlist_preferences


def score_lease_shortlist(utility_clearance_finding, pop_brief):
    frontage_recall_item = utility_clearance_finding.frontage_recall_item
    row = frontage_recall_item.row
    normalized = tuple(
        rule.margin / max(1, rule.target, rule.actual)
        for rule in utility_clearance_finding.checks
    )
    prior = (
        (row.inspection_grade * row.site_visits + 72 * 4) / (row.site_visits + 4) / 100
    )
    retrieval = min(1, frontage_recall_item.score * 4.6)
    provisional = Option(utility_clearance_finding, 0, ())
    sheet = decision_packet(provisional, pop_brief)
    feature_weights = lease_shortlist_preferences(
        sheet, pop_brief, normalized, prior, retrieval
    )
    parts = (
        *feature_weights,
        (utility_clearance_finding.signal, 0.12 * utility_clearance_finding.reserve),
    )
    return replace(
        provisional,
        score_lease_shortlist=fsum(amount for _, amount in parts),
        components=parts,
        field_report=sheet,
    )


def order_lease_shortlist(utility_clearance_findings, pop_brief):
    limit = pop_brief.limit
    lease_shortlist_eligible = [
        score_lease_shortlist(choice, pop_brief)
        for choice in utility_clearance_findings
        if choice.passes
    ]
    if not lease_shortlist_eligible:
        return LeaseOptions((), (), 0)
    selected = select_lease_shortlist(lease_shortlist_eligible, limit)
    shown = tuple(
        replace(candidate, rank=index) for index, candidate in enumerate(selected, 1)
    )
    delivered = {candidate.code for candidate in shown}
    withheld = tuple(
        sorted(
            candidate.code
            for candidate in lease_shortlist_eligible
            if candidate.code not in delivered
        )
    )
    return LeaseOptions(shown, withheld, len(lease_shortlist_eligible))


def explain_lease_shortlist(ordered):
    return {
        "合格候选": ordered.eligible,
        "展示数量": len(ordered.shown),
        "延后候选": len(ordered.remaining),
        "分组覆盖": len({option.group for option in ordered.shown}),
    }


def dominates(a, b):
    first = (
        a.score_lease_shortlist,
        *(rule.margin for rule in a.utility_clearance_finding.checks),
    )
    second = (
        b.score_lease_shortlist,
        *(rule.margin for rule in b.utility_clearance_finding.checks),
    )
    return all(left >= right for left, right in zip(first, second)) and first != second


def select_lease_shortlist(lease_shortlist_eligible, limit):
    taken = []
    remaining = lease_shortlist_eligible[:]
    while remaining and len(taken) < limit:
        frontier = [
            candidate
            for candidate in remaining
            if not any(dominates(other, candidate) for other in remaining)
        ]
        frontier.sort(key=lambda item: (-item.score_lease_shortlist, item.code))
        for option in frontier[: limit - len(taken)]:
            taken.append(replace(option, adjustment="同轮无完全优于它的候选"))
        for option in frontier:
            remaining.remove(option)
    return taken
