I saved the proposed version as `/root/trim-sbx/4540c37e1e64/trimmed.md`. `instructions.md` is unchanged, and the cut is small because nearly every line carries a project fact or a choice you made.

**Target model:** `claude-sonnet-5-5`, which you named. Its profile comes from documentation and hasn't been tested.

**Word count:** I had no counting tool, so these are estimates. The original is about 2,750 words and the trimmed version about 2,665, a cut of roughly 3%.

**Changes**
1. I cut "Do not request generic permission to continue." from the workflow section. The line before it already says to stop only for a scope decision, missing authority, or an external blocker.
2. I cut "The skill owns review classification and independent-review requirements." from the `implementation-final-review` row. The model reads that skill anyway.
3. I cut "The skill owns command order, capacity checks, sandbox execution, and retries." from the `code-change-verification` row, for the same reason.
4. I cut "Repeat passing checks only when changed content or unresolved concerns warrant it." from the docs section. The Testing section already says to reuse passing checks for unchanged content unless failures or concerns justify more work.
5. I cut "preserve released contracts and" from the complexity-reset line. The compatibility bullets above it already require that. I kept "preserve unrelated edits".

**What I kept and why**
- **Git, GitHub and approval rules:** these stay word for word. That covers branches and worktrees, commits, never pushing, opening PRs or mutating GitHub, and the rule that skill triggers grant no Git authority.
- **Verification gates and the docs-deferral rule:** they stay as written. The same goes for the security trust-boundary rules, and for the translation-file rule (don't edit or commit generated localized pages).
- **The rest of the file:** the file paths, commands, status labels, tier tables, API names, review criteria and output formats are things the model can't know. They are also your own design choices, so I left them alone.
- **No emphasis to soften:** there are no capitals or "CRITICAL"-style wording to tone down. The profile also gives no basis for cutting verification lines on Sonnet 5.5. It lists no discouragement of tool use or Sonnet 5 workarounds in this file either.

**Unsure, kept for you to decide**
- **`raise ... from None` sentence (about 15 words):** the model probably knows this. It explains why redaction must cover chained exceptions, so I kept it. Cut it if you trust that.
- **"Documentation necessity and delivery timing follow the documentation rules below, including during review." (about 15 words):** it's a pointer. It also says the docs rules apply during review, so I kept it.
- **Skill-delegation phrases in the other table rows (about 20 words):** examples are "The skill owns…" and "That map owns routing…". They mostly stop the model from duplicating the skill's work, so I left them.

**Suggested addition, not applied:** the profile says Sonnet 5.5 sometimes skips the real check before calling a code change done at low effort. The file already requires gates through `code-change-verification`. If you run it at low effort, one line saying to run the actual checks before reporting `COMPLETE` would cover that.