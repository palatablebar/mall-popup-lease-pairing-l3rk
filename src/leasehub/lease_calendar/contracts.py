from dataclasses import dataclass


@dataclass(frozen=True)
class LeaseUnit:
    lease_code: str
    promoted_name: str
    tenant_terms: str
    mall_zone: str
    approved_kw: int
    daily_rent: int
    build_hours: int
    utility_permits: frozenset[str]
    inspection_grade: int
    site_visits: int
    lease_validity: tuple[int, int]
    received_minute: int
    offer_revision: int
    lease_cancelled: bool
    allowed_teams: frozenset[str]
    existing_bookings: tuple[tuple[int, int], ...]
    electrical_record: tuple[tuple[str, int], ...]

    @property
    def measures(self):
        return self.approved_kw, self.daily_rent, self.build_hours


@dataclass(frozen=True)
class Catalogue:
    lease_calendar_visible: tuple[LeaseUnit, ...]
    exclusions: tuple[tuple[str, str], ...]
    inspected: int


def bounded_integer(raw, key, low, high):
    number = raw.get(key)
    if type(number) != int or not low <= number <= high:
        raise ValueError(key)
    return number


def nonempty(raw, field, upper):
    text = raw.get(field)
    if not isinstance(text, str) or not 1 <= len(text.strip()) <= upper:
        raise ValueError(field)
    return text.strip()


def labels(raw, field):
    data = raw.get(field, [])
    if not isinstance(data, list) or any(
        not isinstance(label, str) or not label for label in data
    ):
        raise ValueError(field)
    return frozenset(data)
