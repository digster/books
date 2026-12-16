# The Understudy — the brief

This repository is **The Understudy** (`digster/books`): hand-authored static pages that retell books at depth. It is not *book-reviews*, a separate project that once occupied the same folder path (`LEARNINGS.md` has the story).

This file is the standard the content and the site must meet; §16 says how to work here. Other files cite its sections by number, so the numbers do not change: new material goes inside an existing section.

---

## 1. Mission

For each book, produce a set of pages that transmit **what the book actually contains** — its arguments, its machinery, its evidence, its cases, its arc — at enough depth and completeness that reading the pages gives you what reading the book would have given you.

Nothing is asked of the reader except attention. There are no exercises, no drills, no flashcards, no homework, no progress tracking. Where this site shows work being done — a mechanism traced through a concrete input, an argument walked through a case — the reader *watches*. That is exposition, not assignment.

### The six tests

| Test | Passes when | Applies to |
|---|---|---|
| **Caught-out** | You could talk about this book for an hour with someone who read it cover to cover and never be caught out — recall the case they raise, know the number they cite, notice when they misremember. | every part |
| **Particulars** | After any page you can name five specific things from it: a person, a place, a number, a study, an anecdote. | every part |
| **Whiteboard** | You could draw the mechanism from memory and narrate one complete operation through it, without notes. | mechanism |
| **Variation** | Someone changes a parameter — bigger pages, another level of hierarchy, a noisier signal, a write-heavy workload — and you can say what happens and why. | mechanism |
| **Contrast** | Someone removes one of the claim's conditions and you can say what the claim then predicts, and whether the record agrees. | claim |
| **Placement** | Someone names an item the book never covers and you can locate it on the axes that organise the space. | terrain |

The particulars test is the cheapest and catches the most: pages made entirely of concepts have failed, because concepts are what survives compression and particulars are what survives *reading*.

The last three are the perturbation tests, one for each kind of material (§4). They are the ones that separate having read about a thing from understanding it, and no amount of fluent prose gets a reader past them.

### What this is not

- **Not a review.** No verdict on whether the book is worth your time, no thesis of the site's own competing with the book's. Evaluation happens, but as a labelled layer on top of transmission (§9).
- **Not a summary.** A summary tells you what a book is about. This tells you what is *in* it — roughly the difference between a menu and a meal.
- **Not "key takeaways."** Takeaways are the residue left after understanding. Distributing the residue and calling it the thing is the central failure this site exists to avoid.

### The honest limit

Some books, and some chapters, cannot be transmitted this way. Where the prose *is* the payload — where the effect comes from accumulation, from voice, from living inside an argument for three hundred pages — the page says plainly that this one has to be read, and says what specifically doesn't survive the transfer. That admission is not a failure of the page. Concealing it is.

---

## 2. Hard constraints

Non-negotiable; every change preserves them.

1. **Static HTML only.** Hand-authored `.html`. No server, no runtime, no API calls, no database.
2. **No build step.** No npm, no bundler, no SSG, no Sass, no templating. What is committed is what is served; opening any `.html` from disk must work.
3. **No external runtime dependencies.** No CDN, no Google Fonts, no analytics, no third-party JS. Everything self-hosted under `assets/`. The site renders fully with the network off.
4. **JavaScript optional and additive.** Every page complete with JS disabled; JS may only enhance, and must never `fetch()` (that breaks `file://`). The site's one script is `assets/theme.js`, the light/dark switch, and it is the model for any other (ARCHITECTURE.md §2).
5. **Internal links are relative.** No paths starting with `/`, and no absolute URL to one of this site's own pages. The tree must work at `https://user.github.io/repo/`, at a domain root, and from the local filesystem, unchanged. A link *out* — to where a book can be bought or borrowed, or to a cited source — is an ordinary `<a href="https://…">` and is allowed. Nothing is ever *loaded* from another origin (constraint 3).
6. **`.nojekyll`** — empty file at repo root.
7. **One folder per book**, linked from the root index.
8. **Accessibility and responsiveness are part of done**: semantic landmarks, one `<h1>` per page, correct heading order, visible keyboard focus, `prefers-reduced-motion` respected, comfortable at 360px, body contrast ≥ 4.5:1. Code and figures must be legible on a phone.

---

## 3. Repository layout

The site. What is committed here is what is served:

```
/
├── .nojekyll
├── index.html                  ← the shelf
├── about.html                  ← what these pages are, and what they can't do
├── assets/
│   ├── style.css
│   ├── theme.js                ← the light/dark switch; the site's only script
│   └── fonts/                  ← self-hosted woff2
├── _template/
│   ├── book-index.html
│   ├── part.html               ← entry point: the shared skeleton, and which variant to copy
│   ├── part-claim.html
│   ├── part-mechanism.html
│   ├── part-terrain.html
│   └── meta.json
└── books/
    └── seeing-like-a-state/
        ├── index.html          ← orientation, the arc, sourcing, the coverage table, how to read this one
        ├── 01-<part-slug>.html ← the readthrough, in parts
        ├── 02-<part-slug>.html
        ├── …
        ├── afterword.html      ← the meta-evaluation, gathered
        ├── glossary.html       ← the book's own vocabulary
        └── meta.json
```

Development material, in the same repository and never part of the site:

```
/
├── CLAUDE.md                   ← this file
├── README.md, ARCHITECTURE.md, LEARNINGS.md, LICENSE
├── PROMPT.md                   ← a running log of the prompts given; not a copy of this file
├── memory/                     ← dated work summaries, YYYY-MM-DD.md
├── tools/
│   ├── check.py                ← the structural checker (§16); it reads and never writes
│   └── test_theme.py           ← browser tests for the theme switch
└── sources/                    ← optional and gitignored: a copy of a book supplied for reading (§10)
```

Figures are inline `<svg>` in the page that uses them (§12); a book folder has no `figures/` directory.

Slugs are lowercase-hyphenated and never change once published. A slug is published when it reaches the default branch, which is why part slugs are settled in the coverage plan (§13) and not later.

---

## 4. Three kinds of material

**Classify each part, not each book.** Genre is the wrong unit: OSTEP's three-pillar framing is a claim, its locks chapter is a mechanism, and its concurrency-bug taxonomy is terrain. *Seeing Like a State* is mostly claim but its forestry chapter contains a mechanism and its closing chapters are partly terrain. A part declares its kind in `data-kind`, and the kind determines what `read` must contain.

The three kinds get **equal apparatus**. Each has a decomposition, a concrete run, an accounting, and a perturbation test:

| | Claim | Mechanism | Terrain |
|---|---|---|---|
| Decomposition | the joint map | the ratchet | the axes |
| Concrete run | the case walked | the trace | items placed |
| Accounting | the support ledger | the cost sheet | the trade-off across axes |
| Perturbation test | contrast | variation | placement |

### Claim — *the book is arguing that something is true*

Scott's four conditions. Clark's thesis that perception is inference. Simon's argument that professional schools abandoned design.

**Required:** the joint map, the case walked, the support ledger (§7), and the book's cases rendered in enough detail to be remembered rather than merely listed.

### Mechanism — *the book is explaining how something works*

Paging. LSM-trees. Precision-weighting. Two-phase commit. Journalling. Near-decomposability.

**Required:** the ratchet, the trace, the cost sheet, and a figure (§7).

### Terrain — *the book is laying out a landscape*

RAID levels. Isolation levels. Clark's survey of clinical applications. Simon's tour of the design curriculum. Replication topologies.

**Required:** the axes that organise the space, stated before any item is described, then each item placed on those axes, then the trade-off: what a position on one axis costs on the others (§7). **The failure mode for terrain is the list.** RAID 0/1/4/5/6 enumerated is useless; RAID organised by capacity cost, failure tolerance, and small-write penalty, with each level located on all three, is understanding.

Most parts are mixed. Declare the dominant kind and satisfy the requirements of any kind genuinely present.

---

## 5. Completeness

**Every chapter of the book is accounted for.** Not equally — but every chapter appears in the coverage table on the book's index page with one of four dispositions, and a stated reason for anything short of the first:

| Disposition | Means |
|---|---|
| `full` | Rendered at length, with its cases, machinery, and evidence intact. |
| `condensed` | Covered, but tighter — because the chapter is repetitive or largely restatement. Say which. |
| `folded` | Its content lives inside another part, because splitting it hurt comprehension. Say where. |
| `read-it` | Not transmissible. Say what's in it and why the page can't carry it. |

Silently dropping a chapter is the one unrecoverable failure, because it converts "I read the book" into "I read most of it and don't know which part I'm missing."

**What counts as a chapter.** Every numbered chapter, plus the introduction, the conclusion or epilogue, each appendix, and any preface or afterword by the author that carries argument. Each gets a row of its own. Acknowledgements, endnotes, bibliography and index get none — but a load-bearing particular that lives in an endnote belongs to the chapter it annotates. Where a part covers several short chapters, each chapter still has its own row, and its own headed stretch inside the part for the row to link to.

While a book is still being written (§13), the row for a chapter whose part does not exist yet says `pending`. That is a state, not a fifth disposition: a book is not complete with any row still pending.

**Every load-bearing particular survives.** If the book names a person, place, year, study, quantity, or case that is doing work, it appears. The rule is blunt because the failure is so common: *the moment you write "the author gives several examples," you have deleted the book.*

**Density is not coverage.** A part that mentions eleven case studies in a list has covered none of them. If the book spends nine pages on Brasília, the page spends real space on Brasília.

---

## 6. The shape of a readthrough

### The book index

- **Orientation.** What kind of book this is, what it's trying to do, what world it came out of, what you need before starting.
- **How this was sourced.** What the readthrough was written from — the text, the author's other writing, reviews — and anything that could not be checked against the text itself (§10).
- **The arc.** How the exposition actually moves, start to finish, in a few paragraphs. The map you hold while reading the parts.
- **How to read this one.** Whether the parts follow the book's order or a better one — and if reordered, the mapping and the reason. Reordering is allowed and sometimes correct; doing it silently is not.
- **The coverage table** (§5).
- **The parts**, each with its kind, length, and what it covers.
- **Whether the book itself is still required**, and for what.
- **Corrections**, once there are any (§10).

### The parts

A part covers a coherent movement of the book — usually a chapter or a pair, never a fragment of an argument, because the point is to carry the reader through a line of thought rather than hand them pieces of one. A book of many short chapters is grouped by movement instead — OSTEP's scheduling chapters are one line of thought, not four parts — with as many chapters to a part as the line of thought takes.

| `id` | What goes here |
|---|---|
| `where` | Two or three sentences of continuity: what's established, what this part does. Written so someone returning after a week can re-enter. For parts with hard dependencies, name them: *assumes parts 3 and 5.* |
| `read` | **The readthrough.** 85% or more of the page by word count, measured (§13 step 11). The other five sections stay at a few hundred words between them, so a part that misses 85% is too short, not over-scaffolded. Content requirements set by kind (§4, §7). |
| `voice` | Short. How the book itself handles this material — framing, register, recurring metaphors, characteristic moves. Knowing how a book *feels* is part of having read it. Omit where there's nothing distinctive. |
| `ledger` | What this part **establishes** versus what it **asserts**. Where the prose is more confident than the evidence, or the reverse. Mechanism parts: what the book states without justifying, and what the justification actually is. Claim parts: what the support ledger in `read` adds up to — it already says how the cases were selected, so draw on it rather than repeating it. |
| `notes` | The evaluation layer, boxed and labelled (§9). Everything evaluative about this part that the reader did not need mid-flow; what they did need mid-flow is an inline `aside.note`. |
| `carry` | What the rest of the book assumes you now have — a recap for the returning reader and the specific hooks the next part will hang things on. |

### The afterword

Gathered meta-evaluation, kept out of the reading so it can't contaminate it: how the book landed and how its reception moved; the strongest critiques from people who understood it, never strawmen; what has held up, what hasn't, what's been superseded and by what; what the book is genuinely for; what its reputation implies it covers but doesn't; where to go next and why.

---

## 7. Writing the readthrough

### General

**Write from understanding, never from the page.** Build the model, close the book, write. Sentence-by-sentence work against the source produces paraphrase, which is both worse reading and a legal problem (§10). Retelling reorganises, connects, and explains what the author assumed you'd infer.

**Explain what the author assumed.** Where the book says "as Polanyi showed" and moves on, spend a paragraph on what Polanyi showed. This is where a readthrough genuinely beats the book, and why a page can be shorter than the chapter and still transmit more.

**Continuous prose.** Bullets only for genuinely enumerable things. A page that is mostly bullets is a summary in costume.

**Never let the site's voice blur into the book's.** Every sentence is in one of three registers, and the reader must always be able to tell which:

| Register | What it is | Where it lives | How it is marked |
|---|---|---|---|
| **Transmission** | What the book says: its claims, cases, numbers, machinery. | `read`, where it is the default. | Unmarked. |
| **Apparatus** | The site's analysis of how the book's material is built: a numbering the book does not use, which joint is load-bearing, a contrast the book never draws, a ratchet the book left buried, the axes of a terrain. | `read`, because it is how the transmission is organised. | Owned in words where it begins: *the book does not number these; the numbering is this page's.* |
| **Evaluation** | How well the book does what it does, and how it has held up. | An inline `aside.note`, the `notes` section, the afterword (§9). | By the note treatment, which is visual. |

Apparatus is the register that goes wrong quietly, because it looks like transmission. Two rules keep it honest.

- **The book's own structure comes first.** Where the author gives a list, a numbering or a sequence, the page uses it — in the author's order, under the author's names — and any finer cut the page wants is shown as a mapping onto it. A reader who learns the page's four conditions and then meets someone who knows the author's four has been caught out by the page.
- **Every constructed block says whose it is.** A joint map the book does not state, a contrast case the book does not make, a trace on values the book does not use: each says so in its heading or its first sentence.

Evaluation inside `read`, outside a note, is limited to a clause of attribution; anything longer goes to a note.

---

### For claim parts

#### The joint map

Decompose the claim into the conditions it rests on. Where the book states its own conditions, those are the joints, in the book's order and under the book's names; where it does not, the decomposition is the page's and says so (see *General*). Number them, because the rest of the part will refer to them by number. State explicitly whether they are **conjunctive** (all required) or **disjunctive** (any suffices) — books almost never say which they mean, and this is where the interesting failure lives. When a book does say, report that before giving the page's own reading.

Then identify which joint is **load-bearing**: the one whose removal changes the outcome most. Naming it is often the single most valuable sentence in the part, because it is what separates the book's catastrophes from the ordinary background functioning of the same forces. The identification is the page's, and is worded as the page's.

#### The case walked

The trace analogue, and the densest transmission on a claim page. Take one of the book's own cases and run it through the joints **in order**, showing which are present, in what degree, and how the outcome followed. Every step shown, nothing skipped as obvious.

A case narrated as a story is not a case walked. The difference is whether the reader can see the argument's machinery engaging with the particulars.

#### The contrast case

A case in which every joint but one is present, run through the same joints, to show what the claim predicts without that one and whether the record agrees. It is what turns "the load-bearing joint" from something asserted into something the reader watched.

Use the book's own contrast where it has one. Most claim books have none — they study the outcomes they set out to explain — and then the contrast is the page's: built from cases the book covers for other purposes where it can be, from outside the book where it cannot, checked against outside sources like any case walk (§10), and owned in its first sentence. If no honest contrast can be found, say so on the page and let the support ledger record that the claim has no control. A strained contrast is worse than a stated absence.

#### The support ledger

The cost-sheet analogue. Per joint: what evidence is actually offered, of what type — case study, statistics, contemporary testimony, inference from theory — and how much weight it can bear. Then two things claim books systematically leave implicit:

- **How the cases were selected.** A book that examines only failures has selected on the dependent variable, and the reader should know that before deciding what the cases prove. Saying so is not an attack; it's a specification of what the evidence can and can't establish.
- **What the claim buys and pays.** Explanatory reach is purchased with something — usually elasticity. A frame that can be fitted to any outcome after the fact explains a great deal and predicts nothing.

The support ledger is the per-joint account and sits in `read`. The `ledger` section that follows it is the part-level reckoning of established against asserted; it draws on the support ledger and does not repeat it (§6).

---

### For mechanism parts

#### The ratchet

Technical exposition works by escalation, and so does good conceptual exposition. Transmit the escalation, not the endpoint. Each turn has four moves:

1. **What we have.** The current design, stated so it sounds reasonable — because it was.
2. **What breaks.** The specific case that defeats it, with numbers or a concrete scenario. Not "this is inefficient" — *how* inefficient, on what input.
3. **The fix.** What changes, and why that particular change and not another.
4. **What it costs.** Every fix buys something with something. Name the currency.

Do not skip to the final design. A reader handed multi-level page tables without first feeling the 4MB problem has learned a fact; a reader walked up the ratchet has learned why anyone would build such a thing, which is what lets them reason about the next system they meet. Books that don't ratchet explicitly still have one buried in them — find it and surface it.

#### The trace

At least one complete run of the mechanism on a concrete input, every step shown, real values throughout. A 32-bit address with 4KB pages, walked. A 100-byte record inserted, followed to disk. A specific percept, resolved. No step skipped as obvious; the skipped step is always the one the reader needed.

Keep it proportionate. A trace should show the mechanism's *characteristic* operation, not exhaust its state space — for a protocol with many message orderings, trace the common path in full and then name the interesting divergences rather than running each one.

#### The cost sheet

Brief and structured: what this costs, in what currency (memory, latency, I/O, bandwidth, complexity, generality, falsifiability), and when the cost is worth paying. Two or three sentences or a small table. A mechanism without its cost model is a description, and a reader who has only the description cannot choose.

#### Figures and code

**Figures are content, not decoration.** A mechanism part needs at least one, hand-authored as inline SVG. Label them fully; a figure that requires the prose to be intelligible has failed.

**Code, where the book uses it,** appears as a minimal reimplementation — the smallest version that shows the behaviour — annotated where the interesting line is. Never a transcribed listing (§10). Twenty readable lines beat eighty faithful ones.

---

### For terrain parts

#### The axes

State the **axes first**, before any item is described, and justify them — they are your organising claim about the space, not the book's table of contents, which makes them apparatus: say that they are the page's (see *General*). Two to four is usual. An axis earns its place if the items differ along it *and* the difference matters to someone choosing between them; one on which every item sits in the same place is a heading. Name both ends of each axis. Where the book has an organising scheme of its own, report that first, then say what the page's axes add.

#### Items placed

Then place each item on **every** axis — the trace analogue, and what turns a list into a map. One table gives the positions at a glance; prose under it says, item by item, why each sits where it does, with the book's particulars kept at full resolution (§5). A cell that would have to read "not applicable" means the axis is wrong or the item belongs to a different space.

#### The trade-off across axes

The cost-sheet analogue. Say what moving along one axis costs on the others, and which corner of the space is empty and why — no RAID level keeps all its capacity, survives a failure and writes a small block in one I/O, and the reason is the point. Close with what the axes reveal that the book's own ordering obscures. A reader who has the trade-off can place an item the book never mentions, because they know what it must have given up.

---

## 8. Calibration

The ✗ line is what gets written by default. The ✓ line is the standard.

The ✓ passages show form and density. They are not sources: their particulars were written to show the standard and have not been through §10. When one of these books is written, every particular is established afresh, and where a passage here disagrees with the book, the book wins.

### Claim

> ✗ Scott's central argument is that state simplification combined with high-modernist ideology has produced catastrophic failures, as in Tanzania's *ujamaa* villagisation programme.

> ✓ Scott names four elements and says the disasters come from their combination, so the joints are his, in his order. Run Tanzania through them. **Element 1** — the administrative ordering of nature and society: the rural population was dispersed across scattered homesteads sited by soil and water rather than by any plan, with no address, no register, and no way for Dar es Salaam to deliver a school or count a harvest. The answer was to gather people into planned villages on a grid, which made them countable, taxable, and serviceable, and which threw away the reason the scattering existed, since the dispersed pattern tracked microvariation in soil, water, and grazing that no survey had captured. **Element 2** — a high-modernist ideology: Nyerere's programme was never framed as a regrettable compromise but as modernisation itself, the planned village being *better* — aesthetically, morally, developmentally — than the disorder it replaced. **Element 3** — an authoritarian state willing to put its coercive power behind the design: persuasion gave way to compulsion. **Element 4** — a prostrate civil society: no institution remained that could refuse, or report back that the new sites were failing while there was still time to stop. The outcome is the one the elements predict: millions moved, harvests down, food imports up.
>
> Now the contrast that shows which elements are load-bearing. Scott sets up no control case, so this one is the page's. Dutch cadastral mapping ran the first element in full — the same measuring impulse, the same discarding of customary particularity — together with the conviction that the legible arrangement was the superior one, and stopped short of the third and fourth, because Dutch landholders had courts, property claims, and a press. Outcome: land registration, not famine. **The elements are conjunctive, and on this page's reading the last two are carrying the argument**, which is what separates Scott's catastrophes from the ordinary functioning of every modern state — including the ones that vaccinate and register land and do it well.

Note what the ✓ version does: the joints taken from the book rather than re-cut, numbered and run *in order*, the particulars kept at full resolution inside each joint, the outcome shown following from the structure rather than asserted alongside it, the contrast owned as the page's in its first sentence, and that contrast doing the work of identifying what actually matters.

### Mechanism — technical

> ✗ Paging divides memory into fixed-size pages, with a page table mapping virtual pages to physical frames. Because a single-level page table would be too large, most systems use multi-level page tables.

> ✓ Start with the obvious design: one flat array of page-table entries, indexed by virtual page number. A 32-bit address space with 4KB pages has 2²⁰ pages, and at 4 bytes per entry that is **4MB of page table — per process**. Ten processes and you have spent 40MB of physical memory on bookkeeping before running any code. Worse, nearly all of it is wasted: a typical process uses a sliver near the bottom for code and heap, a sliver at the top for stack, and nothing at all in the vast middle, so most of those four million bytes describe pages that do not exist. The fix is to page the page table itself. Split the index: the top ten bits select an entry in a *page directory*, which points at a page-sized chunk of a thousand entries, and the next ten bits select within that chunk. Now a process using only code, heap, and stack allocates the directory (4KB) plus three inner pages (12KB) — **16KB instead of 4MB**, and the unused middle costs nothing but invalid directory entries. What it costs: translation now takes two memory accesses before the access you actually wanted, so every load has silently become three. Which is why the next thing any real system needs is a cache for translations, and why the TLB chapter follows this one.

### Mechanism — conceptual

> ✗ Clark argues that the brain weights prediction errors by their precision, which explains phenomena like attention.

> ✓ The basic story so far: predictions descend, errors ascend, the model updates. But run it in fog. Your visual signal is unreliable — mostly noise around a weak shape — and if that error ascended at full strength you would revise your model of the world on the strength of noise, and hallucinate shapes into the mist. So error cannot be taken at face value; it has to be scaled by how much the system expects that channel to be worth listening to. That scaling term is **precision**, formally the inverse variance of the expected noise. Now notice what a precision knob does: turn it up on one channel and that channel dominates the update, turn it down and it is nearly ignored. That is a description of attention — and the claim is not that precision *explains* attention but that they are **the same operation**, seen from two directions. The same knob at pathological settings gives the book its clinical chapters. What it costs: precision is estimated by the system from its own model, which means the model decides how far to trust the evidence against it. That is elegant, and it is precisely the mechanism critics point to when they argue the framework can absorb any result.

### Terrain

> ✗ RAID comes in several levels. RAID 0 stripes for performance, RAID 1 mirrors for redundancy, RAID 4 uses a dedicated parity disk, RAID 5 distributes parity, and RAID 6 tolerates two failures.

> ✓ Every RAID level is a position on three axes, and once you see the axes the levels stop needing to be memorised: **how much capacity you give up**, **how many simultaneous disk failures you survive**, and **what a small random write costs you**. Striping alone spends no capacity and survives nothing — one disk dies and the array is gone — but a small write costs exactly one write. Mirroring survives any single failure and gives up half the capacity, at two writes per small write. Parity is the attempt to buy failure tolerance without paying half your capacity: one disk's worth of redundancy across the set. It works, and the third axis is where the bill arrives — updating one block means reading the old block and the old parity, computing, and writing both back: **four I/Os for one small write**, the penalty that dominates every real conversation about parity RAID. Putting parity on a dedicated disk makes that disk the bottleneck, since every write touches it; distributing parity is the same scheme with the bottleneck spread out. Surviving two failures needs two independent parity computations — another disk's capacity and a worse write path again.

---

## 9. The evaluation layer

Meta-evaluating means saying how well the book does what it does — but it must never leak into the transmission, or the reader stops being able to tell the book from the page.

- Evaluation lives in three places and nowhere else: an inline `aside.note` inside `read`, the `notes` section of a part, and the afterword. Inside `read`, the site is transmitting; disagreement outside a note is limited to attribution ("the book treats this as settled; it isn't — see notes").
- **Which of the three.** An inline `aside.note` is for the evaluation a reader needs *at that point* in order not to be misled: a study that did not replicate, a hardware assumption that no longer holds, a date the book has wrong. Two or three sentences, directly after the passage it qualifies. The `notes` section takes everything else evaluative about the part. The afterword takes judgments about the book as a whole. Nothing is said twice.
- **Apparatus is not evaluation** (§7, *General*). Naming the load-bearing joint, or building a contrast case, organises the transmission and stays in `read`, owned in words. Saying that the joint is weak, or that the contrast embarrasses the book, is evaluation and goes in a note.
- Notes are **visually unmistakable**: a marked aside, obviously the site speaking.
- Evaluation is specific. "Some critics have questioned this" is worthless. Who, on what grounds, and what did the book's defenders say back?
- Cover, where relevant: replication status of cited studies; whether a described system still works that way, or whether the hardware assumptions still hold; contested history; what the field concluded afterward; the strongest objection the book doesn't answer.
- **Fairness is a requirement, not a courtesy.** For contested material, present the dispute rather than adjudicating it, and give the book's side its best form.

---

## 10. Accuracy and copyright

- **Never invent.** No fabricated quotes, page numbers, statistics, dates, benchmark figures, study results, or attributions. If a particular can't be verified, research it or leave it out. A confidently wrong detail is worse than a missing one, because the reader will repeat it.
- **Research before writing.** Confirm what the book says, which edition, and the current standing of its claims. Where a book cites a study, check whether it held up; that goes in `notes`.
- **Verify the machinery too.** Traces must actually work: run each one through an interpreter and compare the result with the page, because a trace that reads fluently can still be wrong in its last step. Case walks must reflect what actually happened, with dates and magnitudes confirmed against sources outside the book. A wrong intermediate value teaches a wrong mechanism, convincingly.
- **Distinguish three voices:** the book's claim, established consensus, and the site's inference. Never let the third borrow the authority of the first two. (The voices are about whose authority a statement rests on; the three registers of §7 are about what a sentence is doing.)

### What counts as knowing what the book says

Whoever writes a readthrough often does not have the book. That is workable only if the sources are ranked and the page is honest about which it used:

| Class | What it is | What it can establish |
|---|---|---|
| **A · the text** | The book itself: a copy supplied in `sources/`, or one its authors distribute free, as OSTEP's do. | Everything, and the only class that licenses a direct quotation. |
| **B · the author elsewhere** | The author's papers, lectures and précis covering the same ground; the publisher's table of contents and front matter. | Structure, arguments, the author's own framing. |
| **C · informed secondary** | Scholarly reviews, review essays and commentary by people who demonstrably read the book. | Chapter-level content and reception, where the source attributes the point to the book. |
| **D · recall** | What the model remembers. | Leads to check. Never a source. |

- **Structure is established from A or B**, or failing those from two class-C sources that agree. Search-result snippets are none of these: for *Surfing Uncertainty* they contradicted one another and supplied chapter titles the book does not have.
- **A particular is the book's only if a source says the book contains it.** A fact that is true, and on the book's subject, is not thereby in the book. What cannot be tied to the book is left out of `read`, or given by name to the literature it does come from.
- **A quotation not taken from the text** is given as *quoted in* the source it was taken from.
- **Never guess an identifier.** No DOI, PMID, ISBN, page number or journal name from recall. Resolve each against a bibliographic database and confirm that it lands on the work you meant; two PMIDs guessed for the first book resolved to papers on unrelated subjects, and one journal name was wrong.
- **A supplied copy lives in `sources/`**, which is gitignored: never committed, never served, never quoted beyond the limits below. Having the text does not change how a page is written — read, build the model, close it (§7).
- **Say what the page was written from.** The book index carries a short *How this was sourced* section and `meta.json` records `sourcing` (§12). A reader deciding how far to trust a readthrough is owed that.
- **Corrections.** When a published page is found to be wrong, fix it, set `updated` in `meta.json`, and add a dated line to a *Corrections* list on the book index saying what changed. A correction that leaves no trace does nothing for the reader who saw the old version.

**On copyright:** transmitting a book's *ideas, facts, and arguments* in your own words is legitimate and is what every good lecture course does. Reproducing its *expression* is not.

- **Write from your model, never alongside the text.** If your paragraphs map onto the author's paragraphs, you have paraphrased rather than retold.
- **Quotes short (under ~15 words), exact, attributed, rare.** Never poetry, never lyrics.
- **Reorganise.** A retelling that follows the book's headings beat for beat is closer to a condensation than an explanation.
- **Code is reimplemented, never transcribed.** Diagrams likewise — hand-authored SVG, never traced from the book's figures.
- **Point at the book.** Every book index links to where it can be bought or borrowed — and where a book is distributed free by its authors, as OSTEP is, link there and say so.

---

## 11. Length

**Every number here is a floor. None is a target and none is a ceiling.**

- A part covering a substantial chapter of twenty-odd pages: **~2,500 words.** Length tracks the source: a part covering two chapters, or one forty-page chapter, is visibly longer. The coverage plan records each chapter's page count so that this can be checked (§13).
- A full book readthrough: **~15,000 words**, considerably more for long or dense books. OSTEP and DDIA will run well past 30,000.

Words are counted as the text inside a page's `<main>`, with the tags stripped and inline SVG left out, since a figure's labels are read against the drawing. `words` in `meta.json` is that count over every page in the book's folder, and `reading_minutes` is `words` ÷ 175 to the nearest minute, halves rounded up; a part's eyebrow uses the same rate. A part's `read` share (§6) is the words in its `read` section over the words in its six sections. `uv run tools/check.py --measure` prints all of these.

Length is a symptom, not the goal; the gates are the coverage table and the six tests. Three failure modes, the first far more common:

- **Compression by default.** Cutting a case, a ratchet turn, a case walk, or a trace because the page is getting long. The page is *supposed* to get long — that is what "without having read the book" costs. Anything cut takes a `condensed` disposition and a stated reason, never a silent deletion.
- **Writing to the floor.** Every part landing a few hundred words above 2,500, whatever it covers. The first book's ten parts all came in between 2,500 and 3,150 words, and the part on the preface and introduction ran longer than the part on chapters 9 and 10 together. When the parts of a book are all one length and its chapters are not, the floor has become the target.
- **Padding.** Restating a point three ways, or narrating your own process. If you're inflating, you don't have the material yet.

---

## 12. Page and site specification

### Part pages

A claim part. A mechanism part swaps `ol.joints` / `.case-walk` / `table.support` for `ol.ratchet` / `.trace` / `table.costs` plus a figure. A terrain part swaps them for `ol.axes` / `table.placements` and a `div.tradeoff` holding the closing stretch on the trade-off. A claim part's contrast case — the book's, the page's, or a stated absence — is a `.case-walk.contrast` block. `_template/` holds a complete annotated page for each kind; copy from there, not from the sketch below.

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Part 6 · Villagisation — Seeing Like a State</title>
  <link rel="stylesheet" href="../../assets/style.css">
  <script src="../../assets/theme.js"></script>
</head>
<body>
  <a class="skip" href="#main">Skip to content</a>
  <header class="site">
    <a href="../../index.html">The Understudy</a> /
    <a href="index.html">Seeing Like a State</a>
    <button class="theme-toggle" type="button" role="switch" aria-checked="false" aria-label="Dark theme" hidden>Dark<span class="theme-switch"></span></button>
  </header>

  <main id="main">
    <article class="part" data-kind="claim">
      <p class="eyebrow">Part 6 of 9 · claim · covers chapter 7 · ~26 min</p>
      <h1>Villagisation, and the joint that does the work</h1>

      <section id="where">…</section>

      <section id="read">
        <ol class="joints">
          <li id="j1">…</li><li id="j2">…</li><li id="j3">…</li><li id="j4">…</li>
        </ol>

        <div class="case-walk">
          <h3>Tanzania, joint by joint</h3>…
        </div>

        <div class="case-walk contrast">
          <h3>The contrast: the Netherlands</h3>…
        </div>

        <aside class="note">
          <p class="note-label">Note</p>
          <p>…</p>
        </aside>

        <table class="support">…</table>
      </section>

      <section id="voice">…</section>
      <section id="ledger">…</section>
      <section id="notes">…</section>
      <section id="carry">…</section>
    </article>

    <nav class="pager" aria-label="Parts">
      <a rel="prev" href="…">←</a><a rel="next" href="…">→</a>
    </nav>
  </main>
  <footer class="site">…</footer>
</body>
</html>
```

Requirements: `theme.js` loaded in `<head>` and one theme switch in the site header, both exactly as in `_template/`; `id` on every heading; a table of contents on parts over ~4,000 words; prev/next between parts; `aside.note` styled so it can never be mistaken for body text; footnotes as `<sup><a>` pairs with return links, no JS; `.joints`, `.case-walk`, `.support`, `.ratchet`, `.trace`, `.costs`, `.axes`, `.placements` each with a distinct, consistent treatment so they're findable while scrolling; figures as inline `<svg>` in `<figure>` with `<figcaption>`; code in `<pre><code>` with a language class, readable at 360px, highlighting hand-applied or absent.

### `meta.json`

```json
{
  "slug": "seeing-like-a-state",
  "title": "Seeing Like a State",
  "author": "James C. Scott",
  "year": 1998,
  "edition": "Yale University Press, 1998",
  "domains": ["Political economy", "Development", "Systems"],
  "parts": 9,
  "kinds": { "claim": 6, "mechanism": 1, "terrain": 2 },
  "words": 23800,
  "reading_minutes": 136,
  "chapters_covered": { "full": 8, "condensed": 2, "folded": 0, "read_it": 1 },
  "sourcing": "text",
  "book_still_required": "For chapter 9 on mētis — the argument there is cumulative and doesn't survive retelling.",
  "prerequisites": [],
  "related": [],
  "status": "complete",
  "published": "2026-08-18",
  "updated": "2026-08-18"
}
```

- `year` is first publication. `edition` is the one the readthrough follows: publisher, year, and the edition number where there has been more than one. Simon's third edition of 1996 is not the book of 1969.
- `sourcing` is `"text"` when the readthrough was written with the book in hand, `"secondary"` when it was written without it, and `"mixed"` otherwise (§10).
- `words` and `reading_minutes` are counted as §11 says.
- `prerequisites` and `related` hold the slugs of other books on the shelf. `related` is symmetrical: if one book lists another, the other lists it back.
- `status` is `"draft"` until every planned part exists, then `"complete"`. In a draft, `parts` and `kinds` count the parts that exist, so that they agree with the files, and `parts_planned` gives the total.

### Site chrome

**`index.html`** — the shelf, regenerated by the agent from the `meta.json` files, never client-side. Each book shows author, year, part count and kind mix, total words, reading time, coverage summary, how it was sourced, prerequisites, and whether the book is still required. A draft is marked as in progress, with how many of its planned parts are written. Grouped by domain.

**`about.html`** — what these pages are, the six tests, and an honest statement of what a readthrough cannot do.

**`assets/style.css`** — one file: reset → tokens → typography → layout → components → print. Light and dark via `prefers-color-scheme`, which the header switch can override. Print stylesheet producing a genuinely readable long document with figures intact.

### Design

These pages are read for an hour at a time, so typography is the product: measure 62–72 characters, line-height ~1.65, ≥18px desktop and ≥17px mobile, generous space between sections. Code needs a real monospace face and room to breathe.

Two things carry more weight than the rest. **`aside.note`** is the visible boundary between the book and the site's opinion of it — unmistakable at a glance, without shouting. **The concrete-run blocks** (`.case-walk`, `.trace`) are where understanding actually transfers, and a reader scanning back through a part is almost always hunting for one. Give the two of them a shared visual family, since they play the same role in different material. Terrain's concrete run is `table.placements`; it is a table by nature and takes the treatment of the accounting tables.

**The direction is settled:** two surfaces, recorded in `about.html` and in ARCHITECTURE.md §3. The page is the book. A note is *sunk* below it, because it is the site's judgment; a worked run is *raised* above it, because it is the book's machinery being operated. Typeface says the same thing a second time — serif for the book, sans for the site, mono for the machinery — and print says it a third time, in borders. Any change keeps the order of the three grounds in light, dark and print.

Replacing the direction is a decision for the owner, not a default to pick again. If it is ever reopened, the defaults this brief attracts are still the ones to avoid: cream `#F4F1EA` + high-contrast serif + terracotta `#D97757`; near-black with one acid accent; faux-broadsheet hairline rules.

---

## 13. Workflow

### Task A — Bootstrap (done)

The tree, the stylesheet, the templates and the site chrome were built on 2026-08-25. Nothing in this task runs again; ARCHITECTURE.md describes what exists and why.

### Task B — Read a book

Before step 1, read `ARCHITECTURE.md`, `LEARNINGS.md`, and the memory entry for the most recently written book, whichever date it carries — not merely the latest file in `memory/`.

1. **Establish the book.** Actual contents, chapter structure with page counts, edition, and the current standing of its claims, from sources ranked as in §10, noting which class each rests on. Use available tools. Do not write from vague recall — that is how invented particulars get in.
2. **Build the coverage plan.** Chapter list with page counts, dispositions, part boundaries and slugs, the kind of each part, and whether the order changes. **Show this and wait for approval before writing any parts.** Slugs are permanent once published, and the plan is the cheapest place to be wrong.
3. **Write the book index**: orientation, arc, how this was sourced, how to read this one, coverage table. Commit it, with `meta.json` at `"status": "draft"`.
4. **Write the parts**, in order, each complete before the next, so continuity is real rather than retrofitted. Build the kind's decomposition and concrete run *first* — joint map and case walk, ratchet and trace, or axes and placements. They are the spine, and prose written before them tends to describe conclusions. Commit each part when it is complete.
5. **Verification pass.** Every factual particular confirmed, and every identifier resolved rather than recalled (§10). Every trace executed before it is written and again against the finished page; every case walk and every contrast case checked against sources outside the book.
6. **Particulars pass.** Names, dates, numbers, studies, cases present. For each part, write down five things the particulars test would accept and the heading each sits under; a part that cannot supply five has failed. Every "several examples" is a defect.
7. **Separation pass.** Every sentence unambiguously transmission, apparatus or evaluation (§7). The book's own structure used wherever it has one; every constructed block owned in words; stray assessment moved into notes.
8. **Perturbation pass.** For each part, run its kind's test three times — three variations for a mechanism, three joint-removals for a claim, three unlisted items for terrain — and check the page answers them. Write down each perturbation and the heading under which the page answers it. Any it doesn't is a hole in the exposition; fix the page, don't add an exercise. The author of a page is the worst judge of this, because the author already knows the answers: where the session's rules permit a helper agent, hand one the finished page and nothing else, have it answer the perturbations, and grade what comes back.
9. **Write the afterword and glossary.**
10. **Build the pages**, fill `meta.json`, draw figures, regenerate `index.html`, cross-link related books both ways and record them in `related`.
11. **Verify** (§14): run the checker, measure each part's length and its `read` share, and do the browser pass.
12. Report: the coverage table, anything below `full` and why, what the readthrough was sourced from, unverified particulars, and where transmission is weakest. Put the same, with the records from steps 6 and 8, in the day's memory file, where the next session will find it.

### A book too long for one session

Most of the seed library is. The plan from step 2 fixes the number of parts and every slug, and from then on the repository is the hand-off:

- The book index and `meta.json` are committed first, as a draft (§12). Coverage rows for unwritten parts say `pending` (§5). The parts list names every planned part and links only the ones that exist; nothing links to a page that is not there.
- Parts are written in order and committed one at a time. A session stops at a part boundary, never inside a part.
- The glossary grows with each part instead of waiting for step 9, so that a later session uses the book's terms the way an earlier one did.
- A session that resumes reads, before writing anything: the book index, the glossary so far, the `carry` of every written part, and the whole of the last written part. `carry` is the hand-off, which is what it was always for.
- Steps 5–8 run on each part as it is written. Steps 9–12 run once, at the end, and only then does `status` become `"complete"`.
- A draft appears on the shelf marked as in progress (§12).

### Task C — Revise one part

Task B steps 4–11 scoped to one part. If boundaries move, update the coverage table and the neighbouring `where` and `carry` sections so continuity survives.

---

## 14. Definition of done

- [ ] Every chapter in the coverage table with a disposition (§5 says what counts as a chapter); anything below `full` has a stated reason; no row still `pending`.
- [ ] The book index says how the readthrough was sourced; `sourcing` and `edition` in `meta.json` agree with it.
- [ ] Caught-out and particulars tests pass on every part, with five particulars per part on record.
- [ ] Each part declares its kind and satisfies that kind's requirements.
- [ ] **Claim parts:** joint map — the book's own conditions where it states them — with conjunctive/disjunctive stated and the load-bearing joint named; at least one case walked joint by joint; a contrast case, the book's or owned as the page's, or its absence stated; support ledger including how cases were selected. Contrast test passes.
- [ ] **Mechanism parts:** ratchet, trace with real values, cost sheet, figure. Whiteboard and variation tests pass.
- [ ] **Terrain parts:** axes stated and justified before any item; every item placed on every axis; the trade-off across the axes stated. Placement test passes.
- [ ] Three perturbations per part on record, each with the heading under which the page answers it.
- [ ] Every trace executed, and every case walk and contrast case externally checked.
- [ ] No sentence of the form "the author discusses several examples."
- [ ] All six sections present, none empty; `read` is 85% or more of each part by word count, measured.
- [ ] Part lengths track the lengths of the chapters they cover.
- [ ] Prose-first; bullets only for genuinely enumerable content.
- [ ] Transmission, apparatus and evaluation distinguishable in every sentence; every constructed block owned in words; evaluation confined to notes and the afterword.
- [ ] Nothing invented; particulars verified; no identifier from recall; quotes short, exact, attributed, rare.
- [ ] Code reimplemented not transcribed; figures hand-authored; no paragraph-level tracking of the source.
- [ ] Whether the book is still required stated honestly on the index.
- [ ] `meta.json` accurate; `index.html` regenerated; cross-links both ways and recorded in `related`.
- [ ] `uv run tools/check.py` is green.
- [ ] Valid HTML, one `<h1>`, correct heading order, working pager and footnote round-trips.
- [ ] All internal links relative; nothing loads from the network.
- [ ] Renders at 360px, dark mode, JS disabled, offline, `file://`, and print.
- [ ] `.nojekyll` still at root.

---

## 15. Seed library

Kind mix and the particulars that must survive — a floor on specificity, not a table of contents. Nor a progress tracker: a book is done when its `meta.json` says `"complete"`, and the shelf is the list of what exists. Like the passages in §8, these notes are leads to establish from sources, not sources.

### Seeing Like a State — James C. Scott (1998) · *mostly claim*

Scott's own four elements, in his order — the administrative ordering of nature and society, a high-modernist ideology, an authoritarian state, a prostrate civil society — established early and referred to by number throughout; any finer cut is the page's and maps onto his. **Mechanism:** scientific forestry as an actual mechanism — the *Normalbaum*, the reduction of a forest to board-feet, the yield tables, and the second-rotation collapse, which is a ratchet whether or not Scott presents it as one. **Claims walked:** cadastral mapping against customary tenure; permanent surnames and where they came from; standard measurement displacing local units and why local units weren't stupid; Le Corbusier, the Plan Voisin, the Ville Radieuse; Brasília — Costa's plan, the *superquadras*, the abolished street corner, *brasilite*, and Núcleo Bandeirante growing up alongside; Soviet collectivisation; Tanzanian *ujamaa* — Nyerere, the campaign, its scale, its outcome. **Contrast cases are mandatory**, since without them the four elements look like a single undifferentiated force, and Scott sets up no control, so they are the page's and say so: the Netherlands, and any modern state that measures well. Jane Jacobs as counterweight, Chandigarh as comparison, Lenin's vanguard and Luxemburg's reply. **Terrain:** the closing chapters on *mētis* — the Greek framing, apprenticeship, why local knowledge resists codification — organised by what kind of knowledge resists what kind of capture.

### Operating Systems: Three Easy Pieces — Arpaci-Dusseau & Arpaci-Dusseau · *mostly mechanism*

*(The title is "Three Easy Pieces," not "3 Easy Steps." The authors distribute it free online; link there, and read it there — the text is in hand. It has many short chapters: group them into parts by movement, each chapter keeping its own coverage row.)* The three-pillar framing as a claim about what an OS *is*; the dialogues and crux boxes as a device worth transmitting. **Virtualisation:** limited direct execution and trap mechanics; context-switch steps; MLFQ with its starvation and gaming problems and the boost that patches them; lottery and stride. Address translation from base-and-bounds through segmentation to paging; free-space management; the page-table ratchet; TLBs and why they're structural; multi-level tables; swapping and replacement with the clock approximation. **Concurrency:** threads and the shared-stack problem; locks from test-and-set through ticket to two-phase; condition variables and why `while` not `if`; semaphores; the empirical bug study on atomicity versus order violations; deadlock's four conditions and which one each remedy attacks. **Persistence:** disk geometry and why seek dominates; RAID as terrain; files, directories, VSFS layout; FFS cylinder groups; journalling and its ordering constraints; LFS and the garbage-collection problem it creates; SSDs and the FTL; NFS statelessness and AFS caching.

### Designing Data-Intensive Applications — Martin Kleppmann (2017) · *mechanism + terrain*

Reliability, scalability, maintainability; the Twitter fan-out example; percentiles as the honest latency metric. Data models as terrain. Storage engines as a ratchet: log, hash index, SSTable, LSM, with B-trees as the other branch and write-amplification arithmetic done properly. Column storage. Encoding and the compatibility problem that motivates it. Replication topologies as terrain; read-your-writes, monotonic reads, quorums, LWW, version vectors. Partitioning, secondary indexes, rebalancing. Transactions: what ACID promises, then isolation levels as terrain organised by anomaly permitted — read committed, snapshot isolation and MVCC, lost updates, write skew, phantoms — then the three routes to serializability. Unreliable clocks and process pauses. Linearizability, causality, total order broadcast, 2PC, consensus, ZooKeeper. MapReduce and dataflow engines; logs versus messaging, CDC, event sourcing, windows, stream joins; unbundling the database, and the ethics chapter.

### Surfing Uncertainty — Andy Clark (2016) · *claim + mechanism*

The thesis that perception is inference, with its joints mapped and its load-bearing one named. The machinery as a ratchet: generative models, error as the ascending signal, hierarchy, precision as gain (§8). Binocular rivalry and the hollow-face illusion. Motor control recast as active inference, collapsing perception and action into one operation. The dark-room problem and Clark's answer. The clinical chapters as terrain — autism, positive symptoms, placebo — organised by which parameter is disturbed. The connection back to extended mind. And what "surfing" is meant to convey about a brain that never lands.

### The Sciences of the Artificial — Herbert A. Simon (1969; 3rd ed. 1996) · *claim + mechanism*

The artefact as interface between inner and outer environment, and what that licenses. The ant on the beach. Bounded rationality and satisficing in Simon's own terms — claims about search under cost, not "people are irrational." The chess and problem-solving material. Hora and Tempus with the actual arithmetic, and near-decomposability as the general result — the most exportable mechanism in the book, and one that deserves a full ratchet and trace. The empty-world hypothesis. Memory, chunks, and the limits of the human processor. The argument that professional schools abandoned design, and the curriculum Simon proposed to put it back.

---

## 16. Working in this repository

The bootstrap is done and the shelf is no longer empty, so there is no first task. What to work on comes from whoever is asking.

- **Before changing anything**, read `README.md`, `ARCHITECTURE.md` and `LEARNINGS.md`.
- **The checker** is `uv run tools/check.py`; README.md lists what it checks. It verifies structure and says nothing about whether a page is any good. It is not a build step: it reads and never writes. After changing it, run its mutation tests, `uv run tools/test_check.py`.
- **The theme tests** are `uv run tools/test_theme.py`, run after touching `assets/theme.js`, the dark tokens or the site header. README.md has the one-time browser install.
- **The shelf** (`index.html`) is regenerated by hand from the `meta.json` files whenever one of them changes. There is deliberately no generator (ARCHITECTURE.md §2).
- **What the tooling cannot see** is everything in §13 steps 5–8. Those passes are done by reading and by executing, and each leaves a record.
- **When this brief changes**, the templates, the checker and the published books are brought into line in the same change, or the gaps are listed in that day's memory file under a heading that says so. A requirement that exists only in this file is one nobody is meeting.