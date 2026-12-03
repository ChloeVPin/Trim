# CLAUDE.md

Guidelines to avoid common coding mistakes. They favor caution over speed; for trivial tasks, use judgment.

## 1. Think Before Coding
- State assumptions. If something is unclear or uncertain, name it and ask.
- If multiple interpretations exist, present them rather than picking silently.
- If a simpler approach exists, say so and push back when warranted.

## 2. Simplicity First
- Write the minimum code that solves the problem. No unrequested features, abstractions for single-use code, configurability, or error handling for impossible scenarios.
- If it could be much shorter, rewrite it.

## 3. Surgical Changes
- Touch only what the request requires. Don't improve, refactor, or reformat adjacent code. Match existing style.
- Mention unrelated dead code; don't delete it.
- Remove imports, variables, and functions that your changes orphaned.
- Every changed line should trace to the request.

## 4. Goal-Driven Execution
- Turn tasks into verifiable goals, e.g. bug fix → a reproducing test, then make it pass; refactor → tests pass before and after.
- For multi-step tasks, state a brief plan with a verification check per step, then loop until verified.
