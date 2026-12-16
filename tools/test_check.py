#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Negative tests for tools/check.py: break one thing per check, watch it fire.

A checker that has only ever passed proves nothing (LEARNINGS.md): a green run
against a correct tree cannot tell a working check from a broken one. So each
test here copies the repository to a scratch directory, damages exactly one
thing, runs the checker on the copy, and asserts that the right check fails
for the right reason.

The first test runs the checker on an undamaged copy and expects it to pass.
If the real tree is red, every other test is meaningless, so that test runs
first and says so plainly.

Standard library only. Like the checker, this never runs at serve time:

    uv run tools/test_check.py
    uv run tools/test_check.py -k meta      # tests whose names contain "meta"

Run it after any change to tools/check.py.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Everything the checker reads is copied; history and local state are not.
IGNORE = shutil.ignore_patterns(".git", "__pycache__", "sources", ".venv",
                                "node_modules", "test-results")

BOOK = "books/surfing-uncertainty"


def first_part(tree: Path) -> Path:
    """The first part page of the first book, whatever it is called."""
    return sorted((tree / "books").glob("*/[0-9][0-9]-*.html"))[0]


class CheckerMutations(unittest.TestCase):
    """Each test: copy the tree, damage one thing, expect one named failure."""

    @classmethod
    def setUpClass(cls) -> None:
        cls._tmp = tempfile.TemporaryDirectory(prefix="understudy-check-")
        cls.pristine = Path(cls._tmp.name) / "pristine"
        shutil.copytree(ROOT, cls.pristine, ignore=IGNORE)

    @classmethod
    def tearDownClass(cls) -> None:
        cls._tmp.cleanup()

    def setUp(self) -> None:
        # A fresh copy per test, so no mutation can leak into the next one.
        self.tree = Path(self._tmp.name) / self.id().rsplit(".", 1)[-1]
        shutil.copytree(self.pristine, self.tree)

    # -- helpers ----------------------------------------------------------

    def check(self) -> tuple[int, str]:
        """Run the copy's own checker; its ROOT is the copy, not the repo."""
        proc = subprocess.run([sys.executable, str(self.tree / "tools" / "check.py"), "-q"],
                              capture_output=True, text=True, timeout=120)
        return proc.returncode, proc.stdout + proc.stderr

    def replace(self, rel: str | Path, old: str, new: str, *, regex: bool = False) -> None:
        """Change one file in the copy, failing loudly if the target is absent."""
        path = rel if isinstance(rel, Path) else self.tree / rel
        text = path.read_text(encoding="utf-8")
        if regex:
            changed, n = re.subn(old, new, text, count=1, flags=re.S)
        else:
            n = text.count(old)
            changed = text.replace(old, new, 1)
        self.assertGreater(n, 0, f"mutation target not found in {path.name}: {old[:60]!r}")
        path.write_text(changed, encoding="utf-8")

    def edit_meta(self, rel: str, **changes) -> None:
        path = self.tree / rel
        data = json.loads(path.read_text(encoding="utf-8"))
        for key, value in changes.items():
            if value is None:
                data.pop(key, None)
            else:
                data[key] = value
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

    def assertFires(self, check: str, needle: str) -> None:
        code, out = self.check()
        self.assertEqual(code, 1, f"checker passed a tree with a broken {check}:\n{out}")
        hits = [line for line in out.splitlines() if f"{check}:" in line and needle in line]
        self.assertTrue(hits, f"expected a '{check}' failure mentioning {needle!r}, got:\n{out}")

    # -- the baseline -----------------------------------------------------

    def test_00_baseline_is_green(self) -> None:
        code, out = self.check()
        self.assertEqual(code, 0, "the real tree fails the checker, so no mutation "
                                  f"test below can mean anything:\n{out}")

    # -- one or more mutations per check ----------------------------------

    def test_nojekyll(self) -> None:
        (self.tree / ".nojekyll").unlink()
        self.assertFires("nojekyll", ".nojekyll")

    def test_links_missing_target(self) -> None:
        self.replace("index.html", 'href="about.html"', 'href="abuot.html"')
        self.assertFires("links", "abuot.html")

    def test_links_absolute_path(self) -> None:
        self.replace("about.html", 'href="index.html"', 'href="/index.html"')
        self.assertFires("links", "/index.html")

    def test_network_external_load(self) -> None:
        self.replace("about.html", "</main>",
                     '<img src="https://example.com/x.png" alt=""></main>')
        self.assertFires("network", "example.com")

    def test_network_script_fetch(self) -> None:
        path = self.tree / "assets" / "theme.js"
        path.write_text(path.read_text(encoding="utf-8") + '\nfetch("x");\n', encoding="utf-8")
        self.assertFires("network", "theme.js")

    def test_structure_second_h1(self) -> None:
        self.replace("about.html", "</main>", '<h1 id="h-extra">Two</h1></main>')
        self.assertFires("structure", "<h1>")

    def test_a11y_lang(self) -> None:
        self.replace("about.html", '<html lang="en">', "<html>")
        self.assertFires("a11y", "lang")

    def test_footnotes_return_link(self) -> None:
        part = next(p for p in sorted((self.tree / "books").rglob("*.html"))
                    if 'class="fn-back"' in p.read_text(encoding="utf-8"))
        self.replace(part, r'class="fn-back" href="#[^"]+"',
                     'class="fn-back" href="#nowhere"', regex=True)
        # The checker reports the return link it expected and did not find.
        self.assertFires("footnotes", "has no return link")

    def test_parts_missing_section(self) -> None:
        self.replace(first_part(self.tree), '<section id="voice"', '<section id="voyce"')
        self.assertFires("parts", "voice")

    def test_kinds_claim_without_contrast(self) -> None:
        self.replace("_template/part-claim.html", 'class="case-walk contrast"',
                     'class="case-walk"')
        self.assertFires("kinds", "contrast case")

    def test_kinds_mechanism_without_trace(self) -> None:
        self.replace("_template/part-mechanism.html", r'class="trace"', 'class="trac"',
                     regex=True)
        self.assertFires("kinds", "the trace")

    def test_kinds_terrain_without_tradeoff(self) -> None:
        self.replace("_template/part-terrain.html", 'class="tradeoff"', 'class="trade"')
        self.assertFires("kinds", "trade-off")

    def test_lengths_read_share(self) -> None:
        # Swell a scaffolding section until read falls below 85% of the six.
        padding = "<p>" + "word " * 4000 + "</p>"
        self.replace(first_part(self.tree), r'(<section id="voice"[^>]*>)',
                     r"\1" + padding, regex=True)
        self.assertFires("lengths", "of the six sections")

    def test_lengths_eyebrow_minutes(self) -> None:
        self.replace(first_part(self.tree), r"~\d+ min", "~999 min", regex=True)
        self.assertFires("lengths", "~999 min")

    def test_theme_script_missing(self) -> None:
        self.replace("about.html", '<script src="assets/theme.js"></script>', "")
        self.assertFires("theme", "about.html")

    def test_meta_missing_key(self) -> None:
        self.edit_meta(f"{BOOK}/meta.json", edition=None)
        self.assertFires("meta", "edition")

    def test_meta_bad_sourcing(self) -> None:
        self.edit_meta(f"{BOOK}/meta.json", sourcing="vibes")
        self.assertFires("meta", "sourcing 'vibes'")

    def test_meta_draft_without_plan(self) -> None:
        self.edit_meta(f"{BOOK}/meta.json", status="draft", parts_planned=None)
        self.assertFires("meta", "parts_planned")

    def test_meta_words_drift(self) -> None:
        data = json.loads((self.tree / BOOK / "meta.json").read_text(encoding="utf-8"))
        words = data["words"] + 175
        self.edit_meta(f"{BOOK}/meta.json", words=words,
                       reading_minutes=int(words / 175 + 0.5))
        self.assertFires("meta", "pages measure")

    def test_meta_minutes_drift(self) -> None:
        data = json.loads((self.tree / BOOK / "meta.json").read_text(encoding="utf-8"))
        self.edit_meta(f"{BOOK}/meta.json", reading_minutes=data["reading_minutes"] + 1)
        self.assertFires("meta", "reading_minutes")

    def test_meta_related_unknown(self) -> None:
        self.edit_meta(f"{BOOK}/meta.json", related=["no-such-book"])
        self.assertFires("meta", "no-such-book")

    def test_meta_related_one_way(self) -> None:
        # A second book that does not list the first one back.
        other = self.tree / "books" / "other-book"
        shutil.copytree(self.tree / BOOK, other)
        self.edit_meta("books/other-book/meta.json", slug="other-book", related=[])
        self.edit_meta(f"{BOOK}/meta.json", related=["other-book"])
        self.assertFires("meta", "does not relate back")

    def test_coverage_no_sourcing(self) -> None:
        self.replace(f"{BOOK}/index.html", '<section id="sourcing"', '<section id="sources"')
        self.assertFires("coverage", "sourcing")

    # The index's prose also shows a "full" badge, so these two mutations
    # must land inside table.coverage, or they test nothing.
    IN_TABLE = r'(<table class="coverage".*?)class="disp disp-full"'

    def test_coverage_count_drift(self) -> None:
        self.replace(f"{BOOK}/index.html", self.IN_TABLE,
                     r'\1class="disp disp-condensed"', regex=True)
        self.assertFires("coverage", "chapters_covered")

    def test_coverage_pending_in_complete_book(self) -> None:
        self.replace(f"{BOOK}/index.html", self.IN_TABLE,
                     r'\1class="disp disp-pending"', regex=True)
        self.assertFires("coverage", "pending")

    def test_shelf_words_drift(self) -> None:
        self.replace("index.html", r"<b>[\d,]+</b>\s*words", "<b>1</b> words", regex=True)
        self.assertFires("shelf", "words 1 vs meta")

    def test_shelf_no_sourcing(self) -> None:
        self.replace("index.html", 'class="sourcing"', 'class="source"')
        self.assertFires("shelf", "sourcing")

    def test_shelf_draft_unmarked(self) -> None:
        data = json.loads((self.tree / BOOK / "meta.json").read_text(encoding="utf-8"))
        self.edit_meta(f"{BOOK}/meta.json", status="draft", parts_planned=data["parts"])
        self.assertFires("shelf", "status-draft")


if __name__ == "__main__":
    unittest.main(verbosity=2)
