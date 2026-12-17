#!/usr/bin/env python3
"""Static integrity checks for the OpenPencil suite and Chinese evals."""

import json
import re
from pathlib import Path


SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
SKILLS_ROOT = REPO_ROOT / "skills"
MANIFEST_PATH = REPO_ROOT / "manifest.json"
EVALS_PATH = REPO_ROOT / "evals" / "pen-command-suite.json"
EXPECTED_SKILLS = {
    "ask-pen",
    "pen-migrate",
    "pen-system",
    "pen-component",
    "pen-page",
    "pen-review",
    "pen-polish",
    "pen-sync-code",
    "pen-design-core",
}
EXPECTED_COMMANDS = {
    "pen-migrate",
    "pen-system",
    "pen-component",
    "pen-page",
    "pen-review",
    "pen-polish",
    "pen-sync-code",
}
EXPECTED_REFERENCES = {
    "interview.md",
    "workflow.md",
    "reuse-and-context.md",
    "execution-and-recovery.md",
    "quality.md",
    "design-code.md",
    "apple.md", "direction.md", "craft.md", "upgrade.md",
}


def main():
    errors = []
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    evals = json.loads(EVALS_PATH.read_text(encoding="utf-8"))
    entries = {item["name"]: item for item in manifest["skills"]}

    if manifest.get("editor") != "OpenPencil" or evals.get("editor") != manifest.get("editor"):
        errors.append("expected OpenPencil in manifest and evals")
    if len(manifest["skills"]) != len(entries) or set(entries) != EXPECTED_SKILLS:
        errors.append(f"manifest: skill set mismatch {sorted(entries)}")

    for name, entry in entries.items():
        folder = SKILLS_ROOT / name
        skill_file = folder / "SKILL.md"
        ui_file = folder / "agents" / "openai.yaml"
        if not skill_file.is_file():
            errors.append(f"{name}: missing SKILL.md")
            continue
        text = skill_file.read_text(encoding="utf-8")
        match = re.search(r"(?m)^name:\s*([^\s]+)\s*$", text)
        if not match or match.group(1) != name:
            errors.append(f"{name}: frontmatter name mismatch")
        if not re.search(r"(?m)^description:\s*.+$", text):
            errors.append(f"{name}: missing description")
        if not re.search(r"(?m)^description:.*OpenPencil", text):
            errors.append(f"{name}: missing OpenPencil trigger")
        if not ui_file.is_file():
            errors.append(f"{name}: missing agents/openai.yaml")
        else:
            ui = ui_file.read_text(encoding="utf-8")
            if f"${name}" not in ui or "OpenPencil" not in ui:
                errors.append(f"{name}: stale UI metadata")
            expected = "true" if name == "pen-design-core" else "false"
            if entry["invocation"] != ("implicit" if expected == "true" else "explicit"):
                errors.append(f"{name}: unexpected invocation policy")
            if f"allow_implicit_invocation: {expected}" not in ui:
                errors.append(f"{name}: invocation policy should be {expected}")
        required = EXPECTED_COMMANDS if name == "ask-pen" else {"pen-design-core"}
        if name == "pen-design-core":
            required = set()
        if set(entry["depends_on"]) != required:
            errors.append(f"{name}: invalid dependencies")
        for document in folder.rglob("*.md"):
            for link in re.findall(r"\]\(([^)]+)\)", document.read_text(encoding="utf-8")):
                if link.startswith(("https://", "#")):
                    continue
                target = (document.parent / link.split("#")[0]).resolve()
                if SKILLS_ROOT not in target.parents or not target.is_file():
                    errors.append(f"{document.name}: unresolved skill reference {link}")

    core = SKILLS_ROOT / "pen-design-core"
    if manifest["version"] not in (core / "SKILL.md").read_text(encoding="utf-8"):
        errors.append("version missing from core")
    actual_refs = {path.name for path in (core / "references").glob("*.md")}
    if actual_refs != EXPECTED_REFERENCES:
        errors.append(f"pen-design-core: reference set mismatch {sorted(actual_refs)}")
    for reference in EXPECTED_REFERENCES:
        if not any(f"]({prefix}{reference})" in doc.read_text(encoding="utf-8")
                   for doc in [core / "SKILL.md", *sorted((core / "references").glob("*.md"))]
                   for prefix in ("references/", "")):
            errors.append(f"pen-design-core: missing pointer to {reference}")

    review_text = (SKILLS_ROOT / "pen-review" / "SKILL.md").read_text(encoding="utf-8").lower()
    if "read-only" not in review_text or "不修改" not in review_text:
        errors.append("pen-review: read-only boundary is not explicit")

    cases = evals.get("cases", [])
    commands = {case.get("command") for case in cases}
    if commands != EXPECTED_COMMANDS | {"ask-pen"}:
        errors.append("evals: incomplete command coverage")
    ids = {case.get("id") for case in cases}
    migration_cases = {
        "selection-only-review", "stale-write", "import-legacy",
        "migrate-opt-in", "migrate-decline", "migrate-accepted",
        "migrate-collision", "migrate-archived", "migrate-review",
    }
    if len(ids) != len(cases) or not migration_cases <= ids:
        errors.append("evals: duplicate id or missing migration scenarios")
    for case in cases:
        for field in ("id", "command", "prompt", "must", "must_not"):
            if not case.get(field):
                errors.append(f"evals: {case.get('id', '(unknown)')} missing {field}")

    for required in (
        SKILLS_ROOT / "pen-migrate" / "scripts" / "migrate.py",
        REPO_ROOT / "evals" / "migration-example.json",
        REPO_ROOT / "evals" / "test_migrate.py",
        REPO_ROOT / "README.md",
        core / "assets" / "DESIGN.template.md",
        REPO_ROOT / "scripts" / "upgrade.py",
        REPO_ROOT / "scripts" / "releases.json",
        REPO_ROOT / "UPGRADE.md",
        REPO_ROOT / "evals" / "test_upgrade.py",
        REPO_ROOT / "scripts" / "install.py",
        REPO_ROOT / "evals" / "forward-test-protocol.md",
    ):
        if not required.is_file():
            errors.append(f"missing repository file: {required.relative_to(REPO_ROOT)}")

    if not any("$" not in c["prompt"] for c in cases):
        errors.append("missing implicit prompts")
    if errors:
        for error in errors:
            print(f"FAIL {error}")
        raise SystemExit(1)
    print(
        f"PASS {len(entries)} skills · "
        f"{len(EXPECTED_REFERENCES)} references · "
        f"{len(cases)} Chinese eval cases"
    )


if __name__ == "__main__":
    main()
