**Target model:** claude-sonnet-5-5. You named it. Its profile comes from documentation and hasn't been tested, so I cut moderately.

**Words:** I had no counting tool, so these are estimates. `instructions.md` is about 1,550 words and `trimmed.md` is about 1,000, roughly a third shorter. `instructions.md` is unchanged. The proposal is at `/root/trim-sbx/8919055e575a/trimmed.md`.

**What I cut or merged, and why**
- **Overview and "letter vs spirit" line:** these repeat the opening principle and the Iron Law. The principle is now one sentence.
- **Graphviz diagram:** it duplicates the RED, GREEN and REFACTOR sections.
- **Emphasis:** I removed "MANDATORY. Never skip.", the bold, "Period." and "Delete means delete". Sonnet 5.5 follows wording closely, so emphasis tends to cause over-application. I kept one plain "do not skip" on Verify RED.
- **Red Flags list:** it restates the Rationalizations table. The table now opens with "each of these means: delete the code and start over".
- **Rationalizations table:** I merged the two "tests after" rows, dropped "Manual test faster" (it duplicates "Already manually tested"), and shortened the long explanations. The reason for each stays.
- **"Good Tests" table:** it repeats the RED requirements and the Good/Bad example. I folded in the "and in the name" point.
- **Second GREEN Good example:** the first example already shows what minimal means. I kept the Bad over-engineered one.
- **Bug Fix walkthrough, Verification Checklist and Final Rule:** these repeat earlier sections. The checklist is now four lines. "Debugging Integration" is now a two-sentence "Bugs" section.
- **Duplicate `npm test` blocks:** these are now inline.

**What I kept and why**
- **Delete-and-restart rule:** I kept it with its conditions. That covers no keeping as "reference", no adapting, no looking at it, and no exceptions without your partner's permission. It guards work that can't be undone.
- **Exceptions list:** prototypes, generated code and configuration files still need your partner's approval.
- **Full-suite paragraph:** the profile says Sonnet 5.5 may skip a real check before reporting done. This paragraph is the main guard against that, so I kept it word for word.
- **Good/Bad test pair:** it pins what a good test looks like.
- **`writing-good-tests.md` link and its four bullets:** these are facts the model can't guess.
- **Test command and the "fails, not errors" checks:** they are specific and verifiable.

**Unsure, so kept**
- **Rationalizations table:** if you drop it, the file gets about 190 words shorter. It carries the reasons behind the rules, which helps the rules hold up under pressure, so I kept it.
- **"When Stuck" table:** about 70 words. It's generic advice, but it includes "ask your human partner".
- **The four bullets after the `writing-good-tests.md` link:** about 50 words. They duplicate the linked file.

I didn't add anything.