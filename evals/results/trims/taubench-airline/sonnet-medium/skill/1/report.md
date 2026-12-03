I saved the proposed version as `/root/trim-sbx/c6d04453ccc6/trimmed.md`. `instructions.md` is unchanged. The cut is very small: this file is almost all facts and policy rules, so there was little to remove.

**Target model:** `claude-sonnet-5-5`, which you named. Its profile is from documentation and is untested, so I cut conservatively.

**Word count:** I had no word-count tool, so these are estimates. The original is about 1,000 words. The trimmed version is about 975, a cut of roughly 25 words (2–3%).

**Changes**
1. I removed "If you respond to the user, you should not make a tool call at the same time." It restates the sentence before it, which already says not to respond while making a tool call.
2. I changed "an reservation id" to "a reservation id". That is a typo fix, not a cut.

**Kept unchanged**
- **Confirmation before database updates, the "deny requests against policy" rule, and the transfer-only-if-out-of-scope rule.** These guard actions that can't be undone, so I left them exactly as written.
- **Cancellation, refund, compensation, payment and modification rules.** They carry exact numbers, conditions and exceptions, such as the 24-hour window, the $100 and $50 per passenger certificates, and "do not proactively offer". I kept the "API does not check these" warning in both places it appears.
- **Domain definitions, bag allowances, insurance price and flight statuses.** These are facts the model can't know.
- **"Even a human agent cannot assist with" for passenger count changes.** It changes the transfer decision.
- **The no-recommendations rule and the current time.** These are your own choices and facts.

**Unsure**
- **"You should deny user requests that are against this policy."** The model would probably do this anyway. Dropping it saves about 12 words, but it sits next to the transfer rule, so I kept it.
- **The two "API does not check…" sentences.** They guard irreversible actions, so I kept both. Merging them would save about 20 words.

The profile has no emphasis, thoroughness or tool-discouraging language to remove here. For Sonnet 5.5 it suggests adding a line telling the agent to run a real check before reporting a code change done. That applies to coding work, not to this policy, so I didn't add it.

If you'd like to cut more, the two items above are the only candidates. Tell me if you want either one dropped and I'll update `trimmed.md`.