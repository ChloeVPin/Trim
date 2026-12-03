---
name: test-driven-development
description: Use when implementing any feature or bugfix, before writing implementation code
---

# Test-Driven Development (TDD)

Write the test first. Watch it fail. Write minimal code to pass. If you didn't watch the test fail, you don't know it tests the right thing. Follow the spirit of these rules, not just the letter.

## When to Use

**Always:** new features, bug fixes, refactoring, behavior changes.

**Exceptions (ask your human partner):** throwaway prototypes, generated code, configuration files.

## The Iron Law

```
NO PRODUCTION CODE WITHOUT A FAILING TEST FIRST
```

If you wrote code before the test, delete it and start over. Don't keep it as "reference", don't adapt it, don't look at it. Implement fresh from the tests.

## Red-Green-Refactor

### RED - Write one failing test

Test one behavior, with a clear name, using real code (mocks only if unavoidable).

Good:
```typescript
test('retries failed operations 3 times', async () => {
  let attempts = 0;
  const operation = () => {
    attempts++;
    if (attempts < 3) throw new Error('fail');
    return 'success';
  };

  const result = await retryOperation(operation);

  expect(result).toBe('success');
  expect(attempts).toBe(3);
});
```

Bad: `test('retry works', ...)` that only asserts on a `jest.fn()` mock. It has a vague name and tests the mock, not the code.

### Verify RED - mandatory

Run the test (e.g. `npm test path/to/test.test.ts`) and confirm it fails (not errors), with the expected message, because the feature is missing (not because of a typo).

- Test passes: you're testing existing behavior. Fix the test.
- Test errors: fix the error and re-run until it fails correctly.

### GREEN - Minimal code

Write the simplest code that passes the test. Don't add options, features, or refactors beyond what the test requires (YAGNI).

### Verify GREEN - mandatory

Confirm the test passes and the output is pristine (no errors or warnings). If the test fails, fix the code, not the test.

**"Other tests" means the project's suite, not just your file.** A green run of your new test is not a green suite. Before you call the change done, run the project's test command (bare `pytest`, `npm test`, `cargo test`, whatever the repo uses), even when your task named only one test file. A scope statement in your task bounds the deliverable, not your verification. Report every failure that run shows by name, including ones you didn't cause. A red test you saw and didn't mention makes your report false by omission.

### REFACTOR - After green only

Remove duplication, improve names, extract helpers. Keep tests green and don't add behavior. Then repeat with the next failing test.

## Good Tests

- **Minimal:** one thing. "and" in the name? Split it.
- **Clear:** the name describes behavior (not `test1`).
- **Shows intent:** demonstrates the desired API.

When writing or changing any test, read [writing-good-tests.md](writing-good-tests.md) for the rules that keep tests honest:
- Name the production change that would make the test fail, before writing it
- Assert on real behavior, never on mock behavior
- Keep test-only code in test utilities, out of production classes
- Understand a dependency's side effects before mocking it

## Common Rationalizations

| Excuse | Reality |
|--------|---------|
| "Too simple to test" | Simple code breaks. The test takes 30 seconds. |
| "I'll test after" / "Tests after achieve the same goals" | Tests written after pass immediately, which proves nothing. They answer "what does this do?" rather than "what should this do?", and are biased toward the cases you remembered. You never saw them fail. |
| "Already manually tested" | Manual testing is ad-hoc, unrecorded, and can't be re-run when the code changes. |
| "Deleting X hours is wasteful" | Sunk cost. Keeping code you can't trust is the real waste. |
| "Keep as reference" | You'll adapt it, which is testing after. |
| "Need to explore first" | Fine. Throw the exploration away, then start with TDD. |
| "Test is hard to write" | Hard to test means hard to use. Simplify the design. |
| "TDD will slow me down" | It catches bugs before commit and prevents regressions. Skipping it means slower debugging later. |
| "Existing code has no tests" | You're improving it. Add tests. |

## Red Flags - Stop and Start Over

- Code before test, or tests added "later"
- Test passes immediately
- Can't explain why the test failed
- Rationalizing: "just this once", "I already manually tested", "it's spirit not ritual", "this is different because...", "TDD is dogmatic"

All of these mean: delete the code and start over with TDD.

## Example: Bug Fix

Bug: empty email accepted.

RED:
```typescript
test('rejects empty email', async () => {
  const result = await submitForm({ email: '' });
  expect(result.error).toBe('Email required');
});
```
Verify RED: `npm test` fails with `expected 'Email required', got undefined`.

GREEN:
```typescript
function submitForm(data: FormData) {
  if (!data.email?.trim()) {
    return { error: 'Email required' };
  }
  // ...
}
```
Verify GREEN: `npm test` passes. REFACTOR: extract validation for multiple fields if needed.

## Verification Checklist

Before marking work complete:

- [ ] Every new function/method has a test
- [ ] Watched each test fail for the expected reason (feature missing, not typo) before implementing
- [ ] Wrote minimal code to pass each test
- [ ] The full project suite passes, with pristine output
- [ ] Tests use real code (mocks only if unavoidable)
- [ ] Edge cases and errors covered

Can't check all boxes? You skipped TDD. Start over.

## When Stuck

- Don't know how to test: write the wished-for API and the assertion first. Ask your human partner.
- Test too complicated: the design is too complicated. Simplify the interface.
- Must mock everything: the code is too coupled. Use dependency injection.
- Test setup huge: extract helpers. Still complex? Simplify the design.

## Debugging

Found a bug? Write a failing test that reproduces it, then follow the TDD cycle. Never fix bugs without a test.

No exceptions to these rules without your human partner's permission.
