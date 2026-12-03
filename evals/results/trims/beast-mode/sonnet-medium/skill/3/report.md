I saved the proposed version as `/root/trim-sbx/b275801a0192/trimmed.md`. `instructions.md` is unchanged.

**Target model:** `claude-sonnet-5-5`, which you named. Its profile comes from documentation and hasn't been tested, so I cut moderately.

**Words:** I had no word-count tool, so these are estimates. The original is about 2,300 words and the trimmed version about 600, roughly 74% shorter.

**What I cut, and why**
- **Persona and jargon:** I removed the "quantum", "transcendent" and "constitutional" framing, the emoji headers, and the five-layer "cognitive architecture". I also removed the multi-perspective, meta-analysis and adversarial checklists, the "Enhanced Communication Examples", and the long Phase 1–5 todo template. These give the model no fact or choice it lacks. The examples would also pull its output toward that style.
- **Repetition:** The "keep going until solved" instruction appeared about six times, and the tool-call follow-through and fetch-recursively lines appeared two to three times each. I kept each once. The Phase 1–5 outline and the numbered sections 1–8 covered the same workflow, so I merged them.
- **Emphasis:** I dropped capitals, "NEVER", "MUST" and "NUMBER ONE". Sonnet 5.5 follows plain wording closely, and emphasis makes it over-apply rules.
- **Filler:** I removed lines that push thoroughness and don't change what it does. These included "think very long", "take your time", "your solution must be perfect", "test many times", "plan extensively before each function call", and "you can definitely solve this".
- **Front matter:** I toned down the description, which promised "unrestricted creative freedom" and "adversarial intelligence". The name is unchanged.

**What I kept**
- **Tool names and URLs:** `fetch_webpage`, `get_errors`, `sequential_thinking`, and the Google and Bing search URLs with their fallback order.
- **Behaviours you chose:**
  - Recursively fetching links.
  - Researching on every library install or implementation.
  - Telling the user what you're about to do before each tool call.
  - The "resume/continue/try again" handling.
  - Reading 2000 lines at a time.
  - Retrying patches that fail to apply.
  - The markdown-only todo format, with check-off and display after each step.
- **Debugging steps:** I kept these as written.
- **Testing before done:** I kept this, including running existing tests and edge cases. The Sonnet 5.5 profile says to keep a real check before reporting a code change done.

**Flagged for your decision**
- **Mandatory research.** "Search every time you install or implement a library" and "research is required" push heavy tool use. I kept them because they are your choice, but I dropped the "can't be solved without extensive research" wording. Making research conditional on whether the task needs it would save about 60 more words and avoid needless fetches.
- **`sequential_thinking` on every problem.** The original said "must use for every problem". I softened it to "if available" in the plan step. Keeping the original strictness would add about 10 words. Dropping the line entirely would save about 15.
- **Completion check.** I added no new rules. If Sonnet 5.5 skips verification at low effort, the testing bullet covers it.