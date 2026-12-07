"""Failure controls for the pinned inventory boundary; no native assurance claim."""
import importlib.util
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("inventory", ROOT / "experiments/dtg-engineering-inventory/collect.py")
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)


class InventoryControls(unittest.TestCase):
    def test_command_failures_are_retained(self):
        for argv in ([sys.executable, "-c", "raise SystemExit(7)"], ["/nonexistent/tpil-command"]):
            with self.subTest(argv=argv), tempfile.TemporaryDirectory() as tmp:
                records = []
                self.assertFalse(MOD.command(Path(tmp), Path(tmp), "control", argv, records))
                self.assertNotEqual(0, records[0]["exit"])
                self.assertTrue((Path(tmp) / "control.stderr").exists())

    def test_timeout_cannot_report_success(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(MOD.subprocess, "run", side_effect=subprocess.TimeoutExpired("control", 1)):
            records = []
            self.assertFalse(MOD.command(Path(tmp), Path(tmp), "control", ["control"], records, timeout=1))
            self.assertEqual(125, records[0]["exit"])

    def test_acquisition_requires_correct_head_clean_tree_and_successful_commands(self):
        for failure, expected in ((None, "source_acquired"), ("head", "identity_mismatch"), ("initial_status", "blocked"), ("tree", "blocked"), ("fetch", "blocked")):
            with self.subTest(failure=failure), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                work = root / "work"
                work.mkdir()
                def command(cwd, out, name, args, records, timeout=180):
                    value = "b" * 40 if failure == "head" else "a" * 40
                    payload = value if name == "head" else (" M file" if name == failure == "initial_status" else "")
                    (out / (name + ".stdout")).write_text(payload)
                    (out / (name + ".stderr")).write_text("")
                    return name != failure or failure in {"head", "initial_status"}
                with patch.object(MOD, "command", side_effect=command):
                    result = MOD.collect("example/spec", "a" * 40, work, root / "out")
                self.assertEqual(expected, result["state"])

    def test_cli_rejects_missing_wrong_or_unpaired_lock_before_acquisition(self):
        with tempfile.TemporaryDirectory() as tmp:
            lock = Path(tmp) / "lock"
            lock.write_text("lock")
            for extra in (["--credential-lock", str(lock)], ["--credential-lock", str(lock), "--credential-lock-sha256", "0" * 64], ["--credential-lock", str(lock) + "-missing", "--credential-lock-sha256", "0" * 64]):
                with self.subTest(extra=extra):
                    result = subprocess.run([sys.executable, str(SPEC.origin), "--output", str(Path(tmp) / "out"), *extra], capture_output=True)
                    self.assertEqual(2, result.returncode)
                    self.assertFalse((Path(tmp) / "out").exists())
