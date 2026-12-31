"""Offline exercise for the adjacent invented fixture. No publication path."""
import argparse
from datetime import date
from itertools import product
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
KIND = "software-index-synthetic-offer-window/0.1.0"
DIMENSIONS = ("build", "edition", "channel")
CELLS = set(product(("a.7", "b.2"), ("base", "plus"), ("package", "image")))
GAPS = ("unknown", "insufficient", "untested", "inapplicable", "conditional",
        "conflicting", "withdrawn", "stale", "ambiguous")
DATES = ("release_by", "deploy", "through")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"duplicate key {key}")
        result[key] = value
    return result


def load_fixture():
    raw = (HERE / "synthetic.json").read_text(encoding="utf-8")
    return json.loads(raw, object_pairs_hook=unique)


def fields(record, keys):
    require(isinstance(record, dict) and set(record) == set(keys),
            f"expected exactly {keys}")


def day(value):
    require(isinstance(value, str) and date.fromisoformat(value).isoformat() == value,
            f"expected YYYY-MM-DD, got {value!r}")
    return value  # Validated calendar dates sort lexically.


def window(value):
    require(isinstance(value, list) and len(value) == 2 and day(value[0]) < day(value[1]),
            "expected a nonempty half-open interval")
    return value


def assess(offer, build, request):
    """Check all premises, retaining gaps even for a decisive exclusion."""
    deploy = request["deploy"]
    failures, gaps = [], {}
    for field in ("offer", "component", "feature", "service"):
        if offer[field] in GAPS:
            gaps[field] = offer[field]
    released = build["released"]
    if released in GAPS:
        gaps["released"] = released
    elif day(released) > request["release_by"]:
        failures.append("late-release")
    if "offer" not in gaps:
        start, end = window(offer["offer"])
        require("released" in gaps or start >= released, "offer precedes release")
        if not start <= deploy < end:
            failures.append("outside-offer")
    if "component" not in gaps:
        require(offer["component"] in ("e.31", "e.43"), "unknown component build")
        if offer["component"] != build["component"]:
            gaps["component"] = "build-mismatch"
    if "feature" not in gaps:
        feature = offer["feature"]
        require(feature in ("included", "excluded", "add-on-only"), "invalid feature")
        if "component" in gaps:
            gaps["feature"] = "unbound-component"
        elif feature != "included":
            failures.append("feature-excluded" if feature == "excluded" else feature)
    if "service" not in gaps:
        start, end = window(offer["service"])
        if start > deploy:
            failures.append("service-starts-late")
        if end <= request["through"]:
            failures.append("service-ends-early")
    outcome = "excluded" if failures else "unresolved" if gaps else "match"
    return {"outcome": outcome, "failures": failures, "gaps": gaps}


def compare(data, **dates):
    fields(data, ("kind", "scope", "request", "builds", "offers"))
    require(data["kind"] == KIND, "synthetic fixture only")
    scope = data["scope"]
    require(scope == {
        "product": "fictional-storage-suite", "region": "laboratory", "target": "lab-x64",
        "operation": "fixture-online-rebuild-v1", "component": "fixture-engine",
        "maintenance": "standard-fixes",
    }, "unsupported scenario")
    fields(data["request"], DATES)
    request = data["request"] | dates
    fields(request, DATES)
    cutoff, deploy, through = map(day, (request[key] for key in DATES))
    require(cutoff <= deploy <= through, "require release_by <= deploy <= through")
    builds = data["builds"]
    fields(builds, ("a.7", "b.2"))
    for key, release, component in (("a.7", "A", "e.31"), ("b.2", "B", "e.43")):
        build = builds[key]
        fields(build, ("release", "released", "component"))
        require((build["release"], build["component"]) == (release, component),
                "unsupported release or component binding")
    require(isinstance(data["offers"], list), "expected an offer list")
    results = {}
    for offer in data["offers"]:
        fields(offer, DIMENSIONS + ("offer", "component", "feature", "service"))
        key = tuple(offer[k] for k in DIMENSIONS)
        require(all(isinstance(part, str) for part in key) and key in CELLS,
                f"unexpected alternative {key}")
        require(key not in results, f"duplicate alternative {key}")
        results[key] = {**dict(zip(DIMENSIONS, key)), **assess(offer, builds[key[0]], request)}
    require(results.keys() == CELLS, "missing alternative, record gaps explicitly")
    counts = {status: sum(r["outcome"] == status for r in results.values())
              for status in ("match", "excluded", "unresolved")}
    return {"fixture": KIND, "status": "unqualified", "request": request, "scope": scope,
            "counts": counts, "alternatives": [results[k] for k in sorted(results)]}


class SingleDate(argparse.Action):
    def __call__(self, parser, namespace, values, option_string=None):
        if hasattr(namespace, self.dest):
            raise argparse.ArgumentError(self, "supply this date only once")
        setattr(namespace, self.dest, values)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for field in DATES:
        parser.add_argument("--" + field.replace("_", "-"), metavar="YYYY-MM-DD",
                            default=argparse.SUPPRESS, action=SingleDate)
    try:
        result = compare(load_fixture(), **vars(parser.parse_args()))
    except (ValueError, OSError) as error:
        parser.error(str(error))
    sys.stdout.buffer.write((json.dumps(result, sort_keys=True, separators=(",", ":")) + "\n").encode())
