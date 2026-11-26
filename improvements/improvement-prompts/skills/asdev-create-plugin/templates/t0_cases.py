"""T0/scripts — a `<name>` gyári plugin, token nélkül (a minta: `tests/lib/t0plugins_factory.py`)."""

from .t0scripts import ROOT, done, expect
from .t0plugins import ROUND, _instance, _project, _run

CODES = ROOT / "prompts" / "plugins"


def _check_and_run(ctx):
    """`--check` hiányzó titokkal `FAIL_FATAL` a névvel; a futás `PASS` / `FAIL_FIXABLE` stabil `id`-vel."""
    problems = []
    root, _ = _project(ctx)
    _instance(root, "01-<name>", "<name>", run=[("validate_scan", 30)], settings={"token_env": "NAME_01_TOKEN"})
    r = _run(ctx, root, CODES, "--check", "01-<name>")
    expect(r, 2, "NAME_01_TOKEN", problems=problems, label="--check titok nélkül")
    r = _run(ctx, root, CODES, "--point", "validate_scan", "--round-dir", ROUND, env={"NAME_01_TOKEN": "t0"})
    expect(r, 0, "01-<name> (<name>, command): PASS", problems=problems, label="futás")
    return done(ctx, problems)


CASES = [("<name>/check-and-run", _check_and_run)]
