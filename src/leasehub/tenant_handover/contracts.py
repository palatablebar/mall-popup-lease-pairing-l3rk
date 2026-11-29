from dataclasses import dataclass


@dataclass(frozen=True)
class ReviewMetrics:
    ndcg: float | None
    recall: float | None
    assessed: int
    precision: float | None
    status: str


@dataclass(frozen=True)
class TenantReceipt:
    input_count: int
    recalled: int
    passed: int
    selected: int
    counts: dict[str, int]
    metrics: ReviewMetrics
    rows: tuple[dict, ...]
    action_metrics: dict


def valid_judgments(labels):
    if not isinstance(labels, dict) or len(labels) > 600:
        raise ValueError("评审标记应为编号到 0–3 等级的映射")
    for key, value in labels.items():
        if (
            not isinstance(key, str)
            or not key
            or type(value) is not int
            or not 0 <= value <= 3
        ):
            raise ValueError("评审等级应在 0 到 3 之间")
    return labels
