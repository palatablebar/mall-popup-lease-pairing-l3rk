from pathlib import Path
from fastapi import APIRouter, FastAPI, HTTPException
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from .cases import csv_receipt, list_cases, load_case
from .workflow import run_case

assets = Path(__file__).with_name("web")
app = FastAPI(title="商场快闪铺位配对", version="1.0")
app.mount("/static", StaticFiles(directory=assets))
workbench = APIRouter()


@workbench.get("/", include_in_schema=False)
def pop_brief_desk():
    return FileResponse(assets / "index.html", media_type="text/html")


@workbench.get("/healthz")
def health():
    return dict(project=app.title, status="ok")


@workbench.get("/api/scenarios")
def list_lease_calendar():
    return {"items": list_cases()}


def open_pop_brief(key):
    try:
        return load_case(key)
    except KeyError:
        raise HTTPException(status_code=404, detail="该场景不存在") from None


@workbench.get("/api/scenarios/{key}")
def read_pop_brief(key: str):
    return open_pop_brief(key)["request"]


def review_utility_clearance(case):
    try:
        return run_case(case)
    except ValueError as invalid:
        raise HTTPException(422, detail=str(invalid)) from invalid


@workbench.get("/api/replay/{key}")
def restore_lease_shortlist(key: str):
    return review_utility_clearance(open_pop_brief(key))


@workbench.post("/api/replay/{key}")
def override_lease_shortlist(key: str, request: dict):
    return review_utility_clearance(open_pop_brief(key) | {"request": request})


@workbench.post("/api/search")
def audit_user_data(case: dict):
    return review_utility_clearance(case)


def dump_tenant_handover(payload):
    headers = {"X-Replay-SHA256": payload["digest"]}
    headers["Content-Disposition"] = 'attachment; filename="leasehub-evidence.csv"'
    return Response(csv_receipt(payload), headers=headers, media_type="text/csv")


@workbench.get("/api/evidence/{key}")
def read_tenant_handover(key: str):
    return dump_tenant_handover(restore_lease_shortlist(key))


@workbench.post("/api/evidence/{key}")
def override_tenant_handover(key: str, request: dict):
    return dump_tenant_handover(override_lease_shortlist(key, request))


app.include_router(workbench)
