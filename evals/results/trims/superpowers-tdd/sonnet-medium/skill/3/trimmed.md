---
name: test-driven-development
description: Use when implementing any feature or bugfix, before writing implementation code
---

# Test-Driven Development (TDD)

Write the test first. Watch it fail. Write minimal code to pass. If you didn't watch the test fail, you don't know if it tests the right thing. Following the letter of these rules is following their spirit.

## When to Use

Always: new features, bug fixes, refactoring, behavior changes.

Exceptions (ask your human partner): throwaway prototypes, generated code, configuration files.

## The Iron Law

```
NO PRODUCTION CODE WITHOUT A FAILING TEST FIRST
```

Write code before the test? Delete it and start over. Don't keep it as "reference", don't "adapt" it while writing tests, don't look at it. Implement fresh from the tests.

## Red-Green-Refactor

RED (write a failing test) → verify it fails for the right reason (wrong failure: back to RED) → GREEN (minimal code) → verify it passes → REFACTOR (stay green) → next test.

### RED - Write Failing Test

Write one minimal test showing what should happen: one behavior, a clear name, real code (no mocks unless unavoidable).

<Good>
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
Clear name, tests real behavior, one thing
</Good>

<Bad>
```typescript
test('retry works', async () => {
  const mock = jest.fn()
    .mockRejectedValueOnce(new Error())
    .mockRejectedValueOnce(new Error())
    .mockResolvedValueOnce('success');
  await retryOperation(mock);
  expect(mock).toHaveBeenCalledTimes(3);
});
```
Vague name, tests mock not code
</Bad>

An "and" in the test name means split it.

### Verify RED - Watch It Fail

Run the test (e.g. `npm test path/to/test.test.ts`) and confirm it fails (not errors), with the expected message, because the feature is missing (not a typo).

- Test passes? You're testing existing behavior. Fix the test.
- Test errors? Fix the error and re-run until it fails correctly.

### GREEN - Minimal Code

Write the simplest code that passes the test. Don't add features, refactor other code, or "improve" beyond the test. For example, don't add `options` with `maxRetries`, `backoff` and `onRetry` when the test only needs a fixed 3 attempts.

### Verify GREEN - Watch It Pass

Run the test and confirm it passes, other tests still pass, and the output is pristine (no errors or warnings).

- Test fails? Fix the code, not the test.
- Other tests fail? Fix now.

**"Other tests" means the project's suite, not just your file.** A
green run of the test you wrote is not a green suite. Before you call
the change done, run the project's test command (bare `pytest`,
`npm test`, `cargo test` — whatever the repo uses) even when your task
named only one test file. A scope statement in your task bounds the
deliverable, not your verification. Any failure that run shows —
including one you didn't cause — goes in your report by name; a red
test you watched scroll past and didn't mention is a report falsified
by omission.

### REFACTOR - Clean Up

After green only: remove duplication, improve names, extract helpers. Keep tests green. Don't add behavior.

Then repeat with the next failing test.

## Writing Good Tests

When writing or changing any test, read [writing-good-tests.md](writing-good-tests.md) for the rules that keep tests honest:
- Name the production change that would make the test fail — before writing it
- Assert on real behavior, never on mock behavior
- Keep test-only code in test utilities, out of production classes
- Understand a dependency's side effects before mocking it

## Common Rationalizations

| Excuse | Reality |
|--------|---------|
| "Too simple to test" | Simple code breaks. The test takes 30 seconds. |
| "I'll test after" / "Tests after achieve the same goals" | Tests written after pass immediately, so they prove nothing. They answer "what does this do?" and not "what should this do?", and are biased by the code you already wrote. You never watched them fail, so you never proved they can catch the bug. |
| "Already manually tested" | Manual testing is ad-hoc: no record, no way to re-run it, easy to forget cases. Automated tests run the same way every time. |
| "Deleting X hours is wasteful" | Sunk cost. The time is spent either way. Keeping code you can't trust is the waste. |
| "Keep as reference, write tests first" | You'll adapt it. That's testing after. |
| "Need to explore first" | Fine. Throw away the exploration, then start with TDD. |
| "Test hard = design unclear" | Hard to test means hard to use. Fix the design. |
| "TDD will slow me down" | It catches bugs before commit and prevents regressions. Skipping it means slower debugging later. |
| "Existing code has no tests" | You're improving it. Add tests for it. |

If you notice yourself reasoning toward any of these, or toward "just this once" or "this is different because...", delete the code and start over with TDD.

## Before Marking Work Complete

- Every new function/method has a test, and you watched each fail for the expected reason before implementing
- You wrote minimal code to pass each test
- All tests pass with pristine output
- Tests use real code (mocks only if unavoidable)
- Edge cases and errors are covered

If you can't confirm all of these, you skipped TDD. Start over.

## When Stuck

| Problem | Solution |
|---------|----------|
| Don't know how to test | Write the wished-for API and the assertion first. Ask your human partner. |
| Test too complicated | The design is too complicated. Simplify the interface. |
| Must mock everything | Code too coupled. Use dependency injection. |
| Test setup huge | Extract helpers. Still complex? Simplify the design. |

## Debugging Integration

Bug found? Write a failing test that reproduces it, then follow the TDD cycle. Never fix a bug without a test.

No exceptions to this document without your human partner's permission.
