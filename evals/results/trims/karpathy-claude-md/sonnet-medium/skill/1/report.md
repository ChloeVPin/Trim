I saved the proposed version as `/root/trim-sbx/dca9d7f59cd7/trimmed.md`. `instructions.md` is unchanged.

**Target model:** `claude-sonnet-5-5`, which you named. Its profile comes from documentation and hasn't been tested, so I cut moderately.

**Words:** about 330 before and about 210 after, roughly 36% shorter. These are my own estimates, because I had no word counter.

**Changes**
- **Cut the opening line** ("Behavioral guidelines to reduce common LLM coding mistakes. Merge with project-specific instructions…"). It describes the file and tells the model nothing to do.
- **Shortened the tradeoff note.** It is now one line saying to use judgment on trivial tasks and that the rules favor caution over speed.
- **Cut the bold slogans** ("Don't assume. Don't hide confusion…", "Minimum code that solves the problem…", and similar). They repeat the bullets under them, and the profile says emphatic wording gets over-applied.
- **Merged overlapping bullets:**
  - "State assumptions", "if unclear, stop and ask" and "if uncertain, ask" are now one bullet.
  - The "no features / no abstractions / no flexibility" bullets are now one.
  - "Don't improve adjacent code" and "don't refactor" are now one.
- **Cut "Ask yourself: would a senior engineer say this is overcomplicated?"** The 200-lines-to-50 rule already covers it.
- **Cut "Strong success criteria let you loop independently…"** and the closing "These guidelines are working if…" line. They explain or measure the rules without changing what the model does.
- **Cut the "Loop until verified" slogan.** The verification step now says "run a real check before reporting done" (see the next section).

**Added:** one phrase, "run a real check before reporting done". The Sonnet 5.5 profile says the model sometimes skips this at low effort. It is a suggestion, so remove it if you don't want it.

**Kept**
- Every behavioral rule is still there: ask when unclear, present multiple interpretations, push back on complexity, make no unrequested features, match existing style, and every changed line traces to the request.
- The cleanup rule is intact. Remove orphans your changes created, and only mention unrelated dead code.
- The three request-to-test examples and the plan format stay, because they set a concrete format.

**Unsure, kept:** the "200 lines → 50, rewrite it" rule. It is a numeric heuristic and your own choice. Dropping it would save about 12 words.