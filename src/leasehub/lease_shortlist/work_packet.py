def decision_packet(pick, brief):
    location = pick.utility_clearance_finding.frontage_recall_item.row
    facility = dict(location.electrical_record)
    allocation = min(location.approved_kw, facility["certificate_kw"])
    left = allocation - brief.approved_kw
    all_in = location.daily_rent + facility["surcharge"]
    return {
        "二次验收功率": allocation,
        "可增机电负载": left,
        "实付日租": all_in,
        "预算留余": brief.daily_rent - all_in,
        "独立供电比例": round(facility["single_phase"] / max(1, allocation), 3),
    }


def lease_shortlist_preferences(schedule, ticket, margin, review, found):
    budget_fraction = schedule["预算留余"] / max(1, ticket.daily_rent)
    certificate_ratio = schedule["独立供电比例"]
    if certificate_ratio >= 0.6:
        insurance_relief = min(0.17, certificate_ratio * 0.16)
    else:
        insurance_relief = 0
    build_margin = margin[2]
    return (
        ("出租匹配", 0.34 * found),
        ("独立回路余量", insurance_relief),
        ("现场复核可信度", 0.19 * review),
        ("日租节约", 0.14 * budget_fraction),
        ("可布展余时", 0.15 * build_margin),
    )
