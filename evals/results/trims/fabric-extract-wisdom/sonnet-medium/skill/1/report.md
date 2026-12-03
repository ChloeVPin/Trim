I saved the proposed version as `/root/trim-sbx/bfdff3839ea7/trimmed.md`. `instructions.md` is unchanged.

**Target model:** claude-sonnet-5-5. You named it. Its profile comes from documentation and hasn't been tested, so I cut conservatively.

**Words:** about 535 before and about 470 after, roughly 12% shorter. I had no word-count tool, so both figures are estimates.

**Changes**
- **Removed "Take a step back and think step-by-step…".** This is a generic reasoning nudge. The profile only says to cut these for Opus 5.5, so applying it to Sonnet is my extrapolation. If you'd rather keep it, it's about 20 words.
- **Removed "Make sure you extract at least 20" from IDEAS.** The "20 to 50" range already says this.
- **Removed "This should include any and all references…" from REFERENCES.** It repeats "Extract all mentions…".
- **Removed "Ensure you follow ALL these instructions…".** Sonnet follows wording closely, so shouted emphasis tends to cause over-application.
- **Merged the five "exactly 16 words" lines into one.** The rule is the same, with no change to which sections it covers.
- **Small edits:** "affect" is now "effect", and "You use bulleted lists" is now the imperative "Use bulleted lists". I also dropped the redundant "of" and "the" in a few places.

**Kept as written**
- Every numeric target, including the 25-word summary, the 15-word takeaway and the exact 16-word bullets.
- The format rules: Markdown only, no warnings or notes, bullets not numbers, no repeats, and no shared opening words.
- The "exact quote text, with speaker" rule and the `INPUT:` trailer.

**Flagged for you to decide**
- **Conflicting minimums:** the steps and the output rules disagree.
  - IDEAS: the steps say 20 to 50, the output rules say at least 25.
  - INSIGHTS: the steps say 10 to 20, the output rules say at least 10.
  - Other sections: the steps say 15 to 30, the output rules say at least 20.
  - Sonnet will probably follow the stricter number, but that's a guess. I left all of it in place because the right numbers are your call. Once you pick, the three "at least" lines can become one sentence, saving about 30 words.
- **Section name colons:** some names have a colon (`IDEAS:`, `QUOTES:`, `FACTS:`) and others don't. This may be deliberate, so I left it.

The profile suggests no additions for this prompt. Its Sonnet advice is about running a check before reporting a code change done, and this prompt isn't a coding task.