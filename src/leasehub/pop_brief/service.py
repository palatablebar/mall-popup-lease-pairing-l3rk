from .contracts import (
    PopLease,
    DEFAULTS,
    LABELS,
    MUST_HAVE,
    RESTRICTED,
    UNITS,
    pop_brief_label,
    pop_brief_integer,
)
from .tenant_terms import interpret, segments


ALLOWED = frozenset(
    {"query", "as_of", "limit", "thresholds", "principal", "window", "essentials"}
)


def pop_brief_fields(raw):
    if not isinstance(raw, dict):
        raise ValueError("请求应为对象")
    unknown = set(raw) - ALLOWED
    if unknown:
        raise ValueError("未识别字段 " + ", ".join(sorted(unknown)))
    return raw


def pop_brief_limits(values):
    if not isinstance(values, (list, tuple)) or len(values) != 3:
        raise ValueError("需要三项业务边界")
    return tuple(
        pop_brief_integer(quantity, label, 0, 10000000)
        for label, quantity in zip(LABELS, values)
    )


def pop_brief_window(raw, start):
    if not isinstance(raw, (tuple, list)) or len(raw) != 2:
        raise ValueError("工作窗需要起止时点")
    first, last = (pop_brief_integer(at, "工作窗", 0, 600000) for at in raw)
    if first < start or first >= last:
        raise ValueError("工作窗须在回放时点之后并且终点大于起点")
    return first, last


def pop_brief_requirements(raw):
    if not isinstance(raw, (tuple, list)) or len(raw) > 6:
        raise ValueError("业务资格最多六项")
    return tuple(
        dict.fromkeys(
            (MUST_HAVE, *(pop_brief_label(label, "资格", 32) for label in raw))
        )
    )


def parse_pop_brief(data):
    business = pop_brief_fields(data)
    submitted = pop_brief_label(business.get("query"), "入驻申请", 180)
    moment = pop_brief_integer(business.get("as_of", 120), "回放时点", 0, 525600)
    workload = pop_brief_limits(business.get("thresholds", DEFAULTS))
    span = pop_brief_window(business.get("window", [moment, moment + 6]), moment)
    required = pop_brief_requirements(business.get("essentials", [MUST_HAVE]))
    return PopLease(
        submitted,
        moment,
        *workload,
        pop_brief_integer(business.get("limit", 3), "推荐上限", 1, 20),
        pop_brief_label(business.get("principal", "desk"), "班组", 30),
        span,
        required,
        interpret(submitted),
    )


def annotate_pop_brief(pop_brief):
    return [
        {
            "term": item.key,
            "source": pop_brief.query[item.start : item.stop],
            "span": [item.start, item.stop],
            "derived": item.derived,
        }
        for item in pop_brief.terms
    ]


def explain_pop_brief(pop_brief):
    limits = [
        f"{field} {amount} {unit}"
        for field, amount, unit in zip(LABELS, pop_brief.need, UNITS)
    ]
    return {
        "业务限制": limits,
        "班组": pop_brief.principal,
        "时点": pop_brief.as_of,
        "工作窗": list(pop_brief.window),
        "准入资格": list(pop_brief.essentials),
        "排除": list(RESTRICTED),
    }
