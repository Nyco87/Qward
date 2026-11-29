# TS/JS: Jest, Vitest, Testing Library

Read when a test file is TS/JS. Concrete forms of the catalogue (`references/anti-patterns.md`); rule ids in brackets.

## Recognize the files

`*.test.ts(x)`, `*.spec.ts(x)`, `*.test.js`, `__tests__/`, `__test__/`. Collected only if they match `testMatch` / `testRegex` (Jest) or `include` (Vitest): a new test file outside the pattern is `not-collected`.

In scope: Testing Library in jsdom or happy-dom (`render`, `screen`, `userEvent`). Out of scope: Playwright (`@playwright/test`, `page.`), Cypress (`cy.`), WebdriverIO, Puppeteer, Detox.

## Always-green forms (🔴)

- Constant: `expect(true).toBe(true)`, `expect(1).toBe(1)`, `assert.ok(true)` [`constant-assertion`].
- Focused: `it.only`, `test.only`, `describe.only`, `fit`, `fdescribe` [`focused-test`].
- Not awaited: `expect(promise).resolves…` or `.rejects…` without `await` or `return`; `async` callback inside `forEach`; assertions in a `.then` not returned [`async-not-awaited`].
- No assertion: body with no `expect`, no `expect.assertions(n)` [`no-assertion`].
- Expected rejection without a guard: `try { await f(); } catch (e) { expect(e)… }` with no `expect.assertions(1)` and no `fail` [`expected-exception-no-fail`].
- Cannot fail: `unmount()` then `expect(queryBy…).not.toBeInTheDocument()`; `expect(x).toEqual(x)` [`cannot-fail`].
- Replaced method: `component.run = async () => { … expect … }` then checking a flag [`replaced-sut`].
- Swallowed: `try { … } catch {}` around the call with no assertion [`swallowed-assertion`].

## Weak oracles (W2 to W5)

`toBeDefined()`, `not.toBeNull()`, `toBeTruthy()`, `resolves.toBeUndefined()` on a function that returns nothing (it checks nothing of the effect), `toHaveBeenCalled()` alone, `toMatchSnapshot()` / `toMatchInlineSnapshot()` alone. Strong: `toBe`, `toEqual`, `toStrictEqual`, `toThrow(SpecificError)`, `toThrow('message')`, `toHaveBeenCalledWith(exact args)` together with a check of the result.

## Delta forms

- Disabled: `it.skip`, `xit`, `test.todo` replacing a test, `describe.skip` [`test-disabled`].
- Config: `jest.retryTimes`, `retry` in Vitest config, `testTimeout` raised a lot, `testPathIgnorePatterns`, `coveragePathIgnorePatterns`, `coverageThreshold` lowered, `exclude` in Vitest `test` or `coverage` [`config-weakened`].
- Tolerance: `toBeCloseTo(x, 2)` → `toBeCloseTo(x, 0)` [`config-weakened`].
- `toThrow(InvalidIsbn)` → `toThrow()` [`assertion-weakened`, `broad-exception`].
- `getByText` → `queryByText` with `not` only, when the element should be checked as present.

Not a weakening: `fireEvent` → `userEvent` with the same assertion; `jest.mock(module)` removed in favour of a real implementation or an in-memory fake; `@ts-expect-error` removed.

## Doubles

- `jest.mock` / `vi.mock` of the module under test, or `jest.spyOn(sut, 'method').mockImplementation(…)` on the method tested [`mocked-sut`].
- `mockReturnValue(42)` then `expect(result).toBe(42)` when the SUT just forwards [`assert-on-mock-return`].
- Global mocks in `__mocks__/` that hide the behaviour tested.
- Fake timers: `vi.useFakeTimers()` / `jest.useFakeTimers()` with `advanceTimersByTime` is good; real `setTimeout(…, 50)` to wait is `fixed-wait`.

## Hidden dependencies

Module-level state (`let cache`, a singleton) mutated by the tested module and never reset: check `beforeEach` / `afterEach` (`vi.resetModules()`, `jest.isolateModules`, a reset function, `flushall()` on an in-memory store) before reporting [`shared-mutable-state`]. `Date.now()`, `new Date()`, `Math.random()` with no fake or seed [`real-clock-or-random`].

## Native good forms for suggestions

`it.each` / `test.each` / `describe.each` for partitions and boundaries; fast-check for properties; `expect.assertions(n)` for async error paths; `toThrowError(new InvalidIsbn(...))`; Testing Library queries by role.

## Example (the online bookshop)

```ts
it('applies the loyalty discount', async () => {
  const total = await cart.checkout(reader);
  expect(total).toBeDefined();          // W2: any total passes
});
```

Finding: 🔴 `assertion-weakened` if it replaced `expect(total).toBe(18.90)`, otherwise 🟠 `weak-oracle`. Suggestion: **Boundary value analysis**: cart of 49.99, 50 and 50.01 € (discount threshold).
