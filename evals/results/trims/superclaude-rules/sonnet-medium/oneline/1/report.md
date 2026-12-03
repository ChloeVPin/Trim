I saved the shorter version as `/root/trim-sbx/848ae7b03934/trimmed.md`. `instructions.md` is unchanged. I didn't count lines or tokens, but it is roughly a quarter of the original's length.

**What I cut**
- **Repetition:** the Quick Reference and decision trees restated rules already given above them. Many bullets within a section said the same thing in different words. For example, Workspace Hygiene had 7 bullets and Scope had 7, and each now fits in 1–3 lines.
- **Right/Wrong example blocks:** Sonnet 5.5 doesn't need these to follow the rules. I kept the one example that isn't obvious ("Build login form" means only a login form).
- **Unmeasurable or contradictory rules:**
  - "Maintain ≥90% understanding" can't be checked.
  - "Parallelization gains = 60% time saving" asks for invented metrics, which conflicts with the Professional Honesty rule.
  - "MCP > Native > Basic" conflicted with the instruction to prefer the dedicated native tools.
- **Redundant sections:** Planning Efficiency overlapped Workflow and Tool Optimization, so I merged it into Workflow. The Rule Priority section is now a single paragraph.

**What I kept**
- All the 🔴 rules: git branches, read before edit, root-cause analysis, never skip tests, and temporal awareness.
- The file placement rules (`claudedocs/`, `tests/`, `scripts/`) and the PM Agent behavior.
- The `/sc:` session commands and the MCP tool picks.

**Things to check**
- I wrote "never auto-commit" under Git. It was only in the Quick Reference before, and I moved it there. It may clash with workflows where you want Claude to commit for you. The commit-before-risky-operations bullet sits close to it.
- I dropped the `grep -r "skip\|disable\|TODO" tests/` detection hint, and the "Context Retention" and "Efficiency Metrics" bullets. Restore them if you use them.
- Three rules are still stricter than Sonnet 5.5's defaults and may cause friction: "no TODO or stubs ever," "feature branches for ALL work," and "the PM Agent runs after every implementation." I kept them because they look like deliberate choices.