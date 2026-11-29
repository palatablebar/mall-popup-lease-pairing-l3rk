from collections import defaultdict
from .contracts import LeaseUnit, Catalogue, bounded_integer, labels, nonempty


def lease_calendar_interval(bounds, label):
    if (
        not isinstance(bounds, (tuple, list))
        or len(bounds) != 2
        or any(type(value) is not int or value < 0 for value in bounds)
        or bounds[0] >= bounds[1]
    ):
        raise ValueError(label)
    return tuple(bounds)


def parse_lease_calendar_entry(sheet):
    if not isinstance(sheet, dict):
        raise ValueError("object")
    start, stop = lease_calendar_interval(sheet.get("effective"), "effective")
    bookable = sheet.get("withdrawn", False)
    slots = sheet.get("reservations", [])
    if type(bookable) is not bool or not isinstance(slots, list):
        raise ValueError("state")
    windows = tuple(
        sorted({lease_calendar_interval(slot, "reservation") for slot in slots})
    )
    check = lease_calendar_decode_limits(sheet)
    return LeaseUnit(
        lease_code=nonempty(sheet, "code", 36),
        promoted_name=nonempty(sheet, "title", 120),
        tenant_terms=nonempty(sheet, "description", 500),
        mall_zone=nonempty(sheet, "group", 60),
        **measurements(check),
        utility_permits=labels(sheet, "permits"),
        inspection_grade=bounded_integer(sheet, "grade", 0, 100),
        site_visits=bounded_integer(sheet, "observations", 0, 1000000),
        lease_validity=(start, stop),
        received_minute=bounded_integer(sheet, "recorded", 0, 1000000),
        offer_revision=bounded_integer(sheet, "revision", 1, 1000000),
        lease_cancelled=bookable,
        allowed_teams=labels(sheet, "readers"),
        existing_bookings=windows,
        electrical_record=lease_calendar_decode_site(sheet),
    )


def lease_calendar_decode_limits(data):
    numbers = data.get("measures")
    if (
        not isinstance(numbers, list)
        or len(numbers) != 3
        or any(type(n) is not int or n < 0 or n > 10000000 for n in numbers)
    ):
        raise ValueError("measures")
    return tuple(numbers)


def lease_calendar_decode_site(data):
    body = data.get("facts", {})
    if not isinstance(body, dict) or any(
        not isinstance(key, str) or type(number) is not int
        for key, number in body.items()
    ):
        raise ValueError("facts")
    return tuple(sorted(body.items()))


def build_lease_calendar(lease_calendar_rows, as_of, window, principal):
    if not isinstance(lease_calendar_rows, list) or len(lease_calendar_rows) > 600:
        raise ValueError("案卷需要列表且最多 600 条记录")
    inspected = defaultdict(list)
    exclusions = []
    for index, raw in enumerate(lease_calendar_rows):
        try:
            item = parse_lease_calendar_entry(raw)
        except ValueError as defect:
            exclusions.append((f"记录{index + 1}", f"BAD_RECORD/{defect}"))
            continue
        inspected[item.lease_code].append(item)
    lease_calendar_visible = []
    for code, timeline in sorted(inspected.items()):
        lease_calendar_entry, reason = choose_lease_calendar_revision(
            timeline, as_of, window, principal
        )
        if reason:
            exclusions.append((code, reason))
        else:
            lease_calendar_visible.append(lease_calendar_entry)
    return Catalogue(
        tuple(lease_calendar_visible),
        tuple(sorted(exclusions)),
        len(lease_calendar_rows),
    )


def lease_calendar_visible_at(item, minute):
    start, stop = item.lease_validity
    return item.received_minute <= minute and start <= minute < stop


def lease_calendar_latest(lease_calendar_rows, key):
    if not lease_calendar_rows:
        return None, "NO_ACTIVE_REVISION"
    version = max(key(item) for item in lease_calendar_rows)
    leaders = {item for item in lease_calendar_rows if key(item) == version}
    if len(leaders) != 1:
        return None, "REVISION_COLLISION"
    lease_calendar_entry = leaders.pop()
    return (
        (None, "WITHDRAWN")
        if lease_calendar_entry.lease_cancelled
        else (lease_calendar_entry, "")
    )


def choose_lease_calendar_revision(timeline, minute, slot, reader):
    lease_calendar_entry, failure = lease_calendar_latest(
        [r for r in timeline if lease_calendar_visible_at(r, minute)],
        lambda r: (r.offer_revision, r.received_minute),
    )
    if failure:
        return None, failure
    if (
        lease_calendar_entry.allowed_teams
        and reader not in lease_calendar_entry.allowed_teams
    ):
        return None, "RESTRICTED_READER"
    if slot[1] > lease_calendar_entry.lease_validity[1]:
        return None, "SPAN_NOT_COVERED"
    for start, stop in lease_calendar_entry.existing_bookings:
        if start < slot[1] and slot[0] < stop:
            return None, "BOOKING_OVERLAP"
    return lease_calendar_entry, ""


def measurements(values):
    return dict(zip(("approved_kw", "daily_rent", "build_hours"), values, strict=True))
