I saved the shorter version as `/root/trim-sbx/cd76c88602bb/trimmed.md`. It's roughly 40% shorter. I didn't open it again after writing it, and I didn't run it against a model. `instructions.md` is unchanged.

**What I cut**
- **Rationalization table and red-flags list:** I merged them into one short paragraph and one bullet list. Sonnet 5.5 doesn't need each excuse rebutted at length.
- **Graphviz diagram:** The RED/GREEN/REFACTOR sections already say the same thing.
- **Good/Bad code pairs:** I kept one test example. The over-engineered "bad" implementation and the "good" implementation are now described in a sentence.
- **Bug-fix example:** I condensed it from full code and shell output to five lines.
- **Repeated statements:** I removed the repeated "delete means delete", "no exceptions" and "start over" lines, and the duplicated checklist items.

**What I kept on purpose**
- The Iron Law, the delete-and-restart rule, and the mandatory verify-RED and verify-GREEN steps.
- The paragraph on running the project's full suite. It also says to report every failure by name, including ones you didn't cause.
- The link to `writing-good-tests.md` and its four rules.
- The exceptions that need your human partner's permission.
- The "When Stuck" guidance, the debugging rule, and the checklist.

**Risks**
- The Iron Law is now less emphatic. If you've seen the model rationalize skipping tests, restore some of the rationalization table.
- I haven't checked that `writing-good-tests.md` exists, so the link may point at nothing.