def review_packet(rows, order_spec):
    bills = {}
    for candidate in rows:
        zone = candidate["group"]
        receipt = bills.setdefault(zone, [])
        receipt.append((candidate["实付日租"], candidate["预算留余"], candidate["id"]))
        if candidate["实付日租"] + candidate["预算留余"] != order_spec.daily_rent:
            raise ValueError("租金与预算结余不一致")
    by_zone = {zone: sorted(bill)[0][2] for zone, bill in sorted(bills.items())}
    return {
        "分区最低实租方案": by_zone,
        "预计单铺最高租金": max((row["实付日租"] for row in rows), default=None),
        "可覆盖机电高峰": [row["id"] for row in rows if row["可增机电负载"] >= 5],
        "配电最小留余": min((row["可增机电负载"] for row in rows), default=None),
    }
