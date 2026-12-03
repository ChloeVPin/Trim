---
name: test-driven-development
description: Use when implementing any feature or bugfix, before writing implementation code
---

# Test-Driven Development (TDD)

Write the test first. Watch it fail. Write minimal code to pass. If you didn't watch the test fail, you don't know it tests the right thing. Follow the spirit of these rules, not only the letter.

## When to Use

Always: new features, bug fixes, refactoring, behavior changes.
Ask your human partner before skipping: throwaway prototypes, generated code, configuration files.

## The Iron Law

NO PRODUCTION CODE WITHOUT A FAILING TEST FIRST.

If you wrote code before the test, delete it and start over. Don't keep it as "reference", don't adapt it, don't look at it. Implement fresh from the tests.

## Red-Green-Refactor

### RED - write one failing test

One behavior, a clear name, real code (mocks only if unavoidable).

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
Bad: `test('retry works')` with a `jest.fn()` mock chain. It has a vague name and tests the mock, not the code.

### Verify RED - mandatory

Run the test (e.g. `npm test path/to/test.test.ts`). Confirm it fails (not errors), the message is the expected one, and it fails because the feature is missing, not because of a typo.
- Test passes: it covers existing behavior. Fix the test.
- Test errors: fix the error and re-run until it fails correctly.

### GREEN - minimal code

Write the simplest code that passes. Don't add features, refactor other code, or "improve" beyond the test. For example, don't add `options`, backoff or `onRetry` parameters to `retryOperation` when the test only needs a fixed 3 attempts.

### Verify GREEN - mandatory

Run the test. Confirm it passes, other tests still pass, and the output is pristine (no errors or warnings).
- Test fails: fix the code, not the test.
- Other tests fail: fix them now.

"Other tests" means the project's whole suite, not just your file. Before calling the change done, run the project's test command (bare `pytest`, `npm test`, `cargo test`, etc.), even if your task named only one test file. The task's scope bounds the deliverable, not your verification. Name every failure that run shows in your report, including ones you didn't cause. A red test you saw and didn't mention makes the report false by omission.

### REFACTOR

After green only: remove duplication, improve names, extract helpers. Keep tests green and don't add behavior. Then repeat with the next failing test.

## Good Tests

- **Minimal:** one thing. If the name contains "and", split it.
- **Clear:** the name describes the behavior (not `test1`).
- **Shows intent:** demonstrates the desired API.

When writing or changing any test, read [writing-good-tests.md](writing-good-tests.md). Its rules:
- Name the production change that would make the test fail, before writing it
- Assert on real behavior, never on mock behavior
- Keep test-only code in test utilities, out of production classes
- Understand a dependency's side effects before mocking it

## Common Rationalizations (all rejected)

- "Too simple to test": simple code breaks, and the test takes 30 seconds.
- "I'll test after" / "tests after achieve the same goal": tests written after pass immediately, which proves nothing. They are biased by the code you already wrote, so you verify the cases you remembered, not the ones you'd have discovered. You never watched them fail.
- "Already manually tested": manual testing is ad hoc, leaves no record and can't be re-run.
- "Deleting X hours of work is wasteful": that's the sunk cost fallacy. Code you can't trust is the real waste.
- "Keep it as reference": you'll adapt it, and that is testing after.
- "Need to explore first": fine. Throw the exploration away, then start with TDD.
- "Hard to test": hard to test means hard to use. Listen to the test and fix the design.
- "TDD slows me down": it catches bugs before commit and lets you refactor safely. Skipping it is slower.
- "Existing code has no tests": you're improving it, so add tests.

## Red Flags - STOP and start over

Code before the test; tests added "later"; a test that passes immediately; being unable to explain why a test failed; any "just this once", "spirit not ritual", "being pragmatic" or "this is different" reasoning.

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
Verify RED: `npm test` fails with expected 'Email required', got undefined.

GREEN:
```typescript
function submitForm(data: FormData) {
  if (!data.email?.trim()) {
    return { error: 'Email required' };
  }
  // ...
}
```
Verify GREEN: `npm test` passes. Then refactor, e.g. extract validation if more fields need it.

## Verification Checklist

Before marking work complete:
- [ ] Every new function/method has a test
- [ ] Watched each test fail first, for the expected reason (feature missing, not a typo)
- [ ] Wrote minimal code to pass each test
- [ ] The full suite passes with pristine output
- [ ] Tests use real code (mocks only if unavoidable)
- [ ] Edge cases and errors covered

Can't check every box? You skipped TDD. Start over.

## When Stuck

- Don't know how to test: write the wished-for API and the assertion first, or ask your human partner.
- Test too complicated: the design is too complicated. Simplify the interface.
- Must mock everything: the code is too coupled. Use dependency injection.
- Huge test setup: extract helpers. If it's still complex, simplify the design.

## Debugging

When you find a bug, write a failing test that reproduces it, then follow the TDD cycle. Never fix a bug without a test.

## Final Rule

Production code means a test exists and failed first. Otherwise it isn't TDD. No exceptions without your human partner's permission.
