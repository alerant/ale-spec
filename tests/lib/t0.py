"""T0 — telepítési mátrix és statikus ellenőrzések (tokenköltség nélkül)."""

from . import static_text
from .cases import Case, Result


def _static_messages(ctx):
    problems = static_text.check()
    for p in problems:
        ctx.log(p)
    if problems:
        return Result("fail", f"{len(problems)} script-üzenet a nyelvi táblán kívül "
                              f"(első: {problems[0]})")
    return Result("pass")


def cases(scope, selection):
    out = [Case(id="T0/static/script-messages", layer="T0", run=_static_messages)]
    return out
