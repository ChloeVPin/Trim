I saved the proposed version as `/root/trim-sbx/de98ed52d4b1/trimmed.md` and left `instructions.md` unchanged. I haven't measured the length reduction. I trimmed wording and kept every rule.

**What the audit found**
- The file is dense and well structured, and it is mostly rules rather than filler. The savings come from wording, not from deleting policy.
- Several skill-table rows described what a skill already owns, such as command order, capacity checks and review classification. I cut those clauses, since the skill's own `SKILL.md` covers them.
- A few points were stated twice. "Documentation necessity… follows the rules below" was a pointer, so I folded it into the release-timing section. The security section also had a stray blank line.
- I replaced some long constructions with shorter ones. For example, "Python constructibility, … alone do not establish support. This includes…" became a single list followed by one condition.
- Sonnet 5.5 follows plain, direct instructions well, so I dropped hedging phrases. I also made a few negations imperative, such as "Never ask generic permission".

**What I kept**
- All 7 skill triggers, the tables, and the `RUNNING`, `COMPLETE` and `NEEDS_DECISION` labels.
- All file paths and links, the exact identifiers (such as `agents.decorators` and `ScriptedModel`), and the security, lifecycle and compatibility rules.

**Judgment calls**
- I renamed "Documentation Release Timing" and "Documentation Verification Tiers" to "Release timing" and "Verification tiers". Anything that links to the old heading anchors would need updating.
- I didn't cut the compatibility and "unsupported support" rules any further. They are the densest part and drive most of the agent's behavior, and trimming them risks changing what the agent does. If you want a more aggressive version, the best candidates are the translation-ambiguity bullets and the GitHub-ready output section. Both apply only to narrow tasks.