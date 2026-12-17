#!/usr/bin/env python3
"""Preview a single pen.dev source. Only --apply runs the OpenPencil CLI."""

import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inspect(raw):
    doc = json.loads(raw)
    if not isinstance(doc, dict) or not isinstance(doc.get("children"), list):
        raise ValueError("Expected a pen.dev document with children")
    types = Counter()
    components = 0
    pending = doc["children"].copy()
    while pending:
        node = pending.pop()
        if not isinstance(node, dict) or not isinstance(node.get("type"), str):
            raise ValueError("Invalid layer")
        types[node["type"]] += 1
        components += bool(node.get("reusable"))
        children = node.get("children", [])
        if not isinstance(children, list):
            raise ValueError("Invalid children")
        pending.extend(children)
    risks = sorted(set(types) & {"script", "browser", "shader", "note", "context"})
    if doc.get("imports"):
        risks.append("external imports")
    if doc.get("fonts") or b'"url"' in raw:
        risks.append("linked assets or fonts")
    return {
        "sha256": hashlib.sha256(raw).hexdigest(),
        "layers": types,
        "components": components,
        "variables": len(doc.get("variables") or {}),
        "themes": doc.get("themes") or {},
        "risks": risks,
    }


def paths(source, output):
    if source.suffix.lower() != ".pen" or source.is_symlink() or not source.is_file():
        raise ValueError("Expected a regular .pen file")
    source = source.resolve(strict=True)
    output = output or source.with_suffix(".fig")
    if output.suffix.lower() != ".fig" or not output.parent.is_dir():
        raise ValueError("Expected a .fig path in an existing directory")
    return source, output.parent.resolve(strict=True) / output.name


def check_fidelity(original, info, variables):
    """Detect obvious loss, without claiming visual or semantic equivalence."""
    issues = []
    for role, expected in (("COMPONENT", original["components"]),
                           ("INSTANCE", original["layers"].get("ref", 0))):
        if (info.get("types") or {}).get(role, 0) < expected:
            issues.append(f"Fewer {role} nodes than expected")
    if variables is not None:
        if variables.get("count", 0) < original["variables"]:
            issues.append("Fewer variables than expected")
        if len(original["themes"]) == 1:
            required = set(next(iter(original["themes"].values())))
            modes = [set(c.get("modes", [])) for c in variables.get("collections", [])]
            if not any(required <= m for m in modes):
                issues.append("Missing or renamed modes")
    return {"status": "differences" if issues else "partial", "issues": issues,
            "pending": ["instance sources and overrides", "bindings and mode values",
                        "fonts, images, layout and visual comparison"]}


def convert(source, output, expected, executable, original):
    cli = shutil.which(executable)
    if not cli:
        raise ValueError("OpenPencil CLI unavailable. Use OpenPencil MCP or supply --cli.")
    cli = str(Path(cli).absolute())

    def run(*args):
        return subprocess.run(
            [cli, *args], check=True, stdout=subprocess.PIPE, text=True, timeout=180
        ).stdout

    # Keep staging on the destination filesystem. Never let convert open the final path.
    with TemporaryDirectory(prefix=".openpencil-", dir=output.parent) as directory:
        staged = Path(directory) / "candidate.fig"
        run("convert", str(source), "-f", "fig", "-o", str(staged))
        if staged.is_symlink() or not staged.is_file() or not staged.stat().st_size:
            raise ValueError("No regular .fig produced")
        info = json.loads(run("info", str(staged), "--json"))
        if not info.get("pages") or not isinstance(info.get("totalNodes"), int):
            raise ValueError("Cannot verify the converted document")
        if original["layers"] and info["totalNodes"] == 0:
            raise ValueError("Conversion lost all layers")
        variables = None
        if original["variables"] or original["themes"]:
            variables = json.loads(run("variables", str(staged), "--json"))
            if not isinstance(variables, dict):
                raise ValueError("Cannot inspect variables")
        original["verification"] = check_fidelity(original, info, variables)
        if digest(source) != expected:
            raise ValueError("Source changed during conversion. Inspect again.")
        # An exclusive link fails if another process claimed the path after preview.
        os.link(staged, output)
        return {"nodes": info["totalNodes"], "types": info.get("types"), "pages": len(info["pages"])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--cli", default="openpencil", help="Trusted OpenPencil executable")
    parser.add_argument("--apply", action="store_true", help="Only after approval of this file pair")
    parser.add_argument("--sha256", help="Source digest returned by preview")
    args = parser.parse_args()
    source, output = paths(args.source, args.output)
    report = inspect(source.read_bytes())
    occupied = os.path.lexists(output)
    report.update(source=str(source), output=str(output), occupied=occupied, status="preview")
    if args.apply:
        if occupied:
            raise ValueError("Destination already exists. Refusing to overwrite.")
        if args.sha256 != report["sha256"]:
            raise ValueError("Missing or stale --sha256. Preview the source first.")
        report["reopened"] = convert(source, output, args.sha256, args.cli, report)
        report["status"] = "saved"
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, TypeError, AttributeError, OSError, subprocess.SubprocessError, RecursionError) as exc:
        sys.exit(f"Migration stopped: {exc}")
