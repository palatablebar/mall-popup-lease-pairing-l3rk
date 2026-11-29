from dataclasses import dataclass
from ..utility_clearance.contracts import LeaseClearance


@dataclass(frozen=True)
class Option:
    utility_clearance_finding: LeaseClearance
    score_lease_shortlist: float
    components: tuple[tuple[str, float], ...]
    rank: int = 0
    adjustment: str = ""
    field_report: dict | None = None

    @property
    def code(self):
        return self.utility_clearance_finding.frontage_recall_item.row.lease_code

    @property
    def group(self):
        return self.utility_clearance_finding.frontage_recall_item.row.mall_zone


@dataclass(frozen=True)
class LeaseOptions:
    shown: tuple[Option, ...]
    remaining: tuple[str, ...]
    eligible: int
