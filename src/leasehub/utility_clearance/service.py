from dataclasses import asdict
from .electrical_gate import check_utility_clearance, group_results


def run_utility_clearance(hits, pop_brief):
    return tuple(
        check_utility_clearance(frontage_recall_item, pop_brief)
        for frontage_recall_item in hits
    )


def reasons(utility_clearance_finding):
    return [
        *utility_clearance_finding.breaches,
        *("缺资格/" + value for value in utility_clearance_finding.missing),
        *("限制/" + value for value in utility_clearance_finding.blocks),
    ]


def brief_utility_clearance(records):
    view = []
    for utility_clearance_finding in records:
        item = utility_clearance_finding.frontage_recall_item.row
        view.append(
            {
                "id": item.lease_code,
                "title": item.promoted_name,
                "group": item.mall_zone,
                "passed": utility_clearance_finding.passes,
                "measurements": [
                    asdict(rule) for rule in utility_clearance_finding.checks
                ],
                "reasons": reasons(utility_clearance_finding),
                utility_clearance_finding.signal: round(
                    utility_clearance_finding.reserve, 4
                ),
            }
        )
    return view
