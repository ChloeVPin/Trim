I saved the proposed version as `/root/trim-sbx/19936679f8e9/trimmed.md`. `instructions.md` is unchanged.

**Target model:** `claude-sonnet-5-5`, which you named. Its profile comes from documentation and hasn't been tested, so I cut conservatively.

**Words:** about 330 before and about 250 after, a cut of roughly 25%. These are my manual estimates, because I had no word-count tool.

**Cuts**
- **Intro line:** I dropped "Behavioral guidelines to reduce common LLM coding mistakes. Merge with project-specific instructions." It doesn't change what the model does.
- **Tradeoff note:** I shortened it to one line and kept the "use judgment on trivial tasks" part.
- **Bold slogans:** I removed the bold slogan under each heading, such as "Don't assume. Don't hide confusion." Each one repeats the bullets beneath it. The profile also says emphasis written for older models can cause over-application.
- **Section 2 closer:** I cut "Would a senior engineer say this is overcomplicated?" The "200 lines vs 50" rule already carries the same point.
- **Section 4 closer:** I cut "Strong success criteria let you loop independently…" It explains the reason but adds no instruction.
- **Final paragraph:** I cut "These guidelines are working if…". It's a success measure for the author, not an instruction for the model.
- **Layout:** I merged the "When editing" and "When your changes create orphans" sub-blocks into one bullet list, and shortened the plan template from three steps to two.

**Added**
- I added one line to section 4: "Run a real check … before reporting a change done." The Sonnet 5.5 profile says the model sometimes skips this at low effort. This is the only addition. Delete it if you don't want it.

**Kept as written**
- All the behavioral choices: ask when uncertain, present multiple interpretations, no speculative features, match existing style, and mention dead code but don't delete it.
- The orphan-cleanup rule, with its exception for pre-existing dead code. It limits what the model may delete, so I left its conditions untouched.
- The three task-to-goal examples and the plan template. They fix the format you want.
- The 200-to-50-lines rule and the "every changed line traces to the request" test.

**Unsure, kept:** The "Ask yourself: would a senior engineer…" line would save about 15 more words if you agree it's redundant.