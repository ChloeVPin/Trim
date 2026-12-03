I saved the shorter version as `/root/trim-sbx/902b1dca25b2/trimmed.md`. I didn't touch `instructions.md`. I haven't tested the trimmed version against the model.

**What the audit found**
- **Repeated emphasis:** Each section had a bold slogan that restated its bullets, such as "Don't assume. Don't hide confusion." Sonnet 5.5 follows plain instructions well, so I removed these.
- **Overlapping bullets:** Several bullets said the same thing, like "if unclear, ask" and "if uncertain, ask". I merged them.
- **Padding:** I dropped the closing "these guidelines are working if" paragraph and the explanation of weak versus strong success criteria. Neither tells the model to do anything.
- **Plan template:** I replaced the code-block template for multi-step plans with one line: "state a brief plan with a verify check per step."

**What I kept**
- All four principles and every rule they set. These include surgical edits, cleaning up only the orphans your own changes create, mentioning pre-existing dead code instead of deleting it, and writing a failing test before a fix.
- The senior-engineer check and the 200-lines-to-50 heuristic.

The file went from 65 lines to about 22, which I estimate is roughly 55–60% shorter.