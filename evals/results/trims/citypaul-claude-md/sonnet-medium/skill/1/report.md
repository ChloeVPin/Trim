I saved the proposed version as `/root/trim-sbx/07b777d7f2f6/trimmed.md`. `instructions.md` is unchanged.

**1. Target model:** `claude-sonnet-5-5`, as you named it. Its profile comes from documentation and hasn't been tested, so I cut conservatively.

**2. Words:** I had no word-count tool, so these figures are estimates. The original is about 3,500 words and the trimmed version is about 2,700, roughly 22% shorter. Nearly all of that comes from cutting the header and repeated sections. I kept the skill-routing lines almost untouched.

**3. Changes and reasons**
- **Header block (lines 3–13) cut.** This covered the version history, the "~160 lines" claim (the file is 208 lines), the architecture notes, the skill list and the external-skill source links. None of it changes what the model does. The skill list duplicated the routing lines below, and the routing lines are what trigger loading. I replaced the block with one line.
- **Repeated TDD statements merged.** The TDD rule appeared in Core Philosophy, Quick Reference, Testing, Working with Claude and the Summary. I kept the full statement once, plus the Workflow section.
- **Repeated sections merged.** I merged Key Principles with Preferred Tools. I dropped the "Quick reference" restatements of the principle in Testing and TypeScript, and the repeated `tdd`, `refactoring` and `testing` pointers.
- **Overlapping routing lines merged.** The two `grill-me` lines became one. The two `find-gaps` lines became one that keeps the "write answers back to the source of truth" detail.
- **Generic style advice cut.** I cut "pure functions wherever possible", "early returns or composition", "array methods or loops by clarity", "options object" and "Think deeply". Sonnet does these unprompted.
- **Emphasis made plain.** "NON-NEGOTIABLE", "ALWAYS", "MINIMUM", "ONLY" and the Core Philosophy shouting are now plain wording. Sonnet follows wording closely, so capitals make it over-apply rules.
- **Smaller cuts.**
  - "Assess refactoring after every green" is folded into the REFACTOR step.
  - "Always try `agent-browser` first" repeated the line before it.
  - The Resources links and the Summary paragraph are gone, except for the "simplicity over cleverness" line.

**4. Kept as written**
- The commit-approval rule ("Wait for commit approval before every commit").
- The `/setup` authorization limits, the hooks authorization limit, and the rule on when CLAUDE.md may be updated.
- The artifact-boundary and plan-only guardrails, and the "3–4 tool calls" number.
- The `N/A` evidence rules, the phase-of-work definition, the pre-PR mutation gate, and the `xstate`, `react-performance` and `evaluate-existing-solutions` rules. These are author choices and project facts.
- The `agent-browser` commands.

**Flagged as unsure**
- **Removed skill list:** `test-design-reviewer` and `diagrams` appeared only in that list. If you want them referenced, add one routing line each. Restoring the whole list adds about 120 words.
- **Removed source links:** if you want the external-skill provenance, restoring it adds about 100 words.
- **Resources links:** removing them cost nothing in behavior, but the `fp-ts` link may have been a hint toward that library. Say so if it was.

**Suggested addition, not applied:** the profile says Sonnet 5.5 sometimes skips verification at low effort. Consider adding "Run a real check (tests, typecheck) before reporting a code change done." The TDD rules only partly cover this.