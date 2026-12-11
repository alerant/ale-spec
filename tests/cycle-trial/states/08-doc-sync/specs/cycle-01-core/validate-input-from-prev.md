# Cycle 01: core — validate input from an earlier phase

- [x] I01 — Runtime prerequisites of the validation: Java 21 and Maven 3.9 on the PATH, access to Maven Central for the first build, and port `8080` free for any manual start of the service. _(source: 03a-write-code-plan)_ → taken into account: Java 21 and Maven 3.9 present, validation run locally
- [x] I02 — The `01-sonar-local` plugin instance is disabled (`"enabled": false`): no coverage report is needed from the build and the `validate_scan` anchor has nothing to run. _(source: 03a-write-code-plan)_ → taken into account: the anchor reports no runnable instance
- [x] I03 — The end-to-end scenario (DoD-10) runs on devint after the merge, outside the cycle; the project has no deployment target, so the validation proves DoD-01 … DoD-09 locally. _(source: 03a-write-code-plan)_ → taken into account: DoD-10 is outside the cycle
