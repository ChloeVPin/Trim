---
name: test-driven-development
description: Use when implementing any feature or bugfix, before writing implementation code
---

# Test-Driven Development (TDD)

Write the test first. Watch it fail. Write minimal code to pass. If you didn't watch the test fail, you don't know it tests the right thing. Following the letter of these rules is following their spirit.

## When to Use

Always: new features, bug fixes, refactoring, behavior changes.
Exceptions, with your human partner's permission: throwaway prototypes, generated code, configuration files.

## The Iron Law

NO PRODUCTION CODE WITHOUT A FAILING TEST FIRST.

If you wrote code before the test, delete it and implement fresh from the tests. Don't keep it as "reference", don't adapt it, don't look at it.

## Red-Green-Refactor

### RED - write one failing test

Test one behavior, with a clear name, using real code (mocks only if unavoidable). Assert on real behavior, not on mock calls.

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

Avoid vague names (`'retry works'`) and tests that only check a mock was called.

### Verify RED - mandatory

Run the test. Confirm it fails (not errors), with the expected message, because the feature is missing (not because of a typo).
- Passes: you're testing existing behavior. Fix the test.
- Errors: fix the error and re-run until it fails correctly.

### GREEN - minimal code

Write the simplest code that passes. Don't add options, features, or refactors beyond the test.

### Verify GREEN - mandatory

Run the test. Confirm it passes and the output is clean (no errors or warnings).
- Test fails: fix the code, not the test.
- Other tests fail: fix them now.

"Other tests" means the project's suite, not just your file. Before calling the change done, run the project's full test command (`pytest`, `npm test`, `cargo test`, etc.), even if your task named only one test file. A scope statement bounds the deliverable, not your verification. Report every failure that run shows by name, including ones you didn't cause.

### REFACTOR - after green only

Remove duplication, improve names, extract helpers. Keep tests green. Don't add behavior.

Then repeat with the next failing test.

## Good Tests

- **Minimal:** one thing. If the name has "and", split it.
- **Clear:** the name describes the behavior.
- **Shows intent:** demonstrates the desired API.

When writing or changing any test, read [writing-good-tests.md](writing-good-tests.md). Its rules:
- Name the production change that would make the test fail, before writing it
- Assert on real behavior, never on mock behavior
- Keep test-only code in test utilities, out of production classes
- Understand a dependency's side effects before mocking it

## Rationalizations to Reject

Tests written after the code pass immediately, so they prove nothing. They answer "what does this do?" instead of "what should this do?", and they are biased toward the cases you already remembered. Manual testing leaves no re-runnable record. Time already spent is sunk cost, and code you can't trust is the real waste. Exploring first is fine, but throw the exploration away and start with TDD. A test that is hard to write means the design is unclear or too coupled. Existing code without tests is still code you are changing, so add tests.

## Red Flags - Stop, Delete the Code, Start Over with TDD

- Code before test, or tests added "later"
- Test passes immediately, or you can't explain why it failed
- "Just this once", "I already manually tested it", "tests after achieve the same purpose", "it's about spirit not ritual", "keep as reference", "deleting X hours is wasteful", "this is different because..."

## Example: Bug Fix

Bug: empty email accepted.

1. RED: `test('rejects empty email', ...)` calls `submitForm({ email: '' })` and expects `result.error` to be `'Email required'`.
2. Verify RED: it fails with `expected 'Email required', got undefined`.
3. GREEN: `if (!data.email?.trim()) return { error: 'Email required' };`
4. Verify GREEN: the suite passes.
5. REFACTOR: extract validation if more fields need it.

## Verification Checklist

Before marking work complete:
- [ ] Every new function/method has a test
- [ ] Watched each test fail first, for the expected reason
- [ ] Wrote minimal code to pass each test
- [ ] Full suite passes with pristine output
- [ ] Tests use real code (mocks only if unavoidable)
- [ ] Edge cases and errors covered

Can't check all boxes? You skipped TDD. Start over.

## When Stuck

- Don't know how to test: write the wished-for API and the assertion first, or ask your human partner.
- Test too complicated: simplify the interface.
- Must mock everything: code is too coupled, so use dependency injection.
- Huge test setup: extract helpers, or simplify the design.

## Debugging

For any bug, first write a failing test that reproduces it, then follow the TDD cycle. Never fix bugs without a test.

## Final Rule

Production code requires a test that failed first. No exceptions without your human partner's permission.
