#!/usr/bin/env python3
"""Upgrade only known project-local Pen skills, with a recoverable snapshot."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
SOURCE = REPO / "skills"
MANIFEST = REPO / "manifest.json"
HISTORY = HERE / "releases.json"
ORIGIN = "andyzhshg/pen-design-skills"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def safe(path):
    require(not path.is_symlink() and not getattr(path, "is_junction", lambda: False)(),
            f"Refusing link: {path}")
    return path


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def folder(path, version=2):
    """skills CLI local lock v2. Only regular files, including unexpected extras."""
    require(safe(path).is_dir(), f"Not a directory: {path}")
    files = {}

    def walk(directory):
        for item in directory.iterdir():
            if safe(item).is_dir():
                walk(item)
            else:
                require(item.is_file(), f"Special file: {item}")
                files[item.relative_to(path).as_posix()] = item.read_bytes()

    walk(path)
    h = hashlib.sha256()
    for name in sorted(files, key=str.lower if version == 1 else None):
        data = files[name]
        h.update(name.encode())
        if version == 2:
            data = data.replace(b"\r\n", b"\n")
            h.update(b"\0" + str(len(data)).encode() + b"\0")
        h.update(data)
    return h.hexdigest()


def inventory(root, names):
    return {name: folder(root / name) for name in names if safe(root / name).exists()}


def release():
    meta = json.loads(MANIFEST.read_text())
    names = sorted(x["name"] for x in meta["skills"])
    require(len(set(names)) == len(names) == 9 and all(
        re.fullmatch(r"pen-[a-z-]+|ask-pen", n) for n in names), "Invalid manifest")
    hashes = inventory(SOURCE, names)
    require(len(hashes) == len(names), "Incomplete distribution")
    known = json.loads(HISTORY.read_text())
    require(hashes == known[meta["version"]]["skills"], "Unverified distribution")
    return meta["version"], hashes, known


def project_paths(project):
    project = safe(project.expanduser()).resolve(strict=True)
    require(project.is_dir() and project not in (Path(project.anchor), Path.home(), REPO, SOURCE),
            "Specify a separate project root")
    target = safe(safe(project / ".agents") / "skills")
    require(target.is_dir() and target != SOURCE, "No project .agents/skills; see UPGRADE.md")
    return project, target, safe(project / "skills-lock.json")


def check_duplicates(project, target, names):
    for base in (project, Path.home()):
        for prefix in (".agents", ".codex", ".claude", ".cursor"):
            root = base / prefix / "skills"
            if root == target:
                continue
            for name in names:
                entry = root / name
                if os.path.lexists(entry) and entry.resolve() != target / name:
                    raise ValueError(f"Separate installation: {entry}; reconcile scope first")


def legacy_notes(project):
    pattern = re.compile(
        r"pen\.dev|(?<!open)pencil mcp|mcp__pencil|batch_design|batch_get|"
        r"snapshot_layout|get_screenshot|audit[_-]pen|\.pen\b|legacy/pen-dev", re.I)
    for name in ("AGENTS.md", "CLAUDE.md", "DESIGN.md", "README.md", ".mcp.json",
                 ".codex/config.toml", "design/README.md", "design/DESIGN.md", "docs/design/README.md"):
        path = project / name
        if path.is_file() and path.resolve() == path:
            for i, line in enumerate(path.read_text(errors="replace").splitlines(), 1):
                if pattern.search(line):
                    print(f"Review project reference (not edited): {name}:{i}")


def lock_bytes(path):
    if not safe(path).exists():
        return None
    require(path.is_file(), "Bad lock file")
    return path.read_bytes()


def updated_lock(raw, hashes, project):
    if raw is None:
        return raw
    doc = json.loads(raw)
    require(isinstance(doc, dict) and doc.get("version") in (1, 2)
            and isinstance(doc.get("skills"), dict), "Unsupported skills-lock.json")
    entries, version = doc["skills"], doc["version"]
    if not entries.keys() & hashes.keys():
        return raw  # Manual install, unrelated package manager entries.
    local = None
    for name in entries.keys() & hashes.keys():
        e = entries[name]
        require(isinstance(e, dict), f"Bad lock entry: {name}")
        if e.get("sourceType") == "local":
            label = e.get("source")
            require(isinstance(label, str) and label and (project / label).resolve() == REPO
                    and not set(e) - {"source", "sourceType", "computedHash"},
                    f"Different source or unsupported lock entry: {name}")
            local = label
            continue
        require(e.get("source") == ORIGIN and e.get("sourceType") == "github"
                and e.get("skillPath") in (None, f"skills/{name}/SKILL.md")
                and not set(e) - {"source", "sourceType", "skillPath", "commit", "ref", "computedHash"},
                f"Different source or unsupported lock entry: {name}")
    if local:
        require(all(entries[n]['sourceType'] == 'local' for n in entries.keys() & hashes.keys()),
                'Mixed local and GitHub lock entries')
    commit = None
    if not local and version == 2 and (REPO / ".git").exists() and SOURCE == REPO / "skills":
        git = ["git", "-C", str(REPO)]
        if not subprocess.check_output(git + ["status", "--porcelain", "--", "skills"]):
            commit = subprocess.check_output(git + ["rev-parse", "HEAD"], text=True).strip()
    for name, value in hashes.items():
        entry = {"source": ORIGIN, "sourceType": "github", "skillPath": f"skills/{name}/SKILL.md",
                 "computedHash": value if version == 2 else folder(SOURCE / name, 1)}
        if local:
            entry = dict(sourceType="local", source=local, computedHash=entry["computedHash"])
        elif version == 2:
            require(commit, "Upgrade a v2 lock from a clean git clone of the release")
            entry["commit"] = commit
        entries[name] = entry
    if doc == json.loads(raw):
        return raw
    return (json.dumps(doc, sort_keys=True, indent=2, ensure_ascii=False) + "\n").encode()


def move(source, dest):
    require(not os.path.lexists(dest), f"New conflict: {dest}")
    safe(source).rename(dest)


def swap(pairs):
    moved = []
    try:
        for src, dst in pairs:
            move(src, dst)
            moved.append((dst, src))
    except (OSError, ValueError, KeyboardInterrupt):
        for src, dst in reversed(moved):
            move(src, dst)
        raise


def fingerprint(raw):
    return None if raw is None else digest(raw)


def upgrade(project, target, lock, apply, verify):
    version, hashes, releases = release()
    check_duplicates(project, target, hashes)
    old = inventory(target, hashes)
    require(old, "No previous installation; use the new installation instructions")
    raw = lock_bytes(lock)
    print(f"Project: {project}\nTarget: {version} ({len(hashes)} skills)")
    unknown = []
    for name, new in hashes.items():
        matches = [v for v, r in releases.items() if name in old and r["skills"].get(name) == old[name]]
        if name in old and not matches:
            unknown.append(name)
        print(f"  {name}: {', '.join(matches) or ('modified' if name in old else 'absent')} -> {version}")
    legacy_notes(project)
    require(not unknown, f"Unknown or modified skill(s): {unknown}. Preserve and merge manually.")
    new_raw = updated_lock(raw, hashes, project)
    changed = [name for name in hashes if hashes[name] != old.get(name)]
    if not changed and new_raw == raw:
        print("Verified installation. Resolve any project references separately.")
        return
    if new_raw != raw:
        print("Refresh suite entries in skills-lock.json (replaces old pins).")
    require(not verify, "Installation or lock differs")
    if not apply:
        print("Preview only. Review scope before --apply.")
        return

    backup = Path(tempfile.mkdtemp(prefix=".pen-upgrade-", dir=target.parent))
    print(f"Backup: {backup}", flush=True)
    staged = backup / "next"
    staged.mkdir()
    changes = []
    for name in changed:
        shutil.copytree(SOURCE / name, staged / name, symlinks=True)
        require(folder(staged / name) == hashes[name], f"Staged mismatch: {name}")
        if name in old:
            changes.append((target / name, backup / name))
        changes.append((staged / name, target / name))
    if raw != new_raw:
        (staged / lock.name).write_bytes(new_raw)
        changes.extend([(lock, backup / lock.name), (staged / lock.name, lock)])
    state = {"project": str(project), "old": old, "new": hashes,
             "lock": fingerprint(raw), "next_lock": fingerprint(new_raw)}
    (backup / "plan.json").write_text(json.dumps(state, indent=2))
    require(inventory(target, hashes) == old and lock_bytes(lock) == raw, "Installation changed")
    swap(changes)
    require(inventory(target, hashes) == hashes and lock_bytes(lock) == new_raw, "Recheck failed")
    print("Verified. Restart the agent and reconcile project references before editing.")


def rollback(project, target, lock, path, apply):
    path = safe(path.expanduser()).resolve(strict=True)
    require(path.parent == target.parent and path.name.startswith(".pen-upgrade-"), "Wrong backup")
    data = json.loads(safe(path / "plan.json").read_text())
    _, hashes, releases = release()
    old = data["old"]
    require(data["project"] == str(project) and data["new"] == hashes and old
            and set(old) <= hashes.keys() and all(
                any(r["skills"].get(k) == v for r in releases.values()) for k, v in old.items()),
            "Backup does not match this project or distribution")
    require(inventory(target, hashes) == hashes and fingerprint(lock_bytes(lock)) == data["next_lock"],
            "Installation changed since upgrade; preserve changes before rollback")
    changed = [n for n in hashes if hashes[n] != old.get(n)]
    require(inventory(path, hashes) == {n: old[n] for n in changed if n in old}, "Backup changed")
    pending = safe(path / "next")
    require(pending.is_dir(), "Missing rollback directory")
    changes = []
    for name in changed:
        changes.append((target / name, pending / name))
        if name in old:
            changes.append((path / name, target / name))
    if data["lock"] != data["next_lock"]:
        require(fingerprint(lock_bytes(path / lock.name)) == data["lock"], "Lock backup changed")
        changes.extend([(lock, pending / lock.name), (path / lock.name, lock)])
    print("Rollback:", project, changed)
    if apply:
        swap(changes)
        require(inventory(target, hashes) == old and fingerprint(lock_bytes(lock)) == data["lock"],
                "Rollback verification failed")
        print("Restored. Restart the agent.")
    else:
        print("Preview only. Add --apply to restore.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--rollback", type=Path, metavar="BACKUP")
    args = parser.parse_args()
    require(not args.verify or not (args.apply or args.rollback), "Use --verify on its own")
    paths = project_paths(args.project)
    if args.rollback:
        rollback(*paths, args.rollback, args.apply)
    else:
        upgrade(*paths, args.apply, args.verify)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, TypeError, KeyError, subprocess.SubprocessError) as exc:
        sys.exit(f"Stopped: {exc}")
