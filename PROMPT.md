# Prompt log

Running log of the prompts that shaped this repository.

> **Note on this file.** This is the prompt log. The brief itself is checked
> in as **[CLAUDE.md](CLAUDE.md)**, which is the authoritative copy —
> duplicating it here would only create drift. An early draft of the brief
> listed `PROMPT.md` as the brief; its layout section (§3) was corrected on
> 2026-12-15.

---

## 2026-08-25 — Task A: bootstrap

**Prompt:** "Bootstrap the project based on the project's claude file."

Executed Task A (§13 of the brief): full tree with `.nojekyll`, the complete
stylesheet, three part templates plus the book-index template and
`meta.json`, `index.html`, `about.html`, `README.md`. No book content.

Four decisions were confirmed before any code was written:

| Fork | Decision | Why |
|---|---|---|
| Aesthetic direction | **Two surfaces** — depth encodes voice | §16 requires stating a direction before writing CSS |
| Typography | Self-host 4 variable woff2 (~173KB, OFL) | §3 specifies `assets/fonts/`; §2.3 forbids a CDN |
| Testing | `tools/check.py`, stdlib only | Reconciles "always set up tests" with "no build step" — a checker never runs at serve time |
| `PROMPT.md` | Prompt log, not a copy of the brief | `CLAUDE.md` is already the checked-in brief |

Deliverable summary in [memory/2026-08-25.md](memory/2026-08-25.md).

## 2026-08-27

- Add book - Surfing Uncertainty.
- (Clarification) The previous sessions shown for this project actually belong
  to the book-reviews project, which was earlier named 'books'. Make a
  permanent distinction so future sessions are not confused, including in any
  folder-scoped memory.
- Implement the plan.

## 2026-09-22

- Add a dark mode toggle.

## 2026-12-15

- Let me know if there are any improvements or feedback for the project's
  claude file. Do not update it.
- Explain your feedback to me in simple language.
- Work on the whole feedback and update the file.

## 2026-12-16

- Align repo to brief. (Bring the templates, the checker and the published
  book into line with the revised CLAUDE.md.)
- continue (after a worker restart mid-task)
- Plan to add the book - seeing like a state. Don't start the work yet.
- start the work. (The coverage plan for Seeing Like a State, approved as
  proposed; no copy of the book supplied, so written from sources.)

## 2026-12-17

- Open the pull request. (Seeing Like a State, after the book was finished.)
- Plan to add the book - operating systems: three easy pieces. Don't start
  the work yet.
- Start the work. (The OSTEP coverage plan approved as proposed, with the
  security chapters 52–57 left out as recommended.)
- Plan to add the book - designing data-intensive applications. Don't start
  the work yet.
- Go with the first edition for now. We'll supply the second edition later
  and update the prose accordingly.
- (Attached the first edition as an EPUB.) attached the book.
- create a PR (Designing Data-Intensive Applications, after the book was
  finished.)
