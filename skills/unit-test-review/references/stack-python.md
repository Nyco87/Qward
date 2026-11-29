# Python: pytest, unittest

Read when a test file is Python. Concrete forms of the catalogue (`references/anti-patterns.md`); rule ids in brackets.

## Recognize the files

`test_*.py`, `*_test.py`, `tests/`. pytest collects functions named `test_*` and classes named `Test*` without `__init__` (configurable in `python_files`, `python_functions`, `python_classes`). `unittest` collects methods starting with `test` in `TestCase` subclasses.

## Always-green forms (🔴)

- Not collected: function without the `test` prefix (`def check_discount():`), class without the `Test` prefix, test class with an `__init__` [`not-collected`].
- Shadowed: two methods with the same name in a class, or two module-level functions with the same name: the first is silently replaced [`shadowed-test`].
- Constant: `assert True`, `assert 1`, `self.assertTrue(True)`, `assert (x, "message")` (a non-empty tuple is always true) [`constant-assertion`].
- No assertion: body that only calls the code, `pass`, `...` [`no-assertion`].
- Not awaited: `async def test_…` without `pytest-asyncio` / `anyio` marker or mode (the coroutine is never run, the test passes); coroutine called without `await` [`async-not-awaited`].
- Swallowed: `try: … except Exception: pass` around the call [`swallowed-assertion`].
- Expected exception without failure: `try: f() except ValueError: assert True` with no `pytest.fail()` after the call; use `pytest.raises` [`expected-exception-no-fail`].
- Early exit: `if not ready: return` before the assertion [`early-exit`].

## Weak oracles

`assert result`, `assert result is not None`, `assert len(x) > 0`, `mock.assert_called()` alone, snapshot plugins alone. Strong: `assert result == 125.50`, `pytest.approx` with a stated tolerance, `pytest.raises(InvalidIsbn, match="…")`, `mock.assert_called_once_with(exact)` together with a check of the result.

## Delta forms

- Disabled: `@pytest.mark.skip`, `@pytest.mark.skipif(True, …)`, `@unittest.skip`, `@pytest.mark.xfail` added on a test that used to pass [`test-disabled`].
- Config (`pytest.ini`, `pyproject.toml`, `setup.cfg`, `tox.ini`, CI command): `--reruns`, `@pytest.mark.flaky`, `--ignore`, `--deselect`, `-k "not …"`, `omit` in coverage, `fail_under` lowered, `filterwarnings` turning errors into ignores [`config-weakened`].
- `pytest.raises(InvalidIsbn)` → `pytest.raises(Exception)` [`assertion-weakened`, `broad-exception`].
- `pytest.approx(x, rel=1e-6)` → `rel=1e-1` [`config-weakened`].

A changed string expectation that mirrors the same change in the code (a documentation string, a message) is `same-direction-change`: look for the reason in the PR before reporting (often justified).

## Doubles

- `mock.patch` of the function under test, or `patch.object(sut, 'method')` on the method tested [`mocked-sut`].
- `MagicMock` accepts any attribute: a stub on a method that does not exist passes silently; prefer `autospec=True` / `create_autospec` [`mock-nonexistent-method`].
- Patch target wrong (`patch('lib.module.func')` while the code imported it elsewhere): the real function runs; report when the test result would not change.

## Hidden dependencies

Module globals, class attributes or `lru_cache` not cleared between tests (check fixtures, `autouse` fixtures, `cache_clear()`) [`shared-mutable-state`]. `datetime.now()`, `time.time()`, `random` without `freezegun` / `time-machine` / an injected clock or a seed [`real-clock-or-random`]. Fixture files read from disk whose content decides the result [`mystery-guest`].

## Native good forms for suggestions

`@pytest.mark.parametrize` with `ids=` for partitions and boundaries; Hypothesis for properties; `pytest.raises(..., match=...)`; fixtures with business names; `tmp_path` rather than real paths.

## Example (the online bookshop)

```python
def test_isbn_validation():
    assert validate_isbn("978-2-07-036024-5")
```

Findings: 🟡 `vague-name`; 🟠 `happy-path-only` if `validate_isbn` rejects inputs. Suggestions: **Equivalence partitioning**: ISBN-10, ISBN-13, invalid check digit; **Error guessing**: empty string, `None`, letters, extra spaces.
