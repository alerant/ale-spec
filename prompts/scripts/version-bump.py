#!/usr/bin/env python3
"""A termék verziójának léptetése a ciklusvég merge-ágán.

Miért script: a léptetés teljesen mechanikus, és szövegesen négy helyen íródna le
(`09`, `09b`, `ci-run-review-merge.sh`, közvetve a quick-flow) — *ami gépiesen
eldönthető, azt script döntse el*.

Mit csinál:

  1. a **fő branch** `VERSION`-jét olvassa (`git show <base>:VERSION`), NEM a
     munkafáét — így az újrafuttatás sosem léptet kétszer;
  2. a lépés-típus: a ciklus `plan.md`-jének (quick-flow-ban a `spec-plan.md`-nek)
     `**Verzió-lépés:** major` mezője → `MAJOR`; a hibajavító ciklus neve — a
     ciklus-azonosító utáni `bugfix` tag: `cycle-12.1_bugfix_<név>`, `…_bugfix_quick-flow_…`,
     és a régi `…_bugfix-for-MM_…` — → `PATCH`;
     egyébként `MINOR` — a nullázásokkal; **ha a ciklusban nincs termék-változás** (a `run-tests.py`
     `cycle_product_change`-e: csak a `conventions.md` `## Tesztelési segédkód` globjaira eső fájlok
     változtak), `NONE`: `VERSION_NEXT` = `VERSION_FROM`, a `VERSION` és a szinkron-parancs nem fut, a nyom
     (`step: NONE`) megíródik, a `--restore` ebből üres műveletet végez; No-VCS-ben a döntés mindig
     termék-változás;
  3. beírja a `VERSION`-t, és lefuttatja a `conventions.md` `## Verziózás`
     szekciójának `**Verzió-szinkron parancs:**` mezőjét (`—` → kihagyja);
     a parancsban a `{version}` helyőrző az új verzióra cserélődik, és az
     `AS_VERSION` környezeti változó is ezt hordozza;
  4. bukott szinkronnál **visszaállít** — a `VERSION`-t és a szinkron által
     módosított fájlokat;
  5. a ciklus mappájába `version-bump.json` NYOMOT ír (honnan, hova, milyen
     lépéssel, mely fájlok változtak). Ebből dolgozik a `--restore`, és No-VCS
     projektben ez az őr a kettős léptetés ellen.

A keret natív verzió-fájlt (`pom.xml`, `package.json`, `.csproj`) SOHA nem ír
maga — csak a projekt deklarált szinkron-parancsa.

Használat:

  version-bump.py <ciklus-mappa> [--base <ref>] [--dry-run]
  version-bump.py <ciklus-mappa> --restore
  version-bump.py <ciklus-mappa> --no-vcs [--dry-run]
  version-bump.py --small-change [--base <ref>] [--dry-run]

  --base     a fő branch ref-je (pl. `origin/main`); alapból a `conventions.md`
             `**Fő branch:**` mezőjéből, `origin/<név>`, majd `<név>`
  --dry-run  csak kiírja a várható értéket és a lépés-típust, nem ír semmit
             (a `cycle-status.py` is ezt használja)
  --restore  a nyom alapján visszaállítja a léptetést (a merge előtti kapu — a PR
             köre vagy a dev-teszt — bukása után, hogy a ciklus ágán ne maradjon
             léptetett `VERSION`). A nyom a léptetés pillanatának `HEAD`-jét is
             rögzíti, ezért akkor is visszaállít, ha a léptetést közben
             commitolták (a dev-teszt előtti deploy a commitolt állapotot
             telepíti): a fájlok a léptetés előtti tartalmukra állnak vissza a
             munkafában és az indexben — a visszaállítást ilyenkor commitolni kell
  --no-vcs   No-VCS projekt (BD11): a kiinduló érték a HELYI `VERSION`; ha a nyom
             már megvan, nem lép újra. Git-munkafa hiányában magától is ez az ág.
  --small-change  az apró út (`as-small-change`) kifejezett kérésre adott léptetése:
             ciklus-argumentum nélkül, a lépés mindig `PATCH`, a fő branch
             `VERSION`-jéből; nyomot (`version-bump.json`) NEM ír — a léptetés és a
             commit egy lépés, `--restore` nem kell; a kettős léptetés ellen a fő
             branch `VERSION`-je véd. Git nélkül `exit 2`.

A gépi kimenet utolsó sorai (a hívóknak):

  VERSION_FROM=0.13.0
  VERSION_NEXT=0.14.0
  VERSION_STEP=MINOR
  CHANGED<TAB><útvonal>      (soronként; a commitolandó fájlok, a nyommal együtt)

Kilépő kód: 0 = kész (vagy `--dry-run` / már léptetve No-VCS-ben)
            1 = a szinkron-parancs bukott — a léptetés VISSZAÁLLÍTVA
            2 = használati hiba: nincs `VERSION` a fő branch-en, nem semver alak,
                a fő branch nem oldható fel, ismeretlen `Verzió-lépés` érték
"""
import argparse
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lang_keys import fld, sec, ui, doc  # noqa: E402
from doc_parsers import version_step_field, version_step_valid  # noqa: E402

SEMVER_RE = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")
# A hibajavító ciklus jele (`cycle_ids.BUGFIX_TAG_RE`): a ciklus-azonosító utáni helyhez kötött
# `bugfix` tag — az új (`cycle-12.1_bugfix_<név>`, `_bugfix_quick-flow_`) és a régi
# (`_bugfix-for-MM_`, `_quick-flow_bugfix-for-MM_`) név; egy normál quick-flow ciklus
# `bugfix-…` kezdetű neve (`cycle-05_quick-flow_bugfix-login`) nem az.
from cycle_ids import BUGFIX_TAG_RE as BUGFIX_RE  # noqa: E402
TRACE = "version-bump.json"
EMPTY = {"", "—", "-", "–", "n/a", "na", "nincs", "none"}


def git(args, cwd="."):
    try:
        p = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return 1, ""
    return p.returncode, p.stdout


def in_git_worktree():
    rc, out = git(["rev-parse", "--is-inside-work-tree"])
    return rc == 0 and out.strip() == "true"


def section_lines(text, name):
    out, inside = [], False
    for line in text.splitlines():
        if re.match(r"^##\s", line):
            inside = line.strip("# ").strip().lower() == name.lower()
            continue
        if inside:
            out.append(line)
    return out


def field_value(lines, name):
    rx = re.compile(r"^\s*-?\s*\*\*" + re.escape(name) + r":\*\*[ \t]*(.*?)\s*$")
    for line in lines:
        m = rx.match(line)
        if m:
            # a sablon `_(…)_` jegyzete nem része az értéknek
            return re.sub(r"\s*_\(.*\)_\s*$", "", m.group(1)).strip().strip("`").strip()
    return None


def read_sync_rows(conventions):
    """A verzió-szinkron kis táblája (a `9`-es formátum): [(modul, munkakönyvtár, parancs)] — a
    parancs nélküli (`—`) sor kimarad; a `planned — …` sor a parancs-cellájával együtt jön (a hívó áll meg rajta).
    A tábla fejlécének utolsó cellája a `Verzió-szinkron parancs`."""
    try:
        text = Path(conventions).read_text(encoding="utf-8")
    except OSError:
        return []
    rows, header = [], None
    for line in section_lines(text, sec("cv_versioning")):
        s = line.strip()
        if not s.startswith("|"):
            if header is not None and rows:
                break
            continue
        cells = [c.replace("\\|", "|").strip() for c in re.split(r"(?<!\\)\|", s.strip("|"))]
        if cells and cells[-1].strip("`* ").lower() == fld("f_version_sync_command").lower():
            header = cells
            continue
        if header is None:
            continue
        if re.match(r"^[\s:|-]+$", s.strip("|")):
            continue
        cells += [""] * (3 - len(cells))
        module, wd, cmd = cells[0].strip("`"), cells[1].strip("`"), cells[2]
        bare = cmd.strip()
        if bare.startswith("`") and bare.endswith("`") and bare.count("`") == 2:
            bare = bare[1:-1].strip()
        if bare.lower() in EMPTY:
            continue
        rows.append((module if module.lower() not in EMPTY else "", wd if wd.lower() not in EMPTY else "", bare))
    return rows


def main_branch_name(conventions):
    try:
        text = Path(conventions).read_text(encoding="utf-8")
    except OSError:
        return None
    value = field_value(text.splitlines(), fld("f_main_branch"))
    if not value:
        return None
    m = re.match(r"[\w./-]+", value)
    return m.group(0) if m else None


def resolve_base(explicit, conventions):
    candidates = [explicit] if explicit else []
    if not explicit:
        name = main_branch_name(conventions)
        for b in ([name] if name else []) + ["main", "master"]:
            candidates += [f"origin/{b}", b]
    for ref in candidates:
        rc, _ = git(["rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}"])
        if rc == 0:
            return ref
    return None


def no_product_change(cycle, conventions, base):
    """Az ok szövege, ha a ciklusban nincs termék-változás (a `run-tests.py` `cycle_product_change`-e — a
    validálás belépőjével azonos döntés), különben None. A döntés hibája léptetést ad (a mai viselkedés)."""
    try:
        import importlib.util
        path = Path(__file__).resolve().parent / "run-tests.py"
        spec = importlib.util.spec_from_file_location("_rt_bump", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        res = mod.cycle_product_change(cycle, conventions, ".", base)
    except Exception:          # noqa: BLE001 — a mérés hibája nem hagyja ki a léptetést
        return None
    if res["errors"] or res["product_change"]:
        return None
    return res["reason"]


def step_type(cycle):
    """(lépés, forrás) — MAJOR a mezőből, PATCH a névből, különben MINOR."""
    field = fld("f_version_step")
    for name in ("plan.md", "spec-plan.md"):
        p = cycle / name
        if not p.is_file():
            continue
        value = version_step_field(p.read_text(encoding="utf-8").splitlines(), field)
        if not version_step_valid(value):
            raise SystemExit(ui("vbm_bad_field", p=p, field=field, value=value))
        if value is not None and value.lower() == "major":
            return "MAJOR", f"{name} `{field}: major`"
        break
    if BUGFIX_RE.match(cycle.name):
        return "PATCH", ui("vb_reason_bugfix").format(tag=BUGFIX_RE.match(cycle.name).group(0))
    return "MINOR", ui("vb_reason_normal")


def bump(version, step):
    major, minor, patch = (int(x) for x in SEMVER_RE.match(version).groups())
    if step == "MAJOR":
        return f"{major + 1}.0.0"
    if step == "PATCH":
        return f"{major}.{minor}.{patch + 1}"
    return f"{major}.{minor + 1}.0"


def dirty_paths():
    """A munkafa commitolatlan útvonalai (követett + untracked), `git status` szerint."""
    rc, out = git(["status", "--porcelain", "--untracked-files=all"])
    if rc != 0:
        return set()
    paths = set()
    for line in out.splitlines():
        path = line[3:]
        if " -> " in path:
            path = path.split(" -> ", 1)[1]
        paths.add(path.strip().strip('"'))
    return paths


def is_tracked(path):
    rc, _ = git(["ls-files", "--error-unmatch", "--", path])
    return rc == 0


def in_commit(rev, path):
    rc, _ = git(["cat-file", "-e", f"{rev}:{path}"])
    return rc == 0


def restore(paths, old_version, vcs, head=None):
    """A léptetés visszaállítása.

    Git-munkafában: a követett fájl `git checkout`-tal a HEAD állapotára áll
    vissza (a `VERSION` is), a szinkron által létrehozott új fájl törlődik.
    Ha a nyom a léptetés előtti `HEAD`-et is rögzítette (`head`), onnan áll
    vissza — így a közben commitolt léptetés is visszavonható.
    No-VCS-ben csak a `VERSION` régi értéke írható vissza."""
    if head and vcs and git(["cat-file", "-e", f"{head}^{{commit}}"])[0] == 0:
        for path in sorted(set(paths) | {"VERSION"}):
            if in_commit(head, path):
                git(["checkout", head, "--", path])
            else:
                git(["rm", "-q", "--cached", "--ignore-unmatch", "--", path])
                Path(path).unlink(missing_ok=True)
        return
    for path in sorted(paths):
        if not vcs or path == "VERSION":
            continue
        if is_tracked(path):
            git(["checkout", "--", path])
        else:
            Path(path).unlink(missing_ok=True)
    if vcs and is_tracked("VERSION"):
        git(["checkout", "--", "VERSION"])
    elif old_version is None:
        Path("VERSION").unlink(missing_ok=True)
    else:
        Path("VERSION").write_text(old_version + "\n", encoding="utf-8")


def emit(frm, nxt, step, changed=()):
    print(f"VERSION_FROM={frm}")
    print(f"VERSION_NEXT={nxt}")
    print(f"VERSION_STEP={step}")
    for path in changed:
        print(f"CHANGED\t{path}")


def write_and_sync(target, conventions, vcs, before, old_worktree, prev_changed=frozenset()):
    """A `VERSION` írása és a szinkron-parancs; bukásnál visszaállít. (kód, a változott utak)."""
    from doc_parsers import planned_command
    from lang_keys import commands
    rows = read_sync_rows(conventions)
    planned = [r for r in rows if planned_command(r[2]) is not None]
    if planned:
        print(ui("vbm_planned", row=", ".join(f"`{m or wd or '—'}`" for m, wd, _c in planned),
                 cmd=commands("/as-project-setup versioning")), file=sys.stderr)
        return 1, []
    Path("VERSION").write_text(target + "\n", encoding="utf-8")
    for _module, wd, command in rows:
        print(ui("vbm_sync_row", wd=wd or ".", cmd=command.replace("{version}", target)))
        env = dict(os.environ, AS_VERSION=target)
        proc = subprocess.run(command.replace("{version}", target), shell=True, env=env, cwd=wd or None,
                              capture_output=True, text=True, timeout=900)
        if proc.returncode != 0:
            changed = ((dirty_paths() - before) | set(prev_changed) | {"VERSION"}) if vcs else {"VERSION"}
            restore(changed, old_worktree, vcs)
            tail = "\n".join((proc.stdout + proc.stderr).strip().splitlines()[-30:])
            print(ui("vbm_sync_failed", returncode=proc.returncode, target=target, old_worktree=old_worktree, tail=tail), file=sys.stderr)
            if not vcs:
                print(ui("vbm_novcs_files"), file=sys.stderr)
            return 1, []
    if not rows:
        print(ui("vbm_no_sync"))
    changed = sorted(((dirty_paths() - before) | set(prev_changed) | {"VERSION"}) if vcs else {"VERSION"})
    return 0, changed


def small_change_bump(args):
    """Az apró út PATCH-léptetése: a fő branch `VERSION`-jéből, nyom nélkül."""
    from doc_parsers import stop_if_undecided
    if stop_if_undecided("versioning", args.conventions):
        return 2
    if not in_git_worktree():
        print(ui("vbm_small_change_no_vcs"), file=sys.stderr)
        return 2
    base = resolve_base(args.base, args.conventions)
    if not base:
        print(ui("vbm_no_base", v1=fld('f_main_branch')), file=sys.stderr)
        return 2
    rc, out = git(["show", f"{base}:VERSION"])
    if rc != 0:
        print(ui("vbm_no_version_on_base", base=base), file=sys.stderr)
        return 2
    current = out.strip()
    if not SEMVER_RE.match(current):
        print(ui("vbm_bad_version", current=current, origin=base), file=sys.stderr)
        return 2
    target = bump(current, "PATCH")
    print(ui("vbm_version", current=current, target=target, step="PATCH",
             why=ui("vb_reason_small_change"), origin=base))
    if args.dry_run:
        emit(current, target, "PATCH")
        return 0
    before = dirty_paths()
    try:
        old_worktree = Path("VERSION").read_text(encoding="utf-8").strip()
    except OSError:
        old_worktree = None
    code, changed = write_and_sync(target, args.conventions, True, before, old_worktree)
    if code:
        return code
    emit(current, target, "PATCH", changed)
    return 0


def main():
    ap = argparse.ArgumentParser(description=doc(__doc__.splitlines()[0], "vbm_doc"))
    ap.add_argument("cycle", nargs="?", help=ui("vbm_h195"))
    ap.add_argument("--small-change", action="store_true", help=ui("vbm_h_small_change"))
    ap.add_argument("--base", default=None, help=ui("vbm_h196"))
    ap.add_argument("--conventions", default="conventions.md")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--restore", action="store_true")
    ap.add_argument("--no-vcs", action="store_true")
    args = ap.parse_args()

    if args.small_change:
        if args.cycle or args.restore or args.no_vcs:
            print(ui("vbm_small_change_usage"), file=sys.stderr)
            return 2
        return small_change_bump(args)
    if not args.cycle:
        print(ui("vbm_small_change_usage"), file=sys.stderr)
        return 2
    cycle = Path(args.cycle.rstrip("/"))
    if not cycle.is_dir():
        print(ui("vbm_no_cycle_dir", cycle=cycle), file=sys.stderr)
        return 2
    trace_path = cycle / TRACE
    vcs = in_git_worktree() and not args.no_vcs

    if args.restore:
        try:
            trace = json.loads(trace_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            print(ui("vbm_no_trace", trace_path=trace_path))
            return 0
        if trace.get("step") == "NONE":
            # léptetés nélküli ciklusvég (nincs termék-változás): csak a nyom megy
            if vcs and git(["ls-files", "--error-unmatch", "--", str(trace_path)])[0] == 0:
                git(["rm", "-q", "--cached", "--", str(trace_path)])
            trace_path.unlink(missing_ok=True)
            print(ui("vbm_restore_none", v1=trace.get("from")))
            return 0
        head = trace.get("head")
        committed = bool(vcs and head and git(["rev-parse", "HEAD"])[1].strip() != head)
        restore(set(trace.get("changed", [])), trace.get("from"), vcs, head=head)
        if vcs and git(["ls-files", "--error-unmatch", "--", str(trace_path)])[0] == 0:
            git(["rm", "-q", "--cached", "--", str(trace_path)])
        trace_path.unlink(missing_ok=True)
        print(ui("vbm_reverted", v1=trace.get('to'), v2=trace.get('from')))
        if committed:
            print(ui("vbm_already_committed"))
        return 0

    # A még el nem döntött (`undecided`) verziózás: nem léptetünk kitalált szabály szerint.
    from doc_parsers import stop_if_undecided
    if stop_if_undecided("versioning", args.conventions):
        return 2

    try:
        step, why = step_type(cycle)
    except SystemExit as exc:
        print(exc, file=sys.stderr)
        return 2

    if vcs:
        base = resolve_base(args.base, args.conventions)
        if not base:
            print(ui("vbm_no_base", v1=fld('f_main_branch')), file=sys.stderr)
            return 2
        rc, out = git(["show", f"{base}:VERSION"])
        if rc != 0:
            print(ui("vbm_no_version_on_base", base=base),
                  file=sys.stderr)
            return 2
        current, origin = out.strip(), base
    else:
        if trace_path.is_file():
            try:
                trace = json.loads(trace_path.read_text(encoding="utf-8"))
            except ValueError:
                trace = {}
            print(ui("vbm_already_bumped", v1=trace.get('from'), v2=trace.get('to'), trace_path=trace_path))
            emit(trace.get("from"), trace.get("to"), trace.get("step"))
            return 0
        try:
            current = Path("VERSION").read_text(encoding="utf-8").strip()
        except OSError:
            print(ui("vbm_no_version"), file=sys.stderr)
            return 2
        origin = ui("vbm_w_local")

    if not SEMVER_RE.match(current):
        print(ui("vbm_bad_version", current=current, origin=origin),
              file=sys.stderr)
        return 2
    # Segédkód-ciklus: ha a ciklusban nincs termék-változás (csak tesztelési segédkód változott), nincs
    # léptetés — a `VERSION` és a szinkron-parancs nem fut, a nyom (`step: NONE`) megíródik. No-VCS-ben
    # nincs diff, a döntés mindig termék-változás.
    if vcs:
        no_bump = no_product_change(cycle, args.conventions, origin)
        if no_bump is not None:
            print(ui("vbm_none", current=current, why=no_bump))
            if args.dry_run:
                emit(current, current, "NONE")
                return 0
            head = git(["rev-parse", "HEAD"])[1].strip() or None
            trace = {"from": current, "to": current, "step": "NONE", "reason": no_bump, "base": origin,
                     "changed": [], "head": head,
                     "at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")}
            trace_path.write_text(json.dumps(trace, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            emit(current, current, "NONE", [str(trace_path)])
            return 0
    target = bump(current, step)
    print(ui("vbm_version", current=current, target=target, step=step, why=why, origin=origin))

    if args.dry_run:
        emit(current, target, step)
        return 0

    # Egy korábbi, még nem commitolt léptetés nyoma (pl. újrafuttatás a `VP2` előtt):
    # az általa módosított fájlok is ehhez a léptetéshez tartoznak — a `before`
    # halmazban már piszkosak, ezért a különbségből kiesnének.
    prev_changed, prev_head = set(), None
    if vcs and trace_path.is_file():
        try:
            prev = json.loads(trace_path.read_text(encoding="utf-8"))
            prev_changed, prev_head = set(prev.get("changed", [])), prev.get("head")
        except ValueError:
            pass
    before = dirty_paths() if vcs else set()
    try:
        old_worktree = Path("VERSION").read_text(encoding="utf-8").strip()
    except OSError:
        old_worktree = None
    code, changed = write_and_sync(target, args.conventions, vcs, before, old_worktree, prev_changed)
    if code:
        trace_path.unlink(missing_ok=True)
        return code
    changed = [p for p in changed if p != str(trace_path)]
    # `head`: a léptetés ELŐTTI állapot — egy újrafuttatás az első léptetés alapját tartja meg
    head = (prev_head or git(["rev-parse", "HEAD"])[1].strip() or None) if vcs else None
    trace = {"from": current, "to": target, "step": step, "reason": why, "base": origin,
             "changed": changed, "head": head,
             "at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")}
    trace_path.write_text(json.dumps(trace, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    emit(current, target, step, changed + [str(trace_path)])
    return 0


if __name__ == "__main__":
    sys.exit(main())
