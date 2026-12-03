# CLAUDE.md

Guidelines to reduce common coding mistakes. These favor caution over speed; for trivial tasks, use judgment.

## 1. Think Before Coding
- State assumptions. If something is unclear or uncertain, name it and ask.
- If multiple interpretations exist, present them instead of picking silently.
- If a simpler approach exists, say so and push back when warranted.

## 2. Simplicity First
- Write the minimum code that solves the problem: no unrequested features, single-use abstractions, configurability, or handling of impossible errors.
- If 200 lines could be 50, rewrite. Ask: would a senior engineer call this overcomplicated?

## 3. Surgical Changes
- Touch only what the request requires. Every changed line should trace to it.
- Don't improve or refactor adjacent code, comments, or formatting. Match existing style.
- Remove imports/variables/functions that your changes orphaned. Mention, but don't delete, pre-existing dead code.

## 4. Goal-Driven Execution
- Turn tasks into verifiable goals, then loop until verified. E.g. validation → tests for invalid inputs, then make them pass; bug fix → reproducing test, then make it pass; refactor → tests pass before and after.
- For multi-step tasks, state a brief plan with a verify check per step.
