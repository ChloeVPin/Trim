I saved the proposed version as `/root/trim-sbx/18b13d11ff36/trimmed.md`. I didn't touch `instructions.md`. I didn't run any checks, such as diffing the rules, so the claim that nothing was lost comes from my own read-through.

**Audit findings**
- The policy is already dense, and almost every line is a rule the agent needs. I cut wording, not rules, so the trimmed version is shorter but not dramatically so.
- **Wordy phrasing:** Several sentences said the same thing in more words than needed. For example, the one-tool-call rule was stated twice in one bullet, and "cannot be booked" was repeated for each flight status.
- **Typos and grammar:** "an reservation id" and "Domain Basic" are fixed.
- **Bag allowance:** This was a long run-on paragraph. It's now a 3×3 table with the same values.
- **Cancellation rule:** This was a dense compound sentence. It's now a bulleted list of the conditions under which cancellation is allowed. The logic is the same.
- **Compensation:** I moved the eligibility conditions into a single line instead of repeating them in each bullet.
- **Kept as is:** The timestamp, the confirmation requirement, the "API does not check these" warnings, and the "do not offer proactively" rule. Those guard against likely mistakes, so I left them in.

**Suited to claude-sonnet-5-5**
- The model follows structured, direct instructions well, so I dropped the filler and kept the rules explicit.
- I did not add any new behavior.

**Things to check**
- The original wording of the insurance condition was "the condition is met". I read it as the health or weather reasons mentioned in the insurance rule. If you meant something broader, adjust that bullet.
- I rewrote the compensation rule as "eligible / not eligible" up front. This matches the original's two conditions, but please confirm it matches your intent.