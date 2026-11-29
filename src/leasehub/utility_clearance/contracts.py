from dataclasses import dataclass
from ..frontage_recall.contracts import Frontage

MEASURE_LABELS = ("供电", "租金", "可布展")
MEASURE_UNITS = ("kW", "元/日", "小时")
CONDITIONS = ("min", "max", "min")
RESTRICTED = ("重油烟", "碳钢风管")


@dataclass(frozen=True)
class RuleCheck:
    label: str
    operator: str
    actual: int
    target: int
    margin: int
    unit: str

    @property
    def passes(self):
        return self.margin >= 0


@dataclass(frozen=True)
class LeaseClearance:
    frontage_recall_item: Frontage
    checks: tuple[RuleCheck, ...]
    missing: tuple[str, ...]
    blocks: tuple[str, ...]
    breaches: tuple[str, ...]
    reserve: float
    signal: str

    @property
    def passes(self):
        return not (self.missing or self.blocks or self.breaches)
