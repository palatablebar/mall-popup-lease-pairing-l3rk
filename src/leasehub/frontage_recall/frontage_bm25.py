from collections import Counter
from math import log, log1p, sqrt
from .contracts import Frontage, frontage_recall_make_channel
from .field_signal import context_channel
from ..pop_brief.service import segments


def frontage_recall_keywords(text):
    return {term.key for term in segments(text)}


def frontage_recall_query_coverage(terms, records):
    wanted = {term.key for term in terms if not term.derived}
    return (
        {
            row.lease_code: len(
                frontage_recall_keywords(row.tenant_terms).intersection(wanted)
            )
            / len(wanted)
            for row in records
        }
        if wanted
        else {}
    )


def frontage_recall_merge_ranks(channels, offset=12):
    if type(offset) is not int or offset < 1:
        raise ValueError("融合平滑参数必须为正整数")
    ranking = {}
    for stream, candidates in channels.items():
        history = set()
        former = None
        rank = 0
        for place, frontage_recall_item in enumerate(candidates, 1):
            if frontage_recall_item.id in history:
                raise ValueError(f"{stream} 召回重复 {frontage_recall_item.id}")
            history.add(frontage_recall_item.id)
            if former != frontage_recall_item.score:
                rank = place
            ranking.setdefault(frontage_recall_item.id, []).append((stream, rank))
            former = frontage_recall_item.score
    return {
        key: (sum(1 / (offset + rank) for _, rank in ranks), tuple(ranks))
        for key, ranks in ranking.items()
    }


def collect_frontage_recall(pop_brief, lease_calendar_rows):
    terms = pop_brief.terms
    if not lease_calendar_rows or not terms:
        return ()
    keys = {item.key for item in terms}
    indexed = {item.lease_code: item for item in lease_calendar_rows}
    main = score_frontage_recall(keys, lease_calendar_rows)
    cover = frontage_recall_query_coverage(terms, lease_calendar_rows)
    field = dict(context_channel(pop_brief, lease_calendar_rows))
    signals = {"倒排 BM25": main, "必要词覆盖": cover, "机电租金": field}
    filtered = {
        key: frontage_recall_make_channel(items) for key, items in signals.items()
    }
    fused = frontage_recall_merge_ranks(filtered)
    matches = []
    for code, (score, ranks) in sorted(
        fused.items(), key=lambda pair: (-pair[1][0], pair[0])
    ):
        row = indexed[code]
        common = keys & frontage_recall_keywords(
            row.tenant_terms + " " + row.promoted_name
        )
        observed = tuple((label, signals[label][code]) for label, _ in ranks)
        matches.append(Frontage(row, score, ranks, tuple(sorted(common)), observed))
    return tuple(matches)


def score_frontage_recall(keys, records):
    words = {
        r.lease_code: Counter(term.key for term in segments(r.tenant_terms))
        for r in records
    }
    average = sum(sum(counts.values()) for counts in words.values()) / len(words) or 1
    occurrences = Counter(term for counts in words.values() for term in counts)
    result = {}
    for code, counts in words.items():
        normalization = 1.25 * (0.27 + 0.73 * sum(counts.values()) / average)
        result[code] = sum(
            log1p((len(words) - occurrences[key] + 0.5) / (occurrences[key] + 0.5))
            * counts[key]
            * 2.25
            / (counts[key] + normalization)
            for key in sorted(keys & counts.keys())
        )
    return result
