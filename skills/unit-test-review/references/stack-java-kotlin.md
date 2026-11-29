# Java and Kotlin: JUnit 4/5, Mockito, MockK, AssertK, Truth, Android

Read when a test file is Java or Kotlin. Concrete forms of the catalogue (`references/anti-patterns.md`); rule ids in brackets.

## Recognize the files

`src/test/` (JVM unit tests) and `src/androidTest/` (instrumented). In `androidTest`, the file is **in scope** when it checks an isolated component (Room DAO, `Worker`, `ContentProvider`, a class that needs a real `Context`) and **out of scope** when it drives the UI: `createComposeRule`, `createAndroidComposeRule`, Espresso (`onView`), UiAutomator (`UiDevice`). Kotlin Multiplatform: `commonTest`, `jvmTest`.

## Always-green forms (🔴)

- Not collected: method without `@Test`; `org.junit.Test` (JUnit 4) in a suite run by the JUnit 5 platform without the vintage engine; non-public class or method in JUnit 4; test placed in `src/main` [`not-collected`].
- Disabled assertions: Kotlin `assert(condition) { "message" }` in `src/androidTest`: an Android app process runs with assertions disabled, the condition is never checked. In `src/test`, Gradle enables JVM assertions: not a finding there, but suggest a JUnit or AssertK assertion [`disabled-assert`].
- Constant: `assertTrue(true)`, `assertThat(true).isTrue()`, `assertEquals(1, 1)` [`constant-assertion`].
- No assertion: body that only calls the code [`no-assertion`].
- Expected exception without failure: `try { f(); } catch (InvalidIsbn e) { }` with no `fail()` after the call; use `assertThrows` / `assertFailsWith` [`expected-exception-no-fail`].
- Coroutines: `runBlocking` or `runTest` missing, a `launch` not joined before the assertion, `GlobalScope` in the code under test [`async-not-awaited`].

## Weak oracles

`assertNotNull(x)` alone, `assertTrue(list.size > 0)`, `verify(mock).save(any())` alone. Strong: `assertEquals(expected, actual)`, AssertK `isEqualTo`, Truth `isEqualTo`, `assertThrows(InvalidIsbn::class.java) { … }` with a check of the message, `verify(repo).save(eq(expectedOrder))` together with a check of the result.

**Equal-strength rewrites** (not new lines): JUnit → AssertK or Truth (`assertEquals(e, a)` → `assertThat(a).isEqualTo(e)`, `assertNull(x)` → `assertThat(x).isNull()`, `assertTrue(x.isEmpty())` → `assertThat(x).isEmpty()`, `assertNotNull(x)` → `assertThat(x).isNotNull()`); Hamcrest → AssertJ; JUnit 4 `@Rule ExpectedException` → `assertThrows`. Adding a lint rule (detekt, ErrorProne) that forbids the old imports is not a configuration weakening.

## Delta forms

- Disabled: `@Ignore`, `@Disabled`, `@DisabledIf…`, `assumeTrue(false)` [`test-disabled`].
- Config (`build.gradle(.kts)`, `pom.xml`): `@RetryingTest` / `@RepeatedIfExceptionsTest`, Gradle `retry` plugin, `exclude` in `test { }`, `ignoreFailures = true`, JaCoCo `minimum` lowered or `excludes` added, Surefire `skipTests`, `testInstrumentationRunnerArguments` that filter tests [`config-weakened`].
- `assertEquals(expected, actual, 0.001)` → `…, 1000.0` [`config-weakened`].
- `assertThrows(InvalidIsbn.class, …)` → `assertThrows(Exception.class, …)` [`assertion-weakened`, `broad-exception`].

## Doubles

- `spy(sut)` with `doReturn` on the method under test [`mocked-sut`].
- Mockito `when(repo.find(id)).thenReturn(book)` then `assertEquals(book, service.find(id))` when the service only forwards [`assert-on-mock-return`].
- `verify(x, times(3))`, `inOrder` with no business reason [`overspecified-verification`].
- MockK `relaxed = true` everywhere: missing stubs return defaults silently; check that the result is still asserted.
- Mocks of `Context`, `SharedPreferences`, Retrofit or OkHttp types instead of an owned adapter or a fake [`mock-unowned-type`].

## Hidden dependencies

`companion object` or `object` singletons mutated in tests without reset in `@After` / `@AfterEach` [`shared-mutable-state`]; `@FixMethodOrder` relied on [`test-order-dependency`]; `System.currentTimeMillis()`, `LocalDate.now()`, `Clock.systemDefaultZone()`, `Random()` without seed [`real-clock-or-random`]; `@VisibleForTesting` added on a method only to test it, reflection on private methods [`relaxed-visibility`].

## Native good forms for suggestions

JUnit 5 `@ParameterizedTest` with `@CsvSource` / `@MethodSource`; Kotest data-driven tests; jqwik or Kotest property tests; `assertAll` for several checks of one behaviour; `TestDispatcher` and an injected `Clock`; Room in-memory database for DAO tests.

## Example (the online bookshop)

```kotlin
@Test
fun wishlistDao_insert() = runTest {
    dao.insert(book)
    assert(dao.count() == 1) { "one book expected" }   // src/androidTest
}
```

Finding: 🔴 STATIC `disabled-assert` (the condition is never checked in an instrumented test), plus 🟡 `vague-name`. Suggestion: **Error guessing** (duplicate): inserting the same book twice → one row.
