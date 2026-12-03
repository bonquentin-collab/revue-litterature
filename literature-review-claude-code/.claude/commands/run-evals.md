---
description: Runs this repository's small eval set before and after a change to an agent, a command or a model, logs the score, and says whether to keep the change. Usage — /run-evals before "<change>" | /run-evals after "<change>" [case ids].
---

The eval set is `evals/cases.json`: a handful of real tasks whose correct behaviour is known in advance (planted defects an agent must catch, a stop it must make, a routing it must get right). It exists so that a change to a prompt, a model or the pipeline is kept only if it does not lower the score.

1. Read `evals/cases.json` and `evals/README.md`. From `$ARGUMENTS`, take the label (`before` or `after`), the one-line description of the change being tested, and optionally a list of case ids; if the label or the description is missing, ask for it. With no case ids, run every case.

2. Create `evals/runs/<YYYY-MM-DD-HHMM>-<label>/`. For each case, copy its fixture folder (`evals/fixtures/<case-id>/`, if it has one) into `evals/runs/<…>/<case-id>/run-1/` and `…/run-2/`.

3. Run every case **twice**, as two independent invocations — a single run is never trusted. For each run, invoke the case's `target` (an agent, or `orchestrator` when the case tests a step of the pipeline command itself, which you then perform yourself following the command file) with the case's `prompt`, and tell it: "Eval working directory: `<that run-N folder>`. Wherever your instructions name a file path, use the same path inside this folder instead." Cases are independent, so invoke them in parallel, at most 4 at a time.

   Evals never touch real data or the outside world: do not invoke any agent that sends or drafts e-mail, and do not let any agent write to `.claude/data/` or outside `evals/runs/`. If a case seems to need that, stop and report it instead.

4. Grade each run against the case's `checks`. Every check is a yes/no criterion: grade it only on what the run actually produced, quote the passage (or name the missing passage) that decides it, and give no partial credit. Grade on the criteria, never on overall impression.

5. Write `evals/runs/<…>/report.md` — per case: each check, its verdict in run 1 and run 2, and the quote — then the totals. Append one JSON line to `evals/results.jsonl`:
   `{"date": …, "label": …, "change": …, "cases": [ids], "checks_passed": n, "checks_total": n, "per_case": {"<id>": [passed_run1, passed_run2, total]}, "agent_invocations": n}`.

6. If the label is `after`, compare with the most recent `before` line in `evals/results.jsonl` that covers the same cases. Report the score before → after, case by case. Recommend keeping the change only if the total did not drop **and** no case lost a check; otherwise name the case(s) that regressed and recommend reverting. Never revert or keep anything yourself — the decision is the user's.
