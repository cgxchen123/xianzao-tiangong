#!/usr/bin/env python3
"""Documentation checks for the XinZaoTianGong archive repository."""

import re
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent

REQUIRED_FILES = (
    "README.md",
    "CHANGELOG.md",
    "CONTRIBUTING.md",
    "SECURITY.md",
    "LICENSE",
    "SOURCE_MIGRATION.md",
    "docs/REPOSITORY_STATUS.md",
    "docs/REPOSITORY_LAYOUT.md",
    "docs/DEVELOPMENT.md",
    "competition/2026-AIC/README.md",
    "history/README.md",
    "releases/README.md",
)
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
FENCE_RE = re.compile(r"^(`{3,}|~{3,}).*?^\1\s*$", re.S | re.M)
INLINE_CODE_RE = re.compile(r"`[^`\n]*`")


def local_links(text):
    text = FENCE_RE.sub("", text)
    text = INLINE_CODE_RE.sub("", text)
    links = []
    for target in LINK_RE.findall(text):
        target = target.strip()
        if target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        links.append(target)
    return links


def missing_required_files(root):
    return [f"missing required file: {rel}" for rel in REQUIRED_FILES if not (root / rel).is_file()]


def check_baseline(readme, changelog):
    errors = []
    if "v5.4.0" not in readme:
        errors.append("README.md: current baseline v5.4.0 not mentioned")
    if "## v5.4.0" not in changelog:
        errors.append("CHANGELOG.md: missing v5.4.0 section")
    return errors


def check_roadmap_baseline(roadmap):
    if "当前基线：v5.4.0" not in roadmap:
        return ["ROADMAP.md: current baseline v5.4.0 not mentioned"]
    return []


def missing_from_index(index_text, markdown_files):
    indexed = set()
    for target in local_links(index_text):
        path_part = unquote(target.split("#")[0])
        if not path_part:
            continue
        parts = []
        for part in ("docs/" + path_part).split("/"):
            if part in ("", "."):
                continue
            if part == "..":
                if parts:
                    parts.pop()
            else:
                parts.append(part)
        indexed.add("/".join(parts))
    errors = []
    for rel in markdown_files:
        if rel == "docs/INDEX_BY_TOPIC.md":
            continue
        if rel not in indexed:
            errors.append(f"docs/INDEX_BY_TOPIC.md: missing {rel}")
    return errors


def main():
    errors = []

    errors.extend(missing_required_files(ROOT))

    markdown_files = sorted(ROOT.rglob("*.md"))
    checked = 0
    for path in markdown_files:
        if ".git" in path.parts:
            continue
        text = path.read_text(encoding="utf-8")
        for target in local_links(text):
            path_part = unquote(target.split("#")[0])
            if not path_part:
                continue
            resolved = (path.parent / path_part).resolve()
            if not resolved.exists():
                errors.append(f"{path.relative_to(ROOT)}: broken link {target}")
            checked += 1

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    errors.extend(check_baseline(readme, changelog))
    roadmap = (ROOT / "ROADMAP.md").read_text(encoding="utf-8")
    errors.extend(check_roadmap_baseline(roadmap))
    index_topic = (ROOT / "docs/INDEX_BY_TOPIC.md").read_text(encoding="utf-8")
    markdown_rel = [path.relative_to(ROOT).as_posix() for path in markdown_files if ".git" not in path.parts]
    errors.extend(missing_from_index(index_topic, markdown_rel))

    for path in markdown_files:
        if ".git" in path.parts:
            continue
        text = path.read_text(encoding="utf-8")
        if "cgxchen123/-" in text:
            errors.append(f"{path.relative_to(ROOT)}: stale repository name cgxchen123/-")

    if errors:
        print(f"FAIL: {len(errors)} issue(s)")
        for error in errors:
            print(" -", error)
        return 1

    print(f"OK: {len(REQUIRED_FILES)} required files present, {checked} local links checked")
    return 0


if __name__ == "__main__":
    sys.exit(main())
