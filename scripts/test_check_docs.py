import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import check_docs as cd


class LocalLinkTests(unittest.TestCase):
    def test_external_and_anchor_links_skipped(self):
        text = "[a](https://example.com) [b](mailto:x@example.com) [c](#part)\n"
        self.assertEqual(cd.local_links(text), [])

    def test_local_link_kept(self):
        text = "see [status](docs/REPOSITORY_STATUS.md)\n"
        self.assertEqual(cd.local_links(text), ["docs/REPOSITORY_STATUS.md"])

    def test_links_inside_fenced_code_ignored(self):
        text = "```markdown\n[x](missing.md)\n```\n"
        self.assertEqual(cd.local_links(text), [])

    def test_links_inside_inline_code_ignored(self):
        text = "use `[x](missing.md)` here\n"
        self.assertEqual(cd.local_links(text), [])


class RequiredFileTests(unittest.TestCase):
    def test_all_missing_in_empty_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            errors = cd.missing_required_files(Path(tmp))
        self.assertEqual(len(errors), len(cd.REQUIRED_FILES))
        self.assertIn("missing required file: README.md", errors)

    def test_all_present(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for rel in cd.REQUIRED_FILES:
                path = root / rel
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("x\n", encoding="utf-8")
            self.assertEqual(cd.missing_required_files(root), [])

    def test_single_missing_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for rel in cd.REQUIRED_FILES:
                if rel == "SECURITY.md":
                    continue
                path = root / rel
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("x\n", encoding="utf-8")
            self.assertEqual(cd.missing_required_files(root), ["missing required file: SECURITY.md"])


class BaselineTests(unittest.TestCase):
    def test_matching_baseline(self):
        readme = "当前基线：v5.4.0"
        changelog = "## v5.4.0 — 2026-10-07\n"
        self.assertEqual(cd.check_baseline(readme, changelog), [])

    def test_missing_readme_baseline(self):
        errors = cd.check_baseline("no version here", "## v5.4.0\n")
        self.assertEqual(len(errors), 1)
        self.assertIn("README.md", errors[0])

    def test_missing_changelog_section(self):
        errors = cd.check_baseline("v5.4.0", "## v5.3.6\n")
        self.assertEqual(len(errors), 1)
        self.assertIn("CHANGELOG.md", errors[0])


class RoadmapBaselineTests(unittest.TestCase):
    def test_matching_baseline(self):
        self.assertEqual(cd.check_roadmap_baseline("当前基线：v5.4.0（2026-10-07）\n"), [])

    def test_missing_baseline_reported(self):
        errors = cd.check_roadmap_baseline("当前基线：v5.3.6\n")
        self.assertEqual(errors, ["ROADMAP.md: current baseline v5.4.0 not mentioned"])


class IndexCoverageTests(unittest.TestCase):
    def test_all_documents_indexed(self):
        index = "## 核心\n\n- [docs/TESTING.md](TESTING.md)\n- [README.md](../README.md)\n"
        files = ["README.md", "docs/TESTING.md", "docs/INDEX_BY_TOPIC.md"]
        self.assertEqual(cd.missing_from_index(index, files), [])

    def test_missing_document_reported(self):
        index = "## 核心\n\n- [README.md](../README.md)\n"
        files = ["README.md", "docs/TESTING.md"]
        self.assertEqual(cd.missing_from_index(index, files), ["docs/INDEX_BY_TOPIC.md: missing docs/TESTING.md"])

    def test_index_itself_exempt(self):
        self.assertEqual(cd.missing_from_index("", ["docs/INDEX_BY_TOPIC.md"]), [])

    def test_anchor_and_fenced_links(self):
        index = "## 核心\n\n- [x](TESTING.md#part)\n```\n[y](DEVELOPMENT.md)\n```\n"
        files = ["docs/TESTING.md", "docs/DEVELOPMENT.md"]
        errors = cd.missing_from_index(index, files)
        self.assertEqual(errors, ["docs/INDEX_BY_TOPIC.md: missing docs/DEVELOPMENT.md"])

class IndexDuplicateTests(unittest.TestCase):
    def test_unique_entries_pass(self):
        text = "- [a](TESTING.md)\n- [b](../README.md)\n"
        self.assertEqual(cd.check_index_duplicates(text), [])

    def test_duplicate_entry_reported(self):
        text = "- [a](TESTING.md)\n- [b](TESTING.md)\n"
        self.assertEqual(cd.check_index_duplicates(text), ["docs/INDEX_BY_TOPIC.md: duplicate entry docs/TESTING.md"])

    def test_duplicate_after_normalization_reported(self):
        text = "- [a](TESTING.md)\n- [b](./TESTING.md)\n"
        self.assertEqual(cd.check_index_duplicates(text), ["docs/INDEX_BY_TOPIC.md: duplicate entry docs/TESTING.md"])


class VersionArchiveTests(unittest.TestCase):
    def make_root(self, tmp, history=("2026-09-29-v5.3.6",), releases=("2026-09-29-v5.3.6",), readme=True):
        root = Path(tmp)
        for name in history:
            folder = root / "history" / name
            folder.mkdir(parents=True, exist_ok=True)
            if readme:
                (folder / "README.md").write_text("x\n", encoding="utf-8")
        for name in releases:
            (root / "releases" / name).mkdir(parents=True, exist_ok=True)
        return root

    def test_matching_archives_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_root(tmp)
            index = "| 2026-09-29 | [v5.3.6](../history/2026-09-29-v5.3.6/README.md) | 正式交付基线 |\n"
            errors = cd.check_version_archives(index, ["2026-09-29-v5.3.6"], ["2026-09-29-v5.3.6"], root)
        self.assertEqual(errors, [])

    def test_missing_history_readme_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_root(tmp, readme=False)
            index = "| 2026-09-29 | [v5.3.6](../history/2026-09-29-v5.3.6/README.md) | x |\n"
            errors = cd.check_version_archives(index, ["2026-09-29-v5.3.6"], [], root)
        self.assertTrue(any("missing history README" in error for error in errors))

    def test_missing_index_entry_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_root(tmp)
            errors = cd.check_version_archives("", ["2026-09-29-v5.3.6"], [], root)
        self.assertEqual(errors, ["docs/INDEX_BY_DATE.md: missing ../history/2026-09-29-v5.3.6/README.md"])

    def test_index_date_mismatch_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_root(tmp)
            index = "| 2026-10-01 | [v5.3.6](../history/2026-09-29-v5.3.6/README.md) | x |\n"
            errors = cd.check_version_archives(index, ["2026-09-29-v5.3.6"], [], root)
        self.assertTrue(any("dated 2026-10-01" in error for error in errors))

    def test_release_without_history_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_root(tmp, releases=("2026-09-29-v5.3.6", "2026-10-07-v5.4.0"))
            errors = cd.check_version_archives(
                "", ["2026-09-29-v5.3.6"], ["2026-09-29-v5.3.6", "2026-10-07-v5.4.0"], root
            )
        self.assertIn("releases/2026-10-07-v5.4.0: no matching history/2026-10-07-v5.4.0 directory", errors)


class IndexDateLabelTests(unittest.TestCase):
    def test_repository_date_labels_match(self):
        index_date = (cd.ROOT / "docs/INDEX_BY_DATE.md").read_text(encoding="utf-8")
        self.assertEqual(cd.check_index_date_labels(index_date, cd.ROOT), [])

    def test_version_prefix_label_passes(self):
        index_date = "| 2026-09-29 | [v5.3.6-final-release](../history/2026-09-29-v5.3.6/README.md) | 正式交付基线 |\n"
        self.assertEqual(cd.check_index_date_labels(index_date, cd.ROOT), [])

    def test_label_mismatch_reported(self):
        index_date = "| 2026-09-29 | [v5.3.5](../history/2026-09-29-v5.3.6/README.md) | 正式交付基线 |\n"
        self.assertEqual(
            cd.check_index_date_labels(index_date, cd.ROOT),
            [
                "docs/INDEX_BY_DATE.md: label v5.3.5 for ../history/2026-09-29-v5.3.6/README.md "
                "does not start with version v5.3.6"
            ],
        )

    def test_non_history_links_skipped(self):
        index_date = "| 2026-10-07 | [HISTORY_INDEX](HISTORY_INDEX.md) | 说明 |\n"
        self.assertEqual(cd.check_index_date_labels(index_date, cd.ROOT), [])


class IndexDateOrderTests(unittest.TestCase):
    def test_ascending_dates_pass(self):
        index_date = "| 日期 | 版本/事件 | 说明 |\n|---|---|---|\n| 2026-09-29 | a | x |\n| 2026-10-07 | b | y |\n"
        self.assertEqual(cd.check_index_date_order(index_date), [])

    def test_out_of_order_date_reported(self):
        index_date = "| 日期 | 版本/事件 | 说明 |\n|---|---|---|\n| 2026-10-07 | b | y |\n| 2026-09-29 | a | x |\n"
        self.assertEqual(
            cd.check_index_date_order(index_date),
            ["docs/INDEX_BY_DATE.md: date 2026-09-29 is earlier than previous date 2026-10-07"],
        )

    def test_same_date_rows_allowed(self):
        index_date = "| 日期 | 版本/事件 | 说明 |\n|---|---|---|\n| 2026-09-28 | a | x |\n| 2026-09-28 | b | y |\n"
        self.assertEqual(cd.check_index_date_order(index_date), [])

    def test_repository_index_dates_ascending(self):
        index_date = (cd.ROOT / "docs/INDEX_BY_DATE.md").read_text(encoding="utf-8")
        self.assertEqual(cd.check_index_date_order(index_date), [])


class HistoryVersionTests(unittest.TestCase):
    def test_matching_version_tables_pass(self):
        index = "| 阶段 | 版本标记 | 主题 |\n|---|---|---|\n| 1 | v5.3.6-final-release | 正式交付 |\n| 2 | v5.4.0 | 基线 |\n"
        detail = "| 日期 | 版本 | Commit | 主题 |\n|---|---|---|---|\n| 2026-09-29 | v5.3.6-final-release | 8781b4f | 正式发布 |\n| 2026-10-07 | v5.4.0 | — | 基线 |\n"
        self.assertEqual(cd.check_history_versions(index, detail), [])

    def test_missing_in_history_index_reported(self):
        index = "| 1 | v5.3.6-final-release | 正式交付 |\n"
        detail = "| 2026-09-29 | v5.3.6-final-release | 8781b4f | x |\n| 2026-10-07 | v5.4.0 | — | x |\n"
        errors = cd.check_history_versions(index, detail)
        self.assertIn("docs/HISTORY_INDEX.md: missing v5.4.0", errors)

    def test_missing_in_version_detail_reported(self):
        index = "| 1 | v5.3.6-final-release | 正式交付 |\n| 2 | v5.4.0 | 基线 |\n"
        detail = "| 2026-10-07 | v5.4.0 | — | x |\n"
        errors = cd.check_history_versions(index, detail)
        self.assertIn("docs/VERSION_HISTORY_DETAILED.md: missing v5.3.6-final-release", errors)

    def test_baseline_required_in_both(self):
        errors = cd.check_history_versions("| 1 | v5.3.6-final-release | x |\n", "| 2026-09-29 | v5.3.6-final-release | x | y |\n")
        self.assertIn("docs/HISTORY_INDEX.md: current baseline v5.4.0 not listed", errors)
        self.assertIn("docs/VERSION_HISTORY_DETAILED.md: current baseline v5.4.0 not listed", errors)


class HistoryReadmeTests(unittest.TestCase):
    def test_matching_entries_pass(self):
        readme = (
            "- 2026-09-29 · v5.3.6-final-release：正式交付基线。\n"
            "- 2026-10-07 · v5.4.0：AI+场景创新比赛整合基线。\n"
        )
        dirs = ["2026-09-29-v5.3.6", "2026-10-07-v5.4.0"]
        self.assertEqual(cd.check_history_readme(readme, dirs), [])

    def test_missing_entry_reported(self):
        readme = "- 2026-09-29 · v5.3.6-final-release：正式交付基线。\n"
        dirs = ["2026-09-29-v5.3.6", "2026-10-07-v5.4.0"]
        errors = cd.check_history_readme(readme, dirs)
        self.assertIn("history/README.md: missing 2026-10-07 entry for 2026-10-07-v5.4.0", errors)

    def test_version_mismatch_reported(self):
        readme = "- 2026-09-29 · v5.5.0：x\n"
        errors = cd.check_history_readme(readme, ["2026-09-29-v5.3.6"])
        self.assertIn("history/README.md: 2026-09-29 lists v5.5.0 but directory is 2026-09-29-v5.3.6", errors)

    def test_extra_entry_reported(self):
        readme = "- 2026-10-01 · v5.4.1：x\n"
        errors = cd.check_history_readme(readme, ["2026-09-29-v5.3.6"])
        self.assertIn("history/README.md: 2026-10-01 entry has no matching history/ directory", errors)

class StatusBaselineTests(unittest.TestCase):
    def test_matching_baseline(self):
        self.assertEqual(
            cd.check_status_baseline("当前工程基线为 v5.4.0，已进入验证阶段。", "当前 tag：`v5.4.0`\n"),
            [],
        )

    def test_missing_project_status_baseline_reported(self):
        errors = cd.check_status_baseline("当前工程基线为 v5.3.6", "当前 tag：`v5.4.0`\n")
        self.assertEqual(errors, ["docs/PROJECT_STATUS.md: current baseline v5.4.0 not mentioned"])

    def test_missing_repository_status_tag_reported(self):
        errors = cd.check_status_baseline("当前工程基线为 v5.4.0", "当前 tag：`v5.3.6`\n")
        self.assertEqual(errors, ["docs/REPOSITORY_STATUS.md: current tag v5.4.0 not mentioned"])

    def test_both_missing_reported(self):
        errors = cd.check_status_baseline("", "")
        self.assertEqual(len(errors), 2)


class ChangelogArchiveTests(unittest.TestCase):
    CHANGELOG = "## v5.4.0 — 2026-10-07\n\nx\n\n## v5.3.6 — 2026-09-29\n\ny\n"
    DIRS = ["2026-09-29-v5.3.6", "2026-10-07-v5.4.0"]

    def test_matching_entries_pass(self):
        self.assertEqual(cd.check_changelog_archives(self.CHANGELOG, self.DIRS), [])

    def test_missing_changelog_entry_reported(self):
        errors = cd.check_changelog_archives("## v5.4.0 — 2026-10-07\n\nx\n", self.DIRS)
        self.assertIn("CHANGELOG.md: missing v5.3.6 entry for history/2026-09-29-v5.3.6", errors)

    def test_date_mismatch_reported(self):
        changelog = "## v5.4.0 — 2026-10-08\n\nx\n\n## v5.3.6 — 2026-09-29\n\ny\n"
        errors = cd.check_changelog_archives(changelog, self.DIRS)
        self.assertIn(
            "CHANGELOG.md: v5.4.0 dated 2026-10-08 but history/2026-10-07-v5.4.0 directory date is 2026-10-07",
            errors,
        )

    def test_version_without_history_dir_reported(self):
        changelog = self.CHANGELOG + "\n## v5.5.0 — 2026-10-20\n\nz\n"
        errors = cd.check_changelog_archives(changelog, self.DIRS)
        self.assertIn("CHANGELOG.md: v5.5.0 has no matching history/ directory", errors)

    def test_out_of_order_versions_reported(self):
        changelog = "## v5.3.6 — 2026-09-29\n\ny\n\n## v5.4.0 — 2026-10-07\n\nx\n"
        errors = cd.check_changelog_archives(changelog, self.DIRS)
        self.assertIn("CHANGELOG.md: v5.4.0 (2026-10-07) listed after v5.3.6 (2026-09-29)", errors)


class ReleaseReadmeTests(unittest.TestCase):
    HISTORY = ["2026-09-29-v5.3.6", "2026-10-07-v5.4.0"]
    RELEASES = ["2026-09-29-v5.3.6", "2026-10-07-v5.4.0"]

    def test_matching_version_passes(self):
        self.assertEqual(
            cd.check_release_readme("当前版本：v5.4.0\n", self.HISTORY, self.RELEASES),
            [],
        )

    def test_missing_version_reported(self):
        self.assertEqual(
            cd.check_release_readme("# 发布归档\n", self.HISTORY, self.RELEASES),
            ["releases/README.md: missing 当前版本"],
        )

    def test_version_mismatch_reported(self):
        errors = cd.check_release_readme("当前版本：v5.3.6\n", self.HISTORY, self.RELEASES)
        self.assertIn(
            "releases/README.md: 当前版本 v5.3.6 != latest history version v5.4.0", errors
        )

    def test_missing_release_directory_reported(self):
        errors = cd.check_release_readme(
            "当前版本：v5.4.0\n", self.HISTORY, ["2026-09-29-v5.3.6"]
        )
        self.assertIn(
            "releases/README.md: latest version has no releases/2026-10-07-v5.4.0 directory", errors
        )


class ReadmeDocIndexTests(unittest.TestCase):
    def make_readme(self, links):
        lines = "\n".join(f"- [{name}](docs/{name})" for name in links)
        return f"# demo\n\n### 文档索引\n\n{lines}\n\n## 当前验证口径\n"

    def test_matching_doc_index_passes(self):
        readme = self.make_readme(["TESTING.md", "DEVELOPMENT.md"])
        self.assertEqual(
            cd.check_readme_doc_index(readme, ["DEVELOPMENT.md", "TESTING.md"]), []
        )

    def test_missing_doc_reported(self):
        readme = self.make_readme(["TESTING.md"])
        errors = cd.check_readme_doc_index(readme, ["DEVELOPMENT.md", "TESTING.md"])
        self.assertEqual(errors, ["README.md: 文档索引 missing docs/DEVELOPMENT.md"])

    def test_unknown_doc_reported(self):
        readme = self.make_readme(["TESTING.md", "OLD.md"])
        errors = cd.check_readme_doc_index(readme, ["TESTING.md"])
        self.assertEqual(errors, ["README.md: 文档索引 links unknown docs/OLD.md"])

    def test_missing_section_reported(self):
        errors = cd.check_readme_doc_index("# demo\n\n## 用法\n", ["TESTING.md"])
        self.assertEqual(errors, ["README.md: missing 文档索引 section"])


class TopicIndexLabelTests(unittest.TestCase):
    def test_matching_labels_pass(self):
        index = "- [docs/TESTING.md](TESTING.md)\n- [README.md](../README.md)\n"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "docs").mkdir()
            self.assertEqual(cd.check_topic_index_labels(index, root), [])

    def test_mismatched_label_reported(self):
        index = "- [docs/OTHER.md](TESTING.md)\n"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "docs").mkdir()
            self.assertEqual(
                cd.check_topic_index_labels(index, root),
                ["docs/INDEX_BY_TOPIC.md: link label docs/OTHER.md does not match target docs/TESTING.md"],
            )

    def test_external_and_anchor_links_skipped(self):
        index = "- [docs](https://example.com)\n- [anchor](#part)\n"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "docs").mkdir()
            self.assertEqual(cd.check_topic_index_labels(index, root), [])

    def test_repository_topic_labels_match(self):
        index_topic = (cd.ROOT / "docs/INDEX_BY_TOPIC.md").read_text(encoding="utf-8")
        self.assertEqual(cd.check_topic_index_labels(index_topic, cd.ROOT), [])


class RoadmapTestCountTests(unittest.TestCase):
    def make_tests(self, tmp, count):
        root = Path(tmp)
        body = "\n".join(f"    def test_{i}(self):\n        pass" for i in range(count))
        (root / "test_sample.py").write_text(f"class T(unittest.TestCase):\n{body}\n", encoding="utf-8")
        return root

    def test_matching_count_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            tests_dir = self.make_tests(tmp, 3)
            self.assertEqual(cd.count_tests(tests_dir), 3)
            self.assertEqual(cd.check_roadmap_test_count("补 2 项测试（共 3 项）。\n", 3), [])

    def test_repository_roadmap_count_matches(self):
        roadmap = (cd.ROOT / "ROADMAP.md").read_text(encoding="utf-8")
        total = cd.count_tests(cd.ROOT / "scripts")
        self.assertEqual(cd.check_roadmap_test_count(roadmap, total), [])

    def test_mismatched_count_reported(self):
        self.assertEqual(
            cd.check_roadmap_test_count("补 2 项测试（共 3 项）。\n", 4),
            ["ROADMAP.md: test count 3 does not match 4 tests"],
        )

    def test_missing_count_reported(self):
        self.assertEqual(
            cd.check_roadmap_test_count("没有写测试数。\n", 4),
            ["ROADMAP.md: missing test count (共 N 项)"],
        )


class HistoryDetailDateTests(unittest.TestCase):
    VERSION_HISTORY = (
        "| 日期 | 版本 | Commit | 主题 |\n|---|---|---|---|\n"
        "| 2026-09-29 | v5.3.6-final-release | 8781b4f | 正式发布整理 |\n"
        "| 2026-10-07 | v5.4.0 | — | 比赛收口 |\n"
    )
    DIRS = ["2026-09-29-v5.3.6", "2026-10-07-v5.4.0"]

    def make_root(self, tmp):
        root = Path(tmp)
        for name, date in (("2026-09-29-v5.3.6", "2026-09-29"), ("2026-10-07-v5.4.0", "2026-10-07")):
            folder = root / "history" / name
            folder.mkdir(parents=True)
            (folder / "README.md").write_text(f"# {name}\n\n日期：{date}\n", encoding="utf-8")
        return root

    def test_matching_dates_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_root(tmp)
            self.assertEqual(cd.check_history_detail_dates(self.VERSION_HISTORY, self.DIRS, root), [])

    def test_readme_date_mismatch_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_root(tmp)
            (root / "history/2026-09-29-v5.3.6/README.md").write_text("# x\n\n日期：2026-09-30\n", encoding="utf-8")
            errors = cd.check_history_detail_dates(self.VERSION_HISTORY, self.DIRS, root)
            self.assertIn(
                "history/2026-09-29-v5.3.6/README.md: 日期 2026-09-30 does not match directory date 2026-09-29",
                errors,
            )

    def test_readme_missing_date_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_root(tmp)
            (root / "history/2026-10-07-v5.4.0/README.md").write_text("# x\n", encoding="utf-8")
            errors = cd.check_history_detail_dates(self.VERSION_HISTORY, self.DIRS, root)
            self.assertIn("history/2026-10-07-v5.4.0/README.md: missing 日期", errors)

    def test_detail_date_mismatch_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_root(tmp)
            version_history = self.VERSION_HISTORY.replace("| 2026-10-07 | v5.4.0", "| 2026-10-08 | v5.4.0")
            errors = cd.check_history_detail_dates(version_history, self.DIRS, root)
            self.assertIn(
                "docs/VERSION_HISTORY_DETAILED.md: v5.4.0 dated 2026-10-08 but history/2026-10-07-v5.4.0 directory date is 2026-10-07",
                errors,
            )

    def test_detail_missing_version_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_root(tmp)
            version_history = self.VERSION_HISTORY.replace("| 2026-10-07 | v5.4.0 | — | 比赛收口 |\n", "")
            errors = cd.check_history_detail_dates(version_history, self.DIRS, root)
            self.assertIn(
                "docs/VERSION_HISTORY_DETAILED.md: missing v5.4.0 for history/2026-10-07-v5.4.0",
                errors,
            )


class HistoryDateOrderTests(unittest.TestCase):
    def test_ascending_dates_pass(self):
        history = (
            "| 日期 | 版本 | Commit | 主题 |\n|---|---|---|---|\n"
            "| 2026-09-28 | v5.0.0-fused | 5c292e9 | 基线 |\n"
            "| 2026-09-29 | v5.3.6-final-release | 8781b4f | 正式发布 |\n"
            "| 2026-10-07 | v5.4.0 | — | 基线 |\n"
        )
        self.assertEqual(cd.check_history_date_order(history), [])

    def test_out_of_order_date_reported(self):
        history = (
            "| 日期 | 版本 | Commit | 主题 |\n|---|---|---|---|\n"
            "| 2026-10-07 | v5.4.0 | — | 基线 |\n"
            "| 2026-09-28 | v5.0.0-fused | 5c292e9 | 基线 |\n"
        )
        self.assertEqual(
            cd.check_history_date_order(history),
            ["docs/VERSION_HISTORY_DETAILED.md: v5.0.0-fused dated 2026-09-28 is earlier than previous date 2026-10-07"],
        )

    def test_same_date_rows_allowed(self):
        history = (
            "| 日期 | 版本 | Commit | 主题 |\n|---|---|---|---|\n"
            "| 2026-09-28 | v5.0.0-fused | 5c292e9 | 基线 |\n"
            "| 2026-09-28 | v5.1.0-provenance | 6308fd9 | provenance |\n"
        )
        self.assertEqual(cd.check_history_date_order(history), [])

    def test_repository_version_history_ascending(self):
        history = (cd.ROOT / "docs/VERSION_HISTORY_DETAILED.md").read_text(encoding="utf-8")
        self.assertEqual(cd.check_history_date_order(history), [])


class HistoryIndexOrderTests(unittest.TestCase):
    def _index(self, rows):
        return "| 阶段 | 版本标记 | 主题 |\n|---|---|---|\n" + "".join(
            f"| {stage} | {version} | 主题 |\n" for stage, version in rows
        )

    def _detail(self, versions):
        return "| 日期 | 版本 | Commit | 主题 |\n|---|---|---|---|\n" + "".join(
            f"| 2026-09-28 | {version} | abc1234 | 主题 |\n" for version in versions
        )

    def test_matching_stages_and_versions_pass(self):
        index = self._index([(1, "v5.0.0-fused"), (2, "v5.4.0")])
        detail = self._detail(["v5.0.0-fused", "v5.4.0"])
        self.assertEqual(cd.check_history_index_order(index, detail), [])

    def test_stage_gap_reported(self):
        index = self._index([(1, "v5.0.0-fused"), (3, "v5.4.0")])
        detail = self._detail(["v5.0.0-fused", "v5.4.0"])
        self.assertEqual(
            cd.check_history_index_order(index, detail),
            ["docs/HISTORY_INDEX.md: stage 3 for v5.4.0 out of sequence (expected 2)"],
        )

    def test_version_order_mismatch_reported(self):
        index = self._index([(1, "v5.0.0-fused"), (2, "v5.4.0")])
        detail = self._detail(["v5.4.0", "v5.0.0-fused"])
        self.assertEqual(
            cd.check_history_index_order(index, detail),
            ["docs/HISTORY_INDEX.md: version order differs from docs/VERSION_HISTORY_DETAILED.md at row 1 (v5.0.0-fused vs v5.4.0)"],
        )

    def test_row_count_mismatch_reported(self):
        index = self._index([(1, "v5.0.0-fused"), (2, "v5.4.0")])
        detail = self._detail(["v5.0.0-fused"])
        self.assertEqual(
            cd.check_history_index_order(index, detail),
            ["docs/HISTORY_INDEX.md: 2 version rows but docs/VERSION_HISTORY_DETAILED.md has 1"],
        )

    def test_repository_history_index_matches_detailed(self):
        index = (cd.ROOT / "docs/HISTORY_INDEX.md").read_text(encoding="utf-8")
        detail = (cd.ROOT / "docs/VERSION_HISTORY_DETAILED.md").read_text(encoding="utf-8")
        self.assertEqual(cd.check_history_index_order(index, detail), [])


class TopicSectionTests(unittest.TestCase):
    def test_sections_with_entries_pass(self):
        index = "# 按主题索引\n\n## 甲\n\n- [docs/A.md](A.md)\n\n## 乙\n\n- [docs/B.md](B.md)\n"
        self.assertEqual(cd.check_topic_sections(index), [])

    def test_empty_section_reported(self):
        index = "## 甲\n\n- [docs/A.md](A.md)\n\n## 乙\n\n## 丙\n\n- [docs/C.md](C.md)\n"
        self.assertEqual(
            cd.check_topic_sections(index),
            ["docs/INDEX_BY_TOPIC.md: section '乙' has no entries"],
        )

    def test_entry_outside_section_reported(self):
        index = "# 按主题索引\n\n- [docs/A.md](A.md)\n\n## 甲\n\n- [docs/B.md](B.md)\n"
        self.assertEqual(
            cd.check_topic_sections(index),
            ["docs/INDEX_BY_TOPIC.md: entry outside any section"],
        )

    def test_trailing_empty_section_reported(self):
        index = "## 甲\n\n- [docs/A.md](A.md)\n\n## 乙\n"
        self.assertEqual(
            cd.check_topic_sections(index),
            ["docs/INDEX_BY_TOPIC.md: section '乙' has no entries"],
        )

    def test_repository_topic_index_passes(self):
        index = (cd.ROOT / "docs/INDEX_BY_TOPIC.md").read_text(encoding="utf-8")
        self.assertEqual(cd.check_topic_sections(index), [])


class IndexDateDescriptionTests(unittest.TestCase):
    def test_rows_with_descriptions_pass(self):
        index = "| 日期 | 版本/事件 | 说明 |\n|---|---|---|\n| 2026-09-29 | [v5.3.6](x.md) | 正式交付基线 |\n"
        self.assertEqual(cd.check_index_date_descriptions(index), [])

    def test_empty_description_reported(self):
        index = "| 2026-09-29 | [v5.3.6](x.md) |  |\n"
        self.assertEqual(
            cd.check_index_date_descriptions(index),
            ["docs/INDEX_BY_DATE.md: 2026-09-29 row is missing a description"],
        )

    def test_missing_description_column_reported(self):
        index = "| 2026-09-29 | [v5.3.6](x.md) |\n"
        self.assertEqual(
            cd.check_index_date_descriptions(index),
            ["docs/INDEX_BY_DATE.md: 2026-09-29 row is missing a description"],
        )

    def test_repository_index_date_rows_have_descriptions(self):
        index = (cd.ROOT / "docs/INDEX_BY_DATE.md").read_text(encoding="utf-8")
        self.assertEqual(cd.check_index_date_descriptions(index), [])


class RepositoryStatusTestCountTests(unittest.TestCase):
    def test_latest_count_matches_total(self):
        status = "- 检查一（`scripts/test_check_docs.py` 共 4 项测试）\n- 检查二（`scripts/test_check_docs.py` 共 6 项测试）\n"
        self.assertEqual(cd.check_repository_status_test_count(status, 6), [])

    def test_mismatched_count_reported(self):
        status = "- 检查一（`scripts/test_check_docs.py` 共 4 项测试）\n"
        self.assertEqual(
            cd.check_repository_status_test_count(status, 6),
            ["docs/REPOSITORY_STATUS.md: test count 4 does not match 6 tests"],
        )

    def test_missing_count_reported(self):
        errors = cd.check_repository_status_test_count("# 状态\n", 6)
        self.assertEqual(errors, ["docs/REPOSITORY_STATUS.md: missing test count (共 N 项测试)"])


class TestingDocCountTests(unittest.TestCase):
    def test_latest_count_matches_total(self):
        text = "- `scripts/test_check_docs.py`：共 4 项测试\n- `scripts/test_check_docs.py`：共 6 项测试\n"
        self.assertEqual(cd.check_testing_doc_count(text, 6), [])

    def test_mismatched_count_reported(self):
        text = "- `scripts/test_check_docs.py`：共 4 项测试\n"
        self.assertEqual(
            cd.check_testing_doc_count(text, 6),
            ["docs/TESTING.md: test count 4 does not match 6 tests"],
        )

    def test_missing_count_reported(self):
        errors = cd.check_testing_doc_count("# 测试与证据\n", 6)
        self.assertEqual(errors, ["docs/TESTING.md: missing test count (共 N 项测试)"])

    def test_repository_testing_doc_matches(self):
        testing = (cd.ROOT / "docs/TESTING.md").read_text(encoding="utf-8")
        total = cd.count_tests(cd.ROOT / "scripts")
        self.assertEqual(cd.check_testing_doc_count(testing, total), [])


class RepositoryLayoutTests(unittest.TestCase):
    def test_repository_layout_paths_exist(self):
        layout = (cd.ROOT / "docs/REPOSITORY_LAYOUT.md").read_text(encoding="utf-8")
        self.assertEqual(cd.check_repository_layout(layout, cd.ROOT), [])

    def test_missing_path_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "docs").mkdir()
            layout = (
                "# 仓库结构说明\n\n## GitHub 仓库当前结构\n\n"
                "- `docs/`：说明。\n- `missing/`：说明。\n\n"
                "## 本地完整交付包结构（未入库）\n\n- `01_程序`：说明。\n"
            )
            self.assertEqual(
                cd.check_repository_layout(layout, root),
                ["docs/REPOSITORY_LAYOUT.md: missing path missing"],
            )

    def test_local_package_section_ignored(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "docs").mkdir()
            layout = (
                "## GitHub 仓库当前结构\n\n- `docs/`：说明。\n\n"
                "## 本地完整交付包结构（未入库）\n\n- `01_程序`：说明。\n"
            )
            self.assertEqual(cd.check_repository_layout(layout, root), [])

    def test_missing_section_reported(self):
        self.assertEqual(
            cd.check_repository_layout("# 仓库结构说明\n", cd.ROOT),
            ["docs/REPOSITORY_LAYOUT.md: missing GitHub 仓库当前结构 section"],
        )


class WorkflowCommandTests(unittest.TestCase):
    def test_repository_workflow_runs_checks_and_tests(self):
        self.assertEqual(cd.check_workflow_commands(cd.ROOT), [])

    def test_missing_doc_check_command_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            workflow = root / ".github/workflows/ci.yml"
            workflow.parent.mkdir(parents=True)
            workflow.write_text(
                'run: python -m unittest discover -s scripts -p "test_*.py" -v\n',
                encoding="utf-8",
            )
            self.assertEqual(
                cd.check_workflow_commands(root),
                [".github/workflows/ci.yml: missing command python scripts/check_docs.py"],
            )

    def test_missing_test_command_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            workflow = root / ".github/workflows/ci.yml"
            workflow.parent.mkdir(parents=True)
            workflow.write_text("run: python scripts/check_docs.py\n", encoding="utf-8")
            self.assertEqual(
                cd.check_workflow_commands(root),
                ['.github/workflows/ci.yml: missing command python -m unittest discover -s scripts -p "test_*.py"'],
            )

    def test_missing_workflow_file_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(
                cd.check_workflow_commands(Path(tmp)),
                [".github/workflows/ci.yml: missing"],
            )


if __name__ == "__main__":
    unittest.main()
