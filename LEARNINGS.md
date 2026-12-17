# Learnings

Gotchas specific to this codebase, recorded as they are found. Read before
making changes; add to it when something surprises you.

---

## The `:target` highlight "not working" was test contamination

Injecting a `<style>` element to preview the print rules on screen leaves the
document altered until a **real** reload — and navigating to the same URL with
only a different fragment does *not* reload. The print block sets
`.footnotes li:target { background: none }`, so the footnote highlight
measured as broken while the stylesheet was in fact correct.

**Rule:** tear down injected test styles explicitly, or force a genuine reload
before trusting the next measurement. Verify the page is clean
(`document.getElementById('print-preview')`) before concluding a CSS rule is
broken.

## Measuring layout inside a `document.write` iframe races the stylesheet

A harness that wrote each page into a hidden 360px iframe reported horizontal
overflow on exactly the two pages with wide content (a five-column table, a
long code block). Both were false: the iframe had not loaded `style.css` yet,
so it had no `overflow-x: auto` containers at all, and every wide element
overflowed. The give-away was in the network log — 404s for
`_template/assets/style.css`, a path no real page requests.

**Rule:** measure responsive layout in the real viewport. If you must use an
iframe, assert the stylesheet applied (`getComputedStyle(body).fontFamily`)
before measuring.

## `getBoundingClientRect()` lies about elements inside scrollers

A child inside `overflow-x: auto` still reports its full extent past the
viewport, even though it is visually clipped and scrollable. A naive "which
elements stick out" probe therefore flags exactly the elements you
deliberately made scrollable.

**Rule:** the honest test for sideways scroll is
`documentElement.scrollWidth > clientWidth`, plus filtering to elements whose
*nearest scrollable ancestor* is the document itself.

## `white-space: nowrap` outside a scroller is a 360px bug

`.val` held a 36-character expression and pushed the page body 50px wide at
360px. Values now use `overflow-wrap: break-word` and wrap at spaces; write
short values that must stay together with `&nbsp;`.

**Rule:** anything with `nowrap` must either be short or live inside
`pre` / `.table-wrap` / `.support-wrap` / `.coverage-wrap`.

## Traces must be executed, not proofread

The mechanism template's trace shipped with `(0x0092 << 12)` written out as
`0x0092_0000` — a shift of 16 instead of 12. Every intermediate field was
correct and the prose read fluently; only the final combine was wrong. A
reader would have absorbed the wrong page-shift without hesitating.

**Rule:** run every trace through an interpreter and diff the result against
the page. This is the brief's §10 in practice: "a wrong intermediate value
teaches a wrong mechanism, convincingly."

## A checker that has never failed proves nothing

The first version of the kind check used a substring match, so a page whose
`ol.joints` had been renamed still passed — the word "joints" appears in the
surrounding prose. The fix over-corrected into a regex that anchored `^`
inside a character-consuming context and failed *every* page. Both bugs were
found by a negative test that breaks one thing per check in a scratch copy of
the tree.

**Rule:** after changing `tools/check.py`, re-run the negative test. A green
run against a correct tree cannot tell a working checker from a broken one.

## Background graphics do not print

Browsers omit them by default, so the sunk/raised grounds that carry the whole
design collapse to white on paper. The print block re-encodes the same
distinction as borders — a full box for notes, a heavy left bar for worked
runs.

**Rule:** any new component that carries meaning in its background needs a
print rule that carries the same meaning in ink.

## SVG text scales with the drawing

There is no build step and no second drawing, so a wide `viewBox` produces an
illegible figure on a phone. Figures are authored at ~420 units wide and
capped at `34rem`, keeping labels between ~12px at 360px and ~20px on desktop.

**Rule:** figures use the `.fig-*` classes and never hardcode a fill — a
hardcoded figure is invisible in dark mode.

## `unicode-range` on one face of a family is a trap

It was originally set on the Literata roman but not the italic, which would
have made the two fall back inconsistently for any codepoint outside the
declared range. With a single subset per family it buys nothing at all, so it
was removed.

## `.nojekyll` is not optional

GitHub Pages runs Jekyll by default, and Jekyll skips directories beginning
with an underscore — which would make `_template/` vanish from a deployed
site.

## A folder path is not a project identity

This repo lives at `my docs/books`, a path previously occupied by a *different*
project — `digster/book-reviews`, renamed away on 2026-08-18. The Understudy
was then bootstrapped at `~/lab/books` and copied in on 2026-08-25. Claude Code
keys sessions, transcripts and per-project memory by absolute path alone, with
no repo UUID and no remote check, so two unrelated projects ended up sharing one
history: renaming a folder orphans its past under the old slug, and reusing a
freed path silently inherits that slug's contents. The give-away was a session
titled "Home feed post duplication" — this site has no feed and no posts.

**Rule:** trust the git remote and `README.md`, not the folder name or the
session list, when identifying which project you are in. Anything about a home
feed, post categories or review posts belongs to `book-reviews`. Markers that
must survive a move go in git-tracked files; `~/.claude` memory is keyed by the
very thing that breaks.

## The preview pane does not apply `:target`, and sanitises the CSSOM

A second `:target` false negative, with a different cause than the first. In the
in-app preview pane, `.footnotes li:target` matched via `matches(':target')` and
via `querySelector`, `--accent-tint` resolved to a real colour, and the computed
background was still transparent. The tell was that a *pre-existing* rule —
`ol.joints > li:target::before`, verified working during bootstrap — failed
identically. The pane also reports `selectorText` as undefined on all 260
parsed rules, so any probe that walks `document.styleSheets` looking for a
selector silently finds nothing and reads as evidence of a missing rule.

Two further pane artefacts cost time in the same session: `documentElement.clientWidth`
reads `0` until an explicit `resize_window`, which makes every overflow
measurement report a false positive; and a `file://` page opens as a `data:`
snapshot, so relative `../../assets/style.css` never loads and the page renders
unstyled.

**Rule:** before trusting a negative rendering result in the pane, reproduce it
against a rule known to work. Always `resize_window` to an explicit viewport and
assert `getComputedStyle(body).fontFamily` before measuring, and serve over
`http://` rather than opening `file://` in the pane. `getComputedStyle` on real
elements is reliable; CSSOM introspection and `:target` are not.

## Author `display` silently overrides the `hidden` attribute

`[hidden] { display: none }` is a user-agent rule, and any author rule that
sets `display` beats it whatever its specificity. The theme switch relies on
this on purpose: it carries `hidden` for no-JS readers, and
`:root[data-theme] .theme-toggle { display: inline-flex }` shows it from the
first frame. The same fact is a trap everywhere else. Put `display: flex` on a
base class, and every `hidden` element with that class reappears.

**Rule:** never set `display` in a component's base rule if its markup may
carry `hidden`; set it only under the condition that should reveal it.

## Checking a test only after load can miss a first-frame bug

Two theme tests passed against deliberately broken copies. One asserted the
switch was visible, but `theme.js` removes `hidden` on DOMContentLoaded, so
deleting the CSS that shows it from the first frame changed nothing the test
could see. The other checked `body` colours in print, but the print block
hard-codes them, so dark tokens leaking into print were invisible there. The
fixes were a MutationObserver probe that records state when the parser
inserts the switch, and asserting on the tokens themselves.

**Rule:** for a first-frame property, observe it before DOMContentLoaded. For
a token cascade, assert on the token, not on an element that might hard-code
the value. Then break the implementation and watch the test fail.

## A theme override needs `:where()`, or print inherits it

`:root[data-theme="dark"]` weighs (0,2,0) and beats the print block's plain
`:root` (0,1,0) whatever the source order, so printing from dark mode would
pull dark ink tokens onto white paper. Both dark-token selectors are wrapped
in `:where()` to weigh exactly what `:root` does, and print wins by coming
later.

**Rule:** any selector that sets theme tokens must weigh no more than `:root`.

## Module scripts do not run from `file://` in Chrome

`<script type="module">` is fetched with CORS, and `file://` has no origin to
satisfy it, so Chrome refuses it. `file://` is a required surface here. Scripts
are classic, and the checker fails `theme.js` loaded as a module.

## Chromium blockifies a flex item's `inline-flex`

The switch is declared `display: inline-flex` but computes as `flex`, because
it is a child of the flex header. An assertion on the exact value failed
while the page was correct. Assert on what matters (`!= "none"`).

## A number in the brief that nothing measures is not being met

The brief asked for `#read` to be 85% or more of every part. The first book's
ten parts measure 76–82%, and nobody knew, because the figure was estimated
and never counted. The same book's parts all landed between 2,509 and 3,149
words against a floor of about 2,500 — the part on the preface and
introduction is longer than the part on chapters 9 and 10 — so the floor had
quietly become the target.

**Rule:** count, don't estimate. Measure each part's length and `#read` share
before calling it done (brief §13 step 11), and compare part lengths with the
lengths of the chapters they cover.

## A calibration example is read as a source

The brief's ✓ example for a claim part walked Tanzania through four numbered
"joints" that were not Scott's own four elements: it split his first in two
and merged his last two. Its seed-library note then called them "the four
joints". An agent writing that book from the brief would have reproduced the
brief's list over the book's.

**Rule:** where the book has its own list, the page uses it, and anything in
the brief's examples or seed notes is a lead to establish from sources, never
a source (brief §7 *General*, §8, §15).

## A mutation test can miss its target and still fail

The first committed run of `tools/test_check.py` failed three of its own
tests while the checker was correct. Two mutations replaced the first
`class="disp disp-full"` in the book index, which sits in the prose above the
coverage table, so the table never changed; the third broke a footnote return
link but looked for a message the checker never prints. A test that asserts
only "the checker failed" would have passed the footnote case for the wrong
reason.

**Rule:** scope each mutation to the element it means to break, and assert on
the check's own message, not merely on a non-zero exit.

## Where a topic sits needs a source too

Binocular rivalry was carried in Part 4 (chapter 3) for nearly four months. Nothing
on the page was false; it was in the wrong chapter's part, and the brief
forbids silent reordering. Michael Rescorla's review put Clark's treatment at
pp. 33–37, inside chapter 1, and that page number was the only evidence.

**Rule:** when a review gives page numbers, check each topic's part against
the book's page ranges (Part I from p. 11, Part II from p. 109, Part III from
p. 241 for this book).

## What can be fetched from here

In this cloud environment, fetching a publisher or catalogue page through a
headless browser, or with a browser's User-Agent after a plain request was
refused, is blocked as circumventing access control. Plain requests to public
APIs work: PubMed E-utilities (three requests a second; sleep between
calls), the Google Books volumes API, figshare's article API (authors'
accepted manuscripts), and NDPR. Paywalled reviews stay paywalled.

**Rule:** use public APIs and search, never a disguised client; record a
source that could not be reached rather than working around it.

## The pinned Playwright and the installed Chromium disagree

`tools/test_theme.py` pins `playwright==1.56.0`, which looks for its own
browser build; a managed session ships a different one. Set
`UNDERSTUDY_CHROMIUM` to the installed browser instead of installing another.

## Reading notes that quote in page order can place a topic

Without the book, the hardest thing to establish is *which chapter* a
passage belongs to. Published reading notes that are mostly verbatim
highlights (for *Seeing Like a State*: Max Nova's and Nat Eliason's) follow
the book's page order. A passage that sits between two passages of known
chapters sits in that stretch of the book. It is evidence, not proof: the
Part 2 placement of Novoselok rested on one reviewer's paraphrase until a
review with page numbers (pp. 40, 42) confirmed it.

**Rule:** use quote order to place a passage, say on the page or in memory
that the placement rests on it, and prefer any source that gives page numbers.

## Read every quotation source to the end of the chapter before writing

Part 8 of *Seeing Like a State* first shipped a "tentative reading" of the
chapter's key term, miniaturization. Scott's own definition was sitting in
quotation notes already downloaded, a few lines past where they had been
read. The part was revised before Part 9 was started.

**Rule:** before writing a part, read every source's material for that
chapter through to the next chapter's first quotation.

## Search-engine summaries can be built from pirated copies

For a book in copyright, several search results were full unauthorised
copies, and the engine's own summaries quoted from them (section headings,
passages). Those summaries are snippets, which §10 says are no source class,
and one of them put the introduction's opening passage in the wrong part of
the book.

**Rule:** treat a summary's quotation of the text as a lead, confirm it from
a ranked source, and never open the copy itself.

## Without the text, part length tracks sourcing

When the book is not in hand, the parts end up proportional to how much of
each chapter the sources carry, not to the chapter's length. *Seeing Like a
State*'s Part 4, written from a scan of chapter 3, runs about 265 words per
source page; parts written from reviews run about 60–120.

**Rule:** say so on the book index, and let a part be short rather than pad
it with recall.

## A simulator can be wrong in the same way as the page

Part 3 of *Operating Systems: Three Easy Pieces* traces MLFQ from a
millisecond-by-millisecond simulator. Its first run reported the gaming job
at 13.5% of the processor under the fixed rules, which looked like a strong
result. It was a bug: at the bottom queue, resetting the used allotment also
reset the time slice, so the long job never yielded. It was caught only
because 13.5% contradicted Rule 2 (equal priorities share in round robin).
In Part 2, the fork–redirect–exec sketch failed on its first run ("Bad file
descriptor") because Python, unlike C, opens descriptors close-on-exec.

**Rule:** executing a trace is necessary but not sufficient. Check the
simulator's output against the book's own rules and numbers before writing
from it, and run every code sketch that appears on a page.

## A regex over the shelf can match the commented exemplar

`index.html` keeps a commented-out exemplar book card with
`status-draft` in it. A script that found "the first draft card, then the
book's heading" matched from the comment and rewrote the exemplar's numbers.

**Rule:** locate a shelf card by its own `<h3 id="h-book-SLUG">` and walk
outwards to its `<article>`; never by the first match of a class.

## `check.py | grep` hides the checker's exit status

A commit was chained after `uv run tools/check.py | grep failure`. The
checker reported one failure (a one-word drift between `meta.json` and the
pages, after a heading was edited), but `grep` matched the summary line and
succeeded, so the `&&` went on to commit and push. It was caught only by
reading the output afterwards.

**Rule:** gate a commit on the checker's own exit status (`uv run
tools/check.py && git commit …`), and re-measure after any edit to a page's
text, however small, since `words` in `meta.json` must match exactly.

## A library catalogue can hold the book's own contents page

For a book that is sold and not distributed, the publisher's site refused
plain requests (O'Reilly, behind Akamai), and so did Google Books (quota)
and Open Library's record viewer (human verification). The contents page
with every section's page number was still public: German library networks
scan it for "catalogue enrichment" and link the PDF from the record's MARC
856 field, labelled *Inhaltsverzeichnis*. For *Designing Data-Intensive
Applications* it was in the Bavarian network's record, read through TUM's
catalogue (`search.ub.tum.de/vufind/Record/DE-604.BV…`, staff view). The
same record gives the edition statement and the collation. K10plus has an
open SRU endpoint (`sru.k10plus.de/opac-de-627`) that answers ISBN queries
in MARCXML.

**Rule:** when the publisher refuses, look for the book's record in a
library union catalogue before falling back on search summaries. A scanned
contents page is class B (brief §10). A recent edition may have no scan
yet, and then its structure stays unestablished: say so.

## The checker crawls `sources/` too

`tools/check.py` checks every `.html` under the repository root that is not
in `.git` or `node_modules`, whether or not git ignores it. An EPUB unpacked
into `sources/` (gitignored) produced 243 failures: its chapter files have
no `<main>`, no `lang`, several `<h1>`s and no theme switch. The site was
fine.

**Rule:** keep a supplied book in `sources/` as the archive itself plus
plain-text extracts. Unpack its HTML outside the repository.

## Converting the book to text can silently drop prose

A home-made EPUB-to-text converter unescaped `&lt;` inside `<pre>` blocks
before stripping tags. Every literal `<` in code (`a < b`, Cypher's `<-`)
then swallowed everything up to the next real tag's `>`, which was often
the start of the next paragraph or two. Chapter 8's lease loop and the
paragraph explaining it vanished; a diff of old against fixed extracts
found one lost sentence of prose in chapter 3 as well, which a published
part had missed.

**Rule:** strip tags first and unescape entities last, everywhere,
including in code. After writing any converter, diff its output word count
against the source's, and grep the extract for each code sample's closing
text.

## Fluent retelling can still track the author's sentences

Writing a part from the model, with the book closed, still produced up to
65 runs of seven or more words shared with the chapter, and paragraphs that
followed the book's paragraph order one for one. The long survey chapters
(lists of systems, causes, examples) were the worst, because a list
retold in its original order invites the original wording. A scan of
shared 7-word runs, and a per-paragraph count of shared 5-word runs, found
them quickly; reordering lists and rewriting from the model brought each
part down to quotations, product names and section titles.

**Rule:** before committing a part written from the text, scan it against
the chapter for runs of seven or more shared words. Every run should be a
quotation in quotation marks, a name or a term of art. Anything in
quotation marks that the scan does not find in the book is either another
source's words, attributed, or the page's own, and then the quotation marks
go.

## A long book's parts drift in length

Parts written in one session came in between 2,451 and 10,478 words. The
first part on the short serializability section failed the 85% `read`
share at 84.5%: its readthrough was too thin, and the cure was adding the
chapter's own summary and two passages it had skipped, not trimming the
other sections. The longest part, on the chapter about distributed-system
faults, was 64% of its chapter's length and needed its tracking rewritten
(previous entry), not cutting.

**Rule:** measure every part against its chapter's word count as well as
the floor. A part far below the median ratio has probably skipped
material; one far above it has probably paraphrased.
