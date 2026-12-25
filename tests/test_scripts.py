"""Regression tests for scripts/sync_index.py and scripts/update_context.py.

Run with: python -m unittest discover -s tests
"""

import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import sync_index  # noqa: E402
import update_context  # noqa: E402


class SyncIndexTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "context").mkdir()
        dirs = {
            "Sessions": self.root / "context" / "sessions",
            "Leads": self.root / "data" / "leads",
            "Research": self.root / "data" / "research",
        }
        for d in dirs.values():
            d.mkdir(parents=True)
        patches = [
            mock.patch.object(sync_index, "REPO_ROOT", self.root),
            mock.patch.object(sync_index, "INDEX_PATH", self.root / "context" / "index.md"),
            mock.patch.object(sync_index, "SCAN_DIRS", dirs),
        ]
        for p in patches:
            p.start()
            self.addCleanup(p.stop)

    def tearDown(self):
        self.tmp.cleanup()

    def _index(self):
        sync_index.rebuild_index()
        return (self.root / "context" / "index.md").read_text(encoding="utf-8")

    def test_links_resolve_from_repo_root(self):
        f = self.root / "context" / "sessions" / "2026-04-12_setup.md"
        f.write_text("---\ndate: 2026-04-12\nsummary: Setup\n---\n", encoding="utf-8")
        index = self._index()
        self.assertIn("](/context/sessions/2026-04-12_setup.md)", index)

    def test_csv_files_are_indexed(self):
        (self.root / "data" / "leads" / "2026-04-12_acme.csv").write_text("name\nAcme\n")
        self.assertIn("](/data/leads/2026-04-12_acme.csv)", self._index())

    def test_nested_files_are_indexed(self):
        nested = self.root / "data" / "research" / "q2"
        nested.mkdir()
        (nested / "2026-04-12_pricing.md").write_text(
            "---\ndate: 2026-04-12\nsummary: Pricing\n---\n", encoding="utf-8"
        )
        self.assertIn("](/data/research/q2/2026-04-12_pricing.md)", self._index())


class UpdateContextTests(unittest.TestCase):
    def test_slugify_strips_unsafe_characters(self):
        self.assertEqual(update_context.slugify("Should we use Groq? #1"), "should-we-use-groq-1")
        self.assertEqual(update_context.slugify("Q1/Q2 API Research"), "q1-q2-api-research")
        self.assertEqual(update_context.slugify("../../etc"), "etc")

    def test_slugify_never_empty(self):
        self.assertEqual(update_context.slugify("???"), "entry")

    def test_slugify_keeps_existing_behavior_for_plain_titles(self):
        self.assertEqual(update_context.slugify("Chose Groq for inference"), "chose-groq-for-inference")


if __name__ == "__main__":
    unittest.main()
