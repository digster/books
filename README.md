# The Understudy

Readthroughs that transmit what a book actually contains — its arguments, its
machinery, its evidence, its cases, its arc — at enough depth and completeness
that reading the pages gives you what reading the book would have given you.

A summary tells you what a book is about. These pages tell you what is *in*
it, which is roughly the difference between a menu and a meal.

The full brief lives in **[CLAUDE.md](CLAUDE.md)** — mission, the six tests,
the three kinds of material, the writing standard, and the definition of done.
Read it before writing any book content.

> **This repo is `digster/books` — The Understudy.** It is *not*
> [`digster/book-reviews`](https://github.com/digster/book-reviews), which is a
> separate site of book **reviews** with a home feed and categories. That
> project occupied this folder (`my docs/books`) until it was renamed on
> 2026-08-18, and The Understudy was copied in from `~/lab/books` on
> 2026-08-25 — so session history, transcripts and tooling keyed to this path
> may still surface the other project's work. A review is a verdict; a
> readthrough is a transmission. They share nothing but a subject.

---

## Status

**Bootstrap complete (Task A), four books on the shelf.** The tree, the
stylesheet, the three part templates, the book-index template and the site
chrome are built and verified.

The first readthrough is **Andy Clark, *Surfing Uncertainty* (2016)**: ten
parts, 39,625 words, four mechanism parts, four claim parts and two terrain
parts, with every chapter accounted for in the coverage table and none marked
`read-it`. It exercises all three kinds of material and all four figures, so
it doubles as the proof that the apparatus works on a real book.

The second is **James C. Scott, *Seeing Like a State* (1998)**: eleven
parts, 41,992 words, eight claim parts, one mechanism part and two terrain
parts. Eleven chapters are `full` and one, the untitled introduction to the
book's third part, is `condensed`. It was written without the whole book in
hand (`sourcing: "mixed"`): chapter 3 from the text, the rest from the
publisher's chapter records, Scott's own restatements and close reviews. Its
index says plainly where that left parts shorter than their chapters.

The third, and the first written entirely from the text, is
**Remzi H. and Andrea C. Arpaci-Dusseau, *Operating Systems: Three Easy
Pieces* (version 1.10)** (`sourcing: "text"`): twenty-two parts, 112,197
words across its folder, eighteen mechanism parts, three terrain parts and
one claim part. All sixty coverage rows are `full`: the preface, the 51
chapters and the eight online appendices. Peter Reiher's security chapters,
published beside the book, are outside its contents and not covered. Every
trace and worked example was executed from scripts kept outside the
repository, and every mechanism part has a figure drawn for it.

The fourth is **Martin Kleppmann, *Designing Data-Intensive Applications*
(first edition, 2017)**, also written from the text (`sourcing: "text"`):
seventeen parts, 103,452 words across its folder, nine mechanism parts, five
claim parts and three terrain parts. Sixteen coverage rows are `full`; the
book's own glossary is `folded` into the site's, which retells all 61 of its
terms. The second edition of 2026 is not covered. Traces were executed from
scripts kept outside the repository, every part's prose was checked for
phrase overlap with the chapter it retells, and the two books on computer
systems are cross-linked.

---

## Viewing it

There is no build step and no install. Open `index.html` in a browser:

```bash
open index.html
```

`file://` is the strictest surface and is fully supported — every path is
relative and nothing loads from the network. To serve it over HTTP instead:

```bash
python3 -m http.server 8347
```

---

## Checking it

A zero-dependency structural checker validates the mechanical half of the
definition of done. Standard library only; it never writes anything and is
**not** a build step — the site works with it deleted.

```bash
uv run tools/check.py
```

```bash
python3 tools/check.py -v
```

It checks: `.nojekyll` present · every link relative and resolving · every
in-page anchor existing · nothing loading from the network · exactly one
`<h1>` per page · heading order never skipping a level · an `id` on every
heading · `lang`, charset, viewport, skip link and landmarks · footnote
`ref → note → return` round-trips · all six sections present and non-empty on
part pages · each `data-kind` carrying that kind's required apparatus,
including a `.contrast` block on claim parts and a `div.tradeoff` on terrain
parts · each part's `#read` at 85% or more of its six sections, and every
eyebrow's minutes matching its measured words at 175 a minute · `meta.json`
complete (with `edition`, `sourcing`, `related`, and `parts_planned` for a
draft), its words matching the book folder as measured, its slugs naming real
books and `related` running both ways · each book index carrying
`section#sourcing` and a coverage table that agrees with `chapters_covered`,
with no chapter `pending` once the book is complete · each shelf card agreeing
with its `meta.json` · `theme.js` loaded synchronously in every `<head>`,
exactly one theme switch in every header, the two copies of the dark tokens
identical, and no script reaching for the network.

Run `python3 tools/check.py --only links` to run one check, and
`python3 tools/check.py --measure` to print every book page's words, `#read`
share and minutes — the numbers the eyebrows, `meta.json` and the shelf must
carry.

### The checker's own tests

A checker that has only ever passed proves nothing, so `tools/test_check.py`
breaks one thing at a time in a scratch copy of the tree — 29 mutations across
every check — and asserts that the right check fails for the right reason. Its
first test runs the checker on an undamaged copy, so a red tree is reported
before anything else. Standard library only:

```bash
uv run tools/test_check.py
```

Run it after any change to `tools/check.py`.

### Browser tests for the theme switch

The checker can see that the switch is wired in; only a browser can see that
it *works*. `tools/test_theme.py` drives headless Chromium through Playwright:
the right theme in the first frame, the choice kept across pages and between
tabs, the OS followed until the reader chooses, print always light, `file://`,
keyboard, blocked storage, and no sideways scroll at 360px on every page.

```bash
uv run tools/test_theme.py
```

Its one dependency is declared inline (PEP 723), so `uv` fetches it into a
throwaway environment and nothing is added to the repo. On a new machine,
install the browser once first:

```bash
uvx --from playwright==1.56.0 playwright install chromium
```

Where a Chromium is already installed and the pinned Playwright cannot find
its own build — as in a managed cloud session — point the tests at it instead:

```bash
UNDERSTUDY_CHROMIUM=/path/to/chrome uv run tools/test_theme.py
```

What neither of them checks is everything that matters most —
whether the particulars are there, whether the trace is arithmetically
correct, whether the voices are separable. Those are the passes in §13 of the
brief, and they are done by reading.

---

## Layout

```
.nojekyll              stops GitHub Pages skipping _template/
index.html             the shelf, regenerated by hand from the meta.json files
about.html             what these pages are, the six tests, the honest limit
assets/
  style.css            the whole stylesheet: reset, tokens, type, layout, components, print
  theme.js             the light/dark switch; the site's only script, additive
  fonts/               4 self-hosted variable woff2 + their OFL licences
_template/
  part.html            entry point; the shared skeleton and how to copy it
  part-claim.html      claim variant      — joints, case walk, support ledger
  part-mechanism.html  mechanism variant  — ratchet, trace, cost sheet, figure
  part-terrain.html    terrain variant    — axes, items placed
  book-index.html      orientation, arc, coverage table, parts, still-required
  meta.json            the per-book metadata schema
books/                 one folder per book
tools/check.py         the structural checker (dev only, never served)
tools/test_check.py    mutation tests for the checker (dev only, never served)
tools/test_theme.py    browser tests for the theme switch (dev only, never served)
```

The templates double as the stylesheet's proving ground — between them they
exercise every component in `style.css`. Their placeholder prose describes
what belongs in each slot, so no book content lives in the bootstrap.

### Two things the layout does on purpose

The brief's layout section (§3) describes this tree as it stands. Two choices
in it are worth knowing the reason for:

- **Three part templates and an entry point, not one file.** Three part
  titles in one file would mean three `<h1>`s, which the brief forbids — or
  demoting every section heading a level, which would stop the real CSS
  selectors from being exercised. `part.html` is the entry point; the variants
  are siblings.
- **`PROMPT.md` is a prompt log**, not a copy of the brief. The brief is
  checked in as `CLAUDE.md`, so a second copy would only drift.

`tools/`, `memory/`, `LEARNINGS.md`, `ARCHITECTURE.md`, and `.claude/` are
development files and are never served as part of the site. So is `sources/`,
which is gitignored: it is where a copy of a book goes when one is supplied
for reading (brief §10), and it is never committed.

---

## Adding a book

Follow Task B in the brief (§13). In short:

1. **Establish the book** — real contents, chapter structure, edition, and the
   current standing of its claims, from ranked sources (§10). Do not write
   from vague recall.
2. **Build the coverage plan** — chapter list with page counts, dispositions,
   part boundaries and slugs, the kind of each part, whether the order
   changes. *Show this and wait for approval before writing any parts.*
3. **Write the book index** — orientation, arc, how it was sourced, how to
   read this one, coverage table.
4. **Write the parts in order**, each complete before the next. Build the
   decomposition and the concrete run *first*; they are the spine.
5. **Verify** — every particular confirmed, every trace re-executed, every
   case walk checked against sources outside the book.
6. **Passes** — particulars, separation, perturbation (§13 steps 6–8).
7. **Afterword and glossary.**
8. **Build the pages**, fill `meta.json`, draw figures, regenerate
   `index.html` by hand, cross-link related books both ways.
9. **Run the checker and the theme tests**, then verify in a browser:
   `file://`, dark mode, 360px, keyboard focus, offline, print. Pages copied
   from `_template/` already carry the `theme.js` line and the header switch.
   The checker fails any page that lacks either.

A book too long for one session is written part by part across sessions; the
hand-off rules are in §13 of the brief.

`index.html` is regenerated **by hand** from the `meta.json` files. It is never
generated client-side — that would need `fetch()`, which breaks `file://` and
is forbidden outright.

---

## Constraints

These are non-negotiable and every change preserves them:

- **Static HTML only**, hand-authored. No server, no runtime, no database.
- **No build step.** No npm, no bundler, no SSG, no Sass, no templating. What
  is committed is what is served.
- **No external runtime dependencies.** No CDN, no Google Fonts, no analytics.
  The site renders fully with the network off.
- **JavaScript optional and additive**, and it may never `fetch()`. The site
  has exactly one script, `assets/theme.js`, which only remembers the
  reader's light/dark choice. Turn it off and every page is complete: the
  switch disappears and the OS setting applies. Footnote round-trips and the
  arrival highlight are pure CSS.
- **Relative links only.** The tree works at a domain root, at
  `https://user.github.io/repo/`, and from the local filesystem, unchanged.
- **Accessibility and responsiveness are part of done** — semantic landmarks,
  one `<h1>`, correct heading order, visible keyboard focus,
  `prefers-reduced-motion` respected, comfortable at 360px, body contrast
  ≥ 4.5:1.

---

## Design

The direction is **two surfaces**, recorded in full in
[about.html](about.html):

> The site's commentary sits below the page surface and the worked runs sit
> above it, so a reader scrolling fast knows who is talking before reading a
> word.

`aside.note` is recessed — set *into* the page, in the site's own typeface.
`.case-walk` and `.trace` are raised — lifted off it, with an indigo rule.
Three typefaces carry the same distinction a second time: **serif for the
book, sans for the site, mono for the machinery.**

The dark theme redefines every ground but preserves their *order*, so the rule
needs no second version.

**The theme switch** sits at the end of every page's header. Pages follow the
OS setting until the reader flips it. A choice that differs from the OS is
remembered across pages (in `localStorage`), and flipping back to match the OS
forgets it, which hands control back to the OS. The script runs in `<head>`,
so the first frame is already in the right theme. Print is always light. In print — where browsers omit background graphics —
the same distinction is re-encoded as borders.

Colour is authored in OKLCH for a perceptually even ramp and committed as plain
hex, with the OKLCH source in a comment beside each token. Every
foreground/background pair clears WCAG AA 4.5:1 on all three grounds, in both
themes.

### Typefaces

| Face | Role | Licence |
|---|---|---|
| [Literata](https://github.com/googlefonts/literata) | the book | SIL OFL 1.1 |
| [Public Sans](https://github.com/uswds/public-sans) | the site | SIL OFL 1.1 |
| [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono) | the machinery | SIL OFL 1.1 |

All self-hosted as variable woff2 under `assets/fonts/` (~173KB total), with
their licence texts alongside.

---

## Licence

[MIT](LICENSE) © digster. The bundled fonts are under the SIL Open Font
License 1.1; their licence texts are in `assets/fonts/`.
