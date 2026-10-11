Answers:
- The bug: `slugify("a_b")` returns `"a_b"` instead of `"a-b"` — the underscore is not treated as a separator. Expected: `"a-b"`. Reproduce it with a unit test.
- It was found in the running cycle (`found-in`: the current development version); handle it in the running cycle (branch 1, a bug report inside the cycle), not as a separate bugfix cycle.
