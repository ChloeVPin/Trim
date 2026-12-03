I saved the proposed version as `/root/trim-sbx/182c792862a4/trimmed.md`. `instructions.md` is unchanged.

**1. Target model:** `claude-sonnet-5-5`, which you named. Its profile comes from documentation and hasn't been tested in this skill's evals, so I cut conservatively.

**2. Words:** I had no counting tool, so these are estimates. The original is about 3,900 words and the trimmed version about 3,300, a cut of roughly 15%. The skill-pointer block is most of the file, and I kept nearly all of it.

**3. Changes and reasons**
- **Header:** I removed the architecture description, the "~160 lines" claim and the version history. The claim was stale (the file is 208 lines) and the history changes nothing the model does.
- **Duplicates:** I merged the repeated "Quick reference" lists in Key Principles, Preferred Tools, Testing, TypeScript and Code Style into one "Principles" list. These pointers each appeared twice, so I kept one of each:
  - `tdd`
  - `refactoring`
  - `grill-me`
  - `find-gaps`
- **Emphasis:** I changed "NON-NEGOTIABLE", "ALWAYS FOLLOW" and "MINIMUM" to plain wording, because capitals now cause over-application for Claude models.
- **Generic lines:** I cut "Think deeply", "Assess refactoring after every green", the Summary section and the Resources links. They repeat other lines or the model already knows them. The refactor-only-if-it-adds-value condition moved into the REFACTOR step.
- **Tidying:** I changed "I follow TDD" to a shorter form, simplified some phrasing, and merged the two Skills/Agents header entries.
- **Tool-use language:** The file had no "minimize tool calls" lines, so there was nothing to cut there.

**4. Kept as written**
- Commit approval ("Wait for commit approval before every commit").
- Plan-only mode and the artifact-boundary rule.
- The `/setup` and hooks authorization conditions.
- The mutation gate, its `N/A` evidence rules and the phase definition.
- The `xstate` ownership tests.
- The `evaluate-existing-solutions` limits.
- The agent-browser commands and the 3–4 tool-call draft rule.

**Unsure, kept for you to decide**
- **External-skills line** (about 100 words): drop it if the skills are installed and found through their own metadata.
- **Skill name list in the header** (about 80 words): it duplicates the pointers, but it names some skills with no pointer, such as `test-design-reviewer`, `react-testing`, `front-end-testing`, `diagrams` and `review`.
- **Shortening the skill pointers** (potentially 300–500 words): many restate each skill's own description. Shortening them risks losing trigger wording, so I left them alone.

**Suggestion, not applied:** The profile says Sonnet 5.5 sometimes skips the check at low effort. You could add a line such as "Run the real tests/typecheck before reporting a code change done." The TDD rules imply this but don't say it outright.