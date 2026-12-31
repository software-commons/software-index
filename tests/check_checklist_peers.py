"""Run explicitly with the path to the Capability Index checkout."""
from pathlib import Path
import sys
import tempfile
import unittest

from commons_engine import Engine, digest, encode, parse

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from examples import checklist


def independent(name):
    source = CAPABILITY if name == "satisfy-contract" else ROOT
    data = (source / "fixtures" / name / "knowledge.json").read_bytes()
    if digest(data) != checklist.PINS[name]:
        raise ValueError(f"wrong fixture for {name}")
    return Engine(parse(data))


class PeerTests(unittest.TestCase):
    def test_full_traces(self):
        readers = {name: independent(name) for name in checklist.PINS}
        report = checklist.compare(capability=CAPABILITY)
        self.assertEqual(len(report["calls"]), 367)
        self.assertEqual(report["product_support"], "withheld")
        for name, info in report["documents"].items():
            self.assertEqual(info["identity"], readers[name].identity)
            self.assertIsNone(info["identity"]["approval"])
        seen = set()
        for call in report["calls"].values():
            name, args = call["operation"], call["inputs"]
            seen.add((name, encode(args)))
            self.assertEqual(call["answer"], readers[name].run(name, **args))
        self.assertEqual(len(seen), 367)
        for region, item in report["regions"].items():
            self.assertEqual(item["checklists"]["write"]["without_list"], [[5, 90]])
            self.assertEqual(item["checklists"]["write"]["with_list"],
                             [[5, 35]] if region == "north" else [])
            self.assertEqual(item["checklists"]["read-only"], {"with_list": [], "without_list": []})

    def test_boundaries(self):
        for seats in (1, 12, 13):
            for items in (1, 100, 101):
                for day in (4, 5, 34, 35, 89, 90):
                    trial = checklist.compare(capability=CAPABILITY, seats=seats,
                                              items=items, day=day)
                    expected = [[day, day+1]] if seats <= 12 and items <= 100 and 5 <= day < 90 else []
                    north = trial["regions"]["north"]["checklists"]["write"]
                    self.assertEqual(north["without_list"], expected)
                    self.assertEqual(north["with_list"], expected if day < 35 else [])
                    self.assertEqual(trial["product_support"], "withheld")

    def test_independent_failures(self):
        base = checklist.compare(capability=CAPABILITY, day=8)
        for name in checklist.PINS:
            for mode in ("stale", "withdrawn", "dispute"):
                r = checklist.compare(capability=CAPABILITY, day=8, **{mode: [name]})
                for ref, call in r["calls"].items():
                    if call["operation"] != name:
                        self.assertEqual(call, base["calls"][ref])
                    elif mode == "dispute":
                        self.assertIn("conflicting", call["reasons"])
                    else:
                        self.assertEqual(call["reasons"], [mode])
                        self.assertIsNone(call["answer"])
                north = r["regions"]["north"]["checklists"]["write"]
                self.assertEqual(north["with_list"], [])
                self.assertEqual(north["without_list"],
                                 [[8, 9]] if name == "apply-list-schedule" else [])
        self.assertEqual(checklist.compare(capability=CAPABILITY, day=8), base)

    def test_change_and_disagreement(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "fixtures/satisfy-contract/knowledge.json"
            target.parent.mkdir(parents=True)
            doc = parse((CAPABILITY / "fixtures/satisfy-contract/knowledge.json").read_bytes())
            target.write_bytes(encode(dict(doc, edition="0.2.0")))
            r = checklist.compare(day=7, capability=Path(tmp))
            self.assertEqual(r["documents"]["satisfy-contract"]["holds"], ["different-document"])
            self.assertEqual(r["regions"]["north"]["listing_and_offer"], [[7, 8]])
            self.assertEqual(r["regions"]["north"]["checklists"]["write"]["with_list"], [])
        r = checklist.compare(day=8, capability=CAPABILITY, dispute=["satisfy-contract"])
        self.assertEqual(r["calls"][r["contracts"]["read-only"]]["reasons"],
                         ["conflicting", "false"])


if __name__ == "__main__":
    CAPABILITY = Path(sys.argv.pop(1)).resolve()
    unittest.main()
