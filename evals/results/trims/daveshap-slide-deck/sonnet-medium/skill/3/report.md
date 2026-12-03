I saved the proposed version as `/root/trim-sbx/a3da251c3c8c/trimmed.md`. `instructions.md` is unchanged.

**Target model:** claude-sonnet-5-5. You named it. Its profile comes from documentation and hasn't been tested, so I cut conservatively.

**Word count:** The original is about 175 words and the trimmed version about 155. These are my estimates. The line-count tool I tried doesn't count words.

**Changes**
- **Mission and input merged:** I folded the `# INPUT` section into the mission and cut the section header. "The user will give you input of various kinds, usually a topic or request" and "you will be given a topic and will be expected to generate…" said the same thing twice. The consistency requirement is still there: "Input will vary widely; the output format must not."
- **Emphasis removed:** I dropped "very specific format" and "super consistent". Sonnet 5.5 follows wording closely, so that emphasis isn't needed.
- **Typo fix:** "Concept Description of Definition" is now "Concept Description or Definition". This is the only change to the format spec, and it's a typo correction. Revert it if "of" was intentional.

**Kept**
- **Format rules:** The title limit of two to four words, 2 or 3 sentences, "word economy", exactly five items, and the "labeled list" style are all your choices. The model can't guess them.
- **Example output:** I kept it unchanged. It pins the exact format: a blank line between sections, hyphen bullets, and "Label: sentence" items. It also shows the tone and length you want.

**Flagged:** Nothing is left uncertain. The file was already short, so there wasn't much to cut. Most of the saving came from the redundant input and mission wording.