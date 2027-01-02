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
LINK_LABEL_RE = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")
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


def check_status_baseline(project_status, repository_status):
    errors = []
    if "当前工程基线为 v5.4.0" not in project_status:
        errors.append("docs/PROJECT_STATUS.md: current baseline v5.4.0 not mentioned")
    if "当前 tag：`v5.4.0`" not in repository_status:
        errors.append("docs/REPOSITORY_STATUS.md: current tag v5.4.0 not mentioned")
    return errors


def _index_rel(target):
    path_part = unquote(target.split("#")[0])
    if not path_part:
        return None
    parts = []
    for part in ("docs/" + path_part).split("/"):
        if part in ("", "."):
            continue
        if part == "..":
            if parts:
                parts.pop()
        else:
            parts.append(part)
    return "/".join(parts)


def missing_from_index(index_text, markdown_files):
    indexed = set()
    for target in local_links(index_text):
        rel = _index_rel(target)
        if rel:
            indexed.add(rel)
    errors = []
    for rel in markdown_files:
        if rel == "docs/INDEX_BY_TOPIC.md":
            continue
        if rel not in indexed:
            errors.append(f"docs/INDEX_BY_TOPIC.md: missing {rel}")
    return errors


def check_index_duplicates(index_text):
    errors = []
    seen = set()
    for target in local_links(index_text):
        rel = _index_rel(target)
        if not rel:
            continue
        if rel in seen:
            errors.append(f"docs/INDEX_BY_TOPIC.md: duplicate entry {rel}")
        seen.add(rel)
    return errors


VERSION_DIR_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})-(v\d+\.\d+\.\d+.*)$")
CHANGELOG_ENTRY_RE = re.compile(r"^## (v\S+) — (\d{4}-\d{2}-\d{2})\s*$", re.M)


def version_dirs(root, name):
    base = root / name
    if not base.is_dir():
        return []
    return sorted(p.name for p in base.iterdir() if p.is_dir() and VERSION_DIR_RE.match(p.name))


def index_date_entries(index_text):
    entries = {}
    for line in index_text.splitlines():
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) < 3 or not re.match(r"^\d{4}-\d{2}-\d{2}$", cells[0]):
            continue
        for target in local_links(cells[1]):
            entries[target.split("#")[0]] = cells[0]
    return entries


def check_version_archives(index_date, history_dirs, release_dirs, root=ROOT):
    errors = []
    entries = index_date_entries(index_date)
    for name in history_dirs:
        date_part = VERSION_DIR_RE.match(name).group(1)
        rel = f"history/{name}/README.md"
        if not (root / rel).is_file():
            errors.append(f"{rel}: missing history README")
        target = f"../{rel}"
        if target not in entries:
            errors.append(f"docs/INDEX_BY_DATE.md: missing {target}")
        elif entries[target] != date_part:
            errors.append(
                f"docs/INDEX_BY_DATE.md: {target} dated {entries[target]} but directory date is {date_part}"
            )
    history_set = set(history_dirs)
    for name in release_dirs:
        if name not in history_set:
            errors.append(f"releases/{name}: no matching history/{name} directory")
    return errors


INDEX_DATE_LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")


def check_index_date_labels(index_date, root=ROOT):
    errors = []
    for line in index_date.splitlines():
        if not line.strip().startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) < 3 or not re.match(r"^\d{4}-\d{2}-\d{2}$", cells[0]):
            continue
        for label, target in INDEX_DATE_LINK_RE.findall(cells[1]):
            target = target.split("#")[0]
            if not target.startswith("../history/"):
                continue
            parts = target.split("/")
            if len(parts) < 4 or parts[1] != "history":
                continue
            match = VERSION_DIR_RE.match(parts[2])
            if not match:
                continue
            version = match.group(2)
            if not label.startswith(version):
                errors.append(
                    f"docs/INDEX_BY_DATE.md: label {label} for {target} does not start with version {version}"
                )
    return errors


def check_index_date_descriptions(index_date):
    errors = []
    for line in index_date.splitlines():
        if not line.strip().startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) < 2 or not re.match(r"^\d{4}-\d{2}-\d{2}$", cells[0]):
            continue
        if len(cells) < 3 or not cells[2]:
            errors.append(f"docs/INDEX_BY_DATE.md: {cells[0]} row is missing a description")
    return errors


def check_index_date_order(index_date):
    errors = []
    previous = None
    for line in index_date.splitlines():
        if not line.strip().startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) < 3 or not re.match(r"^\d{4}-\d{2}-\d{2}$", cells[0]):
            continue
        current = cells[0]
        if previous is not None and current < previous:
            errors.append(
                f"docs/INDEX_BY_DATE.md: date {current} is earlier than previous date {previous}"
            )
        previous = current
    return errors


def _table_versions(text, column):
    versions = set()
    for line in text.splitlines():
        if not line.strip().startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) <= column:
            continue
        value = cells[column]
        if value.startswith("v"):
            versions.add(value)
    return versions


def check_history_versions(history_index, version_history):
    errors = []
    index_versions = _table_versions(history_index, 1)
    detail_versions = _table_versions(version_history, 1)
    for name, versions in (
        ("docs/HISTORY_INDEX.md", index_versions),
        ("docs/VERSION_HISTORY_DETAILED.md", detail_versions),
    ):
        if "v5.4.0" not in versions:
            errors.append(f"{name}: current baseline v5.4.0 not listed")
    for version in sorted(detail_versions - index_versions):
        errors.append(f"docs/HISTORY_INDEX.md: missing {version}")
    for version in sorted(index_versions - detail_versions):
        errors.append(f"docs/VERSION_HISTORY_DETAILED.md: missing {version}")
    return errors


HISTORY_ENTRY_RE = re.compile(r"^- (\d{4}-\d{2}-\d{2}) · (v\S+?)[：:]")


def check_history_readme(history_readme, history_dirs):
    errors = []
    entries = {}
    for line in history_readme.splitlines():
        match = HISTORY_ENTRY_RE.match(line.strip())
        if match:
            entries[match.group(1)] = match.group(2)
    known_dates = set()
    for name in history_dirs:
        match = VERSION_DIR_RE.match(name)
        date_part, version_part = match.group(1), match.group(2)
        known_dates.add(date_part)
        if date_part not in entries:
            errors.append(f"history/README.md: missing {date_part} entry for {name}")
        elif not entries[date_part].startswith(version_part):
            errors.append(
                f"history/README.md: {date_part} lists {entries[date_part]} but directory is {name}"
            )
    for date_part in sorted(set(entries) - known_dates):
        errors.append(f"history/README.md: {date_part} entry has no matching history/ directory")
    return errors


def _detail_entries(version_history):
    entries = []
    for line in version_history.splitlines():
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) < 2 or not re.match(r"^\d{4}-\d{2}-\d{2}$", cells[0]):
            continue
        entries.append((cells[0], cells[1]))
    return entries


def check_history_detail_dates(version_history, history_dirs, root=ROOT):
    errors = []
    entries = _detail_entries(version_history)
    for name in history_dirs:
        match = VERSION_DIR_RE.match(name)
        date_part, version_part = match.group(1), match.group(2)
        rel = f"history/{name}/README.md"
        readme_path = root / rel
        if not readme_path.is_file():
            errors.append(f"{rel}: missing history README")
        else:
            text = readme_path.read_text(encoding="utf-8")
            date_match = re.search(r"日期：(\d{4}-\d{2}-\d{2})", text)
            if not date_match:
                errors.append(f"{rel}: missing 日期")
            elif date_match.group(1) != date_part:
                errors.append(
                    f"{rel}: 日期 {date_match.group(1)} does not match directory date {date_part}"
                )
        matched = [
            (date, version)
            for date, version in entries
            if version == version_part or version.startswith(version_part + "-")
        ]
        if not matched:
            errors.append(f"docs/VERSION_HISTORY_DETAILED.md: missing {version_part} for history/{name}")
        for date, version in matched:
            if date != date_part:
                errors.append(
                    f"docs/VERSION_HISTORY_DETAILED.md: {version} dated {date} but history/{name} directory date is {date_part}"
                )
    return errors


def check_history_date_order(version_history):
    errors = []
    previous = None
    for date_part, version in _detail_entries(version_history):
        if previous is not None and date_part < previous:
            errors.append(
                f"docs/VERSION_HISTORY_DETAILED.md: {version} dated {date_part} is earlier than previous date {previous}"
            )
        previous = date_part
    return errors


def history_index_rows(history_index):
    rows = []
    for line in history_index.splitlines():
        if not line.strip().startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) < 2 or not re.match(r"^\d+$", cells[0]) or not cells[1].startswith("v"):
            continue
        rows.append((int(cells[0]), cells[1]))
    return rows


def check_history_index_order(history_index, version_history):
    rows = history_index_rows(history_index)
    if not rows:
        return ["docs/HISTORY_INDEX.md: missing version rows"]
    errors = []
    for expected, (stage, version) in enumerate(rows, start=1):
        if stage != expected:
            errors.append(
                f"docs/HISTORY_INDEX.md: stage {stage} for {version} out of sequence (expected {expected})"
            )
    index_versions = [version for _, version in rows]
    detail_versions = [version for _, version in _detail_entries(version_history)]
    for position, (left, right) in enumerate(zip(index_versions, detail_versions), start=1):
        if left != right:
            errors.append(
                f"docs/HISTORY_INDEX.md: version order differs from docs/VERSION_HISTORY_DETAILED.md at row {position} ({left} vs {right})"
            )
            break
    if len(index_versions) != len(detail_versions):
        errors.append(
            f"docs/HISTORY_INDEX.md: {len(index_versions)} version rows but docs/VERSION_HISTORY_DETAILED.md has {len(detail_versions)}"
        )
    return errors


def check_changelog_archives(changelog, history_dirs):
    errors = []
    entries = {}
    order = []
    for match in CHANGELOG_ENTRY_RE.finditer(changelog):
        version, date_part = match.group(1), match.group(2)
        entries[version] = date_part
        order.append((version, date_part))
    for name in history_dirs:
        match = VERSION_DIR_RE.match(name)
        date_part, version_part = match.group(1), match.group(2)
        if version_part not in entries:
            errors.append(f"CHANGELOG.md: missing {version_part} entry for history/{name}")
        elif entries[version_part] != date_part:
            errors.append(
                f"CHANGELOG.md: {version_part} dated {entries[version_part]} but history/{name} directory date is {date_part}"
            )
    known = set(history_dirs)
    for version, date_part in order:
        if f"{date_part}-{version}" not in known:
            errors.append(f"CHANGELOG.md: {version} has no matching history/ directory")
    for (prev_version, prev_date), (version, date_part) in zip(order, order[1:]):
        if date_part > prev_date:
            errors.append(
                f"CHANGELOG.md: {version} ({date_part}) listed after {prev_version} ({prev_date})"
            )
    return errors


def check_topic_index_labels(index_topic, root=ROOT):
    errors = []
    base = root.resolve()
    for label, target in LINK_LABEL_RE.findall(index_topic):
        path_part = unquote(target.split("#")[0])
        if not path_part or path_part.startswith(("http://", "https://", "mailto:", "#")):
            continue
        resolved = (root / "docs" / path_part).resolve()
        try:
            rel = resolved.relative_to(base).as_posix()
        except ValueError:
            errors.append(f"docs/INDEX_BY_TOPIC.md: link label {label} points outside repository")
            continue
        if label != rel:
            errors.append(f"docs/INDEX_BY_TOPIC.md: link label {label} does not match target {rel}")
    return errors


def check_topic_sections(index_topic):
    errors = []
    current = None
    count = 0
    entries = 0
    for line in index_topic.splitlines():
        stripped = line.strip()
        if stripped.startswith("## "):
            if current is not None and count == 0:
                errors.append(f"docs/INDEX_BY_TOPIC.md: section '{current}' has no entries")
            current = stripped[3:].strip()
            count = 0
            continue
        if stripped.startswith("- ["):
            if current is None:
                errors.append("docs/INDEX_BY_TOPIC.md: entry outside any section")
            else:
                count += 1
            entries += 1
    if current is not None and count == 0:
        errors.append(f"docs/INDEX_BY_TOPIC.md: section '{current}' has no entries")
    if entries == 0:
        errors.append("docs/INDEX_BY_TOPIC.md: missing entries")
    return errors


def check_readme_doc_index(readme, docs_files):
    match = re.search(r"^### 文档索引\s*$(.*?)^## ", readme, re.S | re.M)
    if not match:
        return ["README.md: missing 文档索引 section"]
    linked = set()
    for target in local_links(match.group(1)):
        rel = unquote(target.split("#")[0])
        if rel.startswith("docs/") and rel.endswith(".md"):
            linked.add(rel[len("docs/"):])
    errors = []
    for name in sorted(set(docs_files) - linked):
        errors.append(f"README.md: 文档索引 missing docs/{name}")
    for name in sorted(linked - set(docs_files)):
        errors.append(f"README.md: 文档索引 links unknown docs/{name}")
    return errors


def check_release_readme(release_readme, history_dirs, release_dirs):
    errors = []
    match = re.search(r"当前版本：(v\S+)", release_readme)
    if not match:
        return ["releases/README.md: missing 当前版本"]
    current = match.group(1)
    if not history_dirs:
        return ["releases/README.md: no history/ version directories found"]
    latest_name = history_dirs[-1]
    latest_version = VERSION_DIR_RE.match(latest_name).group(2)
    if current != latest_version:
        errors.append(
            f"releases/README.md: 当前版本 {current} != latest history version {latest_version}"
        )
    if latest_name not in release_dirs:
        errors.append(f"releases/README.md: latest version has no releases/{latest_name} directory")
    return errors


def count_tests(tests_dir):
    total = 0
    for path in sorted(tests_dir.glob("test_*.py")):
        total += len(re.findall(r"^    def test_", path.read_text(encoding="utf-8"), re.M))
    return total


def check_roadmap_test_count(roadmap, total):
    counts = re.findall(r"共 (\d+) 项", roadmap)
    if not counts:
        return ["ROADMAP.md: missing test count (共 N 项)"]
    if int(counts[-1]) != total:
        return [f"ROADMAP.md: test count {counts[-1]} does not match {total} tests"]
    return []


STATUS_TEST_COUNT_RE = re.compile(r"共 (\d+) 项测试")


def check_repository_status_test_count(status_text, total):
    counts = STATUS_TEST_COUNT_RE.findall(status_text)
    if not counts:
        return ["docs/REPOSITORY_STATUS.md: missing test count (共 N 项测试)"]
    if int(counts[-1]) != total:
        return [f"docs/REPOSITORY_STATUS.md: test count {counts[-1]} does not match {total} tests"]
    return []


def check_testing_doc_count(testing_text, total):
    counts = STATUS_TEST_COUNT_RE.findall(testing_text)
    if not counts:
        return ["docs/TESTING.md: missing test count (共 N 项测试)"]
    if int(counts[-1]) != total:
        return [f"docs/TESTING.md: test count {counts[-1]} does not match {total} tests"]
    return []


def check_repository_layout(layout_text, root=ROOT):
    match = re.search(r"^## GitHub 仓库当前结构\s*$(.*?)(?=^## |\Z)", layout_text, re.S | re.M)
    if not match:
        return ["docs/REPOSITORY_LAYOUT.md: missing GitHub 仓库当前结构 section"]
    errors = []
    for rel in re.findall(r"^- `([^`]+)`", match.group(1), re.M):
        path = rel.rstrip("/")
        if not (root / path).exists():
            errors.append(f"docs/REPOSITORY_LAYOUT.md: missing path {path}")
    return errors


WORKFLOW_COMMANDS = (
    "python scripts/check_docs.py",
    'python -m unittest discover -s scripts -p "test_*.py"',
)


def check_workflow_commands(root=ROOT):
    path = root / ".github/workflows/ci.yml"
    if not path.is_file():
        return [".github/workflows/ci.yml: missing"]
    text = path.read_text(encoding="utf-8")
    return [
        f".github/workflows/ci.yml: missing command {command}"
        for command in WORKFLOW_COMMANDS
        if command not in text
    ]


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
    errors.extend(check_roadmap_test_count(roadmap, count_tests(ROOT / "scripts")))
    project_status = (ROOT / "docs/PROJECT_STATUS.md").read_text(encoding="utf-8")
    repository_status = (ROOT / "docs/REPOSITORY_STATUS.md").read_text(encoding="utf-8")
    errors.extend(check_status_baseline(project_status, repository_status))
    errors.extend(check_repository_status_test_count(repository_status, count_tests(ROOT / "scripts")))
    testing_doc = (ROOT / "docs/TESTING.md").read_text(encoding="utf-8")
    errors.extend(check_testing_doc_count(testing_doc, count_tests(ROOT / "scripts")))
    repository_layout = (ROOT / "docs/REPOSITORY_LAYOUT.md").read_text(encoding="utf-8")
    errors.extend(check_repository_layout(repository_layout))
    errors.extend(check_workflow_commands(ROOT))
    index_topic = (ROOT / "docs/INDEX_BY_TOPIC.md").read_text(encoding="utf-8")
    markdown_rel = [path.relative_to(ROOT).as_posix() for path in markdown_files if ".git" not in path.parts]
    errors.extend(missing_from_index(index_topic, markdown_rel))
    errors.extend(check_index_duplicates(index_topic))
    index_date = (ROOT / "docs/INDEX_BY_DATE.md").read_text(encoding="utf-8")
    history_dirs = version_dirs(ROOT, "history")
    release_dirs = version_dirs(ROOT, "releases")
    errors.extend(check_version_archives(index_date, history_dirs, release_dirs))
    errors.extend(check_index_date_labels(index_date, ROOT))
    errors.extend(check_index_date_order(index_date))
    errors.extend(check_index_date_descriptions(index_date))
    history_index = (ROOT / "docs/HISTORY_INDEX.md").read_text(encoding="utf-8")
    version_history = (ROOT / "docs/VERSION_HISTORY_DETAILED.md").read_text(encoding="utf-8")
    errors.extend(check_history_versions(history_index, version_history))
    history_readme = (ROOT / "history/README.md").read_text(encoding="utf-8")
    errors.extend(check_history_readme(history_readme, history_dirs))
    errors.extend(check_changelog_archives(changelog, history_dirs))
    errors.extend(check_history_detail_dates(version_history, history_dirs, ROOT))
    errors.extend(check_history_date_order(version_history))
    errors.extend(check_history_index_order(history_index, version_history))
    release_readme = (ROOT / "releases/README.md").read_text(encoding="utf-8")
    errors.extend(check_release_readme(release_readme, history_dirs, release_dirs))
    docs_files = sorted(p.name for p in (ROOT / "docs").glob("*.md"))
    errors.extend(check_readme_doc_index(readme, docs_files))
    errors.extend(check_topic_index_labels(index_topic, ROOT))
    errors.extend(check_topic_sections(index_topic))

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
