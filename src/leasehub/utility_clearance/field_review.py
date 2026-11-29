from dataclasses import dataclass

FACT_KEYS = ("single_phase", "certificate_kw", "surcharge")


@dataclass(frozen=True)
class FieldCheck:
    constraints: tuple[str, ...]
    reserve: float
    signal: str


def verify_utility_clearance_site(row, pop_brief):
    electrical_record = dict(row.electrical_record)
    missing = set(FACT_KEYS) - electrical_record.keys()
    if missing:
        return FieldCheck(
            tuple("现场未登记/" + key for key in sorted(missing)),
            0.0,
            "含清场费后的预算余量",
        )
    veto = []
    single_phase = electrical_record["single_phase"]
    approved_feed = min(electrical_record["certificate_kw"], row.approved_kw)
    if single_phase < (pop_brief.approved_kw + 1) // 2:
        veto.append("独立回路无法带动半数设备")
    if approved_feed < pop_brief.approved_kw:
        veto.append("验收铭牌功率不足")
    all_in_rent = row.daily_rent + electrical_record["surcharge"]
    if all_in_rent > pop_brief.daily_rent:
        veto.append("含清场费租金超上限")
    value = max(0, pop_brief.daily_rent - all_in_rent) / max(1, pop_brief.daily_rent)
    return FieldCheck(tuple(veto), min(1.0, max(0.0, value)), "含清场费后的预算余量")
