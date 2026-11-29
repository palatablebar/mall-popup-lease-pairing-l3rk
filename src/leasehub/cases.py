from copy import deepcopy
from csv import DictWriter
from io import StringIO
from json import dumps, loads
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "sample_data" / "short_lease_book.json"


def load_case(key):
    dataset = loads(DATA.read_text(encoding="utf-8"))
    for raw in dataset["cases"]:
        if raw["id"] == key:
            return {**raw, "records": deepcopy(dataset["records"])}
    raise KeyError(key)


def list_cases():
    document = loads(DATA.read_text(encoding="utf-8"))
    return [{"id": case["id"], "label": case["label"]} for case in document["cases"]]


def csv_receipt(result):
    buffer = StringIO(newline="")
    writer = DictWriter(buffer, fieldnames=["环节", "编号", "项目", "明细", "回放摘要"])
    writer.writeheader()
    for panel in result["stages"]:
        for item in panel["rows"]:
            writer.writerow(
                {
                    "环节": safe_cell(panel["label"]),
                    "编号": safe_cell(item.get("id", "")),
                    "项目": safe_cell(item["title"]),
                    "明细": dumps(item, ensure_ascii=False, sort_keys=True),
                    "回放摘要": result["digest"],
                }
            )
    return buffer.getvalue().encode("utf-8-sig")


def safe_cell(value):
    text = str(value)
    return "'" + text if text.lstrip().startswith(("=", "+", "-", "@")) else text
