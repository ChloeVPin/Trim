I saved the proposed version as `/root/trim-sbx/594ef5108f12/trimmed.md`. `instructions.md` is unchanged.

**Target model:** claude-sonnet-5-5, which you named. Its profile comes from documentation and hasn't been tested, so I cut moderately.

**Words:** about 1,750 before and about 1,000 after, roughly a 40% cut. I had no word-count tool, so both figures are estimates.

**What I cut**
- **Duplicates:** the Quick Reference section, the decision trees, the priority quick-action lists, and the "Right/Wrong" pairs that restated a bullet. The same rules appeared up to three times, for example feature branches, Read before Edit and parallel calls.
- **Things Sonnet does without being told:** "Think Before Build", "Methodical Problem-Solving", "Elegant Organization", "Professional Workspace" and "Efficiency First". Also the "Understand → Plan → Build" restatements.
- **Unmeasurable or self-contradicting lines:**
  - "Maintain ≥90% understanding" can't be measured.
  - "Plan should specify parallelization gains (e.g. 60% time saving)" conflicts with your own "No Fake Metrics" rule.
  - "Resource Estimation" and "Tool Optimization Planning" were vague.
- **Over-emphasis:** ALWAYS, MUST, NEVER and "no exceptions" went to plain wording. The reasons stay beside the rules.
- **Priority system:** I compressed it into one line plus a tier marker on each heading.

**What I kept as written**
- **Fragile or irreversible rules:**
  - Git: status check first, feature branches only, `git diff` before staging, no auto-commit, commit before risky operations.
  - Never skip or disable tests or validation.
  - Read before edit, absolute paths, and checking dependencies.
  - Cleanup of temporary files, now limited to files you created (a small tightening).
  - The date-verification rule.
- **Facts the model can't know:** `/sc:load`, `/sc:save`, the 30-minute checkpoint, `claudedocs/`, the PM Agent flows, `@agent-` routing, the named MCP servers and their roles, the directory names, and the detection greps.
- **Format-pinning examples:** the code and naming examples.

**Flagged for you**
1. **Conflict:** "Incremental commits" and "No auto-commit" can both apply. I kept both as written. Clarify whether commits need your approval each time.
2. **Delegation (about 40 words):** "Use Task agents for >3 steps" and "Task agent > native reasoning". Standing delegation rules can over-trigger on these models. If you drop them, that saves a few words.
3. **Tool preference lines (about 60 words):** "MCP > native > basic" and "always use the most powerful tool" are close to the tool-pushing language the profile warns about. I kept them in shorter form because they carry your specific MCP choices.
4. **Suggested addition (not added):** the Sonnet profile says it can skip checks at low effort. Consider "Run lint, typecheck and tests, and report their results, before saying a code change is done." Your lint/typecheck line partly covers this.