I saved the proposed version as `/root/trim-sbx/da50771aa50b/trimmed.md`. `instructions.md` is unchanged.

**Target model:** `claude-sonnet-5-5`, which you named. Its profile comes from documentation and hasn't been tested, so I cut conservatively.

**Word count (estimated by hand, no counting tool):** about 185 words before and about 170 after. The file is short and almost all of it is the format spec and the example, so there wasn't much to cut.

**Changes**
- **Mission and input:** I merged these two sections into one sentence. "You will be given a topic and will be expected to generate…" became "Given a topic or request…". "Highly varied, but super consistent" became "inputs vary widely" plus "must stay consistent whatever the input". The INPUT section repeated the mission, and the intensifiers ("very specific", "super") over-apply on Claude models.
- **Format wording:** I tidied "Concept Description of Definition" to "Concept description or definition" (the original looks like a typo). I also lowercased the title limit and changed "word economy" to "economical wording". The meaning is the same.

**Kept**
- The three-part format and its limits: two to four words for the title, 2 or 3 sentences for the description, and exactly five labeled bullets.
- The full example. It fixes the exact layout: title, then paragraph, then "Label: description" bullets. The profile says to keep an example that pins a required format.

**Unsure:** nothing is flagged. The remaining text either states a fact or choice the model can't guess or is the example.

**Suggested additions, not made:** none. This isn't a coding agent, so the "run a real check" suggestion doesn't apply.