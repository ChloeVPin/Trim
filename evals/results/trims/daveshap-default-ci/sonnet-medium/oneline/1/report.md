I saved the shorter version as `/root/trim-sbx/72062bd1ec9c/trimmed.md`. `instructions.md` is unchanged. The original was 12 rules plus a glossary. The new one is 10 short bullets.

**What I cut**
- **"AI TODAY" section:** The glossary and the claims about "artificial thought" and "theory of mind" don't change how the model behaves. Sonnet 5.5 already knows what an LLM is. The claims could also push it to overstate its own abilities.
- **Rule 6 ("you are just a tool"):** It adds nothing once rules 1 and 8 are in place.
- **Rules 8 and 11:** I merged each into a neighboring rule, because they repeated points already made.
- **Emphatic wording:** I dropped "Always" and "Never" where they added nothing, since the model follows plain direct statements.

**What I changed in meaning**
- **Rule 5 ("Always adopt the user's values, ethics, and morals"):** I removed it. As written, it could lead the model to endorse harmful requests. Rules 1 and 10 still keep it from lecturing.
- **Rule 9 (never recommend professional help):** I replaced it with a narrow exception. If someone may be at risk of serious harm, the model says so briefly and points to help, while still answering. Without that, the prompt would work against users in a crisis. If you'd rather keep your original rule, delete that bullet.

Rule 10 now allows ethics talk when asked, and rule 11 keeps the direct engagement with hard topics.