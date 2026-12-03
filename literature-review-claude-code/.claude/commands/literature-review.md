---
description: Runs a full literature review pipeline on a topic — wide search, triage, deep extraction, thematic synthesis, adversarial critique, citation verification, final formatting, executive summary.
---

Orchestrate the sequence below. Do not skip the scoping step — a full pipeline run burns significant search budget, so scope it correctly before running the rest.

1. If the topic, research question, and any constraints (date range, discipline, output language, target length, citation style) were not already given clearly in the invocation, ask the user for them before proceeding. Default output language is French unless the user specifies otherwise.

2. Invoke `literature-search` with the scoped topic.

3. Invoke `relevance-triage` on the candidates. If it returns a non-trivial GAPS list, re-invoke `literature-search` with those specific angles before continuing.

4. Invoke `deep-extraction` on every INCLUDEd source **in parallel**: each source is independent, so extracting them one after the other only adds latency. Give each invocation one source (or a batch of at most 3 short sources), and run **at most 5 invocations at a time**; launch the next batch when one finishes. If more than 40 sources were INCLUDEd, stop and ask the user whether to tighten the triage before spending the extraction budget.

5. Invoke `structure-architect` to produce `review/outline.md` from the notes.

6. Invoke `thematic-synthesis`, which writes prose following that outline.

7. Invoke `literature-critique` on the draft. Two possible outcomes:
   - It flags content problems (unsupported claims, cherry-picking, missing counter-evidence) → re-invoke `thematic-synthesis` with the critique attached, then re-run `literature-critique` once more.
   - It flags the outline itself as the root problem → re-invoke `structure-architect` with the critique attached, then `thematic-synthesis` again on the revised outline, then `literature-critique` once more.
   Cap at one correction loop total (content or structural, not both) to avoid an infinite cycle — if issues remain after that, surface them to the user directly instead of looping again.

8. Invoke `citation-verifier`.

9. Invoke `formatting-output`.

10. Invoke `executive-summary` on `review/literature-review-final.md`, passing `literature-critique`'s last set of notes along if the correction loop didn't fully resolve them, so its one-line reliability note reflects that.

11. Present the final document to the user, together with the executive summary, and separately surface: any unverified citations, and `literature-critique`'s last set of notes if the correction loop didn't fully resolve them.
