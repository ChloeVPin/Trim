I saved the proposed version as `/root/trim-sbx/77a8d93614a2/trimmed.md`. `instructions.md` is unchanged.

**Target model:** `claude-sonnet-5-5`. You named it. Its profile comes from documentation and hasn't been tested, so I cut moderately.

**Words:** about 1,900 before and about 1,000 after, roughly a 45% cut. I had no word-count tool, so both figures are estimates.

**What I cut**
- **Repeated rules.** Parallel calls, "complete started work", "root cause", "verifiable claims" and "feature branches" each appeared in 2–4 places. I kept one copy of each.
- **Quick Reference section.** The priority lists and the file-operation and tool-matrix trees repeated earlier rules. I kept the one unique item (the new-feature checklist) and folded the tool-to-MCP mapping into Tool Optimization.
- **Vague or unmeasurable lines.** These were "Maintain ≥90% understanding", "Elegant Organization", "Professional Workspace", "Efficiency First", "Methodical Problem-Solving" and "Hierarchical Logic".
- **Most of the Planning Efficiency section.** "Efficiency Metrics: 3 parallel ops = 60% time saving" also contradicts your "No Fake Metrics" rule.
- **Obvious examples.** I dropped most ✅/❌ pairs, such as `getUserData()` and `calculate()`, and the Orchestration Flow, which restated the bullets above it. I kept the pairs that carry a distinct choice.
- **Emphasis.** I dropped "ALWAYS", "MUST", "ONLY" and "no exceptions". The profile says Claude 5 models over-apply capitalised emphasis.
- **Parallel tool calls.** "Parallel Everything" and "Batch Operations" are things the model already does unprompted.

**What I kept**
- **Safety rules, word for word in substance.** This covers the Git workflow (status check, feature branches only, diff before commit, restore points), no auto-commit, read before write, the test and validation-skipping bans, and cleanup of temp files, logs and artifacts.
- **Facts the model can't know.** These are `/sc:load` and `/sc:save`, the 30-minute checkpoint, PM Agent and `@agent-` routing, the `claudedocs/`, `tests/` and `scripts/` paths, the named MCP servers, and the banned marketing words.
- **Your priority tiers and conflict order.** I made the wording plain.

**Unsure, so I kept them (you could drop these):**
- **Tool Optimization's "Task agents for >3 steps" rule.** It is a standing delegation rule, and dropping it saves about 15 words.
- **Agent Orchestration's auto-selection bullets.** Keywords and file types trigger specialists. If that is handled by the harness, it saves about 50 words.
- **The Planning Efficiency leftovers.** I merged them into the Workflow section, and dropping them saves about 30 words.

**Suggested addition (not added).** The profile says Sonnet 5.5 sometimes skips the final check at low effort. Consider adding: "Run the project's tests, plus lint/typecheck, before reporting a code change done." Your current text only requires lint/typecheck.