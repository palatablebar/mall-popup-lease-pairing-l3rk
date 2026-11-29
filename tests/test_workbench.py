from csv import DictReader
from io import StringIO
from fastapi.testclient import TestClient
from leasehub.api import app
from leasehub.cases import load_case

client = TestClient(app)


def test_workbench_and_health_launch():
    assert "商场快闪铺位配对" in client.get("/").text
    assert client.get("/healthz").json()["status"] == "ok"


def test_three_replay_cases_are_discoverable():
    assert {v["id"] for v in client.get("/api/scenarios").json()["items"]} == {
        "baseline",
        "exception",
        "late",
    }


def test_report_and_csv_agree():
    result = client.get("/api/replay/baseline").json()
    receipt = client.get("/api/evidence/baseline")
    assert receipt.headers["X-Replay-SHA256"] == result["digest"]
    rows = list(DictReader(StringIO(receipt.content.decode("utf-8-sig"))))
    assert len(rows) == sum(len(stage["rows"]) for stage in result["stages"])
    assert all(row["回放摘要"] == result["digest"] for row in rows)


def test_adjusted_query_is_executed_consistently():
    change = {"query": "notpresentzz", "limit": 1}
    reply = client.post("/api/replay/baseline", json=change).json()
    evidence = client.post("/api/evidence/baseline", json=change)
    assert reply["recommendations"] == []
    assert evidence.headers["X-Replay-SHA256"] == reply["digest"]


def test_error_request_and_unknown_case_are_distinct():
    assert client.post("/api/replay/baseline", json={"query": " "}).status_code == 422
    assert client.get("/api/replay/never-loaded").status_code == 404


def test_scope_cannot_return_restricted_records():
    example = load_case("baseline")
    assert client.post("/api/search", json=example).json()["recommendations"]
    response = client.get("/api/replay/baseline")
    assert "RES-" not in response.text and "未授权 " not in response.text


def test_exception_and_future_update_are_visible():
    first = client.get("/api/replay/baseline").json()
    denial = client.get("/api/replay/exception").json()
    after = client.get("/api/replay/late").json()
    assert first["recommendations"] and not denial["recommendations"]
    assert after["digest"] != first["digest"] and after["as_of"] > first["as_of"]
