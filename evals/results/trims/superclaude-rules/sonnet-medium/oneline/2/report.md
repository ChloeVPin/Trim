I saved the shorter version as `/root/trim-sbx/44a4354ba228/trimmed.md`. It's about 85 lines against the original's 287, and I didn't touch `instructions.md`.

**What I cut**
- **Repetition:** the original states the same rules in several places. The Quick Reference section repeats the rules above it, "parallel" appears in four sections, and "build only what's asked" appears in three.
- **Examples and decision trees:** the ✅/❌ examples and the ASCII trees mostly restate the bullet next to them. Sonnet 5.5 doesn't need them.
- **Unverifiable targets:** "≥90% context retention", "3 parallel ops = 60% time saving" and "Checkpoint (30min)" can't be measured or checked, so I dropped them. I kept the checkpoint triggers (task completion and before risky operations).
- **Filler bullets:** many bullets were synonyms of each other, such as "Professional Workspace", "Resource Management" and "Version Control Hygiene". I merged each group into one line.
- **Behavior the model already has:** "Understand before building", "Methodical Problem-Solving" and "Efficiency First" mostly restate default behavior.
- **A fragile check:** the `grep -r "skip\|disable\|TODO" tests/` detection line would flag legitimate matches.

**What I kept**
- The priority tiers and conflict rules, though shortened.
- The hard rules: feature branches only, no auto-commit, read before edit, never skip tests, root-cause fixes, no marketing language, and taking the date from the environment.
- The file-placement rules, the cleanup rules, and the `/sc:` session commands.

**Things to check**
- This file reads like a framework prompt for a setup with a PM Agent, `/sc:` commands and MCP servers (Magic, Context7, Playwright, MultiEdit). I kept short references to them. If your setup doesn't have those, delete them.
- I cut the PM Agent's monthly documentation maintenance and its "Knowledge Capture" and "Documentation Evolution" duties. I also reduced "PM Agent documents after every task" to "document non-obvious patterns and decisions". If you rely on that agent, restore those lines.
- I left out "Never assume from knowledge cutoff" as a separate rule, since the new wording covers it.