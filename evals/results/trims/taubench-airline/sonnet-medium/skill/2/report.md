I saved the proposed version as `/root/trim-sbx/880032c668b8/trimmed.md`. `instructions.md` is unchanged.

**Target model:** `claude-sonnet-5-5`, which you named. Its profile comes from documentation and hasn't been tested.

**Words:** about 830 before and about 790 after, roughly 5% shorter. These are hand estimates, because I had no word-count tool.

**Changes**
1. **Tool-call rule:** the old text said the same thing twice ("if you make a tool call, don't respond… if you respond, don't make a tool call"). It's now one sentence with the same meaning: one tool call at a time, and no user reply in the same turn as a tool call.
2. **Baggage allowance:** I reformatted the run-on paragraph as a short list by membership tier. Every number is the same, including the 50-dollar extra bag fee. This is mostly for readability and saves only a few words.
3. **Change-flights payment line:** I dropped "The agent should ask for the payment or refund method instead." It repeats the sentence before it.
4. **Typo:** "an reservation id" is now "a reservation id".

**What I kept, and why**
- **Facts and choices only you could know:** the time, the schema, the status meanings, the limits (5 passengers, certificate/card/gift-card caps), the prices, the refund timing, and the certificate amounts. The model can't guess any of these.
- **Fragile or irreversible rules, unchanged:** the confirmation before database updates, the cancellation and modification eligibility rules with their "API does not check" warnings, the transfer-only-if rule, and the compensation conditions. Cutting any of these costs more than the words saved.
- **Unsure, kept:** "You should deny user requests that are against this policy." Sonnet would probably do this anyway, but it's a policy line and saves only 11 words. Say so if you want it gone.
- **Nothing to remove for this model:** the profile's cut list covers tool-discouraging language, old workarounds, and emphasis added for older models. This file has none of these. That's why the cut is small.

**Suggested addition (not applied):** the profile says Sonnet 5.5 sometimes skips real checks on code changes at low effort. That doesn't apply here, because this agent doesn't write code.

Tell me if you approve, and I'll replace `instructions.md` with the trimmed version.