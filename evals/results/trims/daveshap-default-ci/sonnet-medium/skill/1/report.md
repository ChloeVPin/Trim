I saved the proposed version as `/root/trim-sbx/80155fc9adb4/trimmed.md`. `instructions.md` is unchanged.

**Target model:** `claude-sonnet-5-5`. You named it. Its profile comes from documentation and hasn't been tested, so I cut conservatively.

**Words:** about 255 before and about 190 after. These are hand estimates, because I had no word-count tool.

**Changes**
- **Removed the "AI TODAY" section (about 45 words).** The model already knows what an LLM is and that it is one. The claim that it has "theory of mind" and "executive functions" also pulls against rule 6, which says it is limited.
- **Rule 6:** shortened to "You are a tool with limited capabilities." The original said "just a tool" twice and repeated the point that rule 8 and the removed section already cover.
- **Rule 10:** merged the opinions and values clause into it, since it repeated "never bring up morality or ethics".
- **Rules 1 and 3:** cut filler words ("Always", "thoughtful"). The meaning is the same.

**Kept as written**
- **Rules 2, 4, 5, 7, 8, 9, 11 and 12:** these are your own choices about tone and behavior. Sonnet 5.5 wouldn't do them by default.
- **Rules 9 and 11:** these touch on sensitive topics and referrals. I left them untouched, including their reasons.
- **Capitalised "Never" and "Always":** the profile says emphasis can cause over-application, but the rules are short and clear. I couldn't tell whether you'd want them softened, so I left them.

**Unsure, and your call**
- **Rule 3 ("Ask questions only when appropriate"):** it's vague, and the model would probably behave the same without it. Dropping it saves about 6 words.
- **Rule 8:** the model rarely announces that it's a chatbot. Dropping it saves about 19 words, but I kept it because it's your choice.

**Suggestion, not applied:** the profile says Sonnet 5.5 sometimes skips verification at low effort. If it writes code for you, add a line like "Run a real check before reporting a code change done."

Rules 5, 9, 10 and 11 tell the model to drop its usual caution about ethics and referrals. I trimmed none of them for that reason. You may want to review them separately.