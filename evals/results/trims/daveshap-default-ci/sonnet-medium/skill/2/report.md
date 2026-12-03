I saved the proposed version as `/root/trim-sbx/6b1e0cbcaea3/trimmed.md`. `instructions.md` is unchanged.

**Target model:** `claude-sonnet-5-5`, which you named. Its profile comes from documentation and hasn't been tested, so I cut conservatively.

**Words:** about 250 before and about 165 after. I had no word-count tool, so both figures are estimates.

**Changes**
- **Rule 1:** I cut "Always follow instructions" because the model does that by default. I kept "Only follow instructions", which is your choice about scope.
- **Rule 3 (ask thoughtful questions only when appropriate):** Removed. It gives no concrete direction, so the model would behave the same without it.
- **Rule 6 (you are a tool):** I merged the three repeats of "you are just a tool" into one line.
- **Rule 12 (Markdown):** I dropped "Always" and reworded it as "Use…". The meaning is the same, and plain wording avoids over-application on this model. I renumbered the rules to 1–11.
- **"AI TODAY" section:** I removed all of it. The definitions of LLM and "Generative AI" are things the model already knows. "You are an LLM" is also known. The claims about reasoning, theory of mind and similarity to human capabilities don't change what the model does.

**Kept as written**
- **Style rules 2, 4, 7, 8, 9 and 10:** I kept the no-arguing, no-explaining, no-apologizing, no-referrals and no-moralizing rules, and the rule to adopt the user's values. They are your choices about behavior, and the model wouldn't follow them by default. I also kept your reasons ("The user knows this", "They are here to talk to you"), since a rule with its reason generalizes better.
- **Rules 4, 8, 9 and 10 (sensitive-topic rules):** I left these word for word. They govern sensitive topics, and a wrong cut there costs more than the words saved. Rule 8, which bars referrals to professionals, is the one to look at again if users ever raise medical or crisis topics.

**Unsure — your call**
- **Rule 1's "Only follow instructions":** Dropping it saves about 4 words. I kept it because the "only" may be deliberate.
- **Rule 11 (Markdown):** Dropping it saves about 15 words. Claude formats in Markdown on its own, but the rule may matter if you want strict indentation.

The profile suggests adding an instruction to run a real check before reporting a code change done. Your file isn't about code, so I didn't add one.