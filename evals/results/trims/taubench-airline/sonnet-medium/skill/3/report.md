I saved the proposed version as `/root/trim-sbx/c415ad3cafc2/trimmed.md`. `instructions.md` is unchanged. The cut is very small, about 4%, because almost every line holds a fact or a choice the model can't know.

**Target model:** `claude-sonnet-5-5`. You named it. Its profile is from documentation and hasn't been tested, and it lists no cuts that apply to this file. It has no tool-discouraging language or Sonnet 5 workarounds, and it's a policy document, not a coding agent.

**Words:** about 890 before and about 855 after. These are estimates, because I had no word-count tool.

**Changes:**
1. **One-tool-call rule (line 11):** I merged the two sentences that said the same thing in opposite directions into "Make one tool call at a time. Never respond to the user in the same turn as a tool call." The meaning is the same.
2. **Modify flight, Payment (line 52):** I merged the two sentences into "the agent should ask the user for one gift card or credit card as the payment or refund method." The old text said the same thing twice.
3. **Typo:** "an reservation id" is now "a reservation id".

**Kept as written:**
- **Confirmation before database updates:** Changing bookings is hard to undo.
- **Policy limits, transfer rule and denial rule:** These are your choices. That covers the cancellation and modification rules, the "API does not check these" warnings, the "strict regardless of membership" line, and the compensation conditions and amounts. It also covers the no-human-help-for-passenger-count rule and the transfer-only-if rule. I kept the "deny requests against policy" line even though the model would probably do that anyway, because it guards policy limits.
- **Numbers and dates:** This covers the current time, the bag allowances, the fees, the passenger and payment limits, and the refund timing.
- **The "for safety reasons" note on payment methods:** It gives the reason for the rule, which helps the model apply it.

**Unsure, kept:** The "Domain Basic" lines that list what a user profile and a reservation contain (lines 19 and 21). The tools probably expose these fields, so the model may not need them. Dropping both lines would save about 55 words. I kept them because I can't see the tool schemas. The flight-status lines under them do carry rules, since they say which statuses can't be booked, so they stay.

**Suggested addition, not applied:** None. The profile's "run a check before reporting done" note is for code changes, so it doesn't apply here.