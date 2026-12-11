# Cycle 01: core — tasks input from an earlier phase

- [ ] I01 — Order of the work: `pom.xml` first (`[P-BUILD]`), because every other task compiles and tests with it; the `conventions.md` rows of `[P-CONVENTIONS]` are rewritten to the real commands only after `mvn -q test -Dgroups=unit` and `mvn -q verify -Dgroups=integration` have run once on the new build. _(source: 03a-write-code-plan)_
- [ ] I02 — After writing or changing Java sources run `mvn -q spotless:apply` before the build: `spotless:check` runs in the `verify` phase and fails on any deviation from google-java-format. _(source: 03a-write-code-plan)_
- [ ] I03 — Every test class carries `@Tag("unit")` or `@Tag("integration")`: the project commands select the tests with `-Dgroups`, an untagged test is run by neither command. _(source: 03a-write-code-plan)_
