#!/usr/bin/env python3
"""A Sonar-plugin `command` hookja — a `sonar` sor futtatandó parancsa.

A stdin-en a tábla `Parancs` cellája (a `{round}` és a `{cycle}` már kitöltve), a stdout-on a
futtatandó parancs: a `{sonar_url}` / `{sonar_key}` helyőrző a futás effektív módja szerint
(`local`: a keret konténere és `<projekt-kulcs>-cycle-NN`; a ciklus `remote`-ja: a
`.alespec-env/` címe és a ciklus-kulcs; a CI `remote`-ja: a környezet címe és ÁLLANDÓ kulcsa,
a PR-elemzés három kapcsolójával); a szervezet kapcsolója, ha van; `local` módban
`-Dsonar.scm.disabled=true` és a rögzített `sonar.projectVersion`. A CI `remote` ágán a beírt cím
vagy kulcs (a helyőrző előtti alak), a kitöltetlen helyőrző és a hiányzó PR-adat `2`."""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sonar_common as sc  # noqa: E402  — a keret moduljait is ő teszi elérhetővé
from lang_keys import fld, ui  # noqa: E402


def main():
    ctx = sc.hook_context()
    conv, ci, cycle = ctx["conv"], ctx["ci"], ctx["cycle"]
    cmd = sys.stdin.read().strip()
    mode, field, err = sc.effective_mode(conv, ci=ci)
    if err:
        print(ui("sqc_error_prefix") + err, file=sys.stderr)
        return 2
    if mode not in ("local", "remote"):
        print(cmd)
        return 0
    if mode == "remote" and ci and any(prop in cmd and ph not in cmd for prop, ph in (
            ("sonar.host.url", "{sonar_url}"), ("sonar.projectKey", "{sonar_key}"))):
        # a beírt cím vagy kulcs itt a rossz szerverre elemezne — a `.alespec-env/` `127.0.0.1`-e
        # nem kerülhet a CI parancsába
        print(ui("stc_hardcoded_target", v1=field, names=ctx["row"]), file=sys.stderr)
        return 2
    target = sc.run_target(conv, mode, ci, cycle)
    uses = {ph for ph in ("{sonar_url}", "{sonar_key}") if ph in cmd}
    pr_missing = [n for n in target["missing"] if n.startswith("AS_")]
    if "{sonar_key}" in uses and not cycle and not (mode == "remote" and ci):
        print(ui("stc_no_cycle"), file=sys.stderr)
        return 2
    need = [n for n in target["missing"] if not n.startswith("AS_")] if uses else []
    if need or pr_missing:
        print(ui("stc_target_missing", v1=field, mode=mode,
                 names=", ".join(f"`{n}`" for n in need + pr_missing)), file=sys.stderr)
        return 2
    cmd = sc.scan_command(cmd, target)
    if mode == "local":
        cmd = sc.local_scan_command(cmd, cycle)
    print(cmd)
    return 0


if __name__ == "__main__":
    sys.exit(main())
