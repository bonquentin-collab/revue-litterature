# Literature Review — Claude Code multi-agent pipeline

A domain-agnostic pipeline for producing the highest-quality literature review Claude Code can reasonably produce on a given topic — history, economics, policy, law, whatever you point it at. Same design philosophy as the historical-briefing project: separate finding, judging, extracting, writing, and checking into distinct agents so no single step can quietly cut corners on the ones before it.

## Architecture

```
.claude/
  agents/
    literature-search.md    → wide net across academic/policy sources, multiple rounds + snowball sampling
    relevance-triage.md     → screens and ranks candidates (separate from search, on purpose)
    deep-extraction.md      → structured, source-grounded notes per included source (run in parallel, at most 5 at a time)
    structure-architect.md  → derives the hierarchical outline from the notes, before any prose is written
    thematic-synthesis.md   → writes the actual review, following that outline
    literature-critique.md  → adversarial QA: checks the draft against the notes, hunts for cherry-picking
    citation-verifier.md    → confirms every citation actually exists, keeps a cross-review cache
    formatting-output.md    → assembles the final document, applies corrections, compiles the bibliography
    executive-summary.md    → short, leadership-facing summary of the substantive core; final step of both pipelines
    external-review-auditor.md → adversarial audit of an already-completed review this pipeline didn't produce (no notes/outline needed); used by /critique-review
  commands/
    literature-review.md    → orchestrates the full sequence, including one correction loop
    critique-review.md      → audits a review you already have, then summarizes it — no pipeline run required
  data/
    verified-sources.json   → persistent citation cache, shared across all reviews you run
review/
  notes/                    → one structured extraction note per source
  literature-review-draft.md
  literature-review-final.md
  executive-summary.md
```

## What "highest possible quality" means in this design

- **Search and judgment are separate agents.** A single agent that both finds sources and decides which ones matter tends to keep whatever it found. Splitting them applies real selection pressure.
- **Structure and prose are separate agents.** `structure-architect` derives the outline bottom-up from the actual notes before `thematic-synthesis` writes a single sentence — discovering the right organization for a disparate set of sources and writing compelling academic prose are different skills, and conflating them tends to produce reviews organized around whatever theme happened to come up first while drafting, rather than the structure the corpus actually supports.
- **Every claim in the final review must trace back to a specific extraction note**, and every note must trace back to text actually fetched — not filled in from the model's general background knowledge. `literature-critique` exists specifically to catch violations of this.
- **Citations are verified against real registries** (CrossRef, DOIs, publisher/repository pages), not just re-asserted by the writing agent. Fabricated or misattributed references are the single most damaging failure mode for an LLM-produced review, and the most preventable one.
- **The pipeline actively searches for dissenting positions**, not only the mainstream framing — `literature-search`'s instructions require this explicitly, and `relevance-triage` checks viewpoint diversity in the resulting set.
- **One correction loop is built in**: if `literature-critique` finds real problems, `thematic-synthesis` gets one chance to fix them before the pipeline moves on — this stops short of an infinite loop, but doesn't let a flagged draft ship unchanged either.
- **The citation cache compounds in value** the more you use this on related topics (e.g. comparing the same policy question across several countries) — sources verified once don't need re-verifying every time.
- **Every review ends with a short, standalone executive summary** — `executive-summary` compresses length, not epistemic status: what's confirmed stays confirmed, what's contested stays flagged as such, just without the supporting detail. Built for a reader (e.g. leadership) who won't read the full document.

## Auditing a review you already have

`/literature-review` produces a review from scratch and can critique its own draft because `literature-critique` has the extraction notes and outline to check it against. If you instead already have a finished literature review — written by hand, by another tool, or by a past run of this pipeline you no longer have the intermediate files for — there's nothing to compare it to, so a different agent is needed.

Type `/critique-review` and give it the document path. It runs `external-review-auditor` (same adversarial mandate as `literature-critique`, but verifies claims and citations itself via web search instead of checking against pre-existing notes, and actively searches for what the review left out) followed by `executive-summary`, and writes both alongside the source document.

## Installation

1. Copy the `.claude/` folder to the root of the project where you want to use this, alongside (or instead of) the historical-briefing one — they don't conflict, agent names are distinct.
2. Run Claude Code in that folder.
3. Type `/literature-review` and give it a topic, or just type `/literature-review` alone and answer the scoping questions it asks first. To critique a review you already have instead of running the full pipeline, use `/critique-review <path>`.

## Notes

- Default output language is French; tell it explicitly if you want English or another language for a given review.
- Default citation style is APA; specify another (Chicago, Harvard, etc.) at invocation if you need one.
- `deep-extraction` and `citation-verifier` deliberately avoid quoting sources at length — paraphrase only, short phrases at most — both for citation integrity and to stay well clear of copyright issues if a review is ever shared externally.
- Like the historical-briefing critic, `literature-critique`, `citation-verifier`, and `external-review-auditor` are themselves LLM-based and web-search-backed — a serious vigilance layer, not an infallible one. Treat unresolved flags in the final output as things worth a human look, not settled either way.
- `external-review-auditor` works with a fraction of the research budget the original review had (it's auditing, not re-researching from scratch) — treat its "worth checking" flags accordingly, distinctly from its confirmed findings.

## Hooks and evals

- `.claude/hooks/` — before any write, refuse content that looks like a credential; after any edit, refuse a `.json` file that no longer parses (this protects the `verified-sources.json` cache, which every later review relies on).
- `evals/` and `/run-evals` — a few cases with a known correct outcome (an invented citation, a wrong year, planted overclaims in a draft, the scoping stop). Run `/run-evals before …` and `/run-evals after …` around any change to an agent, a command or a model, and keep the change only if the score holds.
