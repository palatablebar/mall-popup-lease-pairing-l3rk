from .field_review import verify_utility_clearance_site
from .contracts import (
    LeaseClearance,
    CONDITIONS,
    MEASURE_LABELS,
    MEASURE_UNITS,
    RESTRICTED,
    RuleCheck,
)


def signed_room(actual, limit, operation):
    if operation == "min":
        return actual - limit
    if operation == "max":
        return limit - actual
    return int(operation[1:]) - abs(actual - limit)


def check_utility_clearance(frontage_recall_item, pop_brief):
    row = frontage_recall_item.row
    checks = []
    for label, unit, operation, observed, threshold in zip(
        MEASURE_LABELS,
        MEASURE_UNITS,
        CONDITIONS,
        row.measures,
        pop_brief.need,
    ):
        checks.append(
            RuleCheck(
                label,
                operation,
                observed,
                threshold,
                signed_room(observed, threshold, operation),
                unit,
            )
        )
    lacking = tuple(sorted(set(pop_brief.essentials) - row.utility_permits))
    blocks = tuple(tag for tag in RESTRICTED if tag in row.utility_permits)
    violations = issue_utility_clearance_codes(
        tuple(checks), frontage_recall_item, pop_brief
    )
    field = verify_utility_clearance_site(row, pop_brief)
    return LeaseClearance(
        frontage_recall_item,
        tuple(checks),
        lacking,
        blocks,
        (*violations, *field.constraints),
        field.reserve,
        field.signal,
    )


def group_results(verdicts):
    counts = {}
    for item in verdicts:
        group = item.frontage_recall_item.row.mall_zone
        passed, total = counts.get(group, (0, 0))
        counts[group] = (passed + item.passes, total + 1)
    return dict(sorted(counts.items()))


def issue_utility_clearance_codes(checks, frontage_recall_item, pop_brief):
    failures = [
        f"{rule.label}/余额不足" if rule.operator == "min" else f"{rule.label}/超额"
        for rule in checks
        if not rule.passes
    ]
    if frontage_recall_item.row.site_visits == 0:
        failures.append("未采集现场复核数据")
    return tuple(failures)
