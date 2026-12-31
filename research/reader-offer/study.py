"""SW-READER-01. Offline configuration probe. No authority or production input."""
import argparse
import csv
from hashlib import sha256
import io
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

MAP = "a42a1f9edf1ab036da67f8c6dfaacfdb16cce6e9f48ab85a9b762313c8c54c44"
WHEELS = {
    "1.1.1": "f4002eb944e1aea346027a8c85a0a3a2dfbf8bf2325229259da65c56ad1cee47",
    "1.2.1": "23348dcad9fa1f8ce1faef6c4f9ee45b66bfba6e9c6c187ba6f30594338b65b1",
}
CASES = ("local", "renamed", "repurposed", "exact", "missing", "different",
         "withdrawn", "disputed", "blocked")
DEMAND = {"show": "traverse", "prepare": "dependencies"}
REQUEST = {"id": "ship"}
PROFILE = "software-commons/1.0"


def encode(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()


def digest(value):
    return sha256(encode(value)).hexdigest()


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def check_blob(row, data):
    lines = data.splitlines(keepends=True)
    first, last = int(row["first"]), int(row["last"])
    start, stop = int(row["start"]), int(row["stop"])
    require(sha256(data).hexdigest() == row["sha256"] and
            1 <= first <= last <= len(lines) and
            start == len(b"".join(lines[:first - 1])) and
            stop == len(b"".join(lines[:last])) and
            sha256(data[start:stop]).hexdigest() == row["span_sha256"],
            "source mismatch at " + row["key"])


def read_sources(root):
    raw = Path(__file__).with_name("sources.tsv").read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == MAP, "source map mismatch")
    rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8")), delimiter="\t"))
    data = {}
    for repo in sorted({r["repo"] for r in rows}):
        group = [r for r in rows if r["repo"] == repo]
        requests = "".join(f"{r['commit']}:{r['path']}\n" for r in group)
        result = subprocess.run(
            ["git", "--no-replace-objects", "-C", root / repo, "cat-file", "--batch"],
            input=requests.encode(), capture_output=True, check=True, timeout=15,
            env=dict(os.environ, GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0"),
        )
        stream = io.BytesIO(result.stdout)
        for row in group:
            header = stream.readline().split()
            require(len(header) == 3 and header[1] == b"blob", "missing blob " + row["key"])
            blob = stream.read(int(header[2]))
            require(stream.read(1) == b"\n", "invalid Git output")
            check_blob(row, blob)
            data[row["key"]] = blob
    return {r["key"]: r for r in rows}, data


def check_wheel(path, version, modules, checksum):
    name = f"software_commons_engine-{version}-py3-none-any.whl"
    require(path.name == name, "wrong wheel name")
    if version == "1.2.1":
        require(checksum.decode("ascii").split() == [WHEELS[version], name], "release pin mismatch")
    with path.open("rb") as file:
        raw = file.read(1_000_000)
    require(sha256(raw).hexdigest() == WHEELS[version], "wrong wheel digest")
    with ZipFile(io.BytesIO(raw)) as archive:
        files = [key for key in archive.namelist() if key.endswith(".py")]
        require(sorted(files) == sorted(modules) and
                all(archive.read(key) == modules[key] for key in files), "different wheel modules")
    return raw


def record(key, label, links=()):
    return {"id": key, "label": label, "aliases": [], "links": list(links),
            "facts": {"example": {"value": True, "evidence": ["row"]}}, "evidence": ["row"]}


def document(dataset, records, operations, **states):
    evidence = {key: {"revision": "1", "locator": f"synthetic/{dataset}/{key}",
                      "status": states.get(key, "provisional")}
                for key in ("row", "local-link", "external-link", "direct", "closure")}
    doc = {"dataset": dataset, "contract": PROFILE, "edition": "0.1.0",
           "requires": sorted({op["kind"] for op in operations.values()}),
           "schema": {"id": "project", "edition": "0.1.0", "fields": {"example": "boolean"}},
           "rules": {"edition": "0.1.0", "operations": operations},
           "coverage": {"scope": "Synthetic configuration probe", "limitations": ["No real offers"],
                        "exclusions": {"rank": "No preferences"}},
           "records": records, "evidence": evidence}
    doc["source"] = digest(doc)
    return doc


def peer(status="provisional", label="External build"):
    operation = {"kind": "get", "explanation": "Retrieve a synthetic record", "evidence": ["row"]}
    return document("synthetic-peer", [record("build", label)], {"lookup": operation}, row=status)


def configuration(case):
    require(case in CASES, "unknown configuration")
    status = {"withdrawn": "withdrawn", "disputed": "conflicting"}.get(case, "provisional")
    target = peer(status)
    pin = {"dataset": target["dataset"], "edition": target["edition"], "digest": digest(target)}
    local = case in ("local", "renamed", "repurposed")
    references = [] if local or case == "missing" else [target]
    if case == "different":
        references = [peer(label="Different external build")]

    def needs(key):
        return {"relation": "needs", "id": key, "evidence": ["local-link"]}

    external = {"relation": "consult", "id": "build", "external": pin, "evidence": ["external-link"]}
    records = [record("ship", "Ship", [needs("verify"), needs("build"), external]),
               record("verify", "Verify", [needs("audit")]), record("audit", "Audit"),
               record("build", "Local build")]
    direct = {"kind": "traverse", "relation": "needs" if local else "consult",
              "explanation": "Show direct links", "evidence": ["direct"]}
    closure = {"kind": "dependencies", "relation": "needs",
               "explanation": "List local prerequisites", "evidence": ["closure"]}
    ops = {"show": direct, "prepare": closure}
    if case == "renamed":
        ops["inspect"] = ops.pop("show")
    if case == "repurposed":
        ops = {"show": closure, "prepare": direct}
    state = "withdrawn" if case == "blocked" else "provisional"
    return document("synthetic-project", records, ops, closure=state), references


def compare(row, refs):
    """Grade the requested effect only. A resolved id can still be unusable."""
    op, result = row["declared"], row["result"]
    if op["kind"] != row["requested_kind"]:
        return "different-kind"
    if op["relation"] != row["requested_relation"]:
        return "different-relation"
    value = result["value"]
    if result["status"] != "unqualified":
        for entry in result["trace"]:
            for key, evidence in entry["evidence"].items():
                if evidence["status"] in ("withdrawn", "conflicting"):
                    return evidence["status"] + "-" + key
        if result["unknown"] == [{"id": "ship", "field": "consult"}]:
            if not refs:
                return "missing-peer"
            if digest(refs[0]) != value[0]["link"]["external"]["digest"]:
                return "peer-digest-mismatch"
        return "ungraded"
    if op["kind"] == "dependencies":
        if value == ["build", "audit", "verify"]:
            return "rooted-order"
        if value == ["audit", "build", "verify"]:
            return "precedence-only"
        return "different-effect"
    if op["relation"] == "needs":
        expected = [{"label": label, "resolved": True,
                     "link": {"id": key, "relation": "needs", "evidence": ["local-link"]}}
                    for key, label in (("verify", "Verify"), ("build", "Local build"))]
    else:
        peer_pin = {"dataset": "synthetic-peer", "edition": "0.1.0", "digest": digest(peer())}
        expected = [{"label": "External build", "resolved": True,
                     "link": {"id": "build", "relation": "consult", "external": peer_pin,
                              "evidence": ["external-link"]}}]
    return "direct-targets" if sorted(map(encode, value)) == sorted(map(encode, expected)) else "different-effect"


def inspect(engine, case):
    doc, refs = configuration(case)
    peers = [engine.Engine(p, sha256=digest(p)) for p in refs]
    index = engine.Engine(doc, sha256=digest(doc), references=peers)
    discovery = index.describe()
    require(discovery["approval"] is None, "unexpected approval")
    calls = {}
    for name, demand in DEMAND.items():
        op = doc["rules"]["operations"].get(name)
        local = name == "prepare" or case in ("local", "renamed", "repurposed")
        row = {"requested_kind": demand, "requested_relation": "needs" if local else "consult",
               "declared": op}
        try:
            result = index.run(name, **REQUEST)
        except engine.UnsupportedOperation as error:
            require(op is None, "unexpected negotiation failure")
            row.update(error=str(error), comparison="name-absent")
        else:
            require(op is not None and result["operation_sha256"] == digest(op) and
                    result["input_sha256"] == digest(REQUEST) and
                    result["identity"]["approval"] is None and
                    all(item["identity"]["approval"] is None for item in result["trace"]),
                    "unexpected response identity")
            row["result"] = result
            row["comparison"] = compare(row, refs)
        calls[name] = row
    return {"discovery": discovery, "references": [p.identity for p in peers], "calls": calls}


def run(root, version, wheel):
    rows, blobs = read_sources(root)
    modules = {r["path"]: blobs[k] for k, r in rows.items()
               if k.startswith(version + "/") and k.endswith(".py")}
    with TemporaryDirectory(prefix="sw-reader-") as scratch:
        location = Path(scratch)
        if wheel:
            location /= wheel.name
            location.write_bytes(check_wheel(wheel, version, modules, blobs["1.2.1/checksum"]))
        else:
            (location / "commons_engine").mkdir()
            for name, data in modules.items():
                (location / name).write_bytes(data)
        sys.path.insert(0, str(location))
        try:
            import commons_engine as engine
            require(engine.VERSION == version and engine.CONTRACT == PROFILE and
                    Path(engine.__file__) == location / "commons_engine" / "__init__.py",
                    "unexpected reader")
            cases = {key: inspect(engine, key) for key in CASES}
        finally:
            sys.path.pop(0)
    return {
        "study": "SW-READER-01", "product_support_declaration": "withheld",
        "gaps": ["provisional-capability", "no-admitted-offer", "no-independent-review"],
        "capability": {"study": "CAP-RELATIONS-01", "revision": 1, "citation": rows["definitions"],
                       "direct": "traverse", "closure": "dependencies", "profile": PROFILE},
        "publisher_text": [rows[version + "/" + key] for key in
                           (["description", "api", "build"] +
                            (["order", "release", "checksum"] if version == "1.2.1" else []))],
        "sources_sha256": MAP, "package": "software-commons-engine",
        "reader": version, "commit": rows[version + "/project"]["commit"],
        "artifact": ("local-build" if version == "1.1.1" else "release-digest") if wheel else "git-modules",
        "wheel_sha256": WHEELS[version] if wheel else None,
        "python": platform.python_implementation() + " " + platform.python_version(),
        "platform": sys.platform, "request": REQUEST, "cases": cases,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("root", type=Path, help="parent of the four local Git repositories")
    parser.add_argument("version", choices=tuple(WHEELS))
    parser.add_argument("--wheel", type=Path, help="use this exact wheel instead of Git modules")
    args = parser.parse_args()
    if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode):
        parser.error("use python -ISB")
    try:
        sys.stdout.buffer.write(encode(run(args.root, args.version, args.wheel)))
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        parser.error(str(exc))
