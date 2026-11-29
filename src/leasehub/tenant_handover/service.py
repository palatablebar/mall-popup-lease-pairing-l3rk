from dataclasses import asdict
from .handover_delta import assemble_tenant_handover, measure


def issue_tenant_handover(
    lease_calendar_snapshot,
    utility_clearance_findings,
    lease_shortlist_picks,
    judgments,
    pop_brief,
):
    return assemble_tenant_handover(
        lease_calendar_snapshot,
        utility_clearance_findings,
        lease_shortlist_picks,
        judgments,
        pop_brief,
    )


def totals_tenant_handover(tenant_handover_record):
    return {
        "可见材料": tenant_handover_record.input_count,
        "已召回": tenant_handover_record.recalled,
        "已获准": tenant_handover_record.passed,
        "已入选": tenant_handover_record.selected,
        "原因统计": tenant_handover_record.counts,
        "复核指标": asdict(tenant_handover_record.metrics),
        "交接测算汇总": tenant_handover_record.action_metrics,
    }
