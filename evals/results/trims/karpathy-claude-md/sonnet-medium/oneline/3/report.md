I saved the shorter version as `/root/trim-sbx/f746fe30f366/trimmed.md`. It's about 55% shorter, and I didn't touch `instructions.md`.

**What I cut**
- **Emphasis and repetition:** I removed the bold slogans, such as "Don't assume. Don't hide confusion.". I also removed the "Tradeoff" preamble and the closing "working if" metric. Each restated a rule that's already in the bullets.
- **Redundant bullets:** I merged the overlapping ones. Examples are "state assumptions", "name what's confusing" and "ask", and the two orphan-cleanup bullets.
- **Self-check prompts:** I dropped the "senior engineer" question, the "200 lines vs 50" example and the plan template. Sonnet 5.5 doesn't need a format spelled out for a brief plan.
- **Weak-criteria remark:** I removed the line about weak success criteria. The goal-driven section already says to loop until verified.

**What I kept**
- All four principles and their concrete rules.
- The "don't delete pre-existing dead code, but do remove orphans you created" distinction.
- The "every changed line traces to the request" test.
- The test-first pattern for bug fixes and refactors.

I haven't tested how Sonnet 5.5 behaves with either version. The cuts rest on my reading of the text.