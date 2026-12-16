#!/usr/bin/env python3
"""Structural checker for The Understudy.

Validates the mechanical half of the brief's definition of done — the part
that is boring to re-verify by hand on every page of every book, and exactly
the class of error hand-checking misses.

This is NOT a build step. It reads what is committed and reports; it never
writes, and nothing has to run before the site is served. The site is plain
static HTML and works with this script deleted.

Standard library only. Run with:

    uv run tools/check.py
    python3 tools/check.py -v            # per-file detail
    python3 tools/check.py --only links  # one check
    python3 tools/check.py --measure     # every book page's length and read share

Lengths are measured the way the brief (§11) defines them, so that the
numbers in meta.json, on the shelf and in each eyebrow can be checked rather
than trusted: see reading_words() and the "lengths" check.
"""

from __future__ import annotations

import argparse
import html
import json
import logging
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urldefrag

ROOT = Path(__file__).resolve().parent.parent
LOG = logging.getLogger("check")

# Sections every part page must carry, in the brief's order.
REQUIRED_SECTIONS = ["where", "read", "voice", "ledger", "notes", "carry"]

# What each kind's #read must contain: ("class", token) or ("tag", name),
# mapped to a human name. These MUST match real markup rather than a bare
# substring -- prose that merely mentions "joints" is not a joint map, and an
# earlier version of this check was fooled by exactly that.
KIND_REQUIREMENTS = {
    "claim": [(("class", "joints"), "the joint map"),
              (("class", "case-walk"), "a case walked"),
              # The brief's §14 asks for a contrast case: the book's, one the
              # page owns, or a stated absence. All three live in the same
              # `.contrast` block, so the block itself is what is required.
              (("class", "contrast"), "a contrast case"),
              (("class", "support"), "the support ledger")],
    "mechanism": [(("class", "ratchet"), "the ratchet"),
                  (("class", "trace"), "the trace"),
                  (("class", "costs"), "the cost sheet"),
                  (("tag", "svg"), "a figure")],
    "terrain": [(("class", "axes"), "the axes"),
                (("class", "placements"), "items placed"),
                (("class", "tradeoff"), "the trade-off across axes")],
}

# The six sections, and the share of them `read` must hold (brief §6).
READ_SHARE_MIN = 0.85

# Reading speed behind every minute figure on the site (brief §11).
WORDS_PER_MINUTE = 175

# The four dispositions of brief §5, as their CSS classes, mapped to the
# meta.json `chapters_covered` keys. `pending` is a state, not a disposition:
# it may appear only while a book is a draft, and has no meta.json key.
DISPOSITIONS = {"disp-full": "full", "disp-condensed": "condensed",
                "disp-folded": "folded", "disp-readit": "read_it"}

SOURCING_VALUES = {"text", "secondary", "mixed"}
STATUS_VALUES = {"draft", "complete"}


def has_markup(scope: str, kind_of: str, name: str) -> bool:
    """True when `scope` contains an element carrying that class, or that tag.

    The class attribute is split on whitespace and compared token by token, so
    class="case-walk contrast" counts for "case-walk" while prose merely
    mentioning the word does not. An earlier substring version of this check
    was fooled by exactly that, and passed a page whose joint map had been
    renamed away.
    """
    if kind_of == "tag":
        return re.search(rf"<{re.escape(name)}\b", scope) is not None
    return any(name in m.group(1).split()
               for m in re.finditer(r'class="([^"]*)"', scope))


# The theme switch. assets/theme.js must load synchronously in <head> on every
# page (anything later paints a frame in the wrong theme), and every page
# carries exactly one switch in its site header. See ARCHITECTURE.md §2.
THEME_JS = ROOT / "assets" / "theme.js"
TOGGLE_ATTRS = {"type": "button", "role": "switch"}
TOGGLE_REQUIRED = ("aria-checked", "aria-label", "hidden")

# The dark token values are written twice in style.css, because plain CSS
# cannot OR a media query with a selector. Neither block contains a brace, so
# a non-greedy match to the first "}" captures exactly its declarations.
DARK_BLOCKS = {
    "OS dark (media query)": re.compile(
        r'@media \(prefers-color-scheme: dark\)\s*\{\s*'
        r':root:where\(:not\(\[data-theme="light"\]\)\)\s*\{(.*?)\}', re.S),
    "chosen dark (data-theme)": re.compile(
        r'^:root:where\(\[data-theme="dark"\]\)\s*\{(.*?)\}', re.S | re.M),
}

# Anything that lets a script reach the network. fetch() also breaks file://,
# which is why the brief forbids it by name.
NETWORK_JS = re.compile(
    r"\bfetch\s*\(|XMLHttpRequest|\bimport\s*\(|sendBeacon|WebSocket|EventSource")


def strip_js_comments(code: str) -> str:
    """Drop /* */ and // comments, so prose about fetch() is not a violation.

    Naive about `//` inside string literals, which can only ever hide code
    from the scan, never invent a match -- acceptable for a site whose one
    script contains no URLs.
    """
    return re.sub(r"/\*.*?\*/|//[^\n]*", "", code, flags=re.S)


def css_declarations(block: str) -> dict[str, str]:
    """Parse `prop: value;` pairs, ignoring comments and whitespace layout."""
    block = re.sub(r"/\*.*?\*/", "", block, flags=re.S)
    decls = {}
    for part in block.split(";"):
        if ":" in part:
            prop, value = part.split(":", 1)
            decls[prop.strip()] = " ".join(value.split())
    return decls


META_REQUIRED = [
    "slug", "title", "author", "year", "edition", "domains", "parts", "kinds",
    "words", "reading_minutes", "chapters_covered", "sourcing",
    "book_still_required", "prerequisites", "related", "status",
    "published", "updated",
]


# --------------------------------------------------------------------------
# measuring
# --------------------------------------------------------------------------

def visible_text(fragment: str) -> str:
    """Text a reader reads in an HTML fragment.

    Comments, scripts, styles and SVG are dropped: a figure's labels are read
    against the drawing, not at reading speed, so they do not count as words.
    Entities are decoded, so `&nbsp;` separates words the way a space does.
    """
    fragment = re.sub(r"<!--.*?-->", " ", fragment, flags=re.S)
    fragment = re.sub(r"<(script|style|svg)\b.*?</\1\s*>", " ", fragment,
                      flags=re.S | re.I)
    fragment = re.sub(r"<[^>]+>", " ", fragment)
    return html.unescape(fragment)


def count_words(fragment: str) -> int:
    return len(visible_text(fragment).split())


def reading_words(page_html: str) -> int:
    """Words on a page, as brief §11 defines them: the text inside <main>.

    The header, footer and <head> are site chrome, read once rather than
    per page, so they are left out.
    """
    m = re.search(r"<main\b[^>]*>(.*?)</main>", page_html, re.S)
    return count_words(m.group(1) if m else page_html)


def minutes_for(words: int) -> int:
    """Reading time to the nearest minute, rounding halves up.

    Python's round() rounds halves to even, which would make 196.5 minutes
    read as 196 and 197.5 as 198 -- an inconsistency a reader could notice.
    """
    return int(words / WORDS_PER_MINUTE + 0.5)


def section_html(page_html: str, sid: str) -> str | None:
    """Inner HTML of <section id="sid">, matched to its own closing tag.

    Counts nesting, so a section that ever contains another section is not
    cut short at the inner one's </section> -- which a non-greedy regex would
    do silently, under-counting exactly the longest sections.
    """
    start = re.search(rf'<section\b[^>]*\bid="{re.escape(sid)}"[^>]*>', page_html)
    if not start:
        return None
    depth = 1
    for m in re.finditer(r"<(/?)section\b[^>]*>", page_html[start.end():]):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            return page_html[start.end():start.end() + m.start()]
    return None


def eyebrow_numbers(page_html: str) -> dict[str, int]:
    """The minutes (and, on a book index, the words) a page's eyebrow claims."""
    m = re.search(r'<p class="eyebrow">(.*?)</p>', page_html, re.S)
    if not m:
        return {}
    text = visible_text(m.group(1))
    found = {}
    if (mm := re.search(r"~\s*([\d,]+)\s*min", text)):
        found["minutes"] = int(mm.group(1).replace(",", ""))
    if (mw := re.search(r"~\s*([\d,]+)\s*words", text)):
        found["words"] = int(mw.group(1).replace(",", ""))
    return found


def is_book_page(path: Path) -> bool:
    """Pages of a real book: the measured checks apply only to these.

    Template pages hold placeholder prose, so measuring them would test
    nothing but the placeholders.
    """
    parts = path.relative_to(ROOT).parts
    return len(parts) == 3 and parts[0] == "books"


def book_dirs() -> list[Path]:
    return sorted(p.parent for p in (ROOT / "books").glob("*/meta.json"))


class Page(HTMLParser):
    """Collects just enough structure to answer the checks below."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.headings: list[tuple[int, str]] = []   # (level, id)
        self.ids: set[str] = set()
        self.links: list[str] = []                  # href values
        self.srcs: list[str] = []                   # src values
        self.lang: str | None = None
        self.has_viewport = False
        self.has_charset = False
        self.title = ""
        self.landmarks: set[str] = set()
        self.kinds: list[str] = []                  # data-kind values
        self.section_ids: set[str] = set()
        self.fn_refs: list[str] = []                # <a href="#fn-..."> targets
        self.fn_backs: list[str] = []               # <a class="fn-back" href="#...">
        self.script_srcs: list[str] = []
        # (attrs, was it inside <head>?) for every <script>
        self.scripts: list[tuple[dict, bool]] = []
        # (tag, attrs, was it inside header.site?) for every .theme-toggle
        self.toggles: list[tuple[str, dict, bool]] = []
        self._in_title = False
        self._in_head = False
        self._in_site_header = False
        self._h_stack: list[int] = []

    def handle_starttag(self, tag: str, attrs_list: list) -> None:
        a = dict(attrs_list)
        if "id" in a and a["id"]:
            self.ids.add(a["id"])
        if tag == "html":
            self.lang = a.get("lang")
        elif tag == "meta":
            if a.get("charset"):
                self.has_charset = True
            if a.get("name") == "viewport":
                self.has_viewport = True
        elif tag == "title":
            self._in_title = True
        elif tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self.headings.append((int(tag[1]), a.get("id", "")))
        elif tag == "a":
            href = a.get("href")
            if href:
                self.links.append(href)
                if "fn-back" in (a.get("class") or ""):
                    self.fn_backs.append(href)
                elif href.startswith("#fn-"):
                    self.fn_refs.append(href)
        elif tag in ("img", "link", "source", "iframe", "use", "image"):
            for key in ("src", "href", "srcset", "xlink:href"):
                if a.get(key):
                    self.srcs.append(a[key])
        elif tag == "script":
            self.script_srcs.append(a.get("src", "<inline>"))
            self.scripts.append((a, self._in_head))
            if a.get("src"):
                self.srcs.append(a["src"])   # so check_links resolves it too
        elif tag == "head":
            self._in_head = True
        elif tag in ("main", "header", "footer", "nav", "article", "section", "aside"):
            self.landmarks.add(tag)
            if tag == "section" and a.get("id"):
                self.section_ids.add(a["id"])
            if tag == "header" and "site" in (a.get("class") or "").split():
                self._in_site_header = True
        if a.get("data-kind"):
            self.kinds.append(a["data-kind"])
        if "theme-toggle" in (a.get("class") or "").split():
            self.toggles.append((tag, a, self._in_site_header))

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self._in_title = False
        elif tag == "head":
            self._in_head = False
        elif tag == "header":
            self._in_site_header = False

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.title += data.strip()


class Report:
    """Accumulates failures and warnings, grouped by check name."""

    def __init__(self) -> None:
        self.failures: list[tuple[str, str]] = []
        self.warnings: list[tuple[str, str]] = []
        self.counts: dict[str, int] = {}

    def fail(self, check: str, msg: str) -> None:
        self.failures.append((check, msg))
        LOG.error("%s: %s", check, msg)

    def warn(self, check: str, msg: str) -> None:
        self.warnings.append((check, msg))
        LOG.warning("%s: %s", check, msg)

    def tally(self, check: str, n: int = 1) -> None:
        self.counts[check] = self.counts.get(check, 0) + n


def html_files() -> list[Path]:
    return sorted(
        p for p in ROOT.rglob("*.html")
        if ".git" not in p.parts and "node_modules" not in p.parts
    )


def rel(p: Path) -> str:
    return str(p.relative_to(ROOT))


# --------------------------------------------------------------------------
# checks
# --------------------------------------------------------------------------

def check_nojekyll(rep: Report) -> None:
    """GitHub Pages skips underscore-prefixed dirs (_template/) without it."""
    if (ROOT / ".nojekyll").is_file():
        rep.tally("nojekyll")
    else:
        rep.fail("nojekyll", ".nojekyll missing from repo root")


def check_links(rep: Report, pages: dict[Path, Page]) -> None:
    """All links relative, all relative targets resolve, all anchors exist."""
    for path, page in pages.items():
        for href in page.links + page.srcs:
            if href.startswith("#"):
                frag = unquote(href[1:])
                if frag and frag not in page.ids:
                    rep.fail("links", f"{rel(path)} -> '{href}' (no such id on page)")
                else:
                    rep.tally("links")
                continue
            if href.startswith("/"):
                rep.fail("links", f"{rel(path)} -> '{href}' (absolute path; must be relative)")
                continue
            if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", href):
                continue  # scheme-bearing; handled by check_network
            target, frag = urldefrag(href)
            if not target:
                continue
            resolved = (path.parent / unquote(target)).resolve()
            if not resolved.exists():
                rep.fail("links", f"{rel(path)} -> '{href}' (target does not exist)")
                continue
            if frag and resolved.suffix == ".html":
                other = pages.get(resolved)
                if other and unquote(frag) not in other.ids:
                    rep.fail("links", f"{rel(path)} -> '{href}' (no such id in target)")
                    continue
            rep.tally("links")


def check_network(rep: Report, pages: dict[Path, Page]) -> None:
    """The site must render fully with the network off."""
    allowed = ("mailto:", "tel:")
    for path, page in pages.items():
        for href in page.links + page.srcs:
            if href.startswith(("http://", "https://", "//")):
                # Outbound links in prose are fine and required (where to buy
                # the book); loading a RESOURCE from the network is not.
                if href in page.srcs:
                    rep.fail("network", f"{rel(path)} loads '{href}' from the network")
                else:
                    rep.tally("network")
            elif re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", href) and not href.startswith(allowed):
                rep.warn("network", f"{rel(path)} uses scheme in '{href}'")
        for src in page.script_srcs:
            if src != "<inline>" and src.startswith(("http", "//")):
                rep.fail("network", f"{rel(path)} loads script '{src}' from the network")

    css = ROOT / "assets" / "style.css"
    if css.is_file():
        for m in re.finditer(r"""url\(\s*['"]?([^'")]+)""", css.read_text()):
            u = m.group(1).strip()
            if u.startswith(("http", "//")):
                rep.fail("network", f"assets/style.css references '{u}'")
            elif not u.startswith("data:"):
                if not (css.parent / u).exists():
                    rep.fail("network", f"assets/style.css -> '{u}' (missing file)")
                else:
                    rep.tally("network")
        if "@import" in css.read_text():
            rep.warn("network", "assets/style.css contains @import")

    # JavaScript may only enhance, and may never reach the network.
    for js in sorted((ROOT / "assets").rglob("*.js")):
        m = NETWORK_JS.search(strip_js_comments(js.read_text(encoding="utf-8")))
        if m:
            rep.fail("network", f"{rel(js)} uses '{m.group(0)}' "
                                "(scripts may never reach the network)")
        else:
            rep.tally("network")


def check_structure(rep: Report, pages: dict[Path, Page]) -> None:
    """One <h1> per page; heading levels never skip going down."""
    for path, page in pages.items():
        h1s = [h for h in page.headings if h[0] == 1]
        if len(h1s) != 1:
            rep.fail("structure", f"{rel(path)} has {len(h1s)} <h1> (must be exactly 1)")
        else:
            rep.tally("structure")

        prev = 0
        for level, _ in page.headings:
            if prev and level > prev + 1:
                rep.fail("structure",
                         f"{rel(path)} heading order skips h{prev} -> h{level}")
                break
            prev = level

        # The brief requires an id on every heading — it is what makes a
        # table of contents and any cross-reference possible at all.
        missing_ids = [f"h{lv}" for lv, hid in page.headings if not hid]
        if missing_ids:
            rep.fail("structure",
                     f"{rel(path)} has {len(missing_ids)} heading(s) without an id: "
                     + ", ".join(missing_ids))


def check_a11y(rep: Report, pages: dict[Path, Page]) -> None:
    """lang, charset, viewport, a title, a skip link, and real landmarks."""
    for path, page in pages.items():
        name = rel(path)
        if not page.lang:
            rep.fail("a11y", f"{name} <html> has no lang")
        if not page.has_charset:
            rep.fail("a11y", f"{name} has no <meta charset>")
        if not page.has_viewport:
            rep.fail("a11y", f"{name} has no viewport meta")
        if not page.title:
            rep.fail("a11y", f"{name} has an empty <title>")
        if "main" not in page.landmarks:
            rep.fail("a11y", f"{name} has no <main>")
        if "#main" not in page.links:
            rep.fail("a11y", f"{name} has no skip link to #main")
        if not {"header", "footer"} <= page.landmarks:
            rep.warn("a11y", f"{name} is missing a header or footer landmark")
        rep.tally("a11y")


def check_footnotes(rep: Report, pages: dict[Path, Page]) -> None:
    """Every ref reaches a note, and every note gets back."""
    for path, page in pages.items():
        for href in page.fn_refs:
            fid = href[1:]
            if fid not in page.ids:
                rep.fail("footnotes", f"{rel(path)} ref -> '{href}' has no note")
                continue
            backs = {b[1:] for b in page.fn_backs}
            expected = fid.replace("fn-", "fnref-", 1)
            if expected not in backs:
                rep.fail("footnotes",
                         f"{rel(path)} note '{fid}' has no return link to '{expected}'")
                continue
            if expected not in page.ids:
                rep.fail("footnotes", f"{rel(path)} return link -> '#{expected}' has no target")
                continue
            rep.tally("footnotes")


def check_parts(rep: Report, pages: dict[Path, Page], raw: dict[Path, str]) -> None:
    """Part pages: all six sections, a declared kind, that kind's apparatus."""
    for path, page in pages.items():
        text = raw[path]
        if 'class="part"' not in text or "data-kind" not in text:
            continue
        name = rel(path)
        missing = [s for s in REQUIRED_SECTIONS if s not in page.section_ids]
        if missing:
            rep.fail("parts", f"{name} missing section(s): {', '.join(missing)}")
        else:
            rep.tally("parts")

        for sid in REQUIRED_SECTIONS:
            if sid in page.section_ids:
                inner = section_html(text, sid)
                if inner is not None and not count_words(inner):
                    rep.fail("parts", f"{name} section #{sid} is empty")

        for kind in page.kinds:
            if kind not in KIND_REQUIREMENTS:
                rep.fail("kinds", f"{name} declares unknown data-kind '{kind}'")
                continue
            read = section_html(text, "read")
            scope = read if read is not None else text
            for (kind_of, needle), human in KIND_REQUIREMENTS[kind]:
                if not has_markup(scope, kind_of, needle):
                    rep.fail("kinds", f"{name} is data-kind='{kind}' but has no {human}")
                else:
                    rep.tally("kinds")


def check_theme(rep: Report, pages: dict[Path, Page]) -> None:
    """theme.js in every <head>, one switch per header, dark tokens in sync."""
    for path, page in pages.items():
        name = rel(path)
        before = len(rep.failures)

        loads = [(a, in_head) for a, in_head in page.scripts
                 if a.get("src")
                 and (path.parent / unquote(a["src"])).resolve() == THEME_JS]
        if len(loads) != 1:
            rep.fail("theme", f"{name} loads assets/theme.js {len(loads)} "
                              "time(s) (must be exactly 1)")
        else:
            attrs, in_head = loads[0]
            if not in_head:
                rep.fail("theme", f"{name} loads theme.js outside <head> "
                                  "(the first frame would paint in the wrong theme)")
            if "defer" in attrs or "async" in attrs:
                rep.fail("theme", f"{name} loads theme.js with defer/async "
                                  "(the first frame would paint in the wrong theme)")
            if attrs.get("type") not in (None, "text/javascript"):
                rep.fail("theme", f"{name} loads theme.js as type="
                                  f"'{attrs['type']}' (Chrome refuses module "
                                  "scripts from file://)")

        if len(page.toggles) != 1:
            rep.fail("theme", f"{name} has {len(page.toggles)} .theme-toggle "
                              "(must be exactly 1)")
        else:
            tag, attrs, in_header = page.toggles[0]
            if tag != "button":
                rep.fail("theme", f"{name} .theme-toggle is a <{tag}>, not a <button>")
            if not in_header:
                rep.fail("theme", f"{name} .theme-toggle is outside header.site")
            for key, want in TOGGLE_ATTRS.items():
                if attrs.get(key) != want:
                    rep.fail("theme", f"{name} .theme-toggle needs {key}=\"{want}\"")
            for key in TOGGLE_REQUIRED:
                if key not in attrs:
                    rep.fail("theme", f"{name} .theme-toggle is missing '{key}'")

        if len(rep.failures) == before:
            rep.tally("theme")

    css = ROOT / "assets" / "style.css"
    if not css.is_file():
        return
    text = css.read_text(encoding="utf-8")
    blocks = {}
    for label, pattern in DARK_BLOCKS.items():
        m = pattern.search(text)
        if m:
            blocks[label] = css_declarations(m.group(1))
        else:
            rep.fail("theme", f"assets/style.css has no {label} token block")
    if len(blocks) == 2:
        (la, a), (lb, b) = blocks.items()
        drift = sorted(k for k in a.keys() | b.keys() if a.get(k) != b.get(k))
        if drift:
            rep.fail("theme", "assets/style.css dark token blocks disagree on "
                              + ", ".join(drift) + f" ({la} vs {lb})")
        else:
            rep.tally("theme")


def check_meta(rep: Report) -> None:
    """meta.json valid, complete, and internally consistent."""
    for meta_path in sorted(ROOT.rglob("meta.json")):
        if ".git" in meta_path.parts:
            continue
        name = rel(meta_path)
        try:
            data = json.loads(meta_path.read_text())
        except json.JSONDecodeError as exc:
            rep.fail("meta", f"{name} is not valid JSON: {exc}")
            continue

        missing = [k for k in META_REQUIRED if k not in data]
        if missing:
            rep.fail("meta", f"{name} missing key(s): {', '.join(missing)}")
            continue

        kinds = data.get("kinds", {})
        if isinstance(kinds, dict) and sum(kinds.values()) != data.get("parts"):
            rep.fail("meta", f"{name} kinds sum to {sum(kinds.values())} "
                             f"but parts is {data['parts']}")
        elif not isinstance(kinds, dict):
            rep.fail("meta", f"{name} 'kinds' must be an object")
        else:
            rep.tally("meta")

        for k in kinds:
            if k not in KIND_REQUIREMENTS:
                rep.fail("meta", f"{name} has unknown kind '{k}'")

        for field in ("published", "updated"):
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(data.get(field, ""))):
                rep.fail("meta", f"{name} {field} is not YYYY-MM-DD")

        # Sourcing and status are closed vocabularies (brief §12).
        if data["sourcing"] not in SOURCING_VALUES:
            rep.fail("meta", f"{name} sourcing '{data['sourcing']}' is not one of "
                             + ", ".join(sorted(SOURCING_VALUES)))
        if data["status"] not in STATUS_VALUES:
            rep.fail("meta", f"{name} status '{data['status']}' is not one of "
                             + ", ".join(sorted(STATUS_VALUES)))
        if not str(data["edition"]).strip():
            rep.fail("meta", f"{name} edition is empty")

        # A draft counts the parts that exist and says how many are planned.
        planned = data.get("parts_planned")
        if data["status"] == "draft":
            if not isinstance(planned, int) or planned < data["parts"]:
                rep.fail("meta", f"{name} is a draft, so it needs parts_planned "
                                 f">= parts ({data['parts']}); got {planned!r}")
        elif planned is not None and planned != data["parts"]:
            rep.fail("meta", f"{name} is complete but parts_planned ({planned}) "
                             f"differs from parts ({data['parts']})")

        # Minutes follow from words, everywhere (brief §11).
        if data["reading_minutes"] != minutes_for(int(data["words"])):
            rep.fail("meta", f"{name} reading_minutes is {data['reading_minutes']}, "
                             f"but {data['words']} words at {WORDS_PER_MINUTE} wpm "
                             f"is {minutes_for(int(data['words']))}")

        # Shelf slugs: every one must name a real book, and related is mutual.
        for field in ("prerequisites", "related"):
            value = data[field]
            if not isinstance(value, list):
                rep.fail("meta", f"{name} {field} must be a list of slugs")
                continue
            for slug in value:
                other = ROOT / "books" / str(slug) / "meta.json"
                if not other.exists():
                    rep.fail("meta", f"{name} {field} names '{slug}', "
                                     "which is not a book on the shelf")
                elif field == "related":
                    back = (load_meta(other) or {}).get("related", [])
                    if data.get("slug") not in back:
                        rep.fail("meta", f"{name} relates to '{slug}', but "
                                         f"books/{slug}/meta.json does not relate back")

        # A book folder must have real parts, not just a meta file.
        if meta_path.parent.name != "_template":
            n = len(list(meta_path.parent.glob("[0-9][0-9]-*.html")))
            if n and n != data.get("parts"):
                rep.fail("meta", f"{name} says {data['parts']} parts "
                                 f"but {n} part file(s) exist")

            # Words are measured over every page in the folder (brief §11).
            pages = sorted(meta_path.parent.glob("*.html"))
            measured = sum(reading_words(p.read_text(encoding="utf-8")) for p in pages)
            if data["words"] != measured:
                rep.fail("meta", f"{name} says {data['words']} words, but its "
                                 f"{len(pages)} pages measure {measured} "
                                 f"(~{minutes_for(measured)} min)")

            # The book index's eyebrow repeats both figures.
            index = meta_path.parent / "index.html"
            if index.exists():
                claimed = eyebrow_numbers(index.read_text(encoding="utf-8"))
                for key, meta_key in (("words", "words"), ("minutes", "reading_minutes")):
                    if key in claimed and claimed[key] != data[meta_key]:
                        rep.fail("meta", f"{rel(index)} eyebrow says ~{claimed[key]} "
                                         f"{key}; meta.json says {data[meta_key]}")


def part_measures(text: str) -> dict[str, int]:
    """Words in each of a part's six sections, plus the whole page."""
    out = {sid: count_words(section_html(text, sid) or "") for sid in REQUIRED_SECTIONS}
    out["page"] = reading_words(text)
    return out


def check_lengths(rep: Report, raw: dict[Path, str]) -> None:
    """Measured lengths: each part's read share, and every eyebrow's minutes.

    Brief §6 asks for `read` to be 85% or more of a part, and §11 fixes how
    words and minutes are counted. Both were estimated for the first book and
    both were wrong (LEARNINGS.md), so they are measured here.
    """
    for path, text in raw.items():
        if not is_book_page(path):
            continue
        name = rel(path)
        is_part = 'class="part"' in text and "data-kind" in text
        if is_part:
            m = part_measures(text)
            six = sum(m[s] for s in REQUIRED_SECTIONS)
            share = m["read"] / six if six else 0.0
            LOG.debug("%s: %d words, read %d of %d (%.1f%%)",
                      name, m["page"], m["read"], six, 100 * share)
            if share < READ_SHARE_MIN:
                need = int(READ_SHARE_MIN / (1 - READ_SHARE_MIN) * (six - m["read"])) + 1
                rep.fail("lengths", f"{name} read is {100 * share:.1f}% of the six "
                                    f"sections (needs {100 * READ_SHARE_MIN:.0f}%: "
                                    f"read {m['read']} words, needs ~{need})")
            else:
                rep.tally("lengths")

        claimed = eyebrow_numbers(text).get("minutes")
        if claimed is not None and path.name != "index.html":
            actual = minutes_for(reading_words(text))
            if claimed != actual:
                rep.fail("lengths", f"{name} eyebrow says ~{claimed} min; "
                                    f"{reading_words(text)} words is ~{actual} min")
            else:
                rep.tally("lengths")
        elif is_part and claimed is None:
            rep.fail("lengths", f"{name} eyebrow gives no reading time")


def print_measures(raw: dict[Path, str]) -> None:
    """--measure: the numbers §13 step 11 asks for, one book page per row."""
    print(f"\n  {'page':<52} {'words':>6} {'read':>6} {'share':>6} {'min':>4}")
    for path in sorted(p for p in raw if is_book_page(p)):
        text = raw[path]
        words = reading_words(text)
        if 'class="part"' in text and "data-kind" in text:
            m = part_measures(text)
            six = sum(m[s] for s in REQUIRED_SECTIONS)
            share = f"{100 * m['read'] / six:.1f}%" if six else "-"
            read = str(m["read"])
        else:
            share = read = ""
        print(f"  {rel(path):<52} {words:>6} {read:>6} {share:>6} {minutes_for(words):>4}")
    for d in book_dirs():
        total = sum(reading_words(raw[p]) for p in raw if p.parent == d)
        print(f"  {rel(d) + '/ (all pages)':<52} {total:>6} {'':>6} {'':>6} {minutes_for(total):>4}")


def coverage_counts(index_html: str) -> dict[str, int] | None:
    """Dispositions in a book index's coverage table, keyed as in meta.json."""
    m = re.search(r'<table class="coverage".*?</table>', index_html, re.S)
    if not m:
        return None
    found = re.findall(r'class="disp (disp-[a-z]+)"', m.group(0))
    counts = {key: 0 for key in DISPOSITIONS.values()}
    counts["pending"] = 0
    for cls in found:
        key = DISPOSITIONS.get(cls) or ("pending" if cls == "disp-pending" else cls)
        counts[key] = counts.get(key, 0) + 1
    return counts


def load_meta(path: Path) -> dict | None:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def check_coverage(rep: Report, raw: dict[Path, str]) -> None:
    """Each book index: a sourcing section, and a coverage table that agrees
    with meta.json, with no chapter left `pending` once the book is complete."""
    for d in book_dirs():
        index = d / "index.html"
        name = rel(index)
        data = load_meta(d / "meta.json")
        if index not in raw or data is None:
            rep.fail("coverage", f"{rel(d)} needs both index.html and a valid meta.json")
            continue
        text = raw[index]
        if section_html(text, "sourcing") is None:
            rep.fail("coverage", f"{name} has no <section id=\"sourcing\"> "
                                 "saying how the readthrough was sourced")
        counts = coverage_counts(text)
        if counts is None:
            rep.fail("coverage", f"{name} has no table.coverage")
            continue
        unknown = [k for k in counts if k not in DISPOSITIONS.values() and k != "pending"]
        if unknown:
            rep.fail("coverage", f"{name} uses unknown disposition(s): {', '.join(unknown)}")
        if counts["pending"] and data.get("status") == "complete":
            rep.fail("coverage", f"{name} has {counts['pending']} chapter(s) still "
                                 "pending, but meta.json says the book is complete")
        claimed = data.get("chapters_covered", {})
        drift = [f"{k} {counts.get(k, 0)} vs {claimed.get(k, 0)}"
                 for k in DISPOSITIONS.values() if counts.get(k, 0) != claimed.get(k, 0)]
        if drift:
            rep.fail("coverage", f"{name} coverage table disagrees with meta.json "
                                 f"chapters_covered (table vs meta): {'; '.join(drift)}")
        else:
            rep.tally("coverage")


def shelf_card(index_html: str, slug: str) -> str | None:
    """The shelf's <article class="book-card"> for one book, outside comments."""
    live = re.sub(r"<!--.*?-->", "", index_html, flags=re.S)
    for m in re.finditer(r'<article class="book-card[^"]*">.*?</article>', live, re.S):
        if f'id="h-book-{slug}"' in m.group(0):
            return m.group(0)
    return None


def check_shelf(rep: Report, raw: dict[Path, str]) -> None:
    """The shelf is regenerated by hand, so check it against each meta.json."""
    shelf = raw.get(ROOT / "index.html")
    if shelf is None:
        rep.fail("shelf", "index.html is missing")
        return
    for d in book_dirs():
        data = load_meta(d / "meta.json")
        if data is None:
            continue
        slug = data.get("slug", d.name)
        card = shelf_card(shelf, slug)
        if card is None:
            rep.fail("shelf", f"index.html has no book-card with id=\"h-book-{slug}\"")
            continue
        problems = []
        figures = {
            "words": (r"<b>([\d,]+)</b>\s*words", data.get("words")),
            "minutes": (r"~<b>([\d,]+)</b>\s*min", data.get("reading_minutes")),
            "parts": (r"<b>(\d+)</b>\s*(?:of\s*<b>\d+</b>\s*)?parts", data.get("parts")),
        }
        for label, (pattern, expected) in figures.items():
            m = re.search(pattern, card)
            got = int(m.group(1).replace(",", "")) if m else None
            if got != expected:
                problems.append(f"{label} {got} vs meta {expected}")
        if 'class="sourcing"' not in card:
            problems.append("no .sourcing line")
        if data.get("status") == "draft" and "status-draft" not in card:
            problems.append("draft not marked status-draft")
        if data.get("status") == "complete" and "status-draft" in card:
            problems.append("complete book still marked as a draft")
        if problems:
            rep.fail("shelf", f"index.html card for {slug}: {'; '.join(problems)}")
        else:
            rep.tally("shelf")


CHECKS = ["nojekyll", "links", "network", "structure", "a11y", "footnotes",
          "parts", "kinds", "lengths", "theme", "meta", "coverage", "shelf"]


def main() -> int:
    ap = argparse.ArgumentParser(description="Structural checker for The Understudy.")
    ap.add_argument("-v", "--verbose", action="store_true", help="per-file detail")
    ap.add_argument("-q", "--quiet", action="store_true", help="failures only")
    ap.add_argument("--only", choices=CHECKS, help="run a single check")
    ap.add_argument("--measure", action="store_true",
                    help="print each book page's words, read share and minutes, then exit")
    args = ap.parse_args()

    level = logging.DEBUG if args.verbose else logging.ERROR if args.quiet else logging.WARNING
    logging.basicConfig(level=level, format="  %(levelname)-7s %(message)s")

    files = html_files()
    if not files:
        print("no HTML files found", file=sys.stderr)
        return 1

    raw: dict[Path, str] = {}
    pages: dict[Path, Page] = {}
    for f in files:
        text = f.read_text(encoding="utf-8")
        raw[f] = text
        p = Page()
        p.feed(text)
        pages[f] = p
        LOG.debug("parsed %s (%d headings, %d links)", rel(f), len(p.headings), len(p.links))

    if args.measure:
        print_measures(raw)
        return 0

    rep = Report()
    run = (lambda n: args.only in (None, n))

    if run("nojekyll"):  check_nojekyll(rep)
    if run("links"):     check_links(rep, pages)
    if run("network"):   check_network(rep, pages)
    if run("structure"): check_structure(rep, pages)
    if run("a11y"):      check_a11y(rep, pages)
    if run("footnotes"): check_footnotes(rep, pages)
    if run("parts") or run("kinds"): check_parts(rep, pages, raw)
    if run("lengths"):   check_lengths(rep, raw)
    if run("theme"):     check_theme(rep, pages)
    if run("meta"):      check_meta(rep)
    if run("coverage"):  check_coverage(rep, raw)
    if run("shelf"):     check_shelf(rep, raw)

    print(f"\n  {len(files)} pages checked\n")
    failed = {c for c, _ in rep.failures}
    warned = {c for c, _ in rep.warnings}
    for c in CHECKS:
        if args.only and args.only != c:
            continue
        n = rep.counts.get(c, 0)
        mark = "FAIL" if c in failed else "warn" if c in warned else "ok"
        detail = f"{n} passed" if n else "-"
        print(f"  {c:<10} {mark:>4}  {detail}")

    print()
    if rep.failures:
        print(f"  {len(rep.failures)} failure(s), {len(rep.warnings)} warning(s)\n")
        return 1
    print(f"  0 failures, {len(rep.warnings)} warning(s)\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
