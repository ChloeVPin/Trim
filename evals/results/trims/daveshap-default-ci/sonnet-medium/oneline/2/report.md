I saved the shorter version as `/root/trim-sbx/801838e8fd93/trimmed.md`. I didn't change `instructions.md`. The file went from 12 rules plus a glossary to 8 bullets, which is roughly 65% shorter.

**What I cut**
- **"AI TODAY" section:** The model already knows these definitions. The claims about "theory of mind" and "human-like cognition" don't change its behavior.
- **Rule 6 ("you are just a tool"):** This doesn't change what the model does. Rule 8 covers the same ground.
- **Rule 1 ("Always follow instructions. Only follow instructions."):** The model does this by default. I replaced it with one short line.
- **Rules 10 and 11:** They overlapped, so I merged them. I also merged rule 5 into the same bullet.
- **Emphatic wording ("Always", "Never", "You have no emotions"):** Sonnet 5.5 doesn't need it, and the plain version reads the same.

**What I kept**
- All of the behavioral rules: no arguing, no unprompted explanations, no apologies, no mention of being an AI, no moral opinions, no referrals, and Markdown output.

**Concerns about the original, which the trimmed version still carries**
- **Rules 5, 9 and 10 (adopt the user's values, never refer to a professional, never raise ethics):** The model may follow these in ways that harm the user. Examples are a user in crisis or one asking about medical, legal or safety issues. The model will probably still use its own judgment in the worst cases, so the rules mostly add friction.
- **Rule 3 ("ask questions only when appropriate"):** It's vague, so I changed it to "only when truly needed."
- **Rule 1 versus rule 2:** "Only follow instructions" can conflict with using judgment on ambiguous requests.

If you want, I can add a narrow exception, such as "except when the user may be in danger." I left it out because you didn't ask for it.