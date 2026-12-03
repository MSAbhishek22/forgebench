"""ForgeBench's own test suite.

Run:  python -m unittest discover -s tests -t .
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from forgebench.families import FAMILIES, get_family
from forgebench.mutants import apply_mutant
from forgebench.package import tree_hash
from forgebench.pipeline import build_package
from forgebench.spec import draw_spec, spec_to_json, starting_commit
from forgebench.validate import validate_package


class TestSpec(unittest.TestCase):
    def test_spec_is_deterministic(self):
        a = draw_spec("discount", 42)
        b = draw_spec("discount", 42)
        self.assertEqual(a, b)
        self.assertEqual(spec_to_json(a), spec_to_json(b))

    def test_spec_json_round_trip(self):
        spec = draw_spec("tax", 3)
        self.assertEqual(json.loads(spec_to_json(spec)), spec)

    def test_seeds_vary_params(self):
        params = {json.dumps(draw_spec("discount", s)["params"],
                              sort_keys=True)
                  for s in range(20)}
        self.assertGreater(len(params), 5)

    def test_starting_commit_matches_sample_repo(self):
        head = subprocess.run(
            ["git", "-C", str(ROOT / "sample_repo"), "rev-parse", "HEAD"],
            capture_output=True, text=True).stdout.strip()
        self.assertEqual(starting_commit(), head)


class TestMutants(unittest.TestCase):
    def test_apply_mutant_changes_source(self):
        fam = get_family("discount")
        spec = draw_spec("discount", 11)
        impl = fam.render_impl(spec["params"])
        for mutant in fam.mutant_defs(spec["params"]):
            self.assertNotEqual(apply_mutant(impl, mutant), impl)

    def test_apply_mutant_bad_marker_raises(self):
        with self.assertRaises(ValueError):
            apply_mutant("x = 1\n", {"name": "m", "marker": "# M:nope",
                                     "old": "a", "new": "b", "rule": "r"})


class TestGauntletEveryFamily(unittest.TestCase):
    def test_seed_11_all_families_pass_all_gates(self):
        for family_id in sorted(FAMILIES):
            fam = get_family(family_id)
            spec = draw_spec(family_id, 11)
            evidence = validate_package(
                spec, fam.render_impl(spec["params"]),
                fam.render_tests(spec["params"]),
                fam.mutant_defs(spec["params"]))
            self.assertTrue(
                evidence["all_gates_pass"],
                "%s gates failed: %s" % (family_id, evidence["gates"]))


class TestPackaging(unittest.TestCase):
    def test_package_layout_and_reproducibility(self):
        with tempfile.TemporaryDirectory() as d1, \
                tempfile.TemporaryDirectory() as d2:
            r1 = build_package("discount", 7, d1)
            r2 = build_package("discount", 7, d2)
            self.assertTrue(r1["all_gates_pass"])
            self.assertEqual(r1["tree_hash"], r2["tree_hash"])
            pkg = Path(r1["package_dir"])
            for rel in ("task.yaml", "instruction.md", "spec.json",
                        "VALIDATION.md", "environment/Dockerfile",
                        "environment/repo/cartsathi/cart.py",
                        "tests/test_feature.py", "tests/test_regression.py",
                        "tests/run_tests.sh", "solution/solve.sh",
                        "solution/files/cartsathi/discounts.py"):
                self.assertTrue((pkg / rel).is_file(), rel)
            self.assertIn("PASS", (pkg / "VALIDATION.md").read_text())

    def test_tree_hash_detects_change(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            (p / "a.txt").write_text("one")
            h1 = tree_hash(p)
            (p / "a.txt").write_text("two")
            self.assertNotEqual(h1, tree_hash(p))


if __name__ == "__main__":
    unittest.main()
