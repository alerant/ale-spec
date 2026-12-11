"""The runner's settings — every tunable value in ONE place.

The source of the measured values is section 6 of `framework-development.md` (the framework's
tests); changing a value is a change of the test suite, so it falls within the scope of `tests/`.
"""

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TESTS = ROOT / "tests"
RESULTS = TESTS / "results"
GOLDEN = TESTS / "golden"
FIXTURE = TESTS / "fixture"

# ── The one-hour limit (a run never lasts longer than 60 minutes) ──────────────
# The deadline cannot be switched off or raised — a narrowed developer run is no exception.
HARD_DEADLINE_SECONDS = 60 * 60

# ── Parallelism ────────────────────────────────────────────────────────────────
# The local layers (T0, T1, T1′) run on the machine's cores; the end-to-end run in its own queue
# (`E2E_PARALLELISM`).
LOCAL_PARALLELISM = max(4, (os.cpu_count() or 4))

# ── Timeout per case (seconds), by layer ───────────────────────────────────────
CASE_TIMEOUT = {
    "T0": 300,
    "T1": 300,
    "T1p": 600,
    "E2E": HARD_DEADLINE_SECONDS,
}

# ── The end-to-end run (E2E) ───────────────────────────────────────────────────
# One development cycle with the `claude` CLI: the main session and every subagent with Haiku,
# low effort (the User's decision, 2026-10-19). The model check requires an exact match: an
# un-updated `claude-haiku-4-5-20251001` is a failure too.
E2E_MODEL = "haiku"
E2E_MODEL_ID = "claude-haiku-5-5"
E2E_EFFORT = "low"
# The cost budget has two parts. The budget of the first attempts covers the whole run, there is
# no per-step budget (the User's decision, 2026-10-19; 2.00 → 2.30 USD with the seventh, helper-code
# branch, 2026-11-26).
E2E_BUDGET_USD = 2.3
# The separate budget of step retries: a red step runs once more, from the state before the step,
# out of this budget (the User's decision, 2026-11-20). A run thus costs at most the sum of the two.
E2E_RETRY_BUDGET_USD = 1.0
# The timeout of one step; the step cases wait for their parents, so a case's limit is the run's deadline.
E2E_STEP_TIMEOUT = 15 * 60
# The estimate for a step not measured yet (s).
E2E_STEP_ESTIMATE = 150
# The step cases may all wait at once: the queue's limit is larger than the number of steps.
E2E_PARALLELISM = 32

# ── The deprecated `antigravity-legacy` row ────────────────────────────────────
# T0 measures the row's own schema (agent.json). To be deleted when the row is removed.
LEGACY_PLATFORM = "antigravity-legacy"
