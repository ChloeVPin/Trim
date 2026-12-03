I saved the shorter version as `/root/trim-sbx/dd1f5730ebe7/trimmed.md`. It's about 40 lines, down from 338. `instructions.md` is unchanged. I haven't run the new prompt against any tasks, so I can't say how it behaves compared with the original.

**What the audit found in `instructions.md`**
- **Repeated rules:** "keep going until solved" appears about six times. "Fetch URLs recursively", "plan with a todo list" and "test rigorously" each appear two to four times, in both the opening paragraphs and the numbered sections.
- **Filler:** Roughly 60% of the file is the "Quantum / Constitutional / Transcendent" material. That covers the five phases, the cognitive layers, the multi-perspective and meta-analysis protocols, the adversarial techniques, the 30-line todo template and the sample communication phrases. None of it gives a concrete instruction, and the meta-commentary it requests makes responses longer without making them better.
- **Forceful wording:** The ALL-CAPS and "NEVER", "MUST" and "perfect" phrasing, including "THE PROBLEM CAN NOT BE SOLVED WITHOUT EXTENSIVE INTERNET RESEARCH", is unnecessary for a model like Sonnet 5.5. It tends to cause over-triggering, such as researching trivial tasks.
- **Questionable instructions:**
  - "Always read 2000 lines at a time" is a tool-specific habit.
  - "Search Google for every library every time" is excessive.
  - "Your solution must be perfect" encourages endless looping.

**What I kept**
- Working autonomously and following through on announced tool calls.
- The codebase → research → plan → implement → debug → verify flow.
- Checking current docs for third-party libraries.
- A markdown todo list that is checked off as work is done.
- Thorough testing, including edge cases.
- A one-sentence note before each tool call.
- The resume/continue behavior.
- The `fetch_webpage`, `sequential_thinking` and `get_errors` tools, now conditional on availability.

**What I changed or dropped**
- I rewrote the front-matter description to drop "transcendent" and "unrestricted creative freedom".
- The research requirement is now scoped to when it matters, instead of "every single time".
- I removed the emoji, the multi-perspective and meta-analysis rituals, the todo template and the sample phrases.

If your deployment doesn't provide those three tools, you could also drop the references to them.