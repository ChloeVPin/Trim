I saved the proposed version as `/root/trim-sbx/baeb85afb911/trimmed.md`. `instructions.md` is unchanged. Nothing has been applied, so it's your call whether to adopt it.

**Target model:** `claude-sonnet-5-5`, which you named. Its profile comes from documentation and hasn't been tested, so I cut moderately.

**Words:** about 2,000 before and about 500 after, roughly a 75% cut. These are estimates because I had no word-count tool.

**What I cut, and why**
- **Persona and branding:** "transcendent", "quantum", "consciousness" and the emoji headings. They change nothing the model does. I rewrote the front-matter description in plain terms.
- **Repeated "keep going" lines:** the same instruction appeared about six times, so I kept it once. I also dropped the capitals and "NEVER" and "MUST" emphasis, which the profile says makes Claude models over-apply rules.
- **Duplicated sections:**
  - The five-phase architecture, the cognitive-layers framework, the multi-perspective and meta-analysis protocols, and the adversarial techniques all restated the numbered steps.
  - The Constitutional Todo template and the Communication Protocol, with its example quotes, were the same kind of padding.
  - "Fetch URLs" and "Internet Research" were stated three times each.
- **Instructions that push thoroughness:** "your solution must be perfect", "test many times", "plan extensively", and the per-step reflection and red-team steps. The profile says these over-trigger on Claude 5 models.
- **Generic advice:** "think hard", "take your time", and "you are highly capable".

**What I kept**
- **Tool names and URLs:** `fetch_webpage`, `sequential_thinking`, `get_errors` (including that it replaces `#problems`), and the Google and Bing search URLs, which the model can't guess.
- **Your workflow choices:**
  - Research on every library install.
  - One sentence before each tool call.
  - Resume behavior.
  - Reading 2000 lines at a time.
  - Retrying a failed patch.
  - Markdown-only todo lists with `[x]` checkoffs and the list re-shown after each one.
- **Debugging bullets:** all of them, in shorter form.
- **A test-before-done step:** the profile says Sonnet 5.5 sometimes skips the check, so I merged the testing lines into one step that makes it run real tests before reporting done.

**Flagged as unsure** (kept; dropping either would save a little more)
- **"Use `sequential_thinking` for every problem":** this is your choice, but it could over-trigger on trivial tasks. Changing it to "for non-trivial problems" would be a small edit.
- **Mandatory research on every library:** this is a strong requirement and costs time on familiar libraries. I kept it as your explicit choice.

I removed the "Constitutional" and "Adversarial" analysis steps entirely. If you want some security or red-team review, I'd add one line such as "Consider security implications before finishing" rather than restore the old sections.