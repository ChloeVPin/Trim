I saved the shorter version as `/root/trim-sbx/8d6d2276c53d/trimmed.md` and didn't touch `instructions.md`. I didn't measure the size, but it's noticeably shorter. I haven't run it against any test conversations.

**What I cut**
- Wordy and redundant phrasing, such as the doubled "do not respond while making a tool call" sentence.
- Some stray grammar ("an reservation") and repeated "the agent must/should" wording, so the rules read as direct instructions.
- The long baggage paragraph, which is now a 3×3 table (member tier by cabin).
- The cancellation rule, which is now a list of conditions, any one of which allows cancellation. I also dropped the "and the condition is met" wording. It now says the insured reason must apply, which is how I read the original.
- The compensation eligibility rules, which were stated three times. They now appear once, with the not-eligible case next to them.

**What I kept**
- All the actual rules, numbers and limits: the confirmation requirement, one tool call at a time, the passenger and payment limits, the $50 and $30 fees, the 24-hour window, and the $100 and $50 certificate amounts.
- The warnings that the API doesn't check the flight-change and cancellation rules, so the agent has to verify them first.
- The current-time line.

**Judgment calls**
- I added "Only this status can be booked" under "available". The original implied it by saying the other statuses can't be booked.
- I left the rule wording close to the original rather than rewriting it more loosely. A policy like this is easy to break if a trimmed rule drifts from the original.