"""Handwritten expectations for the invented cases. No SCES approval implied."""
from copy import deepcopy
import json
import math
from pathlib import Path
import subprocess
import sys
import unittest

from compare import compare, load_fixture, unique


HERE = Path(__file__).resolve().parent


def matching(data, **dates):
    return [(row["build"], row["edition"], row["channel"])
            for row in compare(data, **dates)["alternatives"] if row["outcome"] == "match"]


class OfferWindowTests(unittest.TestCase):
    def setUp(self):
        self.data = load_fixture()

    def test_design_denominators_and_fixture_identity(self):
        design = json.loads((HERE / "design.json").read_text(encoding="utf-8"),
                            object_pairs_hook=unique)
        plan = design["proposal"]
        self.assertEqual(plan["cells"], math.prod(len(set(v)) for v in plan["axes"].values()))
        self.assertEqual(plan["depth_checks"], plan["cells"] * len(set(plan["depth_axes"])))
        self.assertEqual(plan["cells"], len(self.data["offers"]))
        self.assertEqual(design["state"], "proposed-method-only")
        prototype = design["prototype"]
        self.assertEqual(self.data["kind"], prototype["dataset"] + "/" + prototype["edition"])
        self.assertEqual(prototype["status"], "unqualified")
        self.assertNotIn(plan["lead_only"], json.dumps(self.data))

    def test_date_options_are_single_use(self):
        for flag, default in self.data["request"].items():
            option = "--" + flag.replace("_", "-")
            cmd = [sys.executable, "-I", "-B", str(HERE / "compare.py")]
            single = subprocess.run(cmd + [option + "=" + default],
                                    capture_output=True, check=True, timeout=10)
            self.assertEqual(json.loads(single.stdout), compare(self.data))
            for earlier in (default, "bad", "2000-03-02"):
                with self.subTest(flag=flag, earlier=earlier):
                    result = subprocess.run(cmd + [option, earlier, option + "=" + default],
                                            capture_output=True, timeout=10)
                    self.assertEqual(result.returncode, 2)
                    self.assertEqual(result.stdout, b"")
                    self.assertIn(b"only once", result.stderr)

    def test_default_oracle(self):
        result = compare(self.data)
        self.assertEqual(result["status"], "unqualified")
        self.assertEqual(result["counts"], {"match": 1, "unresolved": 2, "excluded": 5})
        outcomes = [(r["build"], r["edition"], r["channel"], r["outcome"],
                     r["failures"], r["gaps"]) for r in result["alternatives"]]
        self.assertEqual(outcomes, [
            ("a.7", "base", "image", "excluded", ["add-on-only"], {}),
            ("a.7", "base", "package", "excluded", ["feature-excluded"], {}),
            ("a.7", "plus", "image", "excluded", ["outside-offer"], {"feature": "withdrawn"}),
            ("a.7", "plus", "package", "excluded", ["service-ends-early"], {}),
            ("b.2", "base", "image", "unresolved", [], {"feature": "conflicting"}),
            ("b.2", "base", "package", "unresolved", [], {"feature": "unknown"}),
            ("b.2", "plus", "image", "excluded", ["outside-offer", "service-starts-late"], {}),
            ("b.2", "plus", "package", "match", [], {}),
        ])

    def test_three_clocks_and_ties(self):
        a = ("a.7", "plus", "package")
        b = ("b.2", "plus", "package")
        self.assertEqual(matching(self.data), [b])
        self.assertEqual(matching(self.data, through="2000-03-30"), [a, b])
        self.assertEqual(matching(self.data, through="2000-03-01"), [a, b])
        self.assertEqual(matching(self.data, release_by="2000-02-28", through="2000-03-30"), [a])
        self.assertEqual(matching(self.data, deploy="2000-03-02"), [("b.2", "plus", "image")])
        self.assertEqual(matching(self.data, through="2000-04-01"), [])
        self.assertEqual(matching(self.data, deploy="2000-02-29"), [])

    def test_each_missing_premise_blocks_default_match(self):
        for key in ("offer", "released", "component", "feature", "service"):
            for gap in ("unknown", "insufficient", "untested", "inapplicable", "conditional",
                        "conflicting", "withdrawn", "stale", "ambiguous"):
                with self.subTest(key=key, gap=gap):
                    data = deepcopy(self.data)
                    record = data["builds"]["b.2"] if key == "released" else data["offers"][6]
                    record[key] = gap
                    row = compare(data)["alternatives"][-1]
                    self.assertEqual(row["outcome"], "unresolved")
                    self.assertEqual(row["gaps"][key], gap)

    def test_component_substitution_cannot_decide_feature(self):
        for value in ("excluded", "included"):
            self.data["offers"][6].update(component="e.31", feature=value)
            row = compare(self.data)["alternatives"][-1]
            self.assertEqual(row["outcome"], "unresolved")
            self.assertEqual(row["gaps"], {"component": "build-mismatch",
                                          "feature": "unbound-component"})

    def test_order_and_input_preservation(self):
        before = deepcopy(self.data)
        result = compare(self.data)
        self.assertEqual(self.data, before)
        self.data["offers"].reverse()
        self.assertEqual(compare(self.data), result)

    def test_omitted_duplicate_or_foreign_cells(self):
        for change in (lambda d: d["offers"].pop(),
                       lambda d: d["offers"].append(d["offers"][0]),
                       lambda d: d["offers"][1].update(channel="package"),
                       lambda d: d["offers"][1].update(build="latest"),
                       lambda d: d["offers"][1].pop("feature"),
                       lambda d: d["scope"].update(region="other"),
                       lambda d: d["builds"]["b.2"].update(component="e.31"),
                       lambda d: d.update(approved=True)):
            data = deepcopy(self.data)
            change(data)
            with self.assertRaises(ValueError):
                compare(data)
        with self.assertRaises(ValueError):
            json.loads('{"feature":"unknown","feature":"included"}', object_pairs_hook=unique)

    def test_impossible_or_untyped_inputs(self):
        for values in ({"release_by": "2000-03-02"}, {"through": "2000-02-29"},
                       {"deploy": "1900-02-29"}, {"through": "20000331"}, {"through": True},
                       {"day": "2000-03-01"}):
            with self.subTest(values=values), self.assertRaises(ValueError):
                compare(self.data, **values)
        for values in ({"service": ["2000-03-01", "2000-03-01"]},
                       {"service": ["2000-04-01", "2000-03-01"]},
                       {"offer": ["2000-02-28", "2000-03-02"]},
                       {"offer": [None, "2000-03-02"]}, {"feature": True},
                       {"service": "forever"}, {"component": ["e.43"]}):
            data = deepcopy(self.data)
            data["offers"][6].update(values)
            with self.subTest(values=values), self.assertRaises(ValueError):
                compare(data)


if __name__ == "__main__":
    unittest.main()
