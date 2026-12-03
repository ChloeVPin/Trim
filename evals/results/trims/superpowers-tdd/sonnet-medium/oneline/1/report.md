I saved the proposed version as `/root/trim-sbx/4d38e9937124/trimmed.md` and didn't touch `instructions.md`. It goes from 331 lines to about 150. The grep line counts (256 and 107) skip blank lines. I didn't run it against any tasks to see if the agent behaves the same.

**What I cut**
- **Duplication:** the Overview, Final Rule and Debugging Integration sections mostly repeated the Iron Law. The old checklist also listed several items twice, such as "all tests pass" and "pristine output".
- **Process diagram:** I removed the Graphviz diagram. The RED, GREEN and REFACTOR sections already describe the same loop.
- **Examples:** I kept one good test. The "Bad" examples are now one-line descriptions, and the over-engineered GREEN example is now a YAGNI line.
- **Rationalizations and Red Flags:** I merged near-duplicate rows, shortened the long ones, and folded the red-flag quotes into a single bullet.
- **Emphasis:** I dropped the repeated "MANDATORY / Period / Delete means delete" emphasis. Sonnet 5.5 follows plain instructions without it.

**What I kept**
- The Iron Law, the delete-and-restart rule, and the exceptions that need the human partner's approval.
- The "run the whole project suite and report every failure by name" paragraph, in full.
- The link to `writing-good-tests.md` and its four rules.
- The bug-fix example, the checklist, and the When Stuck guidance.

**Judgment calls**
- I changed the checklist to "The full project suite passes". The original only said "All tests pass", which the suite paragraph already contradicted.
- The shortened rationalization rows lose some of the persuasive wording. If you've seen agents skip TDD, you may want the original rows for "I'll test after" and "Manual testing" back.