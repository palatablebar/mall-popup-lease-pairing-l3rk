from dataclasses import asdict
from hashlib import sha256
from json import dumps

from .pop_brief.service import annotate_pop_brief, parse_pop_brief, explain_pop_brief
from .lease_calendar.service import visible_lease_calendar, replay_lease_calendar
from .frontage_recall.service import project_frontage_recall, find_frontage_recall
from .utility_clearance.service import (
    brief_utility_clearance,
    run_utility_clearance,
    group_results,
)
from .lease_shortlist.service import (
    build_lease_shortlist,
    explain_lease_shortlist,
    project_lease_shortlist,
)
from .tenant_handover.service import issue_tenant_handover, totals_tenant_handover

NAMES = (
    "pop_brief",
    "lease_calendar",
    "frontage_recall",
    "utility_clearance",
    "lease_shortlist",
    "tenant_handover",
)
LABELS = ("入驻申请", "铺位档期", "临街召回", "工程条件", "租约比选", "招商签单")


def run_case(case):
    if not isinstance(case, dict) or "request" not in case or "records" not in case:
        raise ValueError("场景需要 request 和 records")
    request = parse_pop_brief(case["request"])
    catalogue = replay_lease_calendar(
        case["records"],
        as_of=request.as_of,
        window=request.window,
        principal=request.principal,
    )
    accepted, excluded = visible_lease_calendar(catalogue)
    candidates = find_frontage_recall(request, catalogue)
    findings = run_utility_clearance(candidates, request)
    ranks = build_lease_shortlist(findings, request)
    receipt = issue_tenant_handover(
        catalogue, findings, ranks, case.get("judgments", {}), request
    )
    stages = [
        stage(
            0,
            [
                {"id": str(index + 1), "title": entry["source"], **entry}
                for index, entry in enumerate(annotate_pop_brief(request))
            ],
            explain_pop_brief(request),
        ),
        stage(1, accepted, {"已处理记录": catalogue.inspected, "异常": excluded}),
        stage(
            2,
            project_frontage_recall(candidates),
            {"参与召回": len(accepted), "搜索命中": len(candidates)},
        ),
        stage(
            3,
            brief_utility_clearance(findings),
            {"按组获准和召回": group_results(findings)},
        ),
        stage(4, project_lease_shortlist(ranks), explain_lease_shortlist(ranks)),
        stage(5, receipt.rows, totals_tenant_handover(receipt)),
    ]
    result = {
        "scenario": {
            "id": case.get("id", "custom"),
            "label": case.get("label", "自定义场景"),
        },
        "query": request.query,
        "as_of": request.as_of,
        "limit": request.limit,
        "stages": stages,
        "recommendations": project_lease_shortlist(ranks),
    }
    result["digest"] = sha256(
        dumps(result, sort_keys=True, ensure_ascii=False).encode()
    ).hexdigest()
    return result


def stage(index, rows, metrics):
    return {
        "key": NAMES[index],
        "label": LABELS[index],
        "rows": list(rows),
        "metrics": metrics,
    }
