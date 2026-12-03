---
name: test-driven-development
description: Use when implementing any feature or bugfix, before writing implementation code
---

# Test-Driven Development (TDD)

Write the test first. Watch it fail. Write minimal code to pass. If you didn't watch the test fail, you don't know if it tests the right thing.

## When to Use

Always: new features, bug fixes, refactoring, behavior changes.

Exceptions (ask your human partner): throwaway prototypes, generated code, configuration files.

## The Iron Law

```
NO PRODUCTION CODE WITHOUT A FAILING TEST FIRST
```

If you wrote code before the test, delete it and start over. Don't keep it as "reference", don't "adapt" it while writing tests, don't look at it. Implement fresh from the tests.

No other exceptions without your human partner's permission.

## Red-Green-Refactor

### RED - Write a failing test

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

When writing or changing any test, read [writing-good-tests.md](writing-good-tests.md) for the rules that keep tests honest:
- Name the production change that would make the test fail — before writing it
- Assert on real behavior, never on mock behavior
- Keep test-only code in test utilities, out of production classes
- Understand a dependency's side effects before mocking it

### Verify RED

Run the test (e.g. `npm test path/to/test.test.ts`). Do not skip this step. Confirm:
- It fails rather than errors
- The failure message is the expected one
- It fails because the feature is missing, not because of a typo

If it passes, you're testing existing behavior: fix the test. If it errors, fix the error and re-run until it fails correctly.

### GREEN - Minimal code

Write the simplest code that passes the test. Don't add features, refactor other code, or "improve" beyond the test.

<Bad>
```typescript
async function retryOperation<T>(
  fn: () => Promise<T>,
  options?: {
    maxRetries?: number;
    backoff?: 'linear' | 'exponential';
    onRetry?: (attempt: number) => void;
  }
): Promise<T> {
  // YAGNI
}
```
Over-engineered: the test needs only three attempts.
</Bad>

### Verify GREEN

Run the test again. Confirm it passes, other tests still pass, and the output is pristine (no errors or warnings). If the test fails, fix the code, not the test. If other tests fail, fix them now.

"Other tests" means the project's suite, not just your file. A green run of the test you wrote is not a green suite. Before you call the change done, run the project's test command (bare `pytest`, `npm test`, `cargo test` — whatever the repo uses) even when your task named only one test file. A scope statement in your task bounds the deliverable, not your verification. Any failure that run shows — including one you didn't cause — goes in your report by name; a red test you watched scroll past and didn't mention is a report falsified by omission.

### REFACTOR - Clean up

After green only: remove duplication, improve names, extract helpers. Keep tests green. Don't add behavior.

Then repeat with the next failing test.

## Common Rationalizations

Each of these means: delete the code and start over with TDD.

| Excuse | Reality |
|--------|---------|
| "Too simple to test" | Simple code breaks. The test takes 30 seconds. |
| "I'll test after" / "Tests after achieve the same goals" | Tests written after pass immediately, which proves nothing. They answer "what does this do?", not "what should this do?", and are biased by the code you already wrote. You never watched them fail, so you never proved they can catch the bug. |
| "Already manually tested" | Manual testing is ad-hoc: no record, no re-run when the code changes. "Worked when I tried it" is not comprehensive. |
| "Deleting X hours is wasteful" | Sunk cost. The time is spent either way. Keeping code you can't trust is the waste. |
| "Keep as reference, write tests first" | You'll adapt it. That's testing after. |
| "Need to explore first" | Fine. Throw away the exploration, then start with TDD. |
| "Test hard = design unclear" | Hard to test means hard to use. Simplify the design. |
| "TDD will slow me down" | It catches bugs before commit and prevents regressions. Skipping it means debugging later. |
| "Existing code has no tests" | You're improving it. Add tests for it. |

## When Stuck

| Problem | Solution |
|---------|----------|
| Don't know how to test | Write the wished-for API and the assertion first. Ask your human partner. |
| Test too complicated | Design too complicated. Simplify the interface. |
| Must mock everything | Code too coupled. Use dependency injection. |
| Test setup huge | Extract helpers. Still complex? Simplify the design. |

## Bugs

Write a failing test that reproduces the bug, then follow the TDD cycle. The test proves the fix and prevents regression. Never fix a bug without a test.

## Before marking work complete

- Every new function/method has a test, and you watched each fail for the expected reason before implementing
- You wrote minimal code to pass each test, with real code rather than mocks where possible
- Edge cases and errors are covered
- The project's full suite passes with pristine output

If you can't confirm all of these, you skipped TDD. Start over.
