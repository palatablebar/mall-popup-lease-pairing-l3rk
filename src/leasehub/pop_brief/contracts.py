from dataclasses import dataclass
from unicodedata import normalize

LABELS = ("供电", "租金", "可布展")
UNITS = ("kW", "元/日", "小时")
DEFAULTS = (18, 3500, 8)
MUST_HAVE, *RESTRICTED = ("给排水", "重油烟", "碳钢风管")


@dataclass(frozen=True)
class SearchTerm:
    key: str
    start: int
    stop: int
    derived: bool = False


@dataclass(frozen=True)
class PopLease:
    query: str
    as_of: int
    approved_kw: int
    daily_rent: int
    build_hours: int
    limit: int
    principal: str
    window: tuple[int, int]
    essentials: tuple[str, ...]
    terms: tuple[SearchTerm, ...]

    @property
    def need(self):
        return self.approved_kw, self.daily_rent, self.build_hours


def pop_brief_integer(value, field, low, high):
    if type(value) is not int or not low <= value <= high:
        raise ValueError(f"{field}需要 {low}–{high} 的整数")
    return value


def pop_brief_label(value, field, limit):
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise ValueError(f"{field}需要 1–{limit} 字符")
    if any(ord(char) < 32 and char not in "\t\n" for char in value):
        raise ValueError(f"{field}包含控制字符")
    return value.strip()
