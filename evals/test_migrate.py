"""Exercise migration guards. Set OPENPENCIL_TEST_CLI to run the actual round trip."""

import json
import runpy
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "skills/pen-migrate/scripts/migrate.py"
CLI = os.environ.get("OPENPENCIL_TEST_CLI")


class MigrationTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.source = self.root / "Checkout page.pen"
        self.output = self.source.with_suffix(".fig")
        self.original = Path(__file__).with_name("migration-example.json").read_bytes()
        self.source.write_bytes(self.original)

    def call(self, *args, ok=True):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), str(self.source), *args],
            cwd=self.root, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0 if ok else 1, result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        return json.loads(result.stdout) if ok else result.stderr

    def test_preview_only(self):
        report = self.call("--cli", "missing-executable")
        self.assertFalse(report["occupied"])
        self.assertEqual(report["components"], 1)
        self.assertEqual(report["themes"]["Mode"], ["Light", "Dark"])
        self.assertEqual(list(self.root.iterdir()), [self.source])
        self.assertEqual(self.source.read_bytes(), self.original)

    def test_partial_loss(self):
        check = runpy.run_path(str(SCRIPT))["check_fidelity"]
        report = check(self.call(), {"types": {"TEXT": 2}}, {"count": 0})
        self.assertEqual(report["status"], "differences")
        self.assertEqual(len(report["issues"]), 4)

    def test_stale_or_missing_digest(self):
        sha = self.call()["sha256"]
        self.assertIn("sha256", self.call("--apply", ok=False))
        self.source.write_bytes(self.original + b" ")
        self.assertIn("sha256", self.call("--sha256", sha, "--apply", ok=False))
        self.assertFalse(self.output.exists())

    def test_destination_collision(self):
        sha = self.call()["sha256"]
        self.output.write_bytes(b"existing")
        self.assertTrue(self.call()["occupied"])
        self.assertIn("already exists", self.call("--apply", "--sha256", sha, ok=False))
        self.assertEqual(self.output.read_bytes(), b"existing")
        self.assertIn(".fig", self.call("--output", str(self.source), ok=False))
        self.assertEqual(self.source.read_bytes(), self.original)

    def test_invalid_source_and_risks(self):
        self.source.write_text("{}", encoding="utf-8")
        self.assertIn("children", self.call(ok=False))
        self.source.write_text(json.dumps({
            "children": [{"type": "note", "id": "warn"}],
            "imports": {"ui": "lib.pen"},
        }), encoding="utf-8")
        self.assertEqual(set(self.call()["risks"]), {"note", "external imports"})

    @unittest.skipUnless(CLI, "set OPENPENCIL_TEST_CLI to a trusted absolute CLI path")
    def test_cli_round_trip(self):
        sha = self.call()["sha256"]
        report = self.call("--apply", "--sha256", sha, "--cli", CLI)
        self.assertEqual(report["status"], "saved")
        self.assertEqual(report["verification"]["status"], "partial")
        self.assertFalse(report["verification"]["issues"])
        self.assertEqual(self.source.read_bytes(), self.original)

        def read(command, *args):
            result = subprocess.check_output(
                [CLI, command, str(self.output), *args, "--json"], cwd=self.root
            )
            return json.loads(result)

        component, instance = read("tree")["children"]
        self.assertEqual((component["type"], instance["type"]), ("COMPONENT", "INSTANCE"))
        self.assertEqual(instance["children"][0]["text"], "Confirm")
        for layer in (component, instance):
            bindings = read("node", "--id", layer["id"])["boundVariables"]
            self.assertEqual(bindings["fills/0/color"]["variableName"], "brand")
        tokens = read("tokens")
        self.assertFalse(tokens["issues"])
        for value in ["#184632", "#8CDEBC"]:
            self.assertIn(value, tokens["output"].upper())
        self.assertEqual(read("variables")["collections"][0]["modes"], ["Light", "Dark"])


if __name__ == "__main__":
    unittest.main()
