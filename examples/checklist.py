"""Find days when independent synthetic purchasing checks all pass."""
import argparse
from pathlib import Path
import sys

from commons_engine import DataError, Engine, VERSION, digest, encode, parse


ROOT = Path(__file__).resolve().parents[1]
PINS = {
    "offered": "f7dd97f1b64b7bd07eecd7a1be7c88dbbc7e08bb515c16dbc1ebf6d2f9dd8eef",
    "plan-support": "8e5ea1c1eaae5e344db068c367ceb371c5f2508ccc3e25bf09799d4753251ea1",
    "apply-list-schedule": "25859c4f0846a43d4013e721c04fb5e3bde34bdbf6f9e25159654101aecb4dbf",
    "satisfy-contract": "db2f3527f2d6239a02e7c10c91c69092ca0719dc5ae612b53d3e9fae52d4cc18",
}
NOTICE = ("Synthetic checklist only. All checks are independent. The anonymous contract "
          "has no link to the plan. Product support remains withheld.")


def load(name, root, stale, withdrawn):
    path = f"fixtures/{name}/knowledge.json"
    owner = "capability-index" if name == "satisfy-contract" else "software-index"
    holds = []
    info = {"owner": "software-commons/" + owner, "path": path, "expected": PINS[name],
            "holds": holds}
    if name in stale:
        holds.append("stale")
    if name in withdrawn:
        holds.append("withdrawn")
    if root is None:
        holds.append("missing")
    else:
        try:
            with (root / path).open("rb") as stream:
                data = stream.read(65537)
        except FileNotFoundError:
            holds.append("missing")
        except OSError:
            holds.append("unreadable")
        else:
            if len(data) > 65536:
                holds.append("oversize")
            else:
                info["observed"] = digest(data)
                if info["observed"] != PINS[name]:
                    holds.append("different-document")
    if holds:
        return info, None
    engine = Engine(parse(data))
    info["identity"] = engine.identity
    return info, engine


def intervals(days):
    """Combine consecutive successful days into half-open intervals."""
    result = []
    for day in days:
        if result and result[-1][1] == day:
            result[-1][1] += 1
        else:
            result.append([day, day + 1])
    return result


def compare(*, capability=None, seats=12, items=100, plan="team", release="2.1",
            operation="export", day=None, stale=(), withdrawn=(), dispute=()):
    if VERSION != "1.1.1":
        raise DataError("use Commons Engine 1.1.1")
    if not set(stale).union(withdrawn, dispute) <= PINS.keys():
        raise DataError("unknown document")
    if not all(type(x) is int and 1 <= x <= 10000 for x in (seats, items)):
        raise DataError("seats and items must each be integers from 1 through 10000")
    if day is not None and not (type(day) is int and 0 <= day <= 90):
        raise DataError("select one day from 0 through 90")
    if (plan not in ("team", "basic") or release not in ("2.1", "2.2")
            or operation not in ("read", "export", "import")):
        raise DataError("unknown example")
    documents, readers, calls = {}, {}, {}
    for name in PINS:
        source = capability if name == "satisfy-contract" else ROOT
        documents[name], readers[name] = load(name, source, stale, withdrawn)

    def ask(name, **inputs):
        inputs["id"] = "conflict" if name in dispute else "premise"
        reader = readers[name]
        answer = None if reader is None else reader.run(name, **inputs)
        reasons = list(documents[name]["holds"])
        if answer is not None:
            if answer["status"] != "unqualified":
                reasons.append(answer["status"])
            if answer["value"] is False:
                reasons.append("false")
            if answer["value"] is None and not reasons:
                reasons.append("unknown")
        ref = str(len(calls))
        calls[ref] = dict(operation=name, inputs=inputs, answer=answer, reasons=reasons)
        return ref

    listing = ask("plan-support", plan=plan, release=release, operation=operation, seats=seats)
    contracts = {role: ask("satisfy-contract", minimum=1, maximum=items,
                           requireUnique=True, canWrite=role == "write")
                 for role in ("read-only", "write")}
    days = range(91) if day is None else [day]
    regions = {}
    for region in ("north", "south"):
        calendar = []
        for when in days:
            offer = ask("offered", plan=plan, release=release, region=region, day=when)
            schedule = ask("apply-list-schedule", plan=plan, region=region, day=when,
                           currency="cr", taxBasis="included", period="monthly", purpose="list")
            calendar.append({"day": when, "offer": offer, "schedule": schedule})

        def passing(*fixed, require_list=False):
            def ready(row):
                refs = [*fixed, row["offer"]]
                if require_list:
                    refs.append(row["schedule"])
                return all(calls[ref]["answer"] is not None
                           and calls[ref]["answer"]["value"] is True
                           and not calls[ref]["reasons"] for ref in refs)
            return intervals(row["day"] for row in calendar if ready(row))

        regions[region] = {
            "calendar": calendar, "listing_and_offer": passing(listing),
            "checklists": {
                role: {"without_list": passing(listing, contract),
                       "with_list": passing(listing, contract, require_list=True)}
                for role, contract in contracts.items()
            },
        }
    return dict(notice=NOTICE, product_support="withheld", documents=documents, calls=calls,
                listing=listing, contracts=contracts, regions=regions)


def display(report):
    def show(ranges):
        return " ".join(f"[{start},{stop})" for start, stop in ranges) or "none"

    def label(ref):
        return ", ".join(report["calls"][ref]["reasons"]) or "true"

    print(report["notice"])
    listing = report["calls"][report["listing"]]["inputs"]
    maximum = report["calls"][report["contracts"]["write"]]["inputs"]["maximum"]
    print(f"Plan {listing['plan']}  Release {listing['release']}  Operation {listing['operation']}  "
          f"Seats {listing['seats']}  Separate contract range 1 through {maximum}")
    print("Intervals include the first day and exclude the last. None means no confirmed overlap.")
    print("Plan listing", label(report["listing"]))
    width = max(24, 2 + max(len(label(ref)) for ref in report["contracts"].values()))
    print(f"{'Region':<9}{'Listing + offer':<18}{'Caller':<12}{'Contract':<{width}}"
          f"{'Without list':<16}With list")
    for region, item in report["regions"].items():
        for role, ranges in item["checklists"].items():
            print(f"{region:<9}{show(item['listing_and_offer']):<18}{role:<12}"
                  f"{label(report['contracts'][role]):<{width}}{show(ranges['without_list']):<16}"
                  f"{show(ranges['with_list'])}")
        for field in ("offer", "schedule"):
            problems = {}
            for row in item["calendar"]:
                for reason in report["calls"][row[field]]["reasons"]:
                    problems.setdefault(reason, []).append(row["day"])
            for reason, days in problems.items():
                print(f"  {field} {reason} on {show(intervals(days))}")


def main():
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    cli.add_argument("--capability", type=Path, help="trusted local Capability Index checkout")
    cli.add_argument("--plan", choices=["team", "basic"], default="team")
    cli.add_argument("--release", choices=["2.1", "2.2"], default="2.1")
    cli.add_argument("--operation", choices=["read", "export", "import"], default="export")
    cli.add_argument("--seats", type=int, default=12)
    cli.add_argument("--items", type=int, default=100, help="upper end of the required range")
    cli.add_argument("--day", type=int, help="show only this day, 0 through 90")
    for flag in ("stale", "withdrawn", "dispute"):
        cli.add_argument("--" + flag, action="append", choices=PINS, default=[])
    cli.add_argument("--json", action="store_true", help="include all requests and full traces")
    args = vars(cli.parse_args())
    emit = args.pop("json")
    try:
        report = compare(**args)
    except DataError as exc:
        cli.error(str(exc))
    if emit:
        sys.stdout.buffer.write(encode(report))
    else:
        display(report)


if __name__ == "__main__":
    main()
