"""Upgrade in temporary projects. Optional PEN_RELEASE_REPO points at a full release clone."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

DEFAULT = Path(__file__).resolve().parents[1]
DIST = Path(os.environ.get("PEN_RELEASE_REPO", DEFAULT)).resolve()
sys.path.insert(0, str(DIST / "scripts"))
import upgrade as u


class Upgrades(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()
        self.project = self.base / "client project"
        self.target = self.project / ".agents/skills"
        self.target.mkdir(parents=True)
        self.lock = self.project / "skills-lock.json"
        self.version, self.hashes, self.releases = u.release()
        home = patch.object(Path, "home", return_value=self.base / "other-home")
        home.start()
        self.addCleanup(home.stop)

    def install(self, version, lock_version=2):
        release = self.releases[version]
        commit = release["commit"]
        git = ["git", "-C", str(DIST)]
        paths = subprocess.check_output(
            git + ["ls-tree", "-r", "--name-only", commit, "skills"], text=True).splitlines()
        for name in paths:
            dest = self.target / Path(name).relative_to("skills")
            self.assertTrue(dest.resolve().is_relative_to(self.target))
            dest.parent.mkdir(exist_ok=True, parents=True)
            dest.write_bytes(subprocess.check_output(git + ["show", f"{commit}:{name}"]))
        self.assertEqual(u.inventory(self.target, self.hashes), release["skills"])
        if lock_version:
            entries = {name: dict(source=u.ORIGIN, sourceType="github",
                                  skillPath=f"skills/{name}/SKILL.md", commit=commit, ref=commit,
                                  computedHash=u.folder(self.target / name, lock_version))
                       for name in release["skills"]}
            entries["unrelated"] = {"source": "other/repo", "extra": True}
            self.lock.write_text(json.dumps(dict(version=lock_version, skills=entries)))

    def run_upgrade(self, apply=True, verify=False):
        u.upgrade(*u.project_paths(self.project), apply, verify)

    def cycle(self, version, lock_version=2):
        self.install(version, lock_version)
        original = u.lock_bytes(self.lock)
        (self.project / "DESIGN.md").write_text("Keep design/app.pen, use batch_get")
        (self.target / "other").mkdir()
        self.run_upgrade(False)
        self.assertEqual(u.lock_bytes(self.lock), original)
        self.assertEqual(list(self.target.parent.iterdir()), [self.target])
        self.run_upgrade()
        self.run_upgrade(False, True)
        self.run_upgrade()
        self.assertEqual(u.inventory(self.target, self.hashes), self.hashes)
        self.assertFalse((self.target / "pen-design-core/scripts/audit_pen.py").exists())
        self.assertTrue((self.target / "other").is_dir())
        self.assertEqual((self.project / "DESIGN.md").read_text(), "Keep design/app.pen, use batch_get")
        if original:
            entries = json.loads(self.lock.read_bytes())["skills"]
            self.assertEqual(entries["unrelated"], json.loads(original)["skills"]["unrelated"])
            for name in self.hashes:
                self.assertNotIn("ref", entries[name])
                self.assertEqual(entries[name]["computedHash"], u.folder(self.target / name, lock_version))
        backup, = self.target.parent.glob(".pen-upgrade-*")
        u.rollback(*u.project_paths(self.project), backup, True)
        self.assertEqual(u.lock_bytes(self.lock), original)
        self.assertEqual(u.inventory(self.target, self.hashes), self.releases[version]["skills"])

    def test_legacy(self):
        self.cycle("0.1.0")

    def test_openpencil_eight(self):
        self.cycle("0.2.0")

    def test_openpencil_nine(self):
        self.cycle("0.3.0")

    def test_lock_v1(self):
        self.cycle("0.1.0", 1)

    def test_manual(self):
        self.cycle("0.2.0", None)

    def test_local_changes(self):
        self.install("0.3.0")
        (self.target / "pen-page/notes.md").write_text("custom")
        with self.assertRaisesRegex(ValueError, "modified"):
            self.run_upgrade()
        self.assertEqual(list(self.target.parent.iterdir()), [self.target])

    def test_mixed_missing_and_rollback_conflict(self):
        self.install("0.1.0")
        (self.target / "pen-page").rename(self.base / "parked")
        shutil.copytree(u.SOURCE / "pen-review", self.target / "pen-migrate")
        with self.assertRaises(ValueError):
            self.run_upgrade()
        (self.target / "pen-migrate").rename(self.base / "different")
        shutil.copytree(u.SOURCE / "pen-migrate", self.target / "pen-migrate")
        self.run_upgrade()
        backup, = self.target.parent.glob(".pen-upgrade-*")
        (self.target / "pen-review/local.md").write_text("new")
        with self.assertRaisesRegex(ValueError, "changed"):
            u.rollback(*u.project_paths(self.project), backup, True)

    def test_link(self):
        (self.target / "pen-page").symlink_to(self.base / "missing")
        with self.assertRaisesRegex(ValueError, "link"):
            self.run_upgrade()

    def test_swap_failure(self):
        first, moved = self.base / "a", self.base / "b"
        first.write_text("a")
        with self.assertRaisesRegex(ValueError, "conflict"):
            u.swap([(first, moved), (self.base / "absent", self.target)])
        self.assertEqual(first.read_text(), "a")

    def test_duplicate(self):
        self.install("0.3.0")
        (self.project / ".claude/skills/pen-page").mkdir(parents=True)
        with self.assertRaisesRegex(ValueError, "Separate installation"):
            self.run_upgrade()

    def test_local_source(self):
        self.install("0.2.0")
        doc = json.loads(self.lock.read_bytes())
        for n in doc["skills"].keys() & self.hashes.keys():
            doc["skills"][n] = dict(sourceType="local", source=os.path.relpath(DIST, self.project))
        self.lock.write_text(json.dumps(doc))
        self.run_upgrade()
        self.run_upgrade(False, True)
        self.assertEqual(json.loads(self.lock.read_bytes())["skills"]["pen-migrate"]["sourceType"], "local")

    def test_foreign_lock(self):
        self.install("0.1.0")
        self.lock.write_text(self.lock.read_text().replace(u.ORIGIN, "other/project"))
        with self.assertRaisesRegex(ValueError, "Different source"):
            self.run_upgrade()


if __name__ == "__main__":
    unittest.main(buffer=True)
