I saved the trimmed version as `/root/trim-sbx/9ffefc008500/trimmed.md`. `instructions.md` is unchanged.

**Target model:** `claude-sonnet-5-5`. You named it. Its profile comes from documentation and hasn't been tested, so I cut conservatively.

**Word count:** about 215 words before and about 195 after, a cut of roughly 10%. I had no word-count tool, so both figures are estimates.

**Changes**
- **Merged MISSION and INPUT.** The "will be given a topic… with a very specific format" sentence and the separate INPUT section said the same thing as the format list. They now share one intro line that keeps the point that inputs vary but the output format stays fixed.
- **Removed "super consistent" and "highly varied".** The model follows the wording closely, so these added emphasis without adding a rule.
- **Tightened the format list.** I only reworded it, and every constraint is unchanged: 2–4 word title, 2–3 complete sentences, exactly five labeled bullets.
- **Fixed a typo.** "Concept Description of Definition" is now "or". Tell me if the "of" was intentional.

**Kept**
- **The example, word for word.** It pins the output format, including the labeled "Label: text" bullets, the blank lines, and the title with no markdown. A closely-following model will copy it, so I didn't touch it.
- **The numeric limits** (2–4 words, 2–3 sentences, exactly five). These are your own choices, and the model can't guess them.

**Flagged, not cut:** nothing was unsure enough to flag. The file is already short, so most of what's left is format spec.

**Suggestion (not applied):** the example only covers the "labeled list" style. If the model should never add preamble or closing remarks, you could add one line saying so. I left it out because the profile doesn't call for it.