from .tenant_book import build_lease_calendar


def replay_lease_calendar(records, *, as_of, window, principal):
    return build_lease_calendar(records, as_of, window, principal)


def visible_lease_calendar(catalogue):
    lease_calendar_rows = []
    for item in catalogue.lease_calendar_visible:
        lease_calendar_rows.append(
            {
                "id": item.lease_code,
                "title": item.promoted_name,
                "group": item.mall_zone,
                "revision": item.offer_revision,
                "from": item.lease_validity[0],
                "to": item.lease_validity[1],
            }
        )
    rejected = [
        {"id": code, "reason": reason}
        for code, reason in catalogue.exclusions
        if reason != "RESTRICTED_READER"
    ]
    return lease_calendar_rows, rejected
