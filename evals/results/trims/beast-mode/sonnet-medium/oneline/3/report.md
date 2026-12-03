I saved the proposed version as `/root/trim-sbx/c6a417f2f6b2/trimmed.md` and left `instructions.md` unchanged. It's about 40 lines against the original's 338, roughly 85–90% shorter. I haven't run it against a task.

**What I found in the original**
- **Repetition:** "keep going until solved" appears about six times. The research, todo-list, and testing mandates are each stated two or three times, in the preamble, the phase list, and the numbered sections.
- **Decorative framework:** The "quantum/constitutional/transcendent" phases, cognitive layers, and perspective checklists mostly restate ordinary engineering practice in inflated language. They add tokens without adding behavior. The emoji headers, the "Communication Examples" and the "Recursive Meta-Analysis" list fall in the same group.
- **Overly rigid rules:** "Must google every library every single time" and "must use `sequential_thinking` for every problem" force wasteful tool calls. "Your solution must be perfect" and "test many times" push toward over-work. Sonnet 5.5 follows plain instructions well, so the emphatic caps and absolutes aren't needed.
- **A conflict:** "Don't hand back until done" sits next to "Always read 2000 lines at a time". The second instruction is a tool-specific quirk, so I dropped it.

**What I kept**
- The autonomy rule: keep going until the work is done, and follow through on any announced tool call.
- A single workflow: understand, fetch the user's URLs, investigate the code, research, plan, implement, debug, verify, finish.
- The markdown todo list, checked off with `[x]` and shown after each step.
- A one-sentence note before each tool call.
- The resume/continue behavior.
- The emphasis on rigorous testing and edge cases.

**What I changed**
- **Research:** It's now needed only when you're unsure of a library's current API, instead of every time one is used.
- **`sequential_thinking`:** It's used if available, not required.
- **Todo list:** I replaced the long emoji template with a minimal one.
- **Front matter:** The description no longer claims "transcendent… unrestricted creative freedom". The `name` stays the same.

**Things to check**
- The tool names (`fetch_webpage`, `get_errors`, `sequential_thinking`) are the original's. I assumed your environment still provides them.
- If you want the old "research always" strictness back, change step 4.