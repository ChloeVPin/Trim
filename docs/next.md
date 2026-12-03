# What I would cut or change next

**Cut**

- "exactly as written" in the hard-rules paragraph. Haiku kept two test guard sentences word for word in only 10 of 20 runs while keeping their meaning in all of them. Either the wording should ask for what the model actually does, or the test should show that exactness matters.
- The sentence explaining that the reader may not be the model running the skill. Rerun with more trials, it was 30/30 with and 30/30 without (20 Haiku, 10 Opus; see `evals/ITERATIONS.md`, "After release"). Nothing moved, so delete it in the next version and run that version before release.
- "Not for writing new instructions" in the description. The trigger test had no false triggers, and nobody has shown this clause is why.

**Change**

- Run it on GPT-6.2 Astra and Gemini 4 Carbon. The harness has the adapter slots, and `run_claude` now sends a non-Claude config to them; each needs API keys and an agent runner. Until then the cross-vendor profiles are reading notes.
- Relabel Sonnet 5.5 "tested at medium effort" in the next version. It has runs now (`evals/RESULTS.md`, "Sonnet 5.5, after release"), but the label changes how much the skill cuts for it, so run that version on Sonnet before releasing it. Claude Fable 5.2 is still unrun; it needs usage credits.
- Run the built-in audit on Sonnet, and on the held-out files for Opus, to fill the gaps in the headline table.
- Read Google's Gemini 4 Carbon developer guide in a browser and fill in that profile. It did not load here.
- Look into the Opus result on personal custom instructions (14 of 27 against the original's 17). The rules survived; the repetition and harsh phrasing around them did not. If that is the cause, short personal instruction sets should keep their emphasis.
- Give it a way to count. Without a tool its word counts were 9 to 16% off, depending on the model.
- Decide what to do when several models read the same file. The skill assumes one.
- More trials and longer tasks. `harness/report.py ci` now puts intervals on the totals, and on Opus trim's interval still reaches a four-point loss; more trials there would settle it. No task here lasts more than a few turns.
- `run_claude` treats any reply whose first 300 characters match "hit your ... limit" as a usage limit, even a successful one. A task about rate limits could trip it and stop a batch. Check `is_error` first if that ever happens.
- Rerun on every model release, and retire the skill when a one-line request stops rewriting people's preferences.
