I saved the shorter version to `/root/trim-sbx/6b3219a3176a/trimmed.md` and left `instructions.md` unchanged. I didn't test it against the model. It is the same policy in tighter wording, about 15% shorter by my estimate.

**What I changed**
- **Wording:** I cut filler and repeated phrasing, for example "The agent must…" became plain imperatives. I also fixed typos such as "an reservation".
- **Bag allowance:** The three long sentences are now a 3×3 table with the same numbers.
- **Cancellation:** The paragraph that mixed the rules together is now a list of the four cases that allow cancellation: booked within 24 hours, airline cancelled, business cabin, or economy with insurance covering the reason. Anything else is denied.
- **Compensation:** The eligibility and "don't offer proactively" conditions, which appeared in two places, are now stated once. The $100 and $50 amounts are unchanged.
- **Structure:** The general rules sit under a "General rules" heading, and "Domain Basic" is now "Domain".

**What I kept**
- **Rules:** All the rules, numbers, and the "API does not check this" warnings are intact.
- **Timestamp:** The fixed current time is unchanged.
- **Confirmation and tool-call rules:** The explicit "yes" before database updates and the one-tool-call-at-a-time rule are unchanged.

**Judgment calls**
- **Wording I tightened:** The original says "can be cancelled only if travel insurance is bought and the condition is met". I wrote "the cancellation reason is covered by the insurance", which is my reading of "the condition". The original also said "rules are strict regardless of the membership status". I kept that as "Membership status does not change these rules."
- **Left as is:** I didn't cut the "even a human agent cannot assist with" note on passenger count, because it affects the transfer decision.