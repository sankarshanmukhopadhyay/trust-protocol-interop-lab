"""Bounded semantic experiment regressions; not independent TIS/TGA evidence."""
import importlib.util
import json
import unittest
from copy import deepcopy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("ara_dr", ROOT / "experiments/ara-decision-resolution/run.py")
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)


def matrix():
    return json.loads(runner.MATRIX.read_text())


class DecisionResolutionBoundaryTests(unittest.TestCase):
    def test_existing_nine_vectors(self):
        vectors = matrix()["scenarios"]
        self.assertEqual(len(vectors), len(runner.EXPECTED_EVENTS))
        self.assertEqual(len(vectors), 9)
        for case in vectors:
            self.assertEqual(runner.evaluate(case), {
                "condition": case["expected_condition"],
                "basis": case["resolution_basis"],
                "authority_changed": case["authority_changed"],
            })

    def test_contradictory_prior_and_chronology_rejected(self):
        vectors = matrix()["scenarios"]
        revocation = deepcopy(next(v for v in vectors if v["event"] == "authority_revoked_before_commitment"))
        revocation["condition_before"] = "unresolved"
        with self.assertRaisesRegex(ValueError, "previously resolved"):
            runner.evaluate(revocation)
        changed = deepcopy(next(v for v in vectors if v["event"] == "in_scope_delegate"))
        changed["establishment_time"] = "2027-01-02T00:00:00Z"
        changed["resolution_time"] = "2027-01-01T00:00:00Z"
        with self.assertRaisesRegex(ValueError, "portable"):
            runner.evaluate(changed)


if __name__ == "__main__":
    unittest.main()
