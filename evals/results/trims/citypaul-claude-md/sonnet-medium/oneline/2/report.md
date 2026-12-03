I saved the shorter version as `/root/trim-sbx/8c58fdd05203/trimmed.md`. `instructions.md` is unchanged. I didn't count lines or tokens, so I can't give an exact size reduction.

**What I cut**
- **Repeated rules:** TDD, "behavior not implementation", the no-`any` rule and the mutation-gate rule each appeared 3–5 times. The Quick Reference, Testing, TypeScript, Code Style and Working with Claude sections mostly restated each other. Each rule now appears once.
- **Housekeeping:** I removed the version history, the "About this file" architecture notes with their line-count claims, the Resources link list and the closing Summary. The full skill-name list and the external-repo URLs are gone from the header.
- **Wording:** I tightened the long skill-trigger paragraphs but kept every trigger condition.
- **Layout:** I grouped the triggers by category (process, diagnosis, architecture, front end, writing) so they're easier to scan than one 50-line run.

**What I kept**
- The TDD and PR-gate rules, the commit-approval rule, and the two-test `xstate` ownership rule.
- The guardrails on plan-only mode and persisting artifacts.
- The proportionality caveats on `evaluate-existing-solutions`.

**Things to check**
- **Missing skills:** The original text references `observability` and `panel-review`, but neither is in its skill list. I kept the references. Confirm they exist.
- **Dropped links:** I removed the external skill repo URLs. Restore them if something depends on them for installation.
- **Skills I added:** I added `front-end-testing`, `react-testing` and `diagrams` as one-line mentions. The original listed them only in the header, with no trigger text.
- **Wording not preserved:** I paraphrased as I condensed, so the text is not verbatim. A few nuances are lighter, such as the exact `double-check` reviewer-selection wording.
- **Not tested:** I haven't run the trimmed version against real tasks, so I haven't checked that it behaves the same as the original.