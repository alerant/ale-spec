#!/usr/bin/env python3
"""A Sonar-plugin `check` hookja — a beállítás ellenőrzése.

Két helyzet:
  · a validálás futása előtt (`AS_ROUND_DIR` adott): a futás effektív módja (a központi CI-ben a
    `Sonar mode in CI`, máshol a `Sonar mode in cycle`); `none` → `10` (nem fut); a CI `remote`
    ágának hiányzó változója → `2`; `local` → a keret konténere indul (`4`, ha nem indítható);
    a ciklus `remote`-ja a helyi gépen, elérhetetlenül → `4` (nem a keret kezeli);
  · önállóan (`static-checks.py --check`): `--ci` alatt a központi CI előellenőrzése (a mező, a
    konténer, a CI-változók, az elérés, a PR azonosítója); `--local` alatt a `00` lezáró kapuja és
    a CI `--local` köre (a szakasz, a mód, a mód adatai, a CI-mező értéke — az `undecided` itt
    csak figyelmeztetés —, `local` módban a konténer indítása).

Kilépő kód: 0 rendben · 2 konfigurációs hiba · 4 környezeti hiba · 10 nem fut (`none`)."""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sonar_common as sc  # noqa: E402  — a keret moduljait is ő teszi elérhetővé
from lang_keys import fld, ui  # noqa: E402


def _local(conv, stream=sys.stdout):
    ok, msg = sc.ensure_local_server(conv, log=lambda m: print(m, file=sys.stderr))
    if ok:
        print(f"✓ Sonar (local): {msg}", file=stream)
        return 0
    print(f"✗ Sonar (local): {msg}", file=sys.stderr)
    return 4


def in_run(conv, ci):
    mode, field, err = sc.effective_mode(conv, ci=ci)
    if not mode and not err:
        # a sor be van kötve, de nincs Sonar-szakasz — itt hiba
        _, err = sc.read_mode(conv, strict=True)
    if err:
        print(ui("sqc_error_prefix") + err, file=sys.stderr)
        return 2
    if mode == "none":
        print(ui("sqc_skip_reason", v1=field))
        return 10
    if mode == "remote" and ci:
        missing = sc.missing_ci_settings()
        if missing:
            print(ui("sqc_error_prefix") + sc.ci_missing_message(missing), file=sys.stderr)
            return 2
    if mode == "local":
        ok, msg = sc.ensure_local_server(conv)
        if not ok:
            print(ui("stc_local_sonar_down"))
            print(ui("stc_env_error", msg=msg), file=sys.stderr)
            return 4
        print(f"· {msg}")
    elif mode == "remote" and not ci:
        st = sc.settings(conv, "remote")
        if st["url"] and sc.is_local_url(st["url"]):
            ok, msg = sc.check_reachable(st["url"], st["key"], st["token"])
            if not ok:
                # a felhasználó kezelte helyi Sonar: nem a keret indítja — rákérdezés, nem magától
                print(ui("stc_unmanaged_down"))
                print(ui("stc_remote_local_down", v1=st["url"], msg=msg), file=sys.stderr)
                return 4
    return 0


def standalone_ci(conv):
    mode, field, err = sc.effective_mode(conv, ci=True)
    if not mode and not err:
        _, err = sc.read_mode(conv, strict=True)
    if err:
        print(ui("sqc_error_prefix") + err, file=sys.stderr)
        return 2
    if mode == "none":
        print(ui("sqc_skip_reason", v1=field))
        return 10
    if mode == "local":
        code = _local(conv)
        if code:
            print(ui("cirm_124").strip(), file=sys.stderr)
            print(ui("cirm_x12", v1=field).strip(), file=sys.stderr)
        return code
    missing = sc.missing_ci_settings()
    if missing:
        print(ui("sqc_error_prefix") + sc.ci_missing_message(missing), file=sys.stderr)
        return 2
    s = sc.ci_settings()
    ok, msg = sc.check_reachable(s["url"], s["key"], s["token"], strict=True)
    if not ok:
        print(ui("sqc_error_prefix") + msg, file=sys.stderr)
        return 2
    if not (os.environ.get("AS_PR_ID") or "").strip():
        print(ui("cirm_sonar_no_pr").strip(), file=sys.stderr)
        return 2
    print(ui("cirm_sonar_ci_ok", v1=msg).strip())
    return 0


def standalone_local(conv):
    mode, err = sc.read_mode(conv, strict=True)
    if err:
        print(ui("sqc_error_prefix") + err, file=sys.stderr)
        return 2
    missing = sc.missing_settings(conv, mode)
    if missing:
        print(ui("sqc_missing_data", v1=fld("f_sonar_mode"), mode=mode)
              + "; ".join(f"`{n}` ({where})" for n, where in missing), file=sys.stderr)
        return 2
    ci_err = sc.ci_field_error(conv)
    if ci_err:
        print(ui("sqc_error_prefix") + ci_err, file=sys.stderr)
        return 2
    print(f"{fld('f_sonar_mode')}: {mode}")
    ci_value = sc.read_ci_mode(conv)
    if ci_value:
        print(f"{fld('f_sonar_in_ci')}: {ci_value}")
    if ci_value == "undecided":
        # a CI-döntés a pluginé: helyben nem állít meg, a központi CI-ben futó PR-kör igen
        print(ui("sqc_ci_undecided_warn", v1=fld("f_sonar_in_ci")), file=sys.stderr)
    for w in sc.local_mode_warnings(conv):
        print(w, file=sys.stderr)
    if mode == "none":
        print(ui("sqc_skip_reason", v1=fld("f_sonar_mode")))
        return 10
    if mode == "local":
        return _local(conv)
    return 0


def main():
    ctx = sc.hook_context()
    if ctx["in_run"]:
        return in_run(ctx["conv"], ctx["ci"])
    return standalone_ci(ctx["conv"]) if ctx["ci"] else standalone_local(ctx["conv"])


if __name__ == "__main__":
    sys.exit(main())
