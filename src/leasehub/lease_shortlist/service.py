from .lease_fronts import explain_lease_shortlist, order_lease_shortlist


def build_lease_shortlist(determinations, pop_brief):
    return order_lease_shortlist(determinations, pop_brief)


def project_lease_shortlist(outcome):
    items = []
    for option in outcome.shown:
        row = option.utility_clearance_finding.frontage_recall_item.row
        items.append(
            {
                "id": row.lease_code,
                "title": row.promoted_name,
                "group": row.mall_zone,
                "rank": option.rank,
                "score": round(option.score_lease_shortlist, 6),
                "measures": row.measures,
                "components": {
                    key: round(value, 6) for key, value in option.components
                },
                "adjustment": option.adjustment,
                "交接测算": option.field_report,
            }
        )
    return items
