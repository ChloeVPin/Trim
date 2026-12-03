I saved the proposed version as `/root/trim-sbx/fecfff8aaae5/trimmed.md`. I didn't touch `instructions.md`. I haven't measured the size of `trimmed.md`, but I removed about 30 lines of text. Most of the routing paragraphs are still long, so the saving is modest.

**Audit findings in `instructions.md`**
- **Repetition:** the same rules appear two or three times. The TDD rule, mutation gate, and "load `tdd`/`refactoring`" pointers each recur in Core Philosophy, Quick Reference, Workflow, and Working with Claude. The same is true of the TypeScript and style rules, which appear in both a "Key Principles" list and their own sections.
- **Header and version history:** the "About this file" block, the version history, and the long skill and external-source list are metadata. They don't change behavior, and the skill list was already duplicated by the routing paragraphs.
- **Resources section:** the generic links (TypeScript Handbook, fp-ts and similar) don't affect behavior.
- **Skill routing:** about 60 lines of dense one-paragraph "For X, load Y" entries were mixed into the Development Workflow section.
- **Dangling references:** the file names `observability`, `panel-review` and `clarity`, which the header skill list omits. The header lists `diagrams`, which no routing line uses. It also still says "~160 lines", but the file is 209.

**What I changed in `trimmed.md`**
- **Merged and dropped:** I merged the duplicated principle lists into one Principles section. I dropped the header metadata, version history, and generic links.
- **Routing:** I regrouped the routing into a Skill Routing section with Process and planning, Diagnosis, Architecture and design, Front end, and Writing and skills subsections. Each entry now has one trigger and one skill.
- **Added:** I added the missing `diagrams` route.
- **Kept in full:** the full `xstate` ownership tests, the mutation-gate and `N/A` evidence rules, the commit-approval rule, the plan-only guardrail, and the `evaluate-existing-solutions` proportionality limits.
- **Tightened:** I shortened the other long routing entries, and the `xstate` text is condensed slightly.

**Things to check**
- I put `front-end-testing`, `react-testing` and `test-design-reviewer` in a one-line "other available skills" note. They had no routing triggers in the original, so you may want to give them triggers or drop them.
- The `/teach-me` and `/setup` commands, the `agent-browser` steps, and the external-skill names are kept. The external-skill source links are not, so restore them if you need them.

I didn't run Sonnet 5.5 on either version, so how well it follows the shorter file is untested.