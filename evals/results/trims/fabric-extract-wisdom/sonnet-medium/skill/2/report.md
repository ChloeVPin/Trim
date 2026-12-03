I saved the proposed version as `/root/trim-sbx/ee15d8c319d7/trimmed.md`. `instructions.md` is unchanged.

**Target model:** claude-sonnet-5-5, which you named. Its profile comes from documentation and hasn't been tested.

**Words:** I had no word-count tool, so these figures are estimates. The original is about 470 words and the trimmed version about 400, a cut of roughly 15%. Most of this prompt is format and count rules the model can't guess, so there was little to cut.

**Changes**
- **Merged the item counts.** The original gave one count in STEPS and another in OUTPUT INSTRUCTIONS:
  - IDEAS: 20–50 vs "at least 25".
  - INSIGHTS: 10–20 vs "at least 10".
  - QUOTES, HABITS, FACTS and RECOMMENDATIONS: 15–30 vs "at least 20".

  I used the stricter minimums: IDEAS 25–50, INSIGHTS 10–20, and the other four 20–30. **Please confirm this.** It is your call, and it raises the floor for QUOTES, HABITS, FACTS and RECOMMENDATIONS from 15 to 20.
- **Collapsed five identical "exactly 16 words" lines into one.** The same five sections are covered.
- **Cut "Make sure you extract at least 20."** It repeated the minimums.
- **Cut "Ensure you follow ALL these instructions."** It is emphasis with no content, and the profile says this wording makes Claude models over-apply rules.
- **Cut the repeated "any and all references" and "This should include…" phrasing in REFERENCES.**
- **Fixed small wording slips:** "affect" to "effect", "less than" to "fewer than", "You use" to "Use", and the stray colons in section names.

**Kept**
- Every section name, the 25-word summary, the 15-word takeaway and the 16-word bullets, because they are your format choices.
- "Use the exact quote text" and the speaker name.
- The interest list, the HABITS examples, "Markdown only", "no warnings or notes", "bullets not numbers", and the no-repeat and no-same-opening rules.
- The `INPUT:` line.

**Flagged, not cut**
- "Take a step back and think step-by-step…" is about 25 words. The Sonnet 5.5 profile doesn't say to drop it, so I kept it. If you drop it, nothing else changes, and Opus-class models don't need it.

**Not applicable:** the profile's Sonnet cuts (tool-discouraging language and workarounds for old refusals or laziness) don't appear in this prompt. Nothing here involves destructive or irreversible actions.