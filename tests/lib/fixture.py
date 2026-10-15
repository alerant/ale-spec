"""A fixture-projekt és a kiinduló állapotok szerkezeti őre (`T0/states/…`).

- `tests/fixture/` — egy apró, futtatható, függőség nélküli projekt (Python + `unittest`);
- `tests/states/<név>/<projekt-nyelv>.bundle` + `<projekt-nyelv>.json` — egy skill
  kiinduló állapota: a projekt git-tárolója (minden ág) és a metaadata (`head`,
  `branches`, `cycle`); a `tests/tools/make_states.py` állítja elő a keret valódi
  futásával (`t3core.snapshot`).

A T0 minden állapotot előállít (klón + a mai keret telepítése), és lefuttatja rajta az
állapotot létrehozó lépés szerkezeti ellenőrzéseit (fájl, mező, keret-kapu) a mai
scriptekkel: az elavult állapot (a keret szerkezete közben változott) `fail` — így a régi
szerkezeten nem lehet hamisan zöld a T3.
"""

import dataclasses

from . import matrix, t3core
from .cases import Result
from .config import STATES

# Ezek az ellenőrzés-fajták az állapot szerkezetét nézik; a kimenet, a commit és a
# munkakönyvtár tisztasága a skill futásáról szól, az állapotról nem.
STRUCTURAL = {"file", "glob", "field", "gate", "grep"}


def producers():
    """Állapot-név → az azt létrehozó lépés."""
    from .t3cases import CHAIN, SIDE_CHAIN
    return {s.produces: s for s in CHAIN + SIDE_CHAIN if s.produces}


def states():
    """A meglévő állapotok: (név, projekt-nyelv) párok."""
    if not STATES.is_dir():
        return []
    return sorted((p.parent.name, p.stem) for p in STATES.glob("*/*.bundle"))


def check_state(ctx, name, lang):
    combo = matrix.Combo("claude", "en", lang)
    proj = ctx.workdir / "proj"
    try:
        meta = t3core.materialise(name, combo, proj)
    except RuntimeError as exc:
        return Result("fail", str(exc))
    step = producers().get(name)
    if step is None:
        if name == "fixture":
            return Result("pass")
        return Result("fail", f"a `{name}` állapotot egyik lépés sem hozza létre (t3cases)")
    from .t3cases import STATE_CHECKS
    checks = [c for c in step.checks if c["type"] in STRUCTURAL]
    step = dataclasses.replace(step, checks=checks + [c for c in STATE_CHECKS if c not in checks])
    problems = t3core.run_checks(ctx, step, combo, proj, meta)
    for p in problems:
        ctx.log("✗ " + p)
    if problems:
        return Result("fail", f"az állapot elavult vagy hibás — {problems[0]}"[:400])
    return Result("pass")
