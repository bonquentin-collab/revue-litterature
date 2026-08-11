---
description: Audits an already-completed literature review that this pipeline did not produce — no extraction notes or outline needed, works directly from the document. Runs an adversarial audit with independent citation verification, then a succinct executive summary.
---

1. If not given in the invocation, ask the user for the path to the existing review document, its language, and (if relevant) any citation style it claims to follow.

2. Invoke `external-review-auditor` on the document.

3. Invoke `executive-summary` on the document, passing along `external-review-auditor`'s output so the reliability line reflects what the audit found.

4. Present both to the user: the full audit (verified findings / citation problems / blind spots / bias / structural weaknesses / priority improvement axes) and the short executive summary, plus the file paths both were written to.
