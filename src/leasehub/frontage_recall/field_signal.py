def context_channel(search, units):
    keyword = {term.key for term in search.terms if not term.derived}
    for unit in units:
        if not keyword.intersection(unit.tenant_terms.split()):
            continue
        subfeeds = dict(unit.electrical_record)
        circuits = subfeeds.get("single_phase")
        if circuits is None:
            continue
        efficiency = circuits / max(1, unit.approved_kw)
        affordability = search.daily_rent / max(
            1, unit.daily_rent + subfeeds.get("surcharge", 0)
        )
        yield unit.lease_code, efficiency * min(1, affordability)
