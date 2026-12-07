import importlib.util
import copy
import json
import subprocess
import sys
from unittest.mock import patch
from pathlib import Path
import tempfile
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "run_current_openvtc_ab_member", ROOT / "scripts" / "run_current_openvtc_ab_member.py"
)
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)


def capture_for(member_name):
    shared, member = MOD.member_contract(member_name)
    requirements = {}
    for requirement_id, expected_surfaces in (member.get("expectations") or {}).items():
        surfaces = {}
        if "*" in expected_surfaces:
            # Representative surfaces are sufficient to test wildcard semantics here;
            # the live runner validates every surface actually produced.
            surfaces = {
                "one": {"classification": expected_surfaces["*"]["classification"]},
                "two": {"classification": expected_surfaces["*"]["classification"]},
            }
        else:
            for surface_name, expected in expected_surfaces.items():
                surface = {}
                execution = {}
                for key, value in expected.items():
                    if key == "context_a_execution":
                        execution["context_a"] = value
                    elif key == "context_b_execution":
                        execution["context_b"] = value
                    else:
                        surface[key] = value
                if execution:
                    surface["execution"] = execution
                surfaces[surface_name] = surface
        requirements[requirement_id] = {"surfaces": surfaces}
    return {
        "provenance": {
            "implementation_repository": MOD.target_contract(shared, member)[0],
            "implementation_revision": MOD.target_contract(shared, member)[1],
        },
        "experiment": {"observed_join": member["observed_join"]},
        "requirements": requirements,
    }


class ReusableOpenVTCABRunnerTests(unittest.TestCase):
    def test_supported_members_are_exactly_two_artifact_evidence_export_members(self):
        supported = []
        for member in ("track-a", "track-b-policy", "track-b-status", "track-b-task"):
            try:
                _, contract = MOD.member_contract(member)
                supported.append((member, len(contract["expected_artifacts"])))
            except ValueError:
                pass
        self.assertEqual(
            [("track-a", 2), ("track-b-status", 2), ("track-b-task", 2)],
            supported,
        )

    def test_policy_fails_closed_because_specialist_integration_is_deeper(self):
        with self.assertRaisesRegex(ValueError, "must not discard deeper specialist semantics"):
            MOD.member_contract("track-b-policy")

    def test_unknown_member_fails_closed(self):
        with self.assertRaisesRegex(ValueError, "unknown characterized member"):
            MOD.member_contract("unknown")

    def test_characterized_capture_validation_accepts_each_supported_member(self):
        for member in ("track-a", "track-b-status", "track-b-task"):
            shared, contract = MOD.member_contract(member)
            with self.subTest(member=member):
                MOD.validate_capture(shared, contract, capture_for(member))

    def test_wrong_join_is_rejected(self):
        shared, contract = MOD.member_contract("track-b-status")
        doc = capture_for("track-b-status")
        doc["experiment"]["observed_join"] = "not-detected"
        with self.assertRaisesRegex(ValueError, "observed_join"):
            MOD.validate_capture(shared, contract, doc)

    def test_not_evidenced_cannot_be_silently_relabelled_absent(self):
        shared, contract = MOD.member_contract("track-a")
        doc = capture_for("track-a")
        doc["requirements"]["ER-STATUS-AB"]["surfaces"]["one"]["classification"] = "absent"
        with self.assertRaisesRegex(ValueError, "expected 'not-evidenced'"):
            MOD.validate_capture(shared, contract, doc)

    def test_status_correlator_origin_is_enforced(self):
        shared, contract = MOD.member_contract("track-b-status")
        doc = capture_for("track-b-status")
        doc["requirements"]["ER-STATUS-AB"]["surfaces"]["status_handle"]["correlator_origin"] = "none"
        with self.assertRaisesRegex(ValueError, "correlator_origin"):
            MOD.validate_capture(shared, contract, doc)

    def test_canonical_cli_rejects_uncharacterized_revision_and_mutable_ref(self):
        for member in ("track-b-task", "track-b-status"):
            for revision in ("76eae3f8093cc09fc6d47428833a158e326a981f", "a" * 40, "main"):
                with self.subTest(member=member, revision=revision), tempfile.TemporaryDirectory() as tmp:
                    out = Path(tmp) / "out"
                    r = subprocess.run([sys.executable, str(SPEC.origin), "--member", member,
                        "--target-repository", "OpenVTC/verifiable-trust-infrastructure",
                        "--target-revision", revision, "--output-dir", str(out), "--check-contract"], capture_output=True)
                    self.assertEqual(2, r.returncode)
                    self.assertFalse(out.exists())

    def test_matching_cli_contract_is_admitted_without_runtime_claim(self):
        for name in ("track-a", "track-b-task", "track-b-status", "vetted-admission"):
            shared, member = MOD.member_contract(name)
            repository, revision = MOD.target_contract(shared, member)
            r = subprocess.run([sys.executable, str(SPEC.origin), "--member", name,
                "--target-repository", repository, "--target-revision", revision,
                "--output-dir", "/unused", "--check-contract"], capture_output=True)
            self.assertEqual(0, r.returncode, r.stderr.decode())

    def test_checkout_identity_origin_and_cleanliness_are_observed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            def git(*args):
                return subprocess.check_output(["git", "-C", tmp, *args], text=True).strip()
            git("init", "-q")
            (root / "Cargo.lock").write_text("locked")
            git("add", ".")
            git("-c", "user.name=Control", "-c", "user.email=control@example.invalid", "commit", "-qm", "control")
            git("remote", "add", "origin", "https://github.com/example/target.git")
            head = git("rev-parse", "HEAD")
            self.assertEqual(64, len(MOD.verify_checkout(root, "example/target", head)))
            for repository, revision in (("example/wrong", head), ("example/target", "a" * 40)):
                with self.assertRaises(ValueError):
                    MOD.verify_checkout(root, repository, revision)
            (root / "untracked").write_text("unexpected")
            with self.assertRaisesRegex(ValueError, "not clean"):
                MOD.verify_checkout(root, "example/target", head)

    def test_stale_output_is_refused_before_capture(self):
        shared, member = MOD.member_contract("track-b-task")
        repository, revision = MOD.target_contract(shared, member)
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "out"
            out.mkdir()
            (out / member["expected_artifacts"][1]).write_text("stale export")
            with patch.object(MOD, "verify_checkout", return_value="unchanged-lock"), patch.object(MOD, "run_checked") as commands:
                with self.assertRaisesRegex(ValueError, "stale evidence"):
                    MOD.execute("track-b-task", out, repository, revision, Path(tmp))
                commands.assert_not_called()

    def test_actual_capture_to_export_path_preserves_identity_and_rejects_tampering(self):
        # Real generic CLI and exporter; synthetic contexts, never target-native evidence.
        with tempfile.TemporaryDirectory() as tmp:
            cap, out = Path(tmp) / "capture.yaml", Path(tmp) / "export.json"
            subprocess.run([sys.executable, str(MOD.CAPTURE), str(ROOT / "cases/dtg-protected-access/runtime-ab-harness.selftest.yaml"), "--output", str(cap)], check=True, capture_output=True)
            subprocess.run([sys.executable, str(MOD.EXPORT), str(cap), "--output", str(out)], check=True, capture_output=True)
            capture = MOD.load_yaml(cap)
            bundle = json.loads(out.read_text())
            MOD.validate_export(capture, bundle)
            for mutation in ("revision", "missing", "duplicate", "surfaces", "experiment", "observer", "summary", "schema"):
                broken = copy.deepcopy(bundle)
                if mutation == "revision":
                    broken["provided_evidence"][0]["source_pins"][0]["revision"] = "b" * 40
                elif mutation == "missing":
                    broken["provided_evidence"].pop()
                elif mutation == "duplicate":
                    broken["provided_evidence"].append(copy.deepcopy(broken["provided_evidence"][0]))
                elif mutation == "surfaces":
                    broken["provided_evidence"][0]["surfaces"] = {}
                elif mutation == "observer":
                    broken["provided_evidence"][0]["observer"]["contexts"][0]["id"] = "B"
                elif mutation == "summary":
                    broken["provided_evidence"][0]["observation_summary"] = "unsupported conclusion"
                elif mutation == "schema":
                    broken["schema"] = "unknown-evidence/v1"
                else:
                    broken["experiment"]["observed_join"] = "counterfeit"
                with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                    MOD.validate_export(capture, broken)

    def test_runtime_context_identity_cannot_be_relabelled_by_manifest(self):
        spec = importlib.util.spec_from_file_location("capture_identity", MOD.CAPTURE)
        capture = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(capture)
        manifest = MOD.load_yaml(ROOT / "cases/dtg-protected-access/current-openvtc-track-b-task-ab.yaml")
        fake = {"observations": {}, "implementation_repository": "example/wrong", "implementation_revision": "a" * 40}
        with patch.object(capture, "run_context", return_value=fake), self.assertRaisesRegex(ValueError, "identity differs"):
            capture.build_capture(manifest)


if __name__ == "__main__":
    unittest.main()
