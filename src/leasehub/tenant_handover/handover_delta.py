from collections import Counter
from math import fsum, log2
from .contracts import TenantReceipt, ReviewMetrics, valid_judgments
from .handoff_report import review_packet


def discounted(grades):
    return fsum((2**value - 1) / log2(index + 2) for index, value in enumerate(grades))


def measure(order_lease_shortlist, labels, head):
    labels = valid_judgments(labels)
    shown = tuple(dict.fromkeys(order_lease_shortlist))[:head]
    relevant = {code for code, grade in labels.items() if grade > 0}
    assessed = sum(code in labels for code in shown)
    if not relevant:
        return ReviewMetrics(
            None, None, assessed, 0 if assessed else None, "NO_RELEVANT_JUDGMENTS"
        )
    true_positive = len(set(shown) & relevant)
    best = discounted(sorted(labels.values(), reverse=True)[:head])
    ranked = discounted([labels.get(code, 0) for code in shown])
    return ReviewMetrics(
        round(ranked / best, 6),
        round(true_positive / len(relevant), 6),
        assessed,
        round(true_positive / assessed, 6) if assessed else None,
        "ASSESSED",
    )


def assemble_tenant_handover(
    lease_calendar_snapshot,
    utility_clearance_findings,
    lease_shortlist_picks,
    judgments,
    pop_brief,
):
    lease_calendar_visible = {
        entry.lease_code for entry in lease_calendar_snapshot.lease_calendar_visible
    }
    assessed = {
        code: grade
        for code, grade in valid_judgments(judgments).items()
        if code in lease_calendar_visible
    }
    chosen = [item.code for item in lease_shortlist_picks.shown]
    reason_totals = Counter(
        reason for finding in utility_clearance_findings for reason in finding.breaches
    )
    for utility_clearance_finding in utility_clearance_findings:
        reason_totals.update(
            "缺资格/" + tag for tag in utility_clearance_finding.missing
        )
        reason_totals.update("限制/" + tag for tag in utility_clearance_finding.blocks)
    reason_totals.update(
        f"目录/{reason}"
        for _, reason in lease_calendar_snapshot.exclusions
        if reason != "RESTRICTED_READER"
    )
    stages = (
        len(lease_calendar_snapshot.lease_calendar_visible),
        len(utility_clearance_findings),
        lease_shortlist_picks.eligible,
        len(lease_shortlist_picks.shown),
    )
    if any(later > previous for previous, later in zip(stages, stages[1:])):
        raise ValueError("候选流量不守恒")
    measured = measure(chosen, assessed, pop_brief.limit)
    rows = itemize_tenant_handover(
        utility_clearance_findings, lease_shortlist_picks, assessed, pop_brief
    )
    transfer = [
        {"id": item.code, "group": item.group, **item.field_report}
        for item in lease_shortlist_picks.shown
    ]
    handoff = review_packet(transfer, pop_brief)
    if any(
        item.code not in lease_calendar_visible for item in lease_shortlist_picks.shown
    ):
        raise ValueError("交接单含目录之外的候选")
    return TenantReceipt(
        *stages, dict(sorted(reason_totals.items())), measured, tuple(rows), handoff
    )


def itemize_tenant_handover(
    utility_clearance_findings, lease_shortlist_picks, assessed, pop_brief
):
    ranks = {item.code: item.rank for item in lease_shortlist_picks.shown}
    for index, verdict in enumerate(utility_clearance_findings, 1):
        row = verdict.frontage_recall_item.row
        rank = ranks.get(row.lease_code)
        action = "入选" if rank else "候补" if verdict.passes else "停止"
        yield {
            "id": row.lease_code,
            "title": row.promoted_name,
            "group": row.mall_zone,
            "status": action,
            "rank": rank,
            "召回位置": index,
            "变动": index - rank if rank else None,
            "最低剩余": min(rule.margin for rule in verdict.checks),
            "复核评级": assessed.get(row.lease_code),
        }
