from .frontage_bm25 import collect_frontage_recall


def find_frontage_recall(pop_brief, lease_calendar_snapshot):
    return collect_frontage_recall(
        pop_brief, lease_calendar_snapshot.lease_calendar_visible
    )


def project_frontage_recall(hits):
    return [
        {
            "id": frontage_recall_item.row.lease_code,
            "title": frontage_recall_item.row.promoted_name,
            "group": frontage_recall_item.row.mall_zone,
            "score": round(frontage_recall_item.score, 6),
            "matched": frontage_recall_item.matched,
            "channelRanks": dict(frontage_recall_item.signals),
            "通道原分": {
                label: round(value, 6)
                for label, value in frontage_recall_item.signal_scores
            },
        }
        for frontage_recall_item in hits
    ]
