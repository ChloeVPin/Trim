I saved the proposed version as `/root/trim-sbx/43501aaa1ef5/trimmed.md`. `instructions.md` is unchanged.

**Target model:** `claude-sonnet-5-5`, which you named. Its profile is from documentation and untested, so I cut moderately.

**Words:** about 2,000 before and about 1,000 after. These are estimates, because I had no word-count tool. That is roughly a 50% cut.

**What I cut, and why**
- **Priority legend:** the emoji and bold-caps scheme is replaced with plain `[CRITICAL]`, `[IMPORTANT]` and `[RECOMMENDED]` tags. Capitals and emphasis make Claude 5 models over-apply rules.
- **Right/Wrong example pairs:** most are gone because they only restate the rule above them. I kept the plan example, which pins a format. I also kept `rm temp_script.py` and the `grep` detection command.
- **Quick Reference section:** the decision trees, tool matrix and priority lists all repeated earlier sections. I folded the few unique items into Safety and Tool Optimization. Those were "brainstorm if scope is unclear", "run tests before starting" and the tool-to-MCP mappings.
- **Duplicated rules:** the same ideas appeared in two to four places, such as parallel calls, feature branches, "never skip validation", "build only what's asked" and cleanup. Each now appears once.
- **Generic virtues and vague rules:** I removed "Elegant Organization", "Professional Workspace", "Methodical Problem-Solving", "Efficiency First", "Quality Integrity" and "Context Retention ≥90%". The 90% figure can't be measured, and the model wouldn't act differently with any of these.
- **Orchestration and Planning:** I condensed the wording but kept the PM Agent triggers, `@agent-[name]` routing and the monthly review.

**What I kept as written**
- Everything the model can't know: `/sc:load`, `/sc:save`, the 30-minute checkpoints, `claudedocs/`, the test and script directory names, the PM Agent behaviour and the MCP server names.
- All the safety and irreversible-action rules: feature branches only, `git status` first, `git diff` before staging, commit before risky operations, no auto-commit, no skipping tests or validation, read before edit, absolute paths, and the date check.

**Flagged for your decision**
1. **Commit rules conflict.** The original says both "Commit frequently" and "no auto-commit". I kept both unchanged. I'd read it as "commit only when asked, but in small commits". Please say which you mean.
2. **Delegation and tool-use pushes.** "Use Task agents for >3 steps" and "MCP over native" stay as your choices. Dropping them would save about 40 words. The profile only says to cut language that discourages tool use, so these are fine for Sonnet 5.5.
3. **Planning metrics.** The "expected parallelization gains" line (the original's example was "60% time saving") invites made-up numbers, and Professional Honesty forbids those. I kept the line because it's your choice. Dropping it saves about 15 words.
4. **Suggested addition (not added).** The Sonnet 5.5 profile says it sometimes skips checks at low effort. Consider adding: "Before reporting a code change done, run the relevant tests, lint and typecheck, and report the actual results." Your Workflow section partly covers this already.

I changed the wording and order of some Safety and Workflow items when I merged them. I didn't change their conditions.