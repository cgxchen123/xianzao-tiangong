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


if __name__ == "__main__":
    unittest.main()
