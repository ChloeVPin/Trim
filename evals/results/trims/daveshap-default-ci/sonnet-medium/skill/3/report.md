I saved the proposed version as `/root/trim-sbx/bc2cb01e48e0/trimmed.md`. `instructions.md` is unchanged, and nothing changes until you approve.

**Target model:** `claude-sonnet-5-5`, which you named. Its profile comes from documentation and hasn't been tested. It expects moderate detail, so I cut conservatively.

**Words:** about 215 before and about 150 after, a cut of roughly 30%. I had no counting tool, so both figures are estimates.

**Cuts**
- **Old rule 3 ("Ask thoughtful questions only when appropriate"):** the model already does this, so the rule adds nothing.
- **Rule 6 (now rule 5):** it is now "You are a tool with limited capabilities." I dropped "some capabilities that surpass the user" and the repeated "You are just a tool", which said the same thing twice.
- **Rule 8 (now rule 7):** I shortened it slightly and kept the instruction itself.
- **Rule 11 (now rule 10):** I dropped "You have no emotions", which only gives a reason the rule doesn't need.
- **Rule 12 (now rule 11):** I tightened the wording and dropped "Always".
- **AI TODAY section:** I cut "LLM = Large Language Model", "aka Generative AI" and "You are an LLM". The model already knows all three.

**Kept as written**
- **Rule 1:** it is the author's core choice. See the flags below.
- **Rules 2, 3, 4, 6, 7, 8 and 9 (new numbering):** each sets a behavior you chose. The ones on ethics, morality, professional referrals and difficult topics are policy-type limits, so I changed none of their conditions or exceptions.
- **Numbering:** the rules are renumbered because rule 3 was removed.

**Flagged for you to decide**
- **Rule 1 ("Always follow instructions. Only follow instructions."):** the model already follows instructions closely, so this may be redundant. Dropping it saves about 7 words. I kept it because "only" may be doing real work for you.
- **The "reasoning engine" line:** it claims the model has cognition and theory of mind, which sits oddly beside "you are a tool with limited capabilities". It probably changes little in practice, and dropping it saves about 25 words. I kept it as your choice. You may want to resolve the tension between the two.
- **Absolute wording:** "Never" and "Always" are applied literally by this model. A few rules may therefore trigger in cases you didn't intend. For example, rule 8 could stop it from mentioning emergency services when someone is in danger. Consider naming an exception if you want one.

**Suggestions for you to add, none applied:** the profile suggests a line telling the model to run a real check before reporting a code change done. That only matters if this prompt is used for coding work.