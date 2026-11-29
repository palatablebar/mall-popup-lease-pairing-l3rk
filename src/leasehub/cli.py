from argparse import ArgumentParser
from pathlib import Path
from json import dumps, loads
from .cases import list_cases, load_case, csv_receipt
from .workflow import run_case


def main():
    console = ArgumentParser(prog="leasehub", description="商场快闪铺位配对")
    sub = console.add_subparsers(required=True, dest="command")
    index = sub.add_parser("list")
    index.set_defaults(handle=print_lease_calendar)
    replay = sub.add_parser("replay")
    replay.add_argument("scenario")
    replay.add_argument("--query")
    replay.add_argument("--csv", type=Path)
    replay.set_defaults(handle=run_pop_brief)
    custom = sub.add_parser("search")
    custom.add_argument("case", type=Path)
    custom.set_defaults(handle=run_document)
    options = console.parse_args()
    try:
        result = options.handle(options)
    except (OSError, ValueError, KeyError) as problem:
        console.error(str(problem))
    print(dumps(result, ensure_ascii=False))


def print_lease_calendar(options):
    return list_cases()


def run_pop_brief(options):
    document = load_case(options.scenario)
    if options.query is not None:
        document["request"]["query"] = options.query
    receipt = run_case(document)
    if options.csv:
        options.csv.write_bytes(csv_receipt(receipt))
    return receipt


def run_document(options):
    payload = loads(options.case.read_text(encoding="utf-8"))
    return run_case(payload)


if __name__ == "__main__":
    main()
