I saved the proposed version as `/root/trim-sbx/d05a79d05729/trimmed.md`. `instructions.md` is unchanged.

**1. Target model:** `claude-sonnet-5-5`, which you named. Its profile comes from documentation and hasn't been tested, so I cut conservatively.

**2. Words:** I had no word-count tool, so these are estimates. The original is about 400 words and the trimmed version about 270, roughly a third shorter.

**3. Changes**
- **Intro line and "Merge with project-specific instructions":** cut. It is meta text, and the model acts the same without it.
- **Bold slogans under each heading** (e.g. "Don't assume. Don't hide confusion…", "Minimum code that solves the problem…"): cut. Each repeats the bullets under it.
- **The two "ask" bullets in section 1:** merged into one, since they said the same thing.
- **"Before implementing:" and "Transform tasks into verifiable goals:":** shortened without changing what they say.
- **"The test:" label in section 3:** dropped, and the sentence kept.
- **Plan template:** cut from three steps to two. The two-step version still shows the format.
- **"Strong success criteria let you loop independently":** cut. It restates "loop until verified".
- **Closing "These guidelines are working if…" line:** cut. It is a note for the author and gives the model nothing to act on.

**4. Kept**
- **Every rule in sections 2 and 3**, including the orphan-cleanup rules and "mention dead code, don't delete it". These are your choices about scope, and the model wouldn't reliably act the same without them.
- **The three goal→test examples and the plan template.** They show the format you want.
- **"For trivial tasks, use judgment."** It sets how much caution applies.
- **The "weak criteria" line.** It gives the reason for the rule.

**Unsure, kept:**
- **The "senior engineer" self-check** (about 20 words). I cut it from `trimmed.md` after all, because it repeats "200 lines → 50". If you want it back, it's a one-line restore.
- **The "state a brief plan" instruction** (about 35 words with the template). Sonnet 5.5 plans on its own for multi-step work. Dropping it would save the most, but the template does pin a format.

**Suggested addition, not applied:** Anthropic's Sonnet 5.5 guidance says it sometimes skips verification at low effort. You could add one line: "Run the tests or a real check before reporting a code change as done."