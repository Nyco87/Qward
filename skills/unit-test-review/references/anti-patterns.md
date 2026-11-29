# Anti-pattern catalogue

Read at every run. Each pattern has a **rule id** (used in the JSON `rule` field), a level and a default label. "STATIC" means STATIC only when the finding cites the exact line and the pattern; otherwise it is INFERRED (see SKILL.md, "Evidence labels"). Concrete forms per language are in the stack files.

## Oracle strength (judge it first)

Every assertion of a changed or new test gets a strength. It is the basis of the delta rules and of the equal-strength rewrite rule.

| Code | Oracle | Example |
| --- | --- | --- |
| W1 | no assertion at all | test body ends after the call |
| W2 | existence or non-null only | `expect(result).toBeDefined()`, `assertNotNull(order)` |
| W3 | boolean only, no value compared | `expect(isValid(x)).toBeTruthy()` on a value that could be anything truthy |
| W4 | mock or call verification only | `verify(repo).save(any())` and nothing on the result |
| W5 | snapshot only | `toMatchSnapshot()` as the only check |
| S1 | equality or comparison of a value | `expect(total).toBe(125.50)` |
| S2 | error, containment or type | `assertThrows(InvalidAmount.class, …)`, `toContain("x")` |
| S3 | at least two strong kinds | a value and an error, a value and a state |

Order: W1 < W2, W3, W4, W5 < S1, S2 < S3. A change from S to W, or from S3 to a single S, is weaker. W2 to W5 are not ordered among themselves: a change between them is neither weaker nor stronger.

**Equal-strength rewrite**: same check, other syntax (`assertEquals(a, b)` → `assertThat(b).isEqualTo(a)`, `fireEvent` → `userEvent` with the same assertion). Not a new line: do not apply the grid to it, do not report its old weaknesses.

## 🔴 Tests that never run or never check (STATIC, blocking when `fail_on` targets 🔴)

The test exists and is green, but it is never executed, or its checks are never evaluated.

**The level is judged on the whole test.** `constant-assertion`, `cannot-fail` and `swallowed-assertion` are 🔴 when no other check of the same test can fail on the behaviour its name states. A check on a setup or intermediate step does not count: in `closes the modal when Close is clicked`, checking that the modal opened leaves the closing unchecked, so the finding stays 🔴. When another check on that behaviour can fail, even a weak one (`XCTAssertFalse(result.isEmpty)` on the result under test), the useless assertion is not 🔴: name it inside the `weak-oracle` finding of that test when its remaining checks are W2 to W5, otherwise as a 🟡 `unclear-test`.

| Rule id | Pattern |
| --- | --- |
| `not-collected` | test not picked up by the runner: Python function without `test_` prefix, JUnit method without `@Test`, JUnit 4 `@Test` imported in a JUnit 5 suite, non-public JUnit 4 class, Jest/Vitest file outside `testMatch` / `include`, Kotlin test in `src/main` |
| `shadowed-test` | two test methods with the same name in one class (Python: the first is silently overwritten) |
| `focused-test` | `it.only`, `describe.only`, `fit`, `fdescribe` left: every other test is skipped |
| `disabled-assert` | Kotlin `assert(condition) { … }` in `src/androidTest`: assertions are disabled in an Android app process, the condition is never checked (not an issue in `src/test`, where Gradle enables them) |
| `no-assertion` | W1: no assertion, no expected exception, no verification; includes `// add assertions later` comments, empty body, `pass` |
| `constant-assertion` | assertion on a constant: `expect(true).toBe(true)`, `assert True`, `assertTrue(true)`, `XCTAssertTrue(true)`, even over several lines |
| `cannot-fail` | the assertion holds whatever the code does: the element is removed (`unmount()`) before checking it is gone, the expected value is read from the result itself, the assertion runs on a copy |
| `replaced-sut` | the method under test is replaced by the test's own implementation (monkey-patched, overridden, spied with a fake body): the real code is not exercised |
| `swallowed-assertion` | assertion inside a `catch` or `except` that swallows the failure, or the whole test body in a `try` with an empty `catch` |
| `early-exit` | the test returns before its only assertion (`if (errorState) { print(…); return }`): the failure counts as a pass |
| `async-not-awaited` | async test whose promise or coroutine is not awaited or returned: assertions run after the test ended, or never |
| `expected-exception-no-fail` | test that expects an exception but passes when nothing is thrown (`try { call(); } catch (e) { expect(e)… }` with no `fail()` after the call) |

## 🔴 Delta rules: weakening (on weaker or deleted lines)

Before reporting, look for the justification (PR description, commits, ticket). Found: no finding or a lower level, cite the source. Not found: 🔴 INFERRED worded as a question, except when STATIC applies.

| Rule id | Pattern | Default label |
| --- | --- | --- |
| `test-deleted` | test removed with no replacement of equal strength | STATIC |
| `test-disabled` | `skip`, `xit`, `@Disabled`, `@Ignore`, `@pytest.mark.skip`, assertion commented out | STATIC |
| `assertion-weakened` | oracle strength lower after the change (`status == REJECTED` → `result != null`; `total == 125.50` → `total > 0`) | STATIC |
| `check-removed` | business checks removed (status + amount + currency → status only) | STATIC |
| `expected-exception-removed` | expected exception or refusal case removed | INFERRED, worded as a question: the removal is visible, but whether the refusal still exists is not proved by the diff |
| `expectation-changed` | expected value changed (20 % → 10 %) without a business reason found | INFERRED |
| `same-direction-change` | code and test changed the same way, no test showed the failure first | INFERRED |
| `config-weakened` | retries added (`jest.retryTimes`, `pytest-rerunfailures`, `@RetryingTest`), large timeout increase, coverage threshold lowered, files excluded from the run or the coverage (`testPathIgnorePatterns`, `--ignore`, `-k "not …"`, `omit`, `exclude`), equality tolerance widened (`toBeCloseTo` with fewer digits, delta raised) | STATIC |
| `test-only-branch` | branch for tests added to production code (`if (isTest)`, test environment variable) to make a test pass | STATIC |

Not a weakening: a global mock removed and replaced by a real dependency or a fake (the test gets stronger); a snapshot changed by a value consistent with a dependency upgrade; a query fixed to match what the test name says.

## 🔴 Behaviour and intent (mostly INFERRED)

| Rule id | Pattern |
| --- | --- |
| `no-business-behaviour` | no identifiable behaviour protected: `shouldExecuteMethod()`, test that only calls the code |
| `copies-implementation` | expected value computed with the same logic as the code (`expected = price * taxRate`): the same bug passes in both |
| `tests-implementation` | verifies calls between internal methods instead of a result ("A calls B" rather than "customer gets the right discount"): breaks on refactoring with no regression |
| `name-contradicts-body` | the name says one thing, the body checks another (`shouldRejectNegativeAmount` asserts acceptance). STATIC when both lines are cited |

## 🟠 High

**One gap, one finding.** The same branch or path is never reported under two rules: take the first that applies in this order: `untested-symbol`, `untested-error-path`, `untested-branch`, `happy-path-only`, `missing-boundaries`. Its other missing cases go to the suggestions.

| Rule id | Pattern | Default label |
| --- | --- | --- |
| `happy-path-only` | no null, empty, error, refusal or exceptional case on a function that has them | INFERRED |
| `missing-boundaries` | boundaries of a comparison, range, length or size not tested (`amount = 999` but never `0` nor the maximum) | INFERRED |
| `untested-error-path` | new `throw`, `catch`, error return or rejecting validation not reached by a test; 🟠 even when the error is only logged | STATIC if the symbol is reached by no test, directly or through tested code; INFERRED otherwise |
| `untested-branch` | new branch with an observable effect (state change, side effect, error or refusal, business rule) not reached | same as above |
| `untested-symbol` | new public function, method or class that no test reaches, neither directly nor through the code the tests call | STATIC (both searches done); INFERRED when tested code calls it |
| `broad-exception` | `assertThrows(Exception.class)`, `toThrow()` with no type or message, `pytest.raises(Exception)` | STATIC |
| `conditional-assertion` | assertion inside an `if` with no `else`, or inside a loop that may not run: nothing is checked when the condition is false | STATIC |
| `weak-oracle` | really new test whose only checks are W2 to W5 on a result that the test name or the code makes precise (a total, a status, a list): `expect(total).toBeDefined()` in `applies the loyalty discount`. Not on an equal-strength rewrite | STATIC |
| `accepts-error-state` | list of accepted states that includes the error or loading state ("one of these exists") | STATIC |
| `swallowed-error-in-code` | empty `catch` or `except: pass` in the code under test, and a test that still passes | INFERRED |
| `redundant-test` | a test of the same behaviour already exists | INFERRED |
| `bug-specific-test` | tests one record rather than the rule (`shouldHandleCustomer12345`) | STATIC |
| `too-many-behaviours` | one test creates a customer, prices, taxes, invoices and notifies | INFERRED |
| `excessive-mocks` | many doubles for one assertion (8 mocks, 1 assertion) | STATIC |
| `mocked-sut` | mock or spy on the unit under test itself (partial mock): the test checks the mock | STATIC |
| `assert-on-mock-return` | the assertion checks the value the mock was told to return | STATIC |
| `mock-unowned-type` | mock of a third-party type instead of a thin adapter the team owns | INFERRED |
| `overspecified-verification` | exact call counts or order with no business reason | INFERRED |
| `mock-nonexistent-method` | stub of a method that does not exist on the real type (typical of generated tests) | STATIC when a search shows the method is absent |
| `shared-mutable-state` | singleton, static or module variable mutated and never reset between tests: result depends on order. Check setup and teardown first | INFERRED |
| `test-order-dependency` | test B relies on test A having run | INFERRED |
| `environment-dependent` | the result depends on the machine: network, real database, files or environment variables decide the outcome | INFERRED |
| `risk-recommended-test-missing` | a unit test recommended by a `risk-analysis` report in the ticket has no matching test (`references/ticket-comparison.md`) | INFERRED; STATIC when a search shows no test touches the named symbol |
| `real-clock-or-random` | real clock, time zone, locale or unseeded random in an assertion path | STATIC |
| `mystery-guest` | external file or fixture whose content does not appear in the test and decides the result | INFERRED |
| `relaxed-visibility` | method made public, `@VisibleForTesting` abuse, reflection on private methods, only to test | STATIC |
| `log-or-display-assertion` | asserts on a log line, `toString()` or display message rather than on behaviour | STATIC |
| `float-equality` | float equality with no tolerance | STATIC |
| `blind-snapshot` | snapshot regenerated in the PR with no explanation of the change, or snapshot as the only check of a business result | INFERRED |
| `missing-regression-test` | bug ticket fixed with no test that reproduces the bug | INFERRED |

## 🟡 Moderate

| Rule id | Pattern |
| --- | --- |
| `meaningless-data` | `123`, `456` rather than `expiredSubscription`, `premiumCustomer` |
| `vague-name` | `testDiscount()` rather than a name that states behaviour and condition |
| `logic-in-test` | loops, conditions or calculations in the test body |
| `unclear-test` | intention unclear, setup too long, no visible Arrange-Act-Assert |
| `fixed-wait` | fixed sleep or timeout to wait for async work (`setTimeout(…, 50)`) |
| `trivial-test` | checks only that a function exists, is async or returns undefined |
| `untested-minor-branch` | uncovered branch with no visible effect (optimization early return, log, technical default) |
| `complexity-above-tests` | fewer tests than the cyclomatic complexity of the changed function (INFERRED) |

One test, one behaviour, with as many assertions as that behaviour needs: several assertions on one result are not a finding.

## 🟢 Debt

| Rule id | Pattern |
| --- | --- |
| `duplicated-tests` | near-identical tests (copied bodies, different names): suggest a parameterized test |
| `slow-test` | network, real database or file system: also not a component test |
| `coverage-driven` | tests written for the percentage, with no business value |
| `single-case-parameterized` | parameterized test with one data set, or expected value computed like the code |

## Good practices (basis of the suggestions, never a "strengths" section)

Arrange-Act-Assert or Given-When-Then visible · one behaviour per test, name with behaviour and condition · builders or object mothers with business names · native parameterized tests for partitions and boundaries · property-based tests (fast-check, Hypothesis, jqwik) when the function has an obvious property (inverse, idempotence, order) · fakes rather than mocks for owned collaborators, clock and random injected · regression test named after the rule, not the ticket · precise assertions, with a message or dedicated matcher when the failure would be obscure · expectations taken from the specification, never recomputed from the code.

## Not a finding

- Lines the PR did not add or change.
- Test infrastructure (setup files, helpers) judged as if it were a test: an empty `catch` there is 🟡 at most.
- Old weaknesses kept by an equal-strength rewrite.
- A changed expectation whose reason is given in the PR or the ticket.
