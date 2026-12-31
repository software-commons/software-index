"""Offline tests for the examples without a Capability checkout."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from commons_engine import DataError, encode, parse
from examples import checklist


class ChecklistTests(unittest.TestCase):
    def test_offer_vs_schedule(self):
        report = checklist.compare()
        self.assertEqual(report["product_support"], "withheld")
        self.assertEqual(len(report["calls"]), 367)
        for region, rows in report["regions"].items():
            self.assertEqual(rows["listing_and_offer"], [[5, 90]])
            self.assertEqual(len(rows["calendar"]), 91)
            for i, row in enumerate(rows["calendar"]):
                self.assertEqual(row["day"], i)
                calls = report["calls"]
                self.assertIs(calls[row["offer"]]["answer"]["value"], 5 <= i < 90)
                self.assertIs(calls[row["schedule"]]["answer"]["value"],
                              region == "north" and 4 <= i < 35)
            for role, ref in report["contracts"].items():
                self.assertIsNone(report["calls"][ref]["answer"])
                self.assertEqual(report["calls"][ref]["reasons"], ["missing"])
                self.assertEqual(rows["checklists"][role], {"with_list": [], "without_list": []})

    def test_scope(self):
        for kwargs in ({"plan": "basic"}, {"release": "2.2"}, {"seats": 13},
                       {"operation": "import"}):
            report = checklist.compare(day=10, **kwargs)
            self.assertEqual(report["regions"]["north"]["listing_and_offer"], [])
            self.assertEqual(report["calls"][report["listing"]]["reasons"], ["false"])
            offer = report["regions"]["north"]["calendar"][0]["offer"]
            self.assertIs(report["calls"][offer]["answer"]["value"],
                          not ("release" in kwargs or "plan" in kwargs))

    def test_dispute_and_concurrent_holds(self):
        trial = checklist.compare(day=5, stale=["satisfy-contract"],
                                  withdrawn=["satisfy-contract"], dispute=["offered"])
        turns = trial["calls"]
        self.assertEqual(turns[trial["contracts"]["write"]]["reasons"],
                         ["stale", "withdrawn", "missing"])
        north = trial["regions"]["north"]["calendar"][0]
        self.assertEqual(turns[north["offer"]]["reasons"], ["conflicting"])
        self.assertEqual(turns[north["schedule"]]["reasons"], [])

    def test_contract_reasons_leave_room_for_intervals(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            path = root / "fixtures/satisfy-contract/knowledge.json"
            path.parent.mkdir(parents=True)
            for doc, reason in [(None, "missing"), (b"{}", "different-document"),
                                (b"x" * 65537, "oversize")]:
                with self.subTest(reason=reason):
                    if doc is not None:
                        path.write_bytes(doc)
                    trial = checklist.compare(day=5, capability=root, stale=["satisfy-contract"],
                                              withdrawn=["satisfy-contract"])
                    output = StringIO()
                    with redirect_stdout(output):
                        checklist.display(trial)
                    lines = output.getvalue().splitlines()
                    title = next(line for line in lines if line.startswith("Region"))
                    rows = [line for line in lines if line.startswith(("north", "south"))]
                    self.assertEqual(len(rows), 4)
                    end = title.index("Without list")
                    for row in rows:
                        self.assertTrue(row[:end].rstrip().endswith(f"stale, withdrawn, {reason}"))
                        self.assertTrue(row[end - 1].isspace())
                        self.assertEqual(row[end:].split(), ["none", "none"])

    def test_pin_before_parsing(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            path = root / "fixtures/plan-support/knowledge.json"
            path.parent.mkdir(parents=True)
            for data, reason in [(None, "missing"), (b"{}", "different-document"),
                                 (b"x" * 65537, "oversize")]:
                if data is not None:
                    path.write_bytes(data)
                with patch.object(checklist, "parse", side_effect=AssertionError):
                    info, reader = checklist.load("plan-support", root, [], [])
                self.assertIsNone(reader)
                self.assertEqual(info["holds"], [reason])

    def test_invalid_input(self):
        for kwargs in ({"seats": 0}, {"items": 10001}, {"day": -1}, {"day": 91},
                       {"seats": True}, {"items": 1.5}, {"day": False}, {"operation": "other"},
                       {"withdrawn": ["typo"]}, {"plan": "Team"}, {"release": "2"}):
            with self.assertRaises(DataError):
                checklist.compare(**kwargs)
        with patch.object(checklist, "VERSION", "1.2.1"), self.assertRaises(DataError):
            checklist.compare(day=4)

    def test_cli(self):
        flags = ["-I"] if sys.flags.isolated else []
        cmd = [sys.executable, *flags, "-B", checklist.__file__, "--json"]
        result = subprocess.check_output([*cmd, "--day", "90"], timeout=30)
        self.assertEqual(encode(parse(result)), encode(checklist.compare(day=90)))
        bad = subprocess.run([*cmd, "--seats", "0"], capture_output=True, timeout=30)
        self.assertEqual((bad.returncode, bad.stdout), (2, b""))
        self.assertIn(b"integers", bad.stderr)


if __name__ == "__main__":
    unittest.main()
