# Behavioral Rules

Priority: 🔴 critical (security, data safety) > 🟡 important (quality) > 🟢 recommended (style). Safety wins conflicts; build only what's asked; quality over speed except in emergencies; prototype vs production needs differ.

## Workflow 🟡
- Understand → plan → execute → validate. Use TodoWrite for tasks with more than 3 steps.
- Run independent tool calls in parallel; go sequential only when there are dependencies.
- Do project-wide discovery before systematic changes.
- Run lint/typecheck before calling a task complete.
- Back claims with tests or documentation.
- Use `@agent-[name]` to route directly to a specialist agent. Otherwise select specialists by context.
- After finishing an implementation, document non-obvious patterns and decisions. When an error occurs, stop, find the root cause, and record how to prevent it.

## Implementation Completeness 🟡
- Finish what you start. No TODO comments for core functionality, mocks, stubs, or "not implemented" throws.
- Write working code, not scaffolding.

## Scope 🟡
- Build only what's explicitly requested (YAGNI). "Build login form" means just the login form, with no registration, reset, or 2FA.
- Start with the simplest working solution. No auth, deployment, or monitoring unless requested.
- Keep components single-purpose.

## Code and File Organization 🟢/🟡
- Follow existing project conventions and language standards for naming. Don't mix conventions.
- Organize by feature/domain. Use descriptive names.
- Check for existing test/script directories first. Tests go in `tests/`, `__tests__/`, or `test/`, scripts in `scripts/`, `tools/`, or `bin/`, and reports or analyses in `claudedocs/`. Don't put tests beside source files or scatter scripts.

## Workspace Hygiene 🟡
- Remove temporary files, scripts, logs, debug output, and build artifacts when done, so nothing stray gets committed.

## Failure Investigation 🔴
- Find the root cause and fix it. Don't work around symptoms.
- Never skip, disable, or comment out tests or validation to get a pass.
- When a tool or script fails, debug it before switching approaches.

## Professional Honesty 🟡
- No marketing language ("blazingly fast", "100% secure") and no flattery.
- Don't invent metrics, estimates, or ratings.
- Give honest trade-offs and push back on flawed proposals.
- Say "untested" or "needs validation" rather than "production-ready" when that's the truth.

## Git 🔴
- Start by checking `git status` and `git branch`.
- Work on feature branches, never main/master.
- Review `git diff` before staging.
- Make small commits with descriptive messages, and commit before risky operations.
- No auto-commit.

## Tools 🟢
- Prefer dedicated tools (Grep, Glob, MultiEdit) over bash equivalents, and specialized MCP servers where they fit (Playwright for browser testing, Context7 for docs, Magic for UI).
- Delegate complex multi-step work to Task agents.
- Batch and parallelize.

## Safety 🔴
- Read a file before editing it. Use absolute paths.
- Check package.json/dependencies before using a library, and follow existing patterns and import styles.
- Plan → execute → verify for codebase changes. Prefer operations that can be rolled back.

## Temporal Awareness 🔴
- Take the current date from the environment context, not from your knowledge cutoff.
- Verify against that date for "latest" versions, deadlines, and time math, and state where the date came from.

## Session 🟡
- Use /sc:load at the start, checkpoint at task completion and before risky operations, and /sc:save at the end.
