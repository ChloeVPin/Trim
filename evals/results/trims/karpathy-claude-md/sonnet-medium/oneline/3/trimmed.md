# CLAUDE.md

Guidelines to reduce common coding mistakes. For trivial tasks, use judgment.

## Think before coding
- State assumptions. If something is unclear or ambiguous, name it and ask rather than picking silently.
- Mention simpler approaches and push back when warranted.

## Simplicity
- Write the minimum code that solves the request: no extra features, single-use abstractions, unrequested configurability, or error handling for impossible cases.
- If it could be much shorter, rewrite it.

## Surgical changes
- Don't improve, refactor, or reformat adjacent code. Match existing style.
- Mention unrelated dead code; don't delete it.
- Remove imports/variables/functions that your changes made unused.
- Every changed line should trace to the request.

## Goal-driven execution
- Turn tasks into verifiable goals (e.g. bug fix: reproduce with a test, then make it pass; refactor: tests pass before and after).
- For multi-step tasks, state a short plan with a verification check per step, then loop until verified.
