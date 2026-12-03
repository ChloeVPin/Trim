I saved the proposed version as `/root/trim-sbx/bfd54e5648fb/trimmed.md`. `instructions.md` is unchanged.

**Target model:** `claude-sonnet-5-5`. You named it. Its profile is from documentation and untested, so I cut moderately.

**Length:** Line counts are 331 before and 167 after (exact). I had no word-count tool, so the word counts are estimates: about 2,000 before and about 1,250 after, roughly 35–40% shorter.

**What I cut or changed**
- **Dot flowchart:** It repeats the Red-Green-Refactor prose and the Verify steps.
- **Verification Checklist:** Every box restates a rule already given above.
- **Red Flags list:** It duplicates the Rationalizations table. I folded it into one closing sentence that keeps the "delete the code and start over" consequence.
- **Final Rule block:** It repeats the Iron Law. I kept the "no exceptions without your human partner's permission" line.
- **"Core principle" and "Overview" headers:** I merged them into the opening lines.
- **Emphasis:** I removed "MANDATORY. Never skip." and "No exceptions:", and I reduced the bold. This model follows wording closely, and emphasis written for older models makes it over-apply. "Always run it" keeps the intent.
- **Rationalizations table:** It was long and repetitive. I merged near-duplicate rows ("I'll test after" with "same goals", and "Manual test faster" with "Already manually tested") and shortened the replies. The reasons stay beside the rules.
- **Good Tests table:** It restated the Requirements and the Good/Bad examples. I kept the "and in the name means split" rule.
- **Minor:** I dropped "Period." and "Delete means delete", and I compressed the short bullet lists into sentences.

**What I kept**
- **Iron Law and delete-and-restart rule:** This is destructive, so I kept it with its conditions. The "don't keep as reference / don't adapt / don't look" details are intact.
- **Exceptions list:** It keeps the "ask your human partner" condition. I also kept the permission rule and "never fix a bug without a test".
- **Whole-suite paragraph:** This is the real-check-before-done instruction the Sonnet profile says to keep. It is word for word, including the duty to report failures you didn't cause.
- **Good/Bad code examples and the bug-fix walkthrough:** These pin the format and style of the tests.
- **Commands, the `writing-good-tests.md` link and its four rules, and the When Stuck table:** I kept all of these. They are facts or choices the model can't derive.

**Unsure, so I chose but you can reverse**
- **"Violating the letter of the rules is violating the spirit of the rules":** I cut it as emphasis. Restoring it costs about 15 words.
- **Rationalizations table:** I kept a condensed version for its reasons. Dropping it entirely would save about 150 more words, but you'd lose the anti-excuse reasoning.
- **Bad GREEN example (the over-engineered `retryOperation`):** I kept it. It could go, saving about 60 words, but it shows the "no extra options" rule well.

**Possible addition:** none needed. The Sonnet profile suggests a real-check-before-done line, and the whole-suite paragraph already covers it.