"""铺位档期公开入口。"""


def measurements(values):
    return dict(zip(("approved_kw", "daily_rent", "build_hours"), values, strict=True))
