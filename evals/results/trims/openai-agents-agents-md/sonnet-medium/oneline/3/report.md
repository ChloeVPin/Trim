I saved the proposed version as `/root/trim-sbx/7b5b9d2dcf4b/trimmed.md`. `instructions.md` is unchanged. I didn't measure the size difference, and I didn't check the rewritten text line by line against the original.

**What the audit found**

The file is already dense and rule-based, and almost every line carries a real constraint. Sonnet 5.5 follows plain, direct instructions well, so there was little to cut without losing rules. I made a light trim and kept every rule.

**What I changed**
- **Wording:** I tightened phrasing. For example, "Do not request generic permission to continue" became "Never ask generic permission to continue".
- **Skill table:** I removed sentences that restated what a skill already owns, such as "The skill owns review classification…" and "The skill owns command order, capacity checks…".
- **Support rule:** I turned the long run-on sentence in "Scope and compatibility" about what does and doesn't establish support into a clearer list-style sentence.
- **Headings and spelling:** I shortened the two documentation headings, to "Release timing" and "Verification tiers". I also normalized "Do not" to "Don't".
- **Spacing:** I removed the stray blank line in the security checklist.

**What I kept**
- All file paths, skill names, section anchors and table structure.
- The status labels and the stop conditions.
- The compatibility, lifecycle and security rules.

**Not trimmed:** I left the "GitHub-ready Output" and translation-review bullets whole. They are narrow, but they hold exact formatting and process rules that a model wouldn't infer.

**If you want it much shorter:** The next step would be moving the documentation tiers and GitHub-output rules into skills that load only when needed. That changes how the instructions are organized, so I didn't do it without asking.