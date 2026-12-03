I saved the proposed version as `/root/trim-sbx/e78075eb7507/trimmed.md`. `instructions.md` is unchanged. The cut is small, about 60 words, because nearly every line carries a choice only you could have made.

**Target model:** `claude-sonnet-5-5`, which you named. Its profile comes from documentation and hasn't been tested, so I cut conservatively.

**Word count:** I had no counting tool, so these are estimates. Before it was about 2,750 words, and after it is about 2,690, roughly 2% shorter.

**Changes**
1. **Authority and workflow, line 6:** I removed "Do not request generic permission to continue." The sentence before it already says to stop only for a scope decision, missing authority or an external blocker, so this repeated it.
2. **Documentation verification, after the tier table:** I removed "Repeat passing checks only when changed content or unresolved concerns warrant it." Testing, line 93, already says to reuse passing checks unless failures or unresolved concerns justify more work, and that rule covers docs too.
3. **Whitespace:** I removed a stray blank line between two bullets in the security section.

**What I kept**
- **Rules about Git, GitHub, approvals and release:** no push, PR or GitHub mutation, approval before branch changes, the release handoff, and the docs timing rules are unchanged, including their conditions and exceptions.
- **Repo-specific facts:** paths, commands, skill names, import rules, `ScriptedModel` and the other test utilities, and the PR template path stay, since the model can't know them.
- **Scope, compatibility and review criteria:** these are your own policy choices and are worded precisely. Shortening them would change behaviour.
- **Skill routing table, including the "Lightweight review does not waive this gate" rule:** the model wouldn't infer these on its own.
- **Verification gates:** the profile says Sonnet 5.5 sometimes skips real checks at low effort. The `code-change-verification` and final-review gates cover that, so I left them alone.
- **No emphasis or discouraging-tool language:** the file has none of the capitalised wording, "be thorough" lines or tool-use limits that the profile says to cut.

**Unsure, not cut**
- **The long "Python constructibility…" bullet (about 130 words):** the model might apply a shorter version well, but the exact exclusion list and the consequence list look deliberate. Cutting it could save about 60 words.
- **The Japanese, Korean and Chinese translation-review bullet (about 110 words):** this is a heavy process rule. If you rarely edit translatable docs, it could shrink to about 50 words. I left it as written.

I'd approve the three changes above and leave the rest.