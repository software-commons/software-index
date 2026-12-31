"""Run with a local checkout root. Optional wheels add exact within-version comparisons."""
import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
WHEELS = {}
sys.path.insert(0, str(HERE))
import study


def execute(version, wheel=None):
    args = [sys.executable, "-ISB", HERE / "study.py", ROOT, version]
    if wheel is not None:
        args.extend(["--wheel", wheel])
    return subprocess.run(args, capture_output=True, timeout=70)


class Probe(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.readers = {}
        for version in ("1.1.1", "1.2.1"):
            run = execute(version)
            if run.returncode:
                raise RuntimeError(run.stderr.decode())
            cls.readers[version] = json.loads(run.stdout)

    def test_optional_wheel_equivalence(self):
        if not WHEELS:
            self.skipTest("Git modules only")
        for version, path in WHEELS.items():
            with self.subTest(version=version):
                run = execute(version, path)
                self.assertEqual(run.returncode, 0, run.stderr)
                report = json.loads(run.stdout)
                expected = dict(self.readers[version], wheel_sha256=study.WHEELS[version],
                                artifact="local-build" if version == "1.1.1" else "release-digest")
                self.assertEqual(study.encode(expected), run.stdout)
                self.assertEqual(report["cases"], self.readers[version]["cases"])

    def test_pins_fail_before_a_report(self):
        with TemporaryDirectory(prefix="sw-reader-test-") as tmp:
            path = Path(tmp) / "software_commons_engine-1.2.1-py3-none-any.whl"
            path.write_bytes(b"wrong bytes")
            for version, message in (("1.1.1", b"wrong wheel name"), ("1.2.1", b"wrong wheel digest")):
                run = execute(version, path)
                self.assertEqual((run.stdout, run.returncode), (b"", 2))
                self.assertIn(message, run.stderr)
        rows, data = study.read_sources(ROOT)
        for key in ("definitions", "1.1.1/runtime.py", "1.2.1/checksum"):
            with self.assertRaisesRegex(ValueError, "source mismatch"):
                study.check_blob(rows[key], data[key] + b"\n")
            with self.assertRaisesRegex(ValueError, "source mismatch"):
                study.check_blob(dict(rows[key], start=1), data[key])

    def test_matrix(self):
        for version, report in self.readers.items():
            self.assertEqual(report["reader"], version)
            self.assertEqual(report["product_support_declaration"], "withheld")
            self.assertEqual(report["request"], {"id": "ship"})
            self.assertEqual(report["capability"]["citation"]["commit"],
                             "17c1d2504c16b5e6078d8d5a280e96eec5f6b873")
            counts = Counter(call["comparison"] for case in report["cases"].values()
                             for call in case["calls"].values())
            order = "precedence-only" if version == "1.1.1" else "rooted-order"
            self.assertEqual(counts, {"direct-targets": 3, order: 7, "name-absent": 1,
                                      "different-kind": 2, "missing-peer": 1, "peer-digest-mismatch": 1,
                                      "withdrawn-row": 1, "conflicting-row": 1, "withdrawn-closure": 1})
            for config in report["cases"].values():
                self.assertIsNone(config["discovery"]["approval"])
                self.assertEqual(set(config["calls"]), {"show", "prepare"})
                for name, call in config["calls"].items():
                    if "result" not in call:
                        self.assertEqual(call["comparison"], "name-absent")
                        continue
                    result = call["result"]
                    self.assertEqual(result["operation"], name)
                    self.assertEqual(result["identity"]["sha256"], config["discovery"]["sha256"])
                    self.assertEqual(result["identity"]["engine"], version)
                    self.assertIsNone(result["identity"]["approval"])
                    self.assertTrue(result["trace"])
                    for entry in result["trace"]:
                        self.assertIsNone(entry["identity"]["approval"])
                        self.assertTrue(entry["evidence"])
                    self.assertIn(result["status"], {"unqualified", "unresolved", "conflicting"})

    def test_name_and_effect(self):
        for version, report in self.readers.items():
            cases = report["cases"]
            self.assertIn("unsupported operation", cases["renamed"]["calls"]["show"]["error"])
            self.assertEqual(cases["renamed"]["discovery"]["operations"]["inspect"]["kind"], "traverse")
            self.assertEqual(cases["repurposed"]["discovery"]["operations"]["show"]["kind"], "dependencies")
            self.assertEqual(cases["repurposed"]["discovery"]["operations"]["prepare"]["kind"], "traverse")
            direct = cases["local"]["calls"]["show"]["result"]["value"]
            self.assertCountEqual([x["link"]["id"] for x in direct], ["build", "verify"])
            self.assertTrue(all(x["resolved"] and x["link"]["evidence"] == ["local-link"] for x in direct))
            order = ["build", "audit", "verify"] if version == "1.2.1" else ["audit", "build", "verify"]
            for key in ("local", "renamed", "missing", "exact", "different", "withdrawn", "disputed"):
                actual = cases[key]["calls"]["prepare"]["result"]
                self.assertEqual(actual["status"], "unqualified")
                self.assertEqual(actual["value"], order)
                self.assertEqual(len(actual["trace"]), 1)

    def test_peer_and_evidence(self):
        for report in self.readers.values():
            cases = report["cases"]
            direct = {k: c["calls"]["show"].get("result") for k, c in cases.items()}
            exact = direct["exact"]
            self.assertEqual(exact["value"][0]["label"], "External build")
            self.assertEqual(exact["value"][0]["link"]["external"]["digest"],
                             cases["exact"]["references"][0]["sha256"])
            for key in ("missing", "different"):
                answer = direct[key]
                self.assertEqual(answer["identity"], exact["identity"])
                self.assertEqual(answer["value"], [{"link": exact["value"][0]["link"], "resolved": False}])
                self.assertEqual(answer["status"], "unresolved")
                self.assertEqual(answer["unknown"], [{"field": "consult", "id": "ship"}])
            self.assertEqual(cases["missing"]["references"], [])
            old, changed = (cases[k]["references"][0] for k in ("exact", "different"))
            self.assertEqual((old["dataset"], old["edition"]), (changed["dataset"], changed["edition"]))
            self.assertNotEqual(old["sha256"], changed["sha256"])
            for key, status, reason in (("withdrawn", "unresolved", "withdrawn"),
                                        ("disputed", "conflicting", "conflicting")):
                answer = direct[key]
                self.assertTrue(answer["value"][0]["resolved"])
                self.assertEqual(answer["unknown"], [])
                self.assertEqual(answer["status"], status)
                evidence = [x["evidence"]["row"]["status"] for x in answer["trace"]
                            if x["identity"]["dataset"] == "synthetic-peer"]
                self.assertEqual(evidence, [reason])
            blocked = cases["blocked"]["calls"]["prepare"]["result"]
            self.assertEqual((blocked["status"], blocked["value"]), ("unresolved", None))
            self.assertEqual(blocked["trace"][0]["evidence"]["closure"]["status"], "withdrawn")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("root", type=Path)
    parser.add_argument("--local-wheel", type=Path)
    parser.add_argument("--release-wheel", type=Path)
    args = parser.parse_args()
    ROOT = args.root
    WHEELS = {key: path for key, path in (("1.1.1", args.local_wheel), ("1.2.1", args.release_wheel)) if path}
    unittest.main(argv=[sys.argv[0]], verbosity=2)
