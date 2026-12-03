I saved the proposed version as `/root/trim-sbx/6e01f373ed8b/trimmed.md`. `instructions.md` is unchanged.

**Target model:** `claude-sonnet-5-5`, which you named. Its profile comes from documentation and hasn't been tested, so I cut conservatively.

**Words:** I had no word-count tool, so these are estimates. The original is about 3,200 words and the trimmed version about 2,550, roughly 20% shorter.

**What I cut**
- **Header block:** the "About this file" note, the version history, and the full skill list. The routing lines carry the same information. The list's provenance links for external skills went too.
- **Repeated Quick-reference bullets:** "Test behavior first", "TypeScript strict", "no unexplained `any`" and "prefer immutable" each appeared two or three times. I merged them into one Principles list.
- **Repeated pointers:** the "For detailed TDD workflow, load `tdd`" and "load `refactoring`" lines appeared up to three times. Each skill is now routed once.
- **Emphasis and filler:** "ALWAYS FOLLOW TDD", "Think deeply", "MINIMUM", "ONLY", and the closing Summary. The profile says capitalised emphasis makes Claude 5 models over-apply rules. The first line of Core Philosophy keeps its capitals, because it states the author's central rule and it is not a repeat.
- **Resources section:** the four generic links. Claude already knows them.
- **"Always try `agent-browser` first":** it repeated the "prefer" line.
- **Wording:** the routing lines became a bulleted list, and the pointer phrasing is shorter.

**What I kept**
- **Rules whose conditions and exceptions are the author's own choices:** the TDD rule, the `N/A` alternate-evidence rules, the single mutation gate, "Wait for commit approval", plan-only mode, the artifact-boundary rule, the `/setup` and hooks authorization limits, and the CLAUDE.md write limit. All of these are unchanged.
- **Project-specific facts:** the "phase of work" definition, `plans/`, `README.md`, the `vercel-react-best-practices` catalogue, and the `agent-browser` commands.
- **All routing triggers:** they name skills and when to load them, which Claude can't guess. I kept the `xstate`, `react-performance` and `evaluate-existing-solutions` paragraphs in full, since the two-test rule and the "no search tax" limits are the author's own decisions.

**Flagged as unsure (not cut)**
- **The "Skills without a routing line" sentence (about 20 words):** it names `test-design-reviewer`, `front-end-testing`, `react-testing`, `diagrams` and `review`. You can drop it if those skills are discoverable from their own descriptions.
- **The "Incremental output: 3-4 tool calls" rule (about 35 words):** it's a specific choice, so I kept it. You may want to re-check it, because Sonnet 5.5 may not need it.
- **The xstate paragraph (about 230 words):** it's long, and I kept it unchanged. It could shrink if you trust the `xstate` skill to hold the detail.

**Suggested addition (not applied)**
- Sonnet 5.5 sometimes skips verification at low effort. If you run it at low effort, consider adding: "Run a real check (tests, typecheck) before reporting a code change done." The TDD gates cover most of this already, so it may not be needed.

Tell me which flagged items to drop or add, and I'll update `trimmed.md`. After that you can copy it over `instructions.md` yourself, or ask me to.