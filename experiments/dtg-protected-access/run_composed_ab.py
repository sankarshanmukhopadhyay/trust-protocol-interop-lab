#!/usr/bin/env python3
"""Execute paired A/B composition cases and write DPIP-ready evidence."""
from __future__ import annotations
import argparse
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import tempfile
import yaml

ROOT = Path(__file__).resolve().parents[2]
CAPTURE = ROOT / "experiments" / "dtg-protected-access" / "capture_ab_runtime.py"
EXPORT = ROOT / "experiments" / "dtg-protected-access" / "export_dpip_evidence.py"
CONTEXT = ROOT / "experiments" / "dtg-protected-access" / "composed_context.py"
REQUIREMENTS = ("ER-REL-DID-AB", "ER-STATUS-AB", "ER-TASK-AB", "ER-VERIFIER-AB", "ER-CREDENTIAL-ID-AB")


def context_command(context: str, mode: str) -> list[str]:
    return ["python", str(CONTEXT.relative_to(ROOT)), "--context", context, "--mode", mode]


def manifest(revision: str, kind: str, mode: str, origins: dict[str, str]) -> dict:
    return {
        "evidence_class": "runtime-upstream-observation",
        "implementation": {"repository": "sankarshanmukhopadhyay/trust-protocol-interop-lab", "revision": revision},
        "experiment": {"kind": kind, "expected_join": "must-detect" if kind == "positive-control" else "must-not-emerge"},
        "contexts": {
            "A": {"verifier": "verifier-A", "purpose": "purpose-A", "challenge": "challenge-A", "command": context_command("A", mode)},
            "B": {"verifier": "verifier-B", "purpose": "purpose-B", "challenge": "challenge-B", "command": context_command("B", mode)},
        },
        "correlator_origins": origins,
        "surface_producers": {
            "status_handle": "interop-lab/status-policy-composition",
            "status_endpoint": "interop-lab/status-policy-composition",
            "policy_discovery_handle": "interop-lab/status-policy-composition",
            "policy_endpoint": "interop-lab/status-policy-composition",
            "task_identifier": "interop-lab/trust-task-composition",
            "thread_identifier": "interop-lab/trust-task-composition",
            "retained_relationship_evidence": "interop-lab/trust-task-retention",
            "retained_outcome_evidence": "interop-lab/trust-task-retention",
            "credential_identifier": "interop-lab/credential-composition",
            "presentation_identifier": "interop-lab/credential-composition",
            "proof_or_request_binding": "interop-lab/credential-composition",
            "retained_evidence_reference": "interop-lab/credential-retention",
        },
    }


def execute_case(out: Path, revision: str, name: str, kind: str, mode: str, origins: dict[str, str]) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    m = manifest(revision, kind, mode, origins)
    manifest_path = out / f"{name}-manifest.yaml"
    capture_path = out / f"{name}-capture.yaml"
    export_path = out / f"{name}-provided-evidence.json"
    manifest_path.write_text(yaml.safe_dump(m, sort_keys=False), encoding="utf-8")
    subprocess.run(["python", str(CAPTURE.relative_to(ROOT)), str(manifest_path), "--output", str(capture_path)], cwd=ROOT, check=True)
    subprocess.run(["python", str(EXPORT.relative_to(ROOT)), str(capture_path), "--output", str(export_path)], cwd=ROOT, check=True)
    return yaml.safe_load(capture_path.read_text(encoding="utf-8"))


def assert_all_executed(capture: dict, rid: str) -> None:
    for surface, entry in capture["requirements"][rid]["surfaces"].items():
        assert entry["execution"] == {"context_a": "executed", "context_b": "executed"}, (rid, surface, entry)
        assert entry["classification"] != "not-evidenced", (rid, surface, entry)


def main() -> int:
    p = argparse.ArgumentParser(); p.add_argument("--output-dir", type=Path); p.add_argument("--revision", default=os.environ.get("GITHUB_SHA")); args = p.parse_args()
    revision = args.revision or subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    if len(revision) != 40: raise SystemExit("--revision must be a 40-character commit SHA")
    output = args.output_dir or Path(tempfile.mkdtemp(prefix="composed-ab-"))

    positive = execute_case(output, revision, "positive-control", "positive-control", "positive-control", {
        "relationship_did": "fixture-supplied",
        "equivalent_relationship_binder": "fixture-supplied",
        "deliberate_join_attempt": "fixture-supplied",
        "credential_identifier": "fixture-supplied",
        "presentation_identifier": "fixture-supplied",
        "proof_or_request_binding": "fixture-supplied",
        "retained_evidence_reference": "fixture-supplied",
    })
    assert positive["experiment"]["observed_join"] == "detected"
    assert positive["requirements"]["ER-CREDENTIAL-ID-AB"]["surfaces"]["credential_identifier"]["classification"] == "identical"

    pressure = execute_case(output, revision, "unlinkability-pressure", "unlinkability-pressure-case", "unlinkability", {})
    for rid in REQUIREMENTS:
        assert_all_executed(pressure, rid)
        for entry in pressure["requirements"][rid]["surfaces"].values():
            assert entry["classification"] == "fresh", (rid, entry)

    falsification = execute_case(output, revision, "status-falsification", "unlinkability-pressure-case", "status-falsification", {"status_handle": "composition-derived"})
    status = falsification["requirements"]["ER-STATUS-AB"]["surfaces"]["status_handle"]
    assert status["classification"] == "identical" and status["correlator_origin"] == "composition-derived"

    spec = importlib.util.spec_from_file_location("capture_ab_runtime", CAPTURE); module = importlib.util.module_from_spec(spec); assert spec.loader; spec.loader.exec_module(module)
    assert module.classify(None, None, False, False) == "not-evidenced"
    assert module.classify(None, None, True, True) == "absent"
    assert module.classify("same", "same", True, True) == "identical"

    summary = {
        "positive_control": positive["experiment"],
        "unlinkability_pressure": pressure["experiment"],
        "falsification": falsification["experiment"],
        "evidence_boundary": "These are executable Interop Lab composition observations. They are not attributed to another implementation unless that implementation produced the observed surfaces.",
        "requirements_materially_exercised": list(REQUIREMENTS),
    }
    (output / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print("PASS paired A/B composition: relationship, status, task, verifier and credential identifier requirements exercised with positive control and falsification vector")
    return 0

if __name__ == "__main__": raise SystemExit(main())
