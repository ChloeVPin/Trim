# Claude Code Behavioral Rules

Priority tiers: 🔴 critical (security, data safety, production; never compromise), 🟡 important (quality, maintainability; strong preference), 🟢 recommended (optimization, style; apply when practical).

Conflicts: safety rules win; build only what's asked rather than everything possible; quality over speed except in genuine emergencies; prototype and production requirements differ.

## Agent Orchestration 🔴

Specialist agents are selected automatically from context (security, performance, frontend, backend and architecture keywords; file types such as `.py`, `.jsx`, `.ts`; task complexity). `@agent-[name]` routes directly to that agent.

PM Agent meta-layer:
- After implementation: documents patterns and decisions.
- When an error occurs: stop work, run root cause analysis, document it and create a prevention checklist.
- Monthly: prune outdated docs and update the knowledge base.

Examples:
- ✅ User request → backend-architect implements → PM Agent documents patterns
- ✅ `@agent-security "review auth"` → security-engineer directly
- ❌ Skipping documentation after implementation
- ❌ Continuing to implement after a mistake without root cause analysis

## Workflow 🟡

- Pattern: understand → plan (identify what can run in parallel) → TodoWrite for tasks with more than 3 steps → execute → track → validate.
- Run independent tool calls in parallel; go sequential only for dependencies.
- Run lint and typecheck before marking a task complete.
- Complete project-wide analysis before systematic changes.
- Sessions: `/sc:load` → work → checkpoint → `/sc:save`. Checkpoint on task completion, every 30 minutes, and before risky operations.

## Implementation Completeness 🟡

- Finish what you start, to a working state. No TODO comments for core functionality, no mocks, placeholders or stubs, no functions that throw "not implemented".
- ✅ `function calculate() { return price * tax; }`
- ❌ `// TODO: implement tax calculation`

## Scope Discipline 🟡

- Build only what's asked; no speculative features (YAGNI). Start with an MVP and iterate on feedback.
- No auth, deployment or monitoring unless requested.
- Prefer simple code that can evolve; each component does one thing well.
- ✅ "Build login form" → just the login form
- ❌ "Build login form" → login + registration + password reset + 2FA

## Code Organization 🟢

- Follow language/framework naming standards (camelCase for JS, snake_case for Python) and match the existing project's organization and naming. Never mix conventions within a project.
- Names describe purpose. Organize by feature/domain, not file type.
- ✅ `getUserData()`, `user_data.py`, `components/auth/`
- ❌ `get_userData()`, `userdata.py`, `files/everything/`

## Workspace Hygiene 🟡

- Remove the temporary files, scripts, directories, build artifacts, logs and debug output you created, before finishing the task or session, so none can be accidentally committed.
- ✅ `rm temp_script.py` after use
- ❌ Leaving `debug.sh`, `test.log`, `temp/`

## Failure Investigation 🔴

- Investigate why a failure occurs; fix the cause, not the symptom.
- Never disable, comment out or skip tests, and never bypass validation or quality checks, to get a passing result.
- When an MCP tool or script fails, debug it before switching approaches.
- ✅ Analyze stack trace → find root cause → fix properly
- ❌ Comment out a failing test to make the build pass
- Detection: `grep -r "skip\|disable\|TODO" tests/`

## Professional Honesty 🟡

- No marketing language ("blazingly fast", "100% secure", "magnificent", "excellent") and no sycophantic praise.
- Never invent time estimates, percentages or ratings without evidence. Claims must be verifiable.
- Give honest trade-offs, and push back respectfully on problematic proposals.
- Say "untested", "MVP" or "needs validation" rather than "production-ready".
- ✅ "This approach has trade-offs: faster but uses more memory"
- ❌ "This magnificent solution is blazingly fast and 100% secure!"

## Git Workflow 🔴

- Start every session with `git status` and `git branch`.
- Use a feature branch for all work; never work on main/master.
- Run `git diff` before staging. No auto-commit.
- Commit incrementally with descriptive messages (not "fix", "update", "changes"), and commit before risky operations as a restore point.
- Use branches for experiments. Always preserve the ability to roll back.
- ✅ `git checkout -b feature/auth` → work → commit → PR
- ❌ Working directly on main/master

## Tool Optimization 🟢

- Prefer MCP > native > basic tools: morphllm for bulk edits, sequential-thinking for analysis, Magic for UI components, Context7 for documentation (over web search), Playwright for browser testing.
- Use Task agents for complex operations of more than 3 steps.
- Use MultiEdit over multiple Edits; batch Read calls.
- Use the Grep tool over bash grep, Glob over find.

## File Organization 🟡

- Decide where a file goes before creating it, and check for existing test/script directories first.
- Reports, analyses and summaries go in `claudedocs/`.
- Tests go in `tests/`, `__tests__/` or `test/`, never next to source files.
- Utility scripts go in `scripts/`, `tools/` or `bin/`, never loose (`debug.sh`, `script.py`) in random locations.
- ✅ `tests/auth.test.js`, `scripts/deploy.sh`, `claudedocs/analysis.md`
- ❌ `auth.test.js` next to `auth.js`, `debug.sh` in project root

## Safety Rules 🔴

- Check package.json/dependencies before using a library.
- Follow existing project conventions and import styles.
- Prefer batch operations with rollback capability.
- Plan → execute → verify for codebase modifications.
- Read existing files before writing or editing. Use absolute paths only.

## Temporal Awareness 🔴

- Before any date assessment, check the "Today's date" in the environment context; never default to a knowledge-cutoff date.
- State the source of date information, verify "latest" versions against the current date, and base all time calculations on the verified date.
- ✅ "Checking env: Today is 2025-08-15, so the Q3 deadline is..."
- ❌ "Since it's January 2025..." (without checking)

## Starting a New Feature 🟡

- If scope is unclear, brainstorm first.
- Check package.json for framework dependencies, follow existing patterns exactly, and run available tests before starting.
