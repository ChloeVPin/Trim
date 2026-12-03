I saved the proposed version as `/root/trim-sbx/bdec8aade936/trimmed.md`. I didn't touch `instructions.md`. I haven't measured the size reduction, and I haven't checked the file against the original line by line.

**Audit findings**
- The original is already dense and well structured. Most of its length comes from long run-on sentences and repeated qualifiers, not from redundant rules.
- The rules repeat each other in places, mainly across three areas:
  - Skill routing, review rules, and the testing section each restate the "reuse passing checks" and "skills own their own process" ideas.
  - The unsupported-input rules and the code review rules both say not to flag speculative defects.
  - The documentation timing rule and the verification tiers both cover when docs are required.
- Sonnet 5.5 follows terse, direct instructions well. The table form and the exact skill and file names were worth keeping because they work as lookups.

**What I changed**
- I tightened wording by dropping filler like "including when" and "belongs only in", and by turning passive phrasing into imperatives.
- I split the longest compound bullets. The "does not establish support" bullet and the lifecycle row now read as lists of triggers and consequences.
- I made the headings and the security bullets consistent. The "Documentation Release Timing" and "Documentation Verification Tiers" headings are shortened to "Release timing" and "Verification tiers".
- I kept every rule, skill name, path, command, anchor link and status label.

**What I didn't cut**
- I left the substantive policy alone, such as the compatibility rules, lifecycle checks and security traces. Cutting any of it would change behavior, which needs your call.
- The next candidates, if you want a bigger reduction, are the GitHub-ready Output section and the translation-review bullets. Both are narrow, situational rules.