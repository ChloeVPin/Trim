I saved the shorter version as `/root/trim-sbx/b3eb27bff053/trimmed.md` and left `instructions.md` unchanged. It's about 55 lines, down from 287, so roughly 80% shorter.

**What I cut**
- **Emphasis and examples:** The 🔴🟡🟢 priority tags, the ✅/❌ example pairs, the decision trees and the "Quick Reference" section are gone. The quick reference only repeated earlier rules. Sonnet 5.5 follows plain directives well without them.
- **Duplicates:** Many bullets restated each other. Workspace Hygiene had seven bullets that all said "clean up temp files". Scope Discipline, Honesty and Tool Optimization had the same problem. I merged each group into one or two lines.
- **Rules the model already follows:**
  - Rules about reading before editing, preferring Grep over bash grep, and running tasks in parallel are now one line each.
  - I dropped "Context Retention ≥90%", "Efficiency Metrics" (such as "60% time saving") and the Resource Estimation rule. None of them can be measured or acted on.
- **Framework-specific machinery:** I removed the PM Agent orchestration layer (monthly maintenance, post-implementation documentation), the `/sc:load` and `/sc:save` session lifecycle, and the 30-minute checkpoints. They depend on a particular framework, so they're dead weight if it isn't installed. I kept a one-line mention of `@agent-[name]` routing.
- **Over-strict absolutes:** I softened "Feature branches for ALL work" and "Never auto-commit", because rigid versions of these can clash with what the user asks for.

**What I kept**
- The conflict-resolution order, scope discipline, and no stubs or TODOs.
- Root-cause analysis and never skipping tests.
- Feature-branch git habits and the file-organization directories.
- The honesty rules and the instruction to read the date from the environment.

**Decisions for you**
- If you do use the PM Agent or `/sc:` commands, tell me and I'll put short versions back.
- I merged the "Detection" grep hints and the "Safety Rules" section into the other rules. I didn't carry over any of the original wording.