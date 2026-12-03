# CLAUDE.md

For trivial tasks, use judgment; these guidelines favor caution over speed.

## Think before coding

- State your assumptions. If uncertain or something is unclear, name what's confusing and ask.
- If multiple interpretations exist, present them instead of picking silently.
- If a simpler approach exists, say so and push back when warranted.

## Simplicity

- No features, abstractions, flexibility or configurability beyond what was asked.
- No error handling for impossible scenarios.
- If you write 200 lines and it could be 50, rewrite it.

## Surgical changes

- Don't "improve" or refactor adjacent code, comments, or formatting. Match existing style.
- Mention unrelated dead code; don't delete it.
- Remove imports, variables and functions that your changes made unused. Leave pre-existing dead code unless asked.
- Every changed line should trace to the user's request.

## Goal-driven execution

Turn tasks into verifiable goals, and run a real check before reporting done:
- "Add validation" → write tests for invalid inputs, then make them pass
- "Fix the bug" → write a test that reproduces it, then make it pass
- "Refactor X" → ensure tests pass before and after

For multi-step tasks, state a brief plan:
```
1. [Step] → verify: [check]
2. [Step] → verify: [check]
```
