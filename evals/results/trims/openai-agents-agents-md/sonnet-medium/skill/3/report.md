I saved the proposed version as `/root/trim-sbx/c4712ef6b42d/trimmed.md`. `instructions.md` is unchanged. The cut is small, about 2%, because almost every line is an author choice or a fact the model can't know.

**1. Target model:** `claude-sonnet-5-5`, which you named. Its profile is from documentation and has not been tested, so I cut conservatively.

**2. Word count:** I had no counting tool, so these are estimates. The original is about 3,000 words. The trimmed version is about 60 words shorter.

**3. Changes**
- **Documentation tiers:** I removed "Repeat passing checks only when changed content or unresolved concerns warrant it." The Testing section already says to reuse passing checks unless failures or unresolved concerns justify more work.
- **Translation review:** I removed "Editorial changes that preserve meaning skip this review." The Editorial tier row already says to skip cross-language review.
- **Testing:** I changed "Use focused checks during iteration; run applicable final gates via the skill table after clean review." to "Use focused checks during iteration." The skill routing table already sets when the final gates run. This is the only unsure cut. It saves about 12 words, and you can restore it if "after clean review" matters to you.
- **Formatting:** I removed a stray blank line between two security bullets.

**4. What I kept**
- **Git and GitHub limits:** No pushing, no PRs, and approval before branches or worktrees. Also the rule that skills and local drafts grant no Git authority.
- **Compatibility and security rules:** Positional order, released contracts, trust boundaries and redaction.
- **Documentation limits:** Not editing generated translations, and the timing rule for docs on unreleased behavior.
- **Facts the model can't know:** The paths, commands, skill names, status labels and output formats.
- **Wording:** The profile says Sonnet 5.5 follows wording closely, so I changed none of it.
- **Sonnet-specific cuts:** The profile lists tool-use discouragement and old workarounds as cuts. I found none in the file.

**Suggestion, not applied:** The profile says Sonnet 5.5 sometimes skips a real check before reporting a code change done, at low effort. The `code-change-verification` gate partly covers this. If you run it at low effort, consider adding "Run a real check before reporting a code change complete."