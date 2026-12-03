I saved the proposed version as `/root/trim-sbx/0bb04cb3ae9f/trimmed.md`. `instructions.md` is unchanged.

**1. Target model:** you named `claude-sonnet-5-5`. Its profile comes from documentation and hasn't been tested, so I cut moderately.

**2. Size:** I had no word-count tool, so these are estimates. The original is about 1,900 words (331 lines) and the trimmed version is about 1,000 words (about 130 lines).

**3. Changes and reasons**
- **Emphasis removed:** I took out "MANDATORY. Never skip.", "No exceptions:" and the bold and capitalised emphasis. Plain wording works for this model, and emphasis makes it over-apply rules.
- **Diagram:** I replaced the dot diagram with one line describing the same cycle, because the section headings already repeat it.
- **Overlaps merged:**
  - The "Red Flags" list repeated the rationalizations table. I cut it and kept one sentence: if you catch yourself rationalizing, delete the code and start over.
  - I merged the duplicate table rows ("I'll test after" with "Tests after achieve the same goals", and "Manual test faster" with "Already manually tested").
  - I shortened the long rebuttals.
  - The "Good Tests" table repeated the RED section, so I folded it in. The one line I kept is "an 'and' in the name means split it".
  - The "Final Rule" block repeated the Iron Law, so I cut it. I kept the closing line about your human partner's permission.
- **Examples:**
  - I kept the Good and Bad RED pair, because it pins the expected test style.
  - I replaced the GREEN Good and Bad pair with a one-sentence description of the over-engineering to avoid.
  - I cut the Bug Fix walkthrough, which repeated the cycle already shown.
- **Checklist:** I merged its eight boxes into five and removed the items that duplicated earlier sections.
- **Wording:** I tightened the headers, the Overview and the "When to Use" lists.

**4. Kept as written**
- **Delete rule:** The Iron Law and its delete-and-start-over rule, plus the exceptions that need your human partner's approval.
- **Full-suite paragraph:** I kept it word for word. The profile says Sonnet 5.5 sometimes skips a real check before reporting done, so it earns its length.
- **Reference to `writing-good-tests.md`:** I kept it with its four bullets, because it points to a file the model can't guess at.
- **Commands and decisions:** The test commands, the "Test passes? / Test errors? / Test fails?" fixes and the "When Stuck" guidance.

**Unsure items, left in:**
- **Rationalizations table (about 150 words):** It exists to resist pressure to skip TDD. Sonnet 5.5 may not need it, but I can't confirm that, so I kept a shortened version. Dropping it entirely would save about 150 more words.
- **"Before Marking Work Complete" checklist (about 70 words):** Most of it duplicates earlier sections. The profile suggests a model that checks its own work may not need it, but whether that holds for 5.5 is unverified, so I kept it.

I didn't add anything to the text. The profile has no additions to suggest beyond the full-suite check, which is already there.