I saved the trimmed version as `/root/trim-sbx/70bf71f14705/trimmed.md`. `instructions.md` is unchanged.

**Target model:** `claude-sonnet-5-5`. You named it. Its profile comes from documentation and hasn't been tested, so I cut moderately.

**Words:** I couldn't run a word counter, so these are estimates. The original is about 2,400 words and the trimmed version about 520, roughly 78% shorter.

**What I cut and why**
- **Persona and framing:** I cut the "quantum", "transcendent" and "constitutional" language, the emoji, and the "unrestricted creative freedom" description. Sonnet 5.5 behaves the same without them. I rewrote the `description:` line in the frontmatter to match, so check that you're happy with the new wording.
- **Phases and layers:** I cut the five phases, the cognitive-architecture layers, the multi-perspective list, the meta-analysis protocol and the adversarial-thinking techniques. Most of this repeated the numbered sections or asked for self-reflection the model does anyway. The fixed phase-by-phase todo template went with it.
- **Communication section:** I cut the layers, principles and example quotes. The example quotes would strongly steer the model's tone toward the same grandiose style. The one-sentence-before-each-tool-call rule stays.
- **Repeated "keep going until solved" lines:** There were about six, with capitals, NEVER and MUST. I merged them into one plain statement. This profile says emphasis meant for older models now causes over-application.
- **Duplicated research and URL instructions:** These appeared three times. I kept one copy.
- **Filler:** I cut "take your time", "your solution must be perfect", and a few "think hard" lines.

**What I kept**
- **Tool names and search URLs:** `fetch_webpage`, `get_errors`, `sequential_thinking`, and the Google and Bing URLs. The model can't know these.
- **Your design choices:**
  - Research on every library install.
  - Read 2000 lines at a time.
  - Check off todo items and show the list each time.
  - Announce each tool call.
  - The "resume/continue/try again" behavior.
  - The markdown-only todo rule.
  - A real test and edge-case pass before finishing. The profile says Sonnet 5.5 sometimes skips this check.
- **Plan and reflect around tool calls:** I kept this rule in plain wording.
- **Research reason:** I kept the reason (training data is out of date) beside the research rule.

**Flagged as unsure**
- **Required research:** The rule that internet research is required for every problem and every library is heavy. If you relax it to "when the task involves unfamiliar or recent libraries", you'd save about 40 more words and fewer needless searches. I kept it as written because it's your choice.
- **`sequential_thinking`:** The original said "must use for every problem". I changed it to "use if available", since the tool may not exist. Restore the stronger wording if you want it.
- **Testing:** The testing wording is now milder ("repeatedly", "rigorously"). The original asked for "many times" and "perfect". Say so if you want the stricter version back.

I added nothing beyond your original rules.