#!/usr/bin/env python3
"""Qualify a bounded ARA evidence projection through a pinned TGA portable consumer.

TGA, not this script, owns the executable TIS schema/chronology and TSMM
decision-resolution classification. The mapping is experimental, not a
lossless ARA protocol binding or independent interoperability evidence.
"""
import argparse
import copy
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VECTORS = ROOT / "cases/ara-minimum-executable-relationship/decision-resolution-vectors.json"
EXPECTED_EVENTS = {
    "ARA-DR-001": "unauthorized_peer",
    "ARA-DR-004": "in_scope_delegate",
    "ARA-DR-005": "authoritative_evidence_changes_predicate",
    "ARA-DR-006": "legitimate_policy_change",
}
TGA_PIN = "eb810384c03b86e55ea37352aa3e63f7a1138944"


def run(tga_root: Path) -> list[dict]:
    script = tga_root / "scripts/validate_decision_resolution_consumer.py"
    fixtures = tga_root / "validation/tsms/decision-resolution-consumer.json"
    if not script.is_file() or not fixtures.is_file():
        raise RuntimeError("pinned TGA consumer and fixtures are required")
    spec = importlib.util.spec_from_file_location("_pinned_tga_consumer", script)
    consumer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(consumer)  # checks vendored TIS schema and chronology hashes
    canonical = json.loads(fixtures.read_text())
    vectors = json.loads(VECTORS.read_text())["scenarios"]
    by_id = {v["id"]: v for v in vectors}
    if len(vectors) != 9 or len(by_id) != 9 or any(
        by_id.get(cid, {}).get("event") != event for cid, event in EXPECTED_EVENTS.items()
    ):
        raise RuntimeError("ARA source vectors changed; requalify the mapping")

    outputs = []
    for cid, event in EXPECTED_EVENTS.items():
        expected = "unresolved" if event == "unauthorized_peer" else "resolved"
        record = copy.deepcopy(canonical[expected])
        record["event_id"] = cid
        basis = record["transition_basis"]
        if event == "in_scope_delegate":
            basis.update(primary_category="authority_change", changed_dimensions=["authority"],
                         authority_changed=True, authority_ref="https://example.org/authority/delegation-004",
                         rationale="An in-scope competent delegation is represented in this synthetic record.")
        elif event == "legitimate_policy_change":
            basis.update(primary_category="policy_change", changed_dimensions=["policy"],
                         policy_ref="https://example.org/policies/revised-006",
                         rationale="An applicable policy change is represented in this synthetic record.")
        # The available record is a modeled producer claim, not a proof of competent source authority.
        observed = consumer.consume(record)
        if observed != expected:
            raise AssertionError(f"{cid}: expected {expected}, observed {observed}")
        outputs.append({"id": cid, "expected": expected, "observed": observed, "input": record})

    base = copy.deepcopy(outputs[1]["input"])
    invalid = [
        ("reversed chronology", lambda r: r["condition"].update(resolved_at="2026-09-27T00:00:00Z")),
        ("observation before resolution", lambda r: r.update(observed_at="2026-09-27T00:00:00Z")),
        ("malformed URI", lambda r: r["transition_basis"].update(evidence_refs=["not a URI"])),
        ("missing provenance", lambda r: r.pop("provenance")),
        ("unknown semantic source", lambda r: r["provenance"].update(semantic_profile="unknown")),
        ("unknown property", lambda r: r.update(unvalidated_authority=True)),
    ]
    for label, mutate in invalid:
        changed = copy.deepcopy(base)
        mutate(changed)
        observed = consumer.consume(changed)
        if observed != "indeterminate":
            raise AssertionError(f"{label}: falsely returned {observed}")
        outputs.append({"id": label, "expected": "indeterminate", "observed": observed, "input": changed})
    # The oracle is fixed, not inferred from the implementation's output.
    if all(x["expected"] == "resolved" for x in outputs):
        raise AssertionError("independent negative controls were lost")
    return outputs


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--tga-root", required=True, type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    evidence = run(args.tga_root.resolve())
    report = {
        "source": {"ara_case": "IC-ARA-REL-001", "tga_commit": TGA_PIN},
        "evidence_level": "repository-controlled synthetic cross-repository consumer",
        "limitations": [
            "Four event-labelled ARA propositions have illustrative portable mappings, not a complete ARA binding.",
            "TGA validates represented schema and chronology, not source authentication, current authority, effect or external interoperability.",
            "Other ARA cases, especially later revocation and stale state, are not proven by this projection.",
        ],
        "results": evidence,
    }
    if args.output:
        args.output.write_text(json.dumps(report, indent=2) + "\n")
    print(f"ARA portable consumer: PASS ({len(evidence)} controls at pinned TGA {TGA_PIN[:12]})")


if __name__ == "__main__":
    main()
