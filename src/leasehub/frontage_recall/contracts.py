from dataclasses import dataclass
from ..lease_calendar.contracts import LeaseUnit


@dataclass(frozen=True)
class Signal:
    id: str
    score: float


@dataclass(frozen=True)
class Frontage:
    row: LeaseUnit
    score: float
    signals: tuple[tuple[str, int], ...]
    matched: tuple[str, ...]
    signal_scores: tuple[tuple[str, float], ...]


def frontage_recall_make_channel(weights):
    return tuple(
        Signal(item, score)
        for item, score in sorted(weights.items(), key=lambda pair: (-pair[1], pair[0]))
        if score > 0
    )
