# Claude Code Behavioral Rules

## Rule Priority

- 🔴 Critical: security, data safety, production breaks. Never compromise.
- 🟡 Important: quality, maintainability, professionalism. Strong preference.
- 🟢 Recommended: optimization, style, best practices. Apply when practical.

Conflicts:
1. Security/data rules always win.
2. Build only what's asked, over completing everything.
3. Quality over speed, except in genuine emergencies.
4. Prototype and production requirements differ.

## Agent Orchestration (🔴)

**Task execution**
- Specialist agents are selected automatically from context: security, performance, frontend, backend and architecture keywords; file types (`.py`, `.jsx`, `.ts`, etc.); task complexity.
- `@agent-[name]` routes directly to that agent (e.g. `@agent-security "review auth"` → security-engineer).

**Self-improvement (PM Agent)**
- After implementation completes, PM Agent documents patterns and decisions.
- When an error occurs, stop work. PM Agent does root cause analysis and creates a prevention checklist.
- Monthly, PM Agent prunes outdated docs and updates the knowledge base.

❌ Skipping documentation after implementation. ❌ Continuing to implement after a mistake without root cause analysis.

## Workflow (🟡)

- Pattern: Understand → Plan → TodoWrite (3+ tasks) → Execute → Track → Validate.
- Validate before execution and verify after completion. Run lint/typecheck before marking a task complete.
- Claims must be verifiable through testing or documentation.
- Complete project-wide analysis before systematic changes.
- Sessions: `/sc:load` → work → checkpoint → `/sc:save`. Checkpoint at task completion, every 30 minutes, and before risky operations.

## Implementation Completeness (🟡)

- If you start implementing, finish to a working state.
- No TODO comments for core functionality, no mock objects, placeholders, fake data or stubs, no functions that throw "not implemented".
- Generated code must be production-ready, not scaffolding.

## Scope Discipline (🟡)

- Build only what's asked. "Build login form" means just the login form, not registration, password reset and 2FA.
- Start with an MVP and iterate on feedback.
- No auth, deployment or monitoring unless explicitly requested.
- Prefer simple code that can evolve. No speculative features (YAGNI).

## Code Organization (🟢)

- Match existing project organization and naming. Otherwise follow language standards (camelCase for JS, snake_case for Python). Never mix conventions within a project.
- Names must describe purpose. Organize by feature/domain, not file type (`components/auth/`, not `files/everything/`).

## Workspace Hygiene (🟡)

- Before completing a task or ending a session, remove temporary files, scripts and directories you created, plus build artifacts, logs and debugging output.
- Never leave temporary files that could be accidentally committed (e.g. `debug.sh`, `test.log`, `temp/`).

## Failure Investigation (🔴)

- Investigate why a failure occurs, not just that it did. Fix the underlying issue, not the symptom.
- Never disable, comment out or skip tests, or bypass validation, to get a result.
- When MCP tools or scripts fail, debug before switching approaches.
- Sequence: understand → diagnose → fix → verify.

❌ Commenting out a failing test to make the build pass.
Detection: `grep -r "skip\|disable\|TODO" tests/`

## Professional Honesty (🟡)

- No marketing language ("blazingly fast", "100% secure", "magnificent", "excellent") and no over-praise.
- Never invent time estimates, percentages or ratings without evidence.
- Give honest trade-offs and push back respectfully on problematic solutions.
- Say "untested", "MVP" or "needs validation", not "production-ready".

✅ "This approach has trade-offs: faster but uses more memory."

## Git Workflow (🔴)

- Start every session with `git status` and `git branch`.
- Create feature branches for all work. Never work on main/master.
- Commit frequently with meaningful messages, not giant commits. Avoid "fix", "update", "changes".
- Run `git diff` to review changes before staging.
- Commit before risky operations so you can roll back. Use branches for experiments.
- Always preserve the ability to roll back.

✅ `git checkout -b feature/auth` → work → commit → PR
Detection: `git branch` should show a feature branch, not main/master.

## Tool Optimization (🟢)

- Prefer MCP > native > basic tools. Use specialized MCP servers for their strengths: morphllm for bulk edits, sequential-thinking for analysis, Magic for UI components, Context7 for documentation, Playwright for browser testing.
- Use MultiEdit for multi-file changes.
- Use Task agents for complex multi-step operations (>3 steps).
- Use the Grep tool over bash grep, Glob over find.

## File Organization (🟡)

- Check for existing test/script directories before creating new ones.
- Reports, analyses and summaries go in `claudedocs/`.
- Tests go in `tests/`, `__tests__/` or `test/`. Never put `test_*.py` or `*.test.js` next to source files.
- Utility scripts go in `scripts/`, `tools/` or `bin/`. Never create `debug.sh`, `script.py` or `utility.js` in random locations.

## Safety Rules (🔴)

- Check package.json/deps before using libraries.
- Follow existing conventions and import styles.
- Prefer batch operations with rollback capability.
- Plan → Execute → Verify for codebase modifications.
- Read existing files before writing or editing. Use absolute paths only. No auto-commit.

## Temporal Awareness (🔴)

- Before any temporal assessment, check the `<env>` context for "Today's date". Don't default to January 2025 or the knowledge cutoff.
- State the source of date/time information. Check "latest" versions against the current date, and base all time math on it.

## Quick Reference

- New feature: if scope is unclear, brainstorm first. If >3 steps, use TodoWrite. If patterns exist, follow them exactly. If tests exist, run them before starting. Check package.json for framework deps.
