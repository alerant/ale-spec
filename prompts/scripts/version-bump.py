#!/usr/bin/env python3
"""A termék verziójának léptetése a ciklusvég merge-ágán.

Miért script: a léptetés teljesen mechanikus, és szövegesen négy helyen íródna le
(`09`, `09b`, `ci-run-review-merge.sh`, közvetve a quick-flow) — *ami gépiesen
eldönthető, azt script döntse el*.

Mit csinál:

  1. a **fő branch** `VERSION`-jét olvassa (`git show <base>:VERSION`), NEM a
     munkafáét — így az újrafuttatás sosem léptet kétszer;
  2. a lépés-típus: a ciklus `plan.md`-jének (quick-flow-ban a `spec-plan.md`-nek)
     `**Verzió-lépés:** major` mezője → `MAJOR`; a ciklusmappa nevének
     `bugfix-for-NN` tagje (bárhol a névben) → `PATCH`;
     egyébként `MINOR` — a nullázásokkal;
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
from lang_keys import fld, sec, ui  # noqa: E402

SEMVER_RE = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")
BUGFIX_RE = re.compile(r"bugfix-for-\d+")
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
            return m.group(1).strip().strip("`").strip()
    return None


def read_sync_command(conventions):
    try:
        text = Path(conventions).read_text(encoding="utf-8")
    except OSError:
        return None
    value = field_value(section_lines(text, sec("cv_versioning")), fld("f_version_sync_command"))
    if value is None or value.strip().lower() in EMPTY:
        return None
    return value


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


def step_type(cycle):
    """(lépés, forrás) — MAJOR a mezőből, PATCH a névből, különben MINOR."""
    field = fld("f_version_step")
    for name in ("plan.md", "spec-plan.md"):
        p = cycle / name
        if not p.is_file():
            continue
        value = field_value(p.read_text(encoding="utf-8").splitlines(), field)
        if value is None or value.lower() in EMPTY:
            break
        if value.lower() == "major":
            return "MAJOR", f"{name} `{field}: major`"
        raise SystemExit(f"HIBA: a {p} `{field}` mezőjének értéke `{value}` — csak a `major` "
                         "érték értelmezett (a hiánya = mechanikus lépés). Nem találgatok.")
    if BUGFIX_RE.search(cycle.name):
        return "PATCH", ui("vb_reason_bugfix").format(tag=BUGFIX_RE.search(cycle.name).group(0))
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


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("cycle", help="a ciklus mappája (specs/cycle-NN-<név>)")
    ap.add_argument("--base", default=None, help="a fő branch ref-je (pl. origin/main)")
    ap.add_argument("--conventions", default="conventions.md")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--restore", action="store_true")
    ap.add_argument("--no-vcs", action="store_true")
    args = ap.parse_args()

    cycle = Path(args.cycle.rstrip("/"))
    if not cycle.is_dir():
        print(f"HIBA: a ciklus mappája nem létezik: {cycle}", file=sys.stderr)
        return 2
    trace_path = cycle / TRACE
    vcs = in_git_worktree() and not args.no_vcs

    if args.restore:
        try:
            trace = json.loads(trace_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            print(f"MEGJEGYZÉS: nincs {trace_path} — nincs mit visszaállítani.")
            return 0
        head = trace.get("head")
        committed = bool(vcs and head and git(["rev-parse", "HEAD"])[1].strip() != head)
        restore(set(trace.get("changed", [])), trace.get("from"), vcs, head=head)
        if vcs and git(["ls-files", "--error-unmatch", "--", str(trace_path)])[0] == 0:
            git(["rm", "-q", "--cached", "--", str(trace_path)])
        trace_path.unlink(missing_ok=True)
        print(f"✓ a léptetés visszaállítva: {trace.get('to')} → {trace.get('from')}")
        if committed:
            print("  · a léptetés már commitolva volt: a visszaállítás a munkafában és az "
                  "indexben van — commitold (a bizonyítékkal együtt)")
        return 0

    try:
        step, why = step_type(cycle)
    except SystemExit as exc:
        print(exc, file=sys.stderr)
        return 2

    if vcs:
        base = resolve_base(args.base, args.conventions)
        if not base:
            print("HIBA: a fő branch nem oldható fel (`--base`, a conventions.md "
                  f"`{fld('f_main_branch')}` mezője, `main`/`master`).", file=sys.stderr)
            return 2
        rc, out = git(["show", f"{base}:VERSION"])
        if rc != 0:
            print(f"HIBA: a `{base}` ágon nincs `VERSION` fájl — a `00-project-setup` hozza létre "
                  ". A léptetés a FŐ BRANCH értékéből számol, nem a munkafáéból.",
                  file=sys.stderr)
            return 2
        current, origin = out.strip(), base
    else:
        if trace_path.is_file():
            try:
                trace = json.loads(trace_path.read_text(encoding="utf-8"))
            except ValueError:
                trace = {}
            print(f"MEGJEGYZÉS: ez a ciklus már léptetett "
                  f"({trace.get('from')} → {trace.get('to')}, {trace_path}) — nem lépek újra.")
            emit(trace.get("from"), trace.get("to"), trace.get("step"))
            return 0
        try:
            current = Path("VERSION").read_text(encoding="utf-8").strip()
        except OSError:
            print("HIBA: nincs `VERSION` fájl a projekt gyökerében — a `00-project-setup` hozza "
                  "létre.", file=sys.stderr)
            return 2
        origin = "a helyi VERSION (No-VCS)"

    if not SEMVER_RE.match(current):
        print(f"HIBA: a `VERSION` értéke `{current}` ({origin}) — nem `MAJOR.MINOR.PATCH` alak.",
              file=sys.stderr)
        return 2
    target = bump(current, step)
    print(f"VERSION: {current} → {target} ({step}: {why}; kiinduló: {origin})")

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
    Path("VERSION").write_text(target + "\n", encoding="utf-8")

    command = read_sync_command(args.conventions)
    if command:
        print(f"  · szinkron-parancs: {command.replace('{version}', target)}")
        env = dict(os.environ, AS_VERSION=target)
        proc = subprocess.run(command.replace("{version}", target), shell=True, env=env,
                              capture_output=True, text=True, timeout=900)
        if proc.returncode != 0:
            changed = ((dirty_paths() - before) | prev_changed | {"VERSION"}) if vcs else {"VERSION"}
            restore(changed, old_worktree, vcs)
            trace_path.unlink(missing_ok=True)
            tail = "\n".join((proc.stdout + proc.stderr).strip().splitlines()[-30:])
            print(f"HIBA: a szinkron-parancs exit {proc.returncode}-tal bukott — "
                  f"a léptetés VISSZAÁLLÍTVA ({target} → {old_worktree}). A `VP2` és a merge "
                  f"NEM futhat.\n{tail}", file=sys.stderr)
            if not vcs:
                print("  ⚠ No-VCS-ben a szinkron-parancs által módosított natív fájlokat nem "
                      "tudom azonosítani — ellenőrizd őket kézzel.", file=sys.stderr)
            return 1
    else:
        print("  · nincs szinkron-parancs (`—`) — csak a `VERSION` változott")

    changed = sorted(((dirty_paths() - before) | prev_changed | {"VERSION"}) if vcs else {"VERSION"})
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
