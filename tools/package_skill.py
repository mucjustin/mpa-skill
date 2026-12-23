#!/usr/bin/env python3
"""Build a reproducible, single-Skill ZIP consumable by Skill importers.

The package deliberately contains no parent repository, caches or real user data.

SKILL.md keeps custom fields under the standard ``metadata`` mapping, which generic
Skill validators require. WorkBuddy documents its display fields as top-level keys,
so ``--target workbuddy`` lifts them in the archive only; the source stays unchanged.
Its developer platform also rejects folders nested below ``mpa-skill/<folder>/``, so
the same target moves the Python package up one level and points the launcher at it.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "mpa-skill"
MAX_ARCHIVE_BYTES = 50 * 1024 * 1024
FORBIDDEN_DIRS = {"__pycache__", ".mpa-evidence", ".git", ".pytest_cache"}
FORBIDDEN_SUFFIXES = {".pyc", ".pyo", ".sqlite", ".sqlite3", ".db", ".key", ".pem"}


TARGETS = ("standard", "workbuddy")
WORKBUDDY_FIELDS = ("display_name", "display_name_en", "description_zh", "description_en",
                    "version", "author", "examples_zh", "examples_en")

NESTED_PACKAGE = "mpa-skill/scripts/evidence_workbench/"
FLAT_PACKAGE = "mpa-skill/evidence_workbench/"
# Exactly one occurrence of each text is required, so a source change cannot silently
# leave the WorkBuddy archive with a launcher or link that points to the old folder.
WORKBUDDY_REWRITES = {
    "mpa-skill/scripts/mpa_evidence.py": (
        "from evidence_workbench.cli import main\n",
        "import sys\nfrom pathlib import Path\n\n"
        "sys.path.insert(0, str(Path(__file__).resolve().parents[1]))\n\n"
        "from evidence_workbench.cli import main  # noqa: E402\n"),
    "mpa-skill/references/execution.md": (
        "../scripts/evidence_workbench/", "../evidence_workbench/"),
}


def workbuddy_entry(name, data):
    """Return the archive path and content of one file in the WorkBuddy package."""
    if name == "mpa-skill/SKILL.md":
        text = data.decode("utf-8").replace("\r\n", "\n")
        data = workbuddy_manifest(text).encode("utf-8")
    elif name in WORKBUDDY_REWRITES:
        old, new = WORKBUDDY_REWRITES[name]
        text = data.decode("utf-8").replace("\r\n", "\n")
        if text.count(old) != 1:
            raise ValueError(f"Expected one {old.strip()!r} in {name}")
        data = text.replace(old, new).encode("utf-8")
    if name.startswith(NESTED_PACKAGE):
        name = FLAT_PACKAGE + name[len(NESTED_PACKAGE):]
    if name.count("/") > 2:
        raise ValueError(f"WorkBuddy allows only mpa-skill/<folder>/<file>: {name}")
    return name, data


def workbuddy_manifest(text):
    """Return SKILL.md text with the metadata fields lifted to top-level keys."""
    parts = re.fullmatch(r"---\n(.*?\n)---\n(.*)", text, re.S)
    if parts is None:
        raise ValueError("SKILL.md YAML frontmatter is missing")
    front, body = parts.groups()
    blocks = re.findall(r"(?ms)^metadata:[ \t]*\n((?:[ \t]+[^\n]*\n|\n)*)", front)
    if len(blocks) != 1:
        raise ValueError("SKILL.md requires one metadata mapping")
    fields = re.findall(r"(?m)^  ([a-z_]+):[ \t]*(.*)\n((?:    .*\n)*)", blocks[0])
    if tuple(name for name, _, _ in fields) != WORKBUDDY_FIELDS:
        raise ValueError("SKILL.md metadata fields must be: " + ", ".join(WORKBUDDY_FIELDS))
    lines = []
    for name, value, nested in fields:
        if value == "|":
            # WorkBuddy documents examples as a list; the source stores one per line.
            items = [line.strip() for line in nested.splitlines() if line.strip()]
            lines.append(f"{name}:")
            lines += [f"  - {json.dumps(item, ensure_ascii=False)}" for item in items]
        elif value and not nested:
            lines.append(f"{name}: {value}")
        else:
            raise ValueError(f"Unsupported metadata value: {name}")
    start = front.index("metadata:")
    kept = front[:start] + front[start:].split("\n", 1)[1].replace(blocks[0], "", 1)
    return "---\n" + kept + "\n".join(lines) + "\n---\n" + body


def skill_files():
    if not (SKILL / "SKILL.md").is_file():
        raise ValueError("Missing primary SKILL.md")
    files = []
    total = 0
    for path in sorted(SKILL.rglob("*")):
        if path.is_symlink():
            raise ValueError(f"Symlink not allowed in Skill bundle: {path}")
        if path.is_dir():
            continue
        relative = path.relative_to(SKILL)
        if any(part in FORBIDDEN_DIRS or part.startswith(".") for part in relative.parts):
            continue
        if path.suffix.lower() in FORBIDDEN_SUFFIXES or path.name in {".DS_Store", "Thumbs.db"}:
            continue
        total += path.stat().st_size
        if total > MAX_ARCHIVE_BYTES:
            raise ValueError("Bundle files exceed 50 MiB")
        files.append((path, Path("mpa-skill") / relative))
    if sum(1 for _, r in files if r.name.lower() == "skill.md") != 1:
        raise ValueError("Exactly one SKILL.md required")
    return files


def package(destination, target="standard"):
    if target not in TARGETS:
        raise ValueError(f"Unknown package target: {target}")
    output = Path(destination).expanduser().resolve()
    if output == SKILL or SKILL in output.parents:
        raise ValueError("Do not write generated packages inside Skill directory")
    output.parent.mkdir(parents=True, exist_ok=True)
    files = skill_files()
    temp = output.with_name(output.name + ".tmp")
    try:
        with zipfile.ZipFile(temp, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
            for real, arc in files:
                name, data = arc.as_posix(), real.read_bytes()
                if target == "workbuddy":
                    name, data = workbuddy_entry(name, data)
                # Fixed timestamps and file perms make the ZIP reproducible across runs.
                info = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = (0o100644 << 16)
                zf.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED)
        if temp.stat().st_size > MAX_ARCHIVE_BYTES:
            raise ValueError("Generated ZIP exceeds 50 MiB")
        os.replace(temp, output)
    finally:
        if temp.exists():
            temp.unlink()
    return output, len(files)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="dist/mpa-skill.zip")
    parser.add_argument("--target", choices=TARGETS, default="standard",
                        help="workbuddy lifts display fields and keeps folders two levels deep")
    args = parser.parse_args()
    try:
        file, count = package(args.output, args.target)
        print(f"SKILL PACKAGE PASS: {file} ({count} files)")
    except (OSError, ValueError) as exc:
        print(f"SKILL PACKAGE FAIL: {exc}", file=sys.stderr)
        raise SystemExit(2)
