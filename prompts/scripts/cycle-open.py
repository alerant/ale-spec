#!/usr/bin/env python3
"""Ciklusszám és ágnyitás — egy hívásban, LLM nélkül.

Miért kell: a következő ciklusszámot és az ágnevet a modell számolta leírásból (a helyi
és a távoli ágak, a `specs/` mappa és a `roadmap.md` maximuma + 1, majd `git switch -c`
a konvenció szerinti névvel). Egy elnézett távoli ág két ciklusnak ugyanazt a számot adta,
egy rosszul behelyettesített ágnév pedig a ciklusvégen bukott el. A script ugyanazt egy
helyen, gépiesen végzi.

Használat:

  cycle-open.py --next [--flow quick-flow] [--json]
  cycle-open.py --create <név> [--flow quick-flow] [--bugfix [--before NN] | --priority --before NN]
                [--planned NN]
                [--jira <kulcs>] [--dry-run] [--json]
  cycle-open.py --create <slug> --flow small-change [--jira <kulcs>] [--dry-run] [--json]
  cycle-open.py --list-open [--json]
  cycle-open.py --check-roadmap [--json]
  cycle-open.py --renumber [--dry-run] [--json]
  cycle-open.py --drop-planned NN [--dry-run] [--json]

  ELKEZDETT az a ciklus, amelynek van ága (helyi vagy távoli), mappája a `specs/`-ben, vagy
  `✅`-tel lezárt roadmap-címsora; TERVEZETT az a roadmap-címsor (`## Cycle NN — …`), amely
  egyik sem. Az elkezdett szám végleges — kivéve, ha egy előrevett ciklus elé kerül: akkor
  eggyel hátrébb tolódik (`cycle-renumber.py`, a `specs/renumber-log.md` naplójával); a
  tervezett nem foglal számot, és tolódik. A roadmap
  invariánsa: a szám 1:1 a ciklussal — egyedi címsor-számok, az elkezdettek után a tervezettek
  folytatólagosan (a legnagyobb elkezdett + 1, + 2 …), a fájlban is ebben a sorrendben. A
  `## Törölt ciklusok` (en: `Deleted cycles`) szakasz kívül esik mindenen: a benne álló ágnév
  történeti adat, az ág (helyi vagy távoli) nem tesz elkezdetté.

  --next        a következő szabad ciklusszám, mellékhatás nélkül: a legnagyobb ELKEZDETT
                szám + 1 — a helyi ágak, a távoliak (`git ls-remote --heads origin`; hálózati
                hibánál figyelmeztetés, és a távoli-követő ágakból számol), a `specs/` mappa
                és a roadmap lezárt címsorai közül. No-VCS projektben csak a két utóbbi. A
                roadmapot is méri (a JSON `planned`, `planned_behind`, `roadmap_errors`,
                `roadmap_fixable`, `roadmap_info`, `renumber_on_create` mezője) — csak jelez,
                `exit 0`. A `--flow quick-flow` mellett a quick-flow-őr is (lent): `exit 2`, a
                JSON `blocked_by` mezőjével.
  --create      a mappanév és az ágnév a konvenció szerint, és az ág megnyitása
                (`git switch -c`). Az új ciklus száma a `--next`-é; a tervezett tételek a
                roadmapban mögé tolódnak (a hivatkozásaikkal együtt: `Előfeltétel:`, a
                `Kivezetési tételek` `cycle-NN` cellája, a mutatók), a blokkok a számuk
                sorrendjében; az új ciklus bejegyzésének helye a JSON `roadmap_insert_before`
                mezője (az első tervezett címsor; nélküle a fájl vége), a tolódás a
                `renumbered` (`[{from, to, title}]`). A roadmapot a munkafában írja, a hívó a
                ciklus első commitjában viszi. A gépiesen nem javítható roadmap-hibán (dupla
                szám, lógó hivatkozás) az új ciklus előtt `exit 1`. A `--planned NN` egy
                tervezett tételt indít: a címsora kapja az új számot (`roadmap_entry`), a
                többi tervezett mögötte tolódik. A név kebab-case. A mappanév:
                  teljes flow             cycle-NN-<név>
                  --flow quick-flow       cycle-NN_quick-flow_<név>
                  --bugfix                cycle-NN_bugfix_<név>
                  --bugfix + quick-flow   cycle-NN_bugfix_quick-flow_<név>
                A hibajavító ciklus (`--bugfix`) futó ciklus nélkül a következő egész számot kapja
                (a tervezettek mögé tolódnak); `--before NN` mellett a futó (vagy felfüggesztett)
                `NN` ciklus ELÉ kerül: a száma a legnagyobb elkezdett, `NN`-nél kisebb egész
                (ha nincs ilyen, `0`) a következő szabad alsorszámmal — `cycle-12.1_bugfix_<név>`,
                utána `12.2` —, a tervezett tételek nem tolódnak, a roadmap-bejegyzés helye az első
                nagyobb számú címsor előtt (`roadmap_insert_before`). Hibajavító ciklus elé
                (`--before 12.1`, vagy a `NN` ciklus mappája / ága `bugfix` tagos) `exit 2`: futó
                hibajavító ciklust másik nem előzhet meg. A ciklusazonosítót minden script a
                `cycle_ids` modullal olvassa (`12` < `12.1` < `12.2` < `13`).
                Az előrevett ciklus (`--priority --before NN`, a `cycle-renumber.py` hívja az
                átszámozás után): a mappanév `cycle-NN_priority[_quick-flow]_<név>` — a futó
                ciklus régi számát veszi át, a futó és a mögötte állók már eggyel hátrébb
                tolódtak; a roadmap-bejegyzés helye az első nagyobb számú címsor előtt
                (`roadmap_insert_before`). A quick-flow-őr nem fogja meg.
                A quick-flow-őr: egy ÚJ `--flow quick-flow` ciklus (a `--bugfix` nélkül) nem
                nyílik, amíg egy aktív (nem felfüggesztett) nyitott ciklus áll (`--list-open`) —
                egyszerre egy ciklus implementál, a quick-flow pedig egy menetben implementál;
                kivétel a `HEAD` ágán álló quick-flow ciklus (a saját ciklus folytatása, a
                hibajavító quick-flow is). Megállásnál `exit 2`, a `/as-report-bug` és a ciklus
                zárásának javaslatával, a JSON `blocked_by` (`[{branch, folder, id}]`) mezőjével.
                Az első-ciklus őr: quick-flow (`--flow quick-flow`, előrevett és hibajavító is) és
                hibajavító (`--bugfix`) ciklus csak egy teljes ciklus után nyílik — a jele a
                `docs-generated/system-overview.md` (a teljes ciklus `08-doc-sync`-je hozza létre).
                Hiánya: `exit 2`, a JSON `first_cycle: true` mezőjével; a `--next --flow quick-flow`
                ugyanígy. A meglévő mappa folytatását nem érinti.
                A `--bugfix` nyitást, a meglévő mappa folytatását, a `--flow` nélküli nyitást (a
                teljes flow tervezési ablaka) és a No-VCS projektet nem érinti.
                Az árva ciklusmappa: az ágváltás előtt (minden megálló ellenőrzés után; a saját ágán
                álló folytatásnál nem) a lemezen álló, a `HEAD` fájában nem álló `specs/cycle-*`
                mappákat — egy másik ág ciklusának maradványát a `git switch` után — eltakarítja, ha
                bennük csak a keret gitignore-olt futási termékei állnak (`test-report/`,
                `analyze/slices/`, és a rendszer-metaadat fájlok: `.DS_Store`, `Thumbs.db`,
                `desktop.ini`; JSON `orphans_cleaned`). Minden más nem követett vagy gitignore-olt
                fájlnál `exit 1`, semmi nem törlődik (`orphans_blocking`: `[{folder, files}]`). A
                `--dry-run` nem töröl, a két listát kiírja (`orphans_to_clean`, `orphans_blocking`).
                Egy MEGLÉVŐ ciklusmappa nevével (`--create cycle-03-login`) a script nem
                számol: csak az ágat nyitja meg hozzá. Ha a munkafa már a ciklus ágán
                áll, az folytatás (nincs ágváltás). No-VCS projektben csak a szám és a
                mappa (`vcs: none`).
  --flow small-change  az apró út (`as-small-change`) rövid ága: ciklusszám és ciklusmappa
                NÉLKÜL; az ágnév-sablon `cycle-NN-<name>` helyére `small-change-<slug>` kerül
                (alapból `feature/small-change-<slug>`; külön álló helyőrzőknél a `cycle-NN`
                helyére `small-change`, a `<name>` helyére a slug). No-VCS projektben
                `exit 2` (az apró útnak ág és commit kell). Az árva ciklusmappát az ágváltás
                előtt ugyanúgy takarítja, mint a `--create`.
  --list-open   a nyitott ciklus-ágak, mellékhatás nélkül: a helyi és a távoli-követő
                ágak közül a `cycle-NN` mintájúak, amelyek nincsenek beolvasztva a fő ágba
                (`conventions.md` fő-ág mezője; `git for-each-ref --no-merged`), és a ciklus
                mappája sem áll a fő ágon (a squash-beolvasztás után megmaradt ág nem
                nyitott). Mindegyikhez az ág, a ciklus mappája (az ág fájáról; a ciklusazonosító
                számsora szerint — a `12.1` ág nem a `12`-es mappát kapja), az azonosító, hogy
                felfüggesztett-e (`suspended.md` az ág mappájában), egyszer már felfüggesztett-e
                (`was_suspended`: egy HIBAJAVÍTÓ ciklus miatt — a `suspended.md` valamelyik
                változata az ág történetében a `Hibajavító ciklus` mezőt hordozta, a ciklus korábbi,
                átszámozás előtti mappáin is; a szinkron után is: egy újabb hiba ilyenkor külön
                hibajavító ciklust kap; az előrevett ciklus miatti felfüggesztés nem számít), és
                hogy hibajavító ciklus-e. No-VCS projektben üres lista. A naplóban
                (`specs/renumber-log.md`, bármely nyitott ágon) átnevezettként álló régi ág — az
                átszámozás után a távolin még álló régi számú ág — nem nyitott ciklus. A hívója az
                `as-report-bug`: a fő ágon állva is megtalálja a futó ciklust.
  --check-roadmap  a roadmap invariánsa: dupla szám, lógó hivatkozás (`exit 1`, kézi
                javítás), a legnagyobb elkezdettnél kisebb tervezett szám, lyuk a tervezettek
                között, a fájl-sorrend eltérése (`exit 1`, a `--renumber` paranccsal); a
                történeti lyuk (egy szám, amely mögött már elkezdett ciklus áll) csak egy
                tájékoztató sor (`exit 0`).
  --renumber    a tervezettek gépies átszámozása a legnagyobb elkezdett + 1-től, a
                hivatkozásokkal, és a blokkok sorrendje; önellenőrzés után ír (`--dry-run`:
                csak kiírja).
  --drop-planned NN  egy tervezett tétel elhagyása: a blokk törlése, a mögötte állók előre
                zárnak; rá mutató hivatkozásnál `exit 1` a hivatkozó sorokkal.
  --jira        a jegyszám, ha a `conventions.md` ágnév-sablonjában `<jira>` áll.
  --dry-run     csak kiszámolja és kiírja; nem hoz létre semmit.

Az ágnév-sablon a `conventions.md` git-szekciójának ágnév-mezője, helyőrzőkkel:
`cycle-NN` (a ciklus azonosítója), `<name>` (a név), `<jira>` (a jegyszám); alapból
`feature/cycle-NN-<name>`. A `cycle-NN-<name>` együtt a teljes mappanévre cserélődik.
Nem sablon-alakú mező (régi projekt) → `exit 2`, a `/as-project-setup frissítés`
javaslatával.

Kilépő kódok: 0 = rendben (a kimenet a szám, a mappa, az ág) · 1 = a git-lépés bukott, vagy
a roadmap hibás (a kimenet az okkal és a javasolt lépéssel; a roadmap nem változott) · 2 =
használati hiba (rossz név, nem sablon-alakú ágnév-szabály, hiányzó `--jira`, túl hosszú
ágnév, nem tervezett `--planned` / `--drop-planned` szám)
"""
import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from lang_keys import doc, fld, ui  # noqa: E402
import cycle_ids  # noqa: E402
from cycle_ids import fmt, heading_id, parse, parse_all, to_id  # noqa: E402
from roadmap_ids import (DELETED_MARK, ENTRY_RE, H2_RE, REF_RE, _renumber_refs, iter_refs,  # noqa: E402,F401
                         apply_renumber, deleted_title, deleted_titles, plan_renumber, ref_id,
                         roadmap_segments)

NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
EXISTING_RE = re.compile(r"^cycle-\d+(?:\.\d+)?[-_]")
DEFAULT_TEMPLATE = "feature/cycle-NN-<name>"
MAX_BRANCH_BYTES = 244


def git(args, cwd=None, timeout=None):
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    try:
        return subprocess.run(["git"] + args, cwd=cwd, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=timeout, env=env)
    except FileNotFoundError:
        return None
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(args, 124, "", "timeout")


def out(args, cwd=None, timeout=None):
    r = git(args, cwd, timeout)
    return r.stdout if r is not None and r.returncode == 0 else None


def conv_text(path):
    try:
        return Path(path).read_text(encoding="utf-8")
    except OSError:
        return ""


def conv_field(text, key):
    # a mezőnév után egy zárójeles jegyzet is állhat (`Branch-elnevezési stratégia (BD8)`)
    rx = re.compile(r"^\s*[-*]?\s*\*\*" + re.escape(fld(key)) + r"(?:\s*\([^)*]*\))?:\*\*[ \t]*(.*)$",
                    re.MULTILINE)
    m = rx.search(text)
    return m.group(1).strip() if m else None


def is_no_vcs(text):
    value = conv_field(text, "f_vcs")
    if not value:
        return False
    value = value.strip("_*`\"„” ").lower()
    return value.startswith("nincs") or value.startswith("no ") or value == "no"


def branch_template(text):
    """(sablon | None, nyers érték). A sablon az első backtickes szakasz, vagy az érték
    első szava; `cycle-NN` nélkül nem sablon-alakú."""
    raw = conv_field(text, "f_branch_naming")
    if raw is None or not raw.strip() or raw.strip().startswith("_"):
        return DEFAULT_TEMPLATE, raw
    tick = re.search(r"`([^`]+)`", raw)
    cand = (tick.group(1) if tick else raw.split()[0]).strip()
    return (cand if "cycle-NN" in cand else None), raw


def numbers_from(names):
    """A nevek ciklusazonosítói számsorként (`cycle_ids`): {(12,), (12, 1), …}."""
    return parse_all(names)


def scan(root, vcs, fetch_timeout):
    """{forrás: {számok}}, figyelmeztetések."""
    found, warnings = {}, []
    specs = root / "specs"
    if specs.is_dir():
        found["specs"] = numbers_from(d.name for d in specs.iterdir() if d.is_dir())
    roadmap = specs / "roadmap.md"
    gone = set()
    if roadmap.is_file():
        rtext = roadmap.read_text(encoding="utf-8")
        # csak a lezárt (`✅`) címsor tesz elkezdetté — a tervezett címsor nem foglal számot
        found["roadmap"] = {cid for line in rtext.splitlines()
                            for cid in [heading_id(line)] if cid and "✅" in line}
        gone = deleted_branches(rtext)
    if vcs:
        local = out(["for-each-ref", "--format=%(refname:short)", "refs/heads/"], root) or ""
        found["local"] = numbers_from(b for b in local.split() if b not in gone)
        remotes = (out(["remote"], root) or "").split()
        if "origin" in remotes:
            r = git(["ls-remote", "--heads", "origin"], root, timeout=fetch_timeout)
            if r is not None and r.returncode == 0:
                found["remote"] = numbers_from(b for b in (line.split("refs/heads/", 1)[-1]
                                                           for line in r.stdout.splitlines()) if b not in gone)
            else:
                err = ((r.stderr if r is not None else "") or "").strip().splitlines()
                warnings.append(ui("co_remote_failed", error=err[-1] if err else "git ls-remote"))
                tracking = out(["for-each-ref", "--format=%(refname:short)", "refs/remotes/"], root) or ""
                found["remote-tracking"] = numbers_from(
                    b for b in tracking.split() if b.split("/", 1)[-1] not in gone)
    return found, warnings


def next_number(found):
    """A legnagyobb ELKEZDETT egész szám + 1 (ág, mappa, lezárt címsor; a tervezett címsor nem
    foglal; egy alsorszámos — beszúrt hibajavító — ciklus nem foglal egész számot)."""
    nums = set().union(*found.values()) if found else set()
    return (max(c[0] for c in nums) if nums else 0) + 1


def next_sub(found, before):
    """A `before` (egész) ciklus elé szúrt hibajavító ciklus azonosítója: az alap a legnagyobb
    elkezdett egész, amely kisebb a `before`-nál (ha nincs ilyen, `0`), az alsorszám az alapon a
    következő szabad (`(12, 1)`, egy már elkezdett `12.1` mellett `(12, 2)`)."""
    nums = set().union(*found.values()) if found else set()
    base = max((c[0] for c in nums if len(c) == 1 and c[0] < before), default=0)
    subs = [c[1] for c in nums if len(c) == 2 and c[0] == base]
    return (base, (max(subs) if subs else 0) + 1)


def folder_name(cid, name, flow, bugfix, priority=False):
    return cycle_ids.folder(cid, name, quick_flow=flow == "quick-flow", bugfix=bugfix, priority=priority)


def split_folder(folder):
    """(a ciklus-azonosító a flow- és a bugfix-taggel, a név): a sablon `cycle-NN` és
    `<name>` helyőrzője ezekre cserélődik, ha nem együtt állnak (az új és a régi alak is)."""
    parts = cycle_ids.split(folder)
    return (parts["ident"], parts["slug"]) if parts else (folder, "")


# A spec / terv külső review-jának ága (`<a ciklus ága>--review-<fázis>`) nem ciklus: a ciklus
# ágáról ágazik le, és a ciklus ágába olvad — sem a számozásban, sem a nyitott ciklusok között nem áll.
REVIEW_BRANCH_RE = re.compile(r"--review-(02|03a|03b)$")


def cycle_names(root, vcs):
    """A ciklusmappák és a ciklus-ágak nevei (`specs/`, helyi és távoli-követő ágak; a külső
    review ága nélkül)."""
    names = []
    specs = root / "specs"
    if specs.is_dir():
        names += [d.name for d in specs.iterdir() if d.is_dir()]
    if vcs:
        names += (out(["for-each-ref", "--format=%(refname:short)", "refs/heads/", "refs/remotes/"], root) or "").split()
    return [n for n in names if parse(n) is not None and not REVIEW_BRANCH_RE.search(n)]


def branch_name(template, folder, jira):
    ident, name = split_folder(folder)
    b = template.replace("cycle-NN-<name>", folder)
    b = b.replace("cycle-NN", ident).replace("<name>", name)
    if "<jira>" in b:
        b = b.replace("<jira>", jira or "")
    return b


def main_branch(text):
    value = conv_field(text, "f_main_branch") or ""
    tick = re.search(r"`([^`]+)`", value)
    cand = (tick.group(1) if tick else (value.split() or [""])[0]).strip()
    return cand if cand and not cand.startswith("_") else "main"


def list_open(root, text, vcs):
    """A fő ágba be nem olvasztott ciklus-ágak: [{branch, ref, remote_only, folder, suspended,
    was_suspended, bugfix}]. A külső review ága (`…--review-<fázis>`) nem nyitott ciklus."""
    main = main_branch(text)
    if not vcs:
        return main, []
    base = next((ref for ref in (f"refs/heads/{main}", f"refs/remotes/origin/{main}")
                 if out(["rev-parse", "--verify", "--quiet", ref], root)), None)
    if base is None:
        return main, []
    refs = (out(["for-each-ref", "--no-merged", base, "--format=%(refname)",
                 "refs/heads/", "refs/remotes/origin/"], root) or "").split()
    main_specs = set((out(["ls-tree", "-d", "--name-only", base, "specs/"], root) or "").split())
    rtext = read_roadmap(root)[1]
    gone = deleted_branches(rtext) if rtext else set()
    # az átszámozott ciklus régi (még a távolin álló) ága nem nyitott ciklus: a napló bármely
    # nyitott ágon megnevezi
    renamed = set()
    for ref in refs:
        log = out(["show", f"{ref}:{cycle_ids.LOG_REL}"], root)
        if log:
            renamed |= cycle_ids.renamed_branches(log)
    found = {}
    for ref in refs:
        if ref.startswith("refs/heads/"):
            name, remote = ref[len("refs/heads/"):], False
        else:
            name, remote = ref[len("refs/remotes/origin/"):], True
        if name == "HEAD" or parse(name) is None or (remote and name in found) or name in gone \
                or REVIEW_BRANCH_RE.search(name):
            continue
        if remote and name in renamed:
            continue
        dirs = (out(["ls-tree", "-d", "--name-only", ref, "specs/"], root) or "").split()
        cycle_dirs = [d for d in dirs if d.split("/", 1)[-1] in name.replace("/", " ").split()
                      or d.split("/", 1)[-1] == name.rsplit("/", 1)[-1]]
        if not cycle_dirs:
            # a ciklusazonosító számsora szerint: a `cycle-12.1_…` ág nem a beolvadt `12`-es mappát kapja
            cid = parse(name.rsplit("/", 1)[-1]) or parse(name)
            cycle_dirs = [d for d in dirs if parse(d.split("/", 1)[-1]) == cid]
        folder = cycle_dirs[0] if cycle_dirs else None
        if folder and folder in main_specs:
            continue                      # a mappa a fő ágon áll: beolvasztva (squash)
        suspended = bool(folder) and git(["cat-file", "-e", f"{ref}:{folder}/suspended.md"], root).returncode == 0
        was_suspended = bool(folder) and bugfix_suspended(root, ref, folder)
        cid = parse((folder or "").split("/", 1)[-1]) or parse(name)
        found[name] = {"branch": name, "ref": ref, "remote_only": remote, "folder": folder,
                       "id": fmt(cid), "suspended": suspended, "was_suspended": was_suspended,
                       "bugfix": cycle_ids.is_bugfix((folder or "").split("/", 1)[-1] or name.rsplit("/", 1)[-1])}
    return main, sorted(found.values(), key=lambda x: x["branch"])


BUGFIX_FIELD_NAMES = ("Hibajavító ciklus", "Bugfix cycle")


_SUSPENSION_FIELDS = ("Hibajavító ciklus", "Bugfix cycle", "Előrevett ciklus", "Priority cycle")


def resumable(root, text, vcs):
    """The suspended open cycles whose cause (the priority or bugfix cycle in its `suspended.md`) is already
    closed on the main branch's roadmap (`✅`) or merged into the main branch: they wait only for their
    continuation (`/as-synchronize` on their branch). [{branch, folder, cause}]; a cause still open — none."""
    main, items = list_open(root, text, vcs)
    if not items:
        return []
    base = next((ref for ref in (f"refs/remotes/origin/{main}", f"refs/heads/{main}")
                 if out(["rev-parse", "--verify", "--quiet", ref], root)), None)
    if base is None:
        return []
    rm = out(["show", f"{base}:specs/roadmap.md"], root) or ""
    rx = re.compile(r"^\s*\*\*(?:" + "|".join(re.escape(n) for n in _SUSPENSION_FIELDS) + r"):\*\*(.*)$", re.MULTILINE)
    found = []
    for i in items:
        if not i.get("suspended") or not i.get("folder"):
            continue
        marker = out(["show", f"{i['ref']}:{i['folder']}/suspended.md"], root) or ""
        m = rx.search(marker)
        hit = re.search(r"\b(cycle-\d+(?:\.\d+)?[\w.-]*)", m.group(1) if m else marker)
        if not hit:
            continue
        cause = hit.group(1).rstrip(".-")
        merged = out(["cat-file", "-e", f"{base}:specs/{cause}"], root) is not None
        cid = parse(cause)
        closed = bool(cid) and any(line.lstrip().startswith("#") and cycle_ids.heading_matches(line.strip(), cid)
                                   and "✅" in line for line in rm.splitlines())
        if merged or closed:
            found.append({"branch": i["branch"], "folder": i["folder"], "cause": cause})
    return found


def bugfix_suspended(root, ref, folder):
    """Egyszer már felfüggesztve egy HIBAJAVÍTÓ ciklus miatt: a `suspended.md` valamelyik változata
    az ág történetében a `Hibajavító ciklus` mezőt hordozta (a szinkron törli a jelölőt; az
    előrevett ciklus miatti felfüggesztés nem számít — a hibajavítás helyéről még nem döntöttünk).
    A ciklus korábbi, átszámozás előtti mappáin is (`cycle_ids.commit_idents`, a napló az ágon).
    A hibajavítás helye ciklusonként egyszer dől el: egy újabb hiba külön hibajavító ciklust kap."""
    names = [fld("f_bugfix_cycle")] + [n for n in BUGFIX_FIELD_NAMES if n != fld("f_bugfix_cycle")]
    rx = re.compile(r"^\+\s*\*\*(?:" + "|".join(re.escape(n) for n in names) + r"):\*\*", re.MULTILINE)
    log = out(["show", f"{ref}:{cycle_ids.LOG_REL}"], root) or ""
    folders = cycle_ids.commit_idents(root, folder.split("/", 1)[-1], log_text=log)
    text = out(["log", "-p", "--format=%H", ref, "--", *[f"specs/{n}/suspended.md" for n in folders]], root) or ""
    return bool(rx.search(text))


def qf_blockers(root, text, vcs):
    """A quick-flow-őr: az aktív (nem felfüggesztett) nyitott ciklusok [{branch, folder, id}], amelyek
    mellett új quick-flow ciklus nem nyílik — egyszerre egy ciklus implementál, a quick-flow pedig egy
    menetben implementál. Kivétel a `HEAD` ágán álló quick-flow ciklus: az a saját ciklus folytatása (a
    `/as-report-bug` után indított hibajavító quick-flow is). No-VCS projektben üres."""
    if not vcs:
        return []
    current = (out(["symbolic-ref", "--quiet", "--short", "HEAD"], root) or "").strip()
    _main, items = list_open(root, text, vcs)
    return [{"branch": i["branch"], "folder": i["folder"], "id": i["id"]} for i in items
            if not i["suspended"] and not (i["branch"] == current and cycle_ids.is_quick_flow(
                (i["folder"] or "").split("/", 1)[-1] or i["branch"].rsplit("/", 1)[-1]))]


SYSTEM_OVERVIEW = "docs-generated/system-overview.md"


def first_cycle_block(root, args):
    """A quick-flow or a bugfix cycle opens only after a full cycle: the project's first cycle is always a
    full one, whose `08-doc-sync` makes `docs-generated/system-overview.md` (the quick-flow's narrow doc-sync
    only updates the generated documentation, it never builds it). The message, or None."""
    if not (args.flow == "quick-flow" or args.bugfix):
        return None
    if (root / SYSTEM_OVERVIEW).is_file():
        return None
    return ui("co_first_cycle_full", path=SYSTEM_OVERVIEW)


def qf_blocked_message(blockers):
    cycles = ", ".join(f"`{b['folder'] or b['branch']}` (`{b['branch']}`)" for b in blockers)
    return ui("co_qf_running_cycle", cycles=cycles, folder=blockers[0]["folder"] or blockers[0]["branch"])


# ── Az árva ciklusmappa: egy másik ág ciklusának maradványa a lemezen ───────────
# A `git switch` a gitignore-olt fájlokat a lemezen hagyja: egy felfüggesztett (vagy más ágon futó) ciklus
# mappája a riportjaival és a `05` szeleteivel az új ágon is ott állna. Csak a keret újra előállítható futási
# termékei törölhetők; minden más fájl a felhasználóé lehet, azon a script megáll.
RUNTIME_DIRS = ("test-report/", "analyze/slices/")
OS_METADATA = (".DS_Store", "Thumbs.db", "desktop.ini")


def runtime_product(folder, path, root="."):
    rel = path[len(folder) + 1:] if path.startswith(folder + "/") else path
    return (rel.startswith(RUNTIME_DIRS) or rel.rsplit("/", 1)[-1] in OS_METADATA
            or (rel.startswith("plugins/") and _self_hidden(Path(root), folder, rel)))


def _self_hidden(root, folder, rel):
    """Egy plugin saját magát elrejtő mappájában áll-e (a mappa `.gitignore`-ja egyetlen `*`, pl. a
    docbridge `pages/`-e: a beolvasott oldal szövege, sosem commitolódik) — a pont futási terméke."""
    base = root / folder
    p = base / rel
    for parent in ([p] if p.is_dir() else []) + list(p.parents):
        if parent == base or base not in parent.parents:
            break
        try:
            if (parent / ".gitignore").read_text(encoding="utf-8").strip() == "*":
                return True
        except OSError:
            continue
    return False


def orphan_scan(root, keep):
    """(eltakarítható [{folder, files}], megálló [{folder, files}]): a lemezen álló `specs/cycle-*` mappák,
    amelyek a `HEAD` fájában nincsenek, és nem a `keep` (a most nyitott vagy folytatott ciklus) mappái."""
    specs = root / "specs"
    if not specs.is_dir():
        return [], []
    in_head = set((out(["ls-tree", "-d", "--name-only", "HEAD", "specs/"], root) or "").split())
    clean, blocking = [], []
    for d in sorted(specs.iterdir()):
        rel = f"specs/{d.name}"
        if not d.is_dir() or d.is_symlink() or parse(d.name) is None or d.name in keep or rel in in_head:
            continue
        status = out(["status", "--porcelain", "--untracked-files=all", "--", rel], root)
        ignored = out(["ls-files", "-o", "-i", "--exclude-standard", "--", rel], root)
        if status is None or ignored is None:
            blocking.append({"folder": rel, "files": ["git status / git ls-files"]})
            continue
        others = [line[3:] for line in status.splitlines() if line.strip()]
        ignored = [f for f in ignored.splitlines() if f.strip()]
        bad = others + [f for f in ignored if not runtime_product(rel, f, root)]
        (blocking if bad else clean).append({"folder": rel, "files": bad[:20] if bad else ignored})
    return clean, blocking


def orphan_remove(root, items):
    """A futási termékek törlése, utána a mappa üres almappái alulról felfelé (és maga a mappa)."""
    for item in items:
        for f in item["files"]:
            try:
                (root / f).unlink()
            except FileNotFoundError:
                pass
        for dirpath, _dirs, _files in os.walk(root / item["folder"], topdown=False):
            try:
                os.rmdir(dirpath)
            except OSError:
                pass
    return [i["folder"] for i in items]


def orphan_lines(clean, blocking, dry_run):
    if dry_run:
        return ([ui("co_orphan_dry_clean", folder=i["folder"], n=len(i["files"])) for i in clean]
                + [ui("co_orphan_dry_block", folder=i["folder"], files=", ".join(f"`{f}`" for f in i["files"]))
                   for i in blocking])
    return [ui("co_orphan_cleaned", folder=i["folder"]) for i in clean]


def orphan_cleanup(args, root, keep, data):
    """Az ágváltás előtti takarítás: `None` (mehet a váltás; a sorok a `data`-ban és a visszatérésben), vagy
    a kilépő kód (`--dry-run`: 0, megálló fájl: 1)."""
    clean, blocking = orphan_scan(root, keep)
    if args.dry_run:
        data["orphans_to_clean"] = [i["folder"] for i in clean]
        data["orphans_blocking"] = blocking
        return orphan_lines(clean, blocking, True)
    if blocking:
        data["orphans_blocking"] = blocking
        return fail(args, 1, "\n".join(ui("co_orphan_untracked", folder=i["folder"],
                                            files=", ".join(f"`{f}`" for f in i["files"])) for i in blocking), data)
    data["orphans_cleaned"] = orphan_remove(root, clean)
    return orphan_lines(clean, [], False)


# ── A roadmap: elkezdett és tervezett ciklusok, a szám 1:1 a ciklussal ───────────
# ELKEZDETT az a ciklus, amelynek van ága (helyi vagy távoli), mappája a `specs/`-ben, vagy a
# roadmap-címsora `✅`; a száma végleges. TERVEZETT az a roadmap-címsor, amely egyik sem: a
# száma nem foglal, és új téma felvételekor hátrébb tolódik, egy tervezett tétel elhagyásakor
# előre zár. A roadmap invariánsa: minden `## Cycle NN` címsor pontosan egy ciklus, egyedi
# számmal; az elkezdettek után a tervezettek folytatólagosan (`max(elkezdett) + 1`, `+ 2` …),
# a fájlban is ebben a sorrendben. A törölt ciklusok szakasza (`## <sec:roadmap_deleted>`)
# kívül esik a számoláson, az átszámozáson és a hivatkozások mérésén; a benne álló ágnév
# történeti adat, és az ág nem tesz elkezdetté.
def deleted_branches(text):
    """A törölt ciklusok szakaszában álló ágnevek (a backtickes, `cycle-NN`-t hordozó tokenek)."""
    lines, segs = roadmap_segments(text)
    out = set()
    for seg in segs:
        if seg["kind"] != "deleted":
            continue
        for line in lines[seg["start"]:seg["end"]]:
            for tok in re.findall(r"`([^`\s]+)`", line):
                if parse(tok) is not None:
                    out.add(tok[len("origin/"):] if tok.startswith("origin/") else tok)
    return out


def read_roadmap(root):
    p = root / "specs" / "roadmap.md"
    try:
        return p, p.read_text(encoding="utf-8")
    except OSError:
        return p, None


def started_numbers(found):
    """Az elkezdett ciklusok számai a `scan` forrásaiból (a roadmap tervezett címsorai nélkül)."""
    return set().union(*[v for k, v in found.items() if k != "roadmap"]) if found else set()


def roadmap_state(text, started):
    """A roadmap mérése: {entries, planned, errors, fixable, info} — `errors`: a gépiesen nem
    javítható hibák (dupla szám, lógó hivatkozás; soronként), `fixable`: a `--renumber`-rel
    javíthatók (a legnagyobb elkezdettnél kisebb tervezett szám, lyuk a tervezettek között, a
    fájl-sorrend eltérése), `info`: a történeti lyukak (egy szám, amely mögött már elkezdett
    ciklus áll). A számok számsorok (`cycle_ids`): az alsorszámos (beszúrt hibajavító) ciklus
    a két egész között áll, nem lyuk, nem foglal egész számot, és sosem tervezett."""
    lines, segs = roadmap_segments(text)
    entries = [s for s in segs if s["kind"] == "cycle"]
    for e in entries:
        e["done"] = "✅" in e["title"]
        e["started"] = e["done"] or e["num"] in started or len(e["num"]) > 1
    top = max([c[0] for c in started] + [e["num"][0] for e in entries if e["started"]], default=0)
    planned = [e for e in entries if not e["started"]]
    for e in planned:
        e["n"] = e["num"][0]
    errors, fixable, info = [], [], []
    nums = [e["num"] for e in entries]
    for n in sorted({n for n in nums if nums.count(n) > 1}):
        errors.append(ui("co_rm_duplicate", n=fmt(n),
                         lines=", ".join(str(e["start"] + 1) for e in entries if e["num"] == n)))
    known = set(nums) | set(started)
    for seg in segs:
        if seg["kind"] == "deleted":
            continue
        for i in range(seg["start"], seg["end"]):
            for m in iter_refs(lines[i]):
                if ref_id(m) not in known:
                    errors.append(ui("co_rm_dangling", line=i + 1, ref=m.group(0), text=lines[i].strip()[:120]))
    behind = [e for e in planned if e["n"] <= top]
    for e in behind:
        fixable.append(ui("co_rm_planned_behind", n=f"{e['n']:02d}", top=f"{top:02d}", title=e["title"]))
    want = list(range(top + 1, top + 1 + len(planned)))
    if not behind and [e["n"] for e in planned] != want:
        fixable.append(ui("co_rm_planned_gap", have=", ".join(f"{e['n']:02d}" for e in planned),
                          want=", ".join(f"{n:02d}" for n in want)))
    order = [e["num"] for e in entries]
    if not errors and order != sorted(order):
        fixable.append(ui("co_rm_order", have=", ".join(fmt(n) for n in order)))
    whole = {c[0] for c in known if len(c) == 1}
    for n in range(min(whole, default=top), top):
        if n not in whole:
            info.append(ui("co_rm_hole", n=f"{n:02d}"))
    return {"lines": lines, "segments": segs, "entries": entries, "planned": planned, "top": top,
            "errors": errors, "fixable": fixable, "info": info}


def renumbered_list(state, mapping):
    return [{"from": old, "to": new, "title": next(e["title"] for e in state["planned"] if e["n"] == old)}
            for old, new in mapping.items() if old != new]


def roadmap_check_after(text, started):
    st = roadmap_state(text, started)
    return st["errors"] + st["fixable"]


def emit(args, data, lines):
    if args.json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        print("\n".join(lines))


def fail(args, code, message, data=None):
    payload = dict(data or {}, error=message)
    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(message, file=sys.stderr)
    return code


def open_small_change(args, root, text, vcs):
    """Az apró út rövid ága: nincs ciklusszám és ciklusmappa; az ág a fő branch-ről,
    a munkafa (az apró változás) változatlanul átjön rá."""
    slug = args.create.strip().strip("/")
    if not NAME_RE.match(slug):
        return fail(args, 2, ui("co_bad_name", name=slug))
    if args.bugfix or args.before is not None:
        return fail(args, 2, ui("co_small_change_bugfix"))
    data = {"vcs": "git" if vcs else "none", "number": None, "folder": None, "branch": None,
            "created_branch": False, "resumed": False, "existing_folder": False,
            "dry_run": args.dry_run, "warnings": []}
    if not vcs:
        return fail(args, 2, ui("co_small_change_no_vcs"), data)
    template, raw = branch_template(text)
    if template is None:
        return fail(args, 2, ui("co_not_template", v1=fld("f_branch_naming"), raw=raw or "—"), data)
    if "<jira>" in template and not args.jira:
        return fail(args, 2, ui("co_jira_required", v1=fld("f_branch_naming"), template=template), data)
    branch = template.replace("cycle-NN-<name>", f"small-change-{slug}")
    branch = branch.replace("cycle-NN", "small-change").replace("<name>", slug)
    if "<jira>" in branch:
        branch = branch.replace("<jira>", args.jira or "")
    data["branch"] = branch
    if len(branch.encode("utf-8")) > MAX_BRANCH_BYTES:
        return fail(args, 2, ui("co_too_long", n=len(branch.encode("utf-8")), max=MAX_BRANCH_BYTES), data)
    if git(["check-ref-format", "--branch", branch], root).returncode != 0:
        return fail(args, 2, ui("co_bad_branch", branch=branch), data)
    current = (out(["symbolic-ref", "--quiet", "--short", "HEAD"], root) or "").strip()
    if current == branch:
        data["resumed"] = True
        emit(args, data, [ui("co_small_change_resume", branch=branch)])
        return 0
    if args.dry_run:
        emit(args, data, [ui("co_small_change_dry_run", branch=branch)] + orphan_cleanup(args, root, (), data))
        return 0
    if out(["rev-parse", "--verify", "--quiet", f"refs/heads/{branch}"], root):
        return fail(args, 1, ui("co_small_change_exists", branch=branch), data)
    cleaned = orphan_cleanup(args, root, (), data)
    if isinstance(cleaned, int):
        return cleaned
    r = git(["switch", "-c", branch], root)
    if r is None or r.returncode != 0:
        err = ((r.stderr if r is not None else "") or "").strip()
        return fail(args, 1, "\n".join(cleaned + [ui("co_switch_failed", branch=branch,
                                                      error=err[-300:] or "git switch")]), data)
    data["created_branch"] = True
    emit(args, data, cleaned + [ui("co_small_change_created", branch=branch)])
    return 0



def roadmap_mode(args, root, vcs):
    """`--check-roadmap` · `--renumber` · `--drop-planned NN` — a roadmap invariánsa."""
    rm_path, rtext = read_roadmap(root)
    if rtext is None:
        return fail(args, 2, ui("co_rm_no_roadmap"))
    found, warnings = scan(root, vcs, args.fetch_timeout)
    started = set().union(*found.values()) if found else set()
    st = roadmap_state(rtext, started)
    data = {"errors": st["errors"], "fixable": st["fixable"], "info": st["info"],
            "planned": [{"num": e["n"], "title": e["title"]} for e in st["planned"]], "warnings": warnings}
    if args.check_roadmap:
        lines = warnings + [f"✗ {x}" for x in st["errors"]] + [f"✗ {x}" for x in st["fixable"]]
        if st["fixable"] and not st["errors"]:
            lines.append(ui("co_rm_fix_renumber"))
        if st["errors"]:
            lines.append(ui("co_rm_fix_by_hand"))
        lines += [f"· {x}" for x in st["info"]]
        if not st["errors"] and not st["fixable"]:
            lines.insert(0, ui("co_rm_ok", n=len(st["entries"]), p=len(st["planned"])))
        emit(args, data, lines)
        return 1 if st["errors"] or st["fixable"] else 0
    if st["errors"]:
        return fail(args, 1, "\n".join(st["errors"] + [ui("co_rm_fix_by_hand")]), data)
    drop = None
    planned = st["planned"]
    if args.drop_planned:
        drop = to_id(args.drop_planned) or (-1,)
        target = next((e for e in planned if e["num"] == drop), None)
        if target is None:
            return fail(args, 2, ui("co_rm_not_planned", n=args.drop_planned,
                                    planned=", ".join(f"{e['n']:02d}" for e in planned) or "—"), data)
        refs = []
        for seg in st["segments"]:
            if seg["kind"] == "deleted" or seg is target:
                continue
            for i in range(seg["start"], seg["end"]):
                if any(ref_id(m) == drop for m in iter_refs(st["lines"][i])):
                    refs.append(ui("co_rm_ref_line", line=i + 1, text=st["lines"][i].strip()[:160]))
        if refs:
            return fail(args, 1, "\n".join([ui("co_rm_drop_referenced", n=fmt(drop))] + refs), data)
        st["planned"] = [e for e in planned if e["num"] != drop]
    mapping = plan_renumber(st, st["top"] + 1)
    new_text = apply_renumber(st, mapping, drop=drop)
    after = roadmap_state(new_text, started)
    problems = after["errors"] + after["fixable"]
    if problems:
        return fail(args, 1, "\n".join([ui("co_rm_self_check")] + problems), data)
    data["renumbered"] = renumbered_list(st, mapping)
    data["dropped"] = drop
    data["written"] = new_text != rtext and not args.dry_run
    if data["written"]:
        rm_path.write_text(new_text, encoding="utf-8")
    lines = ([ui("co_rm_dropped", n=fmt(drop))] if drop is not None else []) + [
        ui("co_rm_renumbered", old=f"{r['from']:02d}", new=f"{r['to']:02d}", title=r["title"])
        for r in data["renumbered"]]
    if new_text == rtext:
        lines.append(ui("co_rm_nothing"))
    elif args.dry_run:
        lines.append(ui("co_rm_dry_run"))
    emit(args, data, lines)
    return 0



def _cycle_branches(root, num, gone):
    """A `num` azonosítójú (számsor) ciklus ágai: (helyiek, távoliak) — a már törölt bejegyzések
    ágai nélkül."""
    def pick(names):
        return sorted(n for n in names if parse(n.rsplit("/", 1)[-1]) == num and n not in gone)
    local = pick((out(["for-each-ref", "--format=%(refname:short)", "refs/heads/"], root) or "").split())
    remote = pick(r[len("origin/"):] for r in
                  (out(["for-each-ref", "--format=%(refname:short)", "refs/remotes/origin/"], root) or "").split()
                  if r != "origin/HEAD")
    return local, remote


def deleted_entry(seg_lines, title, reason, branches, today):
    """A törölt ciklus bejegyzése: szám nélküli `### <cím> — DELETED` címsor (a `Cycle NN` alak a
    címsorban nem állhat — a lezárás-olvasó ciklusnak látná), alatta a dátum, az ok, a korábbi
    ág, és a régi blokk törzse (az alcímei egy szinttel lejjebb)."""
    name = title.split(" — ", 1)[1] if " — " in title else re.sub(r"^##\s+", "", title)
    name = name.replace("✅", "").strip()
    out_lines = [f"### {name} — {DELETED_MARK}", "",
                 "- " + ui("co_ab_date", date=today),
                 "- " + ui("co_ab_reason", reason=reason),
                 "- " + ui("co_ab_branch", branch=", ".join(f"`{b}`" for b in branches) or "—")]
    body = list(seg_lines[1:])
    while body and (not body[-1].strip() or body[-1].strip() == "---"):
        body.pop()
    while body and not body[0].strip():
        body.pop(0)
    if any(l.strip() for l in body):
        out_lines += [""] + [("#" + l) if l.startswith("#") else l for l in body]
    return out_lines


def abandon(args, root, text, vcs):
    """`--abandon NN --reason "<ok>"` — egy el nem készült ciklus elvetése: a roadmap-bejegyzése
    a `## <sec:roadmap_deleted>` szakaszba kerül szám nélkül, a száma felszabadul (a mögötte
    álló tervezettek előre zárnak), a helyi ága törlődik, a távoli törlés parancsa kiíródik."""
    from datetime import date
    num = to_id(args.abandon)
    if num is None:
        return fail(args, 2, ui("co_ab_bad_num", n=args.abandon))
    if not (args.reason or "").strip():
        return fail(args, 2, ui("co_ab_reason_required"))
    nn = fmt(num)
    main = main_branch(text)
    rm_path, rtext = read_roadmap(root)
    gone = deleted_branches(rtext) if rtext else set()
    data = {"number": num[0] if len(num) == 1 else nn, "main": main, "local_branches": [], "remote_branches": [],
            "roadmap_written": False,
            "renumbered": [], "local_deleted": [], "remote_delete": [], "dry_run": args.dry_run}
    if vcs:
        current = (out(["symbolic-ref", "--quiet", "--short", "HEAD"], root) or "").strip()
        if current != main:
            return fail(args, 2, ui("co_ab_not_on_main", main=main, current=current or "—"), data)
        main_rm = out(["show", f"{main}:specs/roadmap.md"], root) or ""
        merged_dirs = [d for d in (out(["ls-tree", "-d", "--name-only", main, "specs/"], root) or "").split()
                       if parse(d.split("/", 1)[-1]) == num]
        done_head = any(ENTRY_RE.match(l) and to_id(ENTRY_RE.match(l).group(1)) == num and "✅" in l
                        for l in main_rm.splitlines())
        if merged_dirs or done_head:
            return fail(args, 2, ui("co_ab_merged", n=nn, main=main), data)
        local, remote = _cycle_branches(root, num, gone)
    else:
        local, remote = [], []
    data["local_branches"], data["remote_branches"] = local, remote
    branches = sorted(set(local) | set(remote))
    lines = []
    st = roadmap_state(rtext, set()) if rtext is not None else None
    entry = next((e for e in st["entries"] if e["num"] == num), None) if st else None
    if entry is None and not branches:
        return fail(args, 2, ui("co_ab_unknown", n=nn), data)
    if entry is not None:
        # A szám felszabadul: a ciklus nem elkezdett (az ága a törölt bejegyzésben áll).
        found, _w = scan(root, vcs, args.fetch_timeout)
        started = (set().union(*found.values()) if found else set()) - {num}
        seg_lines = st["lines"][entry["start"]:entry["end"]]
        new_entry = deleted_entry(seg_lines, entry["title"], args.reason.strip(), branches,
                                  date.today().isoformat())
        st2 = roadmap_state(rtext, started)
        st2["planned"] = [e for e in st2["planned"] if e["num"] != num]
        mapping = plan_renumber(st2, st2["top"] + 1)
        new_text = apply_renumber(st2, mapping, drop=num)
        lines_new = new_text.rstrip("\n").splitlines()
        _l, segs = roadmap_segments(new_text)
        dseg = next((sg for sg in segs if sg["kind"] == "deleted"), None)
        if dseg is None:
            lines_new += ["", f"## {deleted_title()}", ""] + new_entry
        else:
            at = dseg["end"]
            while at > dseg["start"] and not lines_new[at - 1].strip():
                at -= 1
            lines_new[at:at] = [""] + new_entry
        new_text = "\n".join(lines_new) + "\n"
        after = roadmap_state(new_text, started)
        problems = after["errors"] + after["fixable"]
        if problems:
            return fail(args, 1, "\n".join([ui("co_rm_self_check")] + problems), data)
        data["renumbered"] = renumbered_list(st2, mapping)
        data["roadmap_info"] = after["info"]
        if not args.dry_run:
            rm_path.write_text(new_text, encoding="utf-8")
            data["roadmap_written"] = True
        lines.append(ui("co_ab_moved", n=nn, title=entry["title"]))
        lines += [ui("co_rm_renumbered", old=f"{r['from']:02d}", new=f"{r['to']:02d}", title=r["title"])
                  for r in data["renumbered"]]
        lines += [f"· {x}" for x in after["info"]]
    else:
        lines.append(ui("co_ab_no_trace", n=nn, main=main))
    for b in local:
        if args.dry_run:
            continue
        r = git(["branch", "-D", b], root)
        if r is not None and r.returncode == 0:
            data["local_deleted"].append(b)
            lines.append(ui("co_ab_local_deleted", branch=b))
        else:
            lines.append(ui("co_ab_local_failed", branch=b, error=((r.stderr if r else "") or "").strip()[-200:]))
    for b in remote:
        cmd = f"git push origin --delete {b}"
        data["remote_delete"].append(cmd)
        lines.append(ui("co_ab_remote_cmd", cmd=cmd))
    if data["roadmap_written"]:
        lines.append(ui("co_ab_commit", n=nn, reason=args.reason.strip()))
    if args.dry_run:
        lines.append(ui("co_rm_dry_run"))
    emit(args, data, lines)
    return 0


def main():
    ap = argparse.ArgumentParser(description=doc(__doc__.splitlines()[0], "co_doc"))
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--next", action="store_true", help=ui("co_h_next"))
    mode.add_argument("--create", metavar=ui("co_metavar_name"), help=ui("co_h_create"))
    mode.add_argument("--list-open", action="store_true", help=ui("co_h_list_open"))
    mode.add_argument("--check-roadmap", action="store_true", help=ui("co_h_check_roadmap"))
    mode.add_argument("--renumber", action="store_true", help=ui("co_h_renumber"))
    mode.add_argument("--drop-planned", metavar="NN", help=ui("co_h_drop_planned"))
    mode.add_argument("--abandon", metavar="NN", help=ui("co_h_abandon"))
    ap.add_argument("--reason", help=ui("co_h_reason"))
    ap.add_argument("--planned", metavar="NN", help=ui("co_h_planned"))
    ap.add_argument("--flow", choices=("quick-flow", "small-change"), help=ui("co_h_flow"))
    ap.add_argument("--bugfix", action="store_true", help=ui("co_h_bugfix"))
    ap.add_argument("--before", metavar="NN", help=ui("co_h_before"))
    ap.add_argument("--priority", action="store_true", help=ui("co_h_priority"))
    ap.add_argument("--jira", help=ui("co_h_jira"))
    ap.add_argument("--conventions", default=None, help=ui("co_h_conventions"))
    ap.add_argument("--dry-run", action="store_true", help=ui("co_h_dry_run"))
    ap.add_argument("--json", action="store_true", help=ui("co_h_json"))
    ap.add_argument("--fetch-timeout", type=int, default=60)
    args = ap.parse_args()

    top = out(["rev-parse", "--show-toplevel"])
    root = Path(top.strip()) if top else Path.cwd()
    text = conv_text(args.conventions or root / "conventions.md")
    vcs = bool(top) and not is_no_vcs(text)

    if args.next:
        found, warnings = scan(root, vcs, args.fetch_timeout)
        num = next_number(found)
        data = {"vcs": "git" if vcs else "none", "next": num, "next_id": f"cycle-{num:02d}",
                "sources": {k: [c[0] if len(c) == 1 else fmt(c) for c in sorted(v)] for k, v in found.items()},
                "warnings": warnings}
        lines = warnings + [ui("co_next", n=f"{num:02d}",
                               v1=", ".join(f"{k}: {fmt(max(v)) if v else '—'}" for k, v in found.items()) or "—")]
        _path, rtext = read_roadmap(root)
        if rtext is not None:
            st = roadmap_state(rtext, set().union(*found.values()) if found else set())
            data["planned"] = [{"num": e["n"], "title": e["title"]} for e in st["planned"]]
            data["planned_behind"] = [{"num": e["n"], "title": e["title"]} for e in st["planned"]
                                      if e["n"] <= st["top"]]
            data["roadmap_errors"] = st["errors"]
            data["roadmap_fixable"] = st["fixable"]
            data["roadmap_info"] = st["info"]
            if not st["errors"]:
                data["renumber_on_create"] = renumbered_list(st, plan_renumber(st, num + 1))
            lines += [f"⚠ {x}" for x in st["errors"] + st["fixable"]] + [f"· {x}" for x in st["info"]]
            if st["errors"]:
                lines.append(ui("co_rm_fix_by_hand"))
        # a suspended cycle whose cause is already done waits only for its continuation: the skill asks
        # (continue it first — the recommendation — or open a new cycle next to it)
        data["resumable"] = resumable(root, text, vcs)
        for r in data["resumable"]:
            lines.append(ui("co_next_resumable", branch=r["branch"], folder=r["folder"], cause=r["cause"]))
        first = first_cycle_block(root, args)
        if first:
            return fail(args, 2, first, dict(data, first_cycle=True))
        if args.flow == "quick-flow":
            data["blocked_by"] = qf_blockers(root, text, vcs)
            if data["blocked_by"]:
                return fail(args, 2, qf_blocked_message(data["blocked_by"]), data)
        emit(args, data, lines)
        return 0

    if args.check_roadmap or args.renumber or args.drop_planned:
        return roadmap_mode(args, root, vcs)
    if args.abandon:
        return abandon(args, root, text, vcs)

    if args.list_open:
        main, items = list_open(root, text, vcs)
        data = {"vcs": "git" if vcs else "none", "main": main, "open": items}
        lines = ([ui("co_open_head", main=main)] + [
            ui("co_open_item", branch=i["branch"], folder=i["folder"] or "—",
               remote=ui("co_open_remote") if i["remote_only"] else "",
               suspended=(ui("co_open_suspended") if i["suspended"] else
                          ui("co_open_was_suspended") if i["was_suspended"] else "")
               + (ui("co_open_bugfix") if i["bugfix"] else "")) for i in items]
                 if items else [ui("co_open_none", main=main)])
        emit(args, data, lines)
        return 0

    if args.flow == "small-change":
        return open_small_change(args, root, text, vcs)

    name = args.create.strip().strip("/")
    if name.startswith("specs/"):
        name = name[len("specs/"):]
    existing = bool(EXISTING_RE.match(name)) and (root / "specs" / name).is_dir()
    warnings = []
    new_roadmap, rm_path = None, None
    rm = {"renumbered": [], "roadmap_insert_before": None, "roadmap_entry": None}
    if args.before is not None and not (args.bugfix or args.priority):
        return fail(args, 2, ui("co_before_needs_bugfix"))
    if args.priority and (args.bugfix or args.before is None):
        return fail(args, 2, ui("co_priority_needs_before"))
    if existing:
        if args.planned:
            return fail(args, 2, ui("co_rm_planned_existing", folder=name))
        folder, num = name, parse(name)
    else:
        if not NAME_RE.match(name):
            return fail(args, 2, ui("co_bad_name", name=name))
        first = first_cycle_block(root, args)
        if first:
            return fail(args, 2, first, {"first_cycle": True})
        if args.flow == "quick-flow" and not (args.bugfix or args.priority):
            blockers = qf_blockers(root, text, vcs)
            if blockers:
                return fail(args, 2, qf_blocked_message(blockers), {"blocked_by": blockers})
        before = None
        if args.before is not None:
            before = to_id(args.before)
            if before is None:
                return fail(args, 2, ui("co_bad_before", v1=args.before))
            if args.planned:
                return fail(args, 2, ui("co_before_planned"))
            # futó hibajavító ciklust másik nem előzhet meg: alsorszámos azonosító, vagy a `NN`
            # ciklus mappája / ága `bugfix` tagos (az új és a régi név)
            hits = [n for n in cycle_names(root, vcs) if parse(n.rsplit("/", 1)[-1]) == before
                    and cycle_ids.is_bugfix(n.rsplit("/", 1)[-1])]
            if args.priority and len(before) > 1:
                return fail(args, 2, ui("co_bad_before", v1=args.before))
            if args.bugfix and (len(before) > 1 or hits):
                return fail(args, 2, ui("co_before_bugfix", n=fmt(before), names=", ".join(f"`{h}`" for h in hits[:4]) or "—"))
        found, warnings = scan(root, vcs, args.fetch_timeout)
        if args.priority:
            num = before     # a futó ciklus régi száma: a futó már eggyel hátrébb tolódott
        else:
            num = next_sub(found, before[0]) if before else (next_number(found),)
        folder = folder_name(num, name, args.flow, args.bugfix, args.priority)
        rm_path, rtext = read_roadmap(root)
        started = set().union(*found.values()) if found else set()
        if rtext is None and args.planned:
            return fail(args, 2, ui("co_rm_not_planned", n=args.planned, planned="—"))
        if rtext is not None:
            st = roadmap_state(rtext, started)
            if st["errors"]:
                return fail(args, 1, "\n".join([ui("co_rm_create_blocked")] + st["errors"]
                                                + [ui("co_rm_fix_by_hand")]))
            if before:
                # a futó ciklus elé szúrt hibajavító ciklus: a tervezett tételek nem tolódnak; a
                # bejegyzés helye az első, nála nagyobb számú címsor előtt (különben a fájl vége)
                nxt = next((e for e in sorted(st["entries"], key=lambda e: e["num"]) if e["num"] > num), None)
                rm["roadmap_insert_before"] = nxt["title"] if nxt else None
            else:
                # A tervezett tételek tolódnak: az új ciklus a legnagyobb elkezdett + 1, a tervezettek
                # mögötte folytatólagosan (a `--planned` tétele kapja az új számot).
                first = None
                if args.planned:
                    first = int(args.planned) if str(args.planned).isdigit() else -1
                    if first not in [e["n"] for e in st["planned"]]:
                        return fail(args, 2, ui("co_rm_not_planned", n=args.planned,
                                                planned=", ".join(f"{e['n']:02d}" for e in st["planned"]) or "—"))
                mapping = plan_renumber(st, num[0] if first is not None else num[0] + 1, first)
                rm["renumbered"] = renumbered_list(st, mapping)
                candidate = apply_renumber(st, mapping)
                after = roadmap_state(candidate, started | {num})
                problems = after["errors"] + after["fixable"]
                if problems:
                    return fail(args, 1, "\n".join([ui("co_rm_self_check")] + problems))
                if first is not None:
                    rm["roadmap_entry"] = next(e["title"] for e in after["entries"] if e["num"] == num)
                elif after["planned"]:
                    rm["roadmap_insert_before"] = after["planned"][0]["title"]
                if candidate != rtext:
                    new_roadmap = candidate
    data = {"vcs": "git" if vcs else "none", "number": (num[0] if len(num) == 1 else fmt(num)) if num else None,
            "id": fmt(num), "bugfix": cycle_ids.is_bugfix(folder), "priority": cycle_ids.is_priority(folder),
            "folder": f"specs/{folder}",
            "branch": None, "created_branch": False, "resumed": False, "existing_folder": existing,
            "dry_run": args.dry_run, "warnings": warnings, **rm, "roadmap_written": False}
    rm_lines = [ui("co_rm_renumbered", old=f"{r['from']:02d}", new=f"{r['to']:02d}", title=r["title"])
                for r in rm["renumbered"]]
    if rm["roadmap_insert_before"]:
        rm_lines.append(ui("co_rm_insert_before", title=rm["roadmap_insert_before"]))
    if rm["roadmap_entry"]:
        rm_lines.append(ui("co_rm_entry", title=rm["roadmap_entry"]))

    def write_roadmap():
        if new_roadmap is not None and not args.dry_run:
            rm_path.write_text(new_roadmap, encoding="utf-8")
            data["roadmap_written"] = True

    if not vcs:
        if not args.dry_run:
            (root / "specs" / folder).mkdir(parents=True, exist_ok=True)
            write_roadmap()
        emit(args, data, warnings + [ui("co_no_vcs", folder=f"specs/{folder}")] + rm_lines)
        return 0

    template, raw = branch_template(text)
    if template is None:
        return fail(args, 2, ui("co_not_template", v1=fld("f_branch_naming"), raw=raw or "—"), data)
    if "<jira>" in template and not args.jira:
        return fail(args, 2, ui("co_jira_required", v1=fld("f_branch_naming"), template=template), data)
    branch = branch_name(template, folder, args.jira)
    data["branch"] = branch
    if len(branch.encode("utf-8")) > MAX_BRANCH_BYTES:
        return fail(args, 2, ui("co_too_long", n=len(branch.encode("utf-8")), max=MAX_BRANCH_BYTES), data)
    if git(["check-ref-format", "--branch", branch], root).returncode != 0:
        return fail(args, 2, ui("co_bad_branch", branch=branch), data)

    current = (out(["symbolic-ref", "--quiet", "--short", "HEAD"], root) or "").strip()
    if current == branch:
        data["resumed"] = True
        if not args.dry_run:
            (root / "specs" / folder).mkdir(parents=True, exist_ok=True)
        emit(args, data, warnings + [ui("co_resume", branch=branch, folder=f"specs/{folder}")])
        return 0
    if args.dry_run:
        emit(args, data, warnings + [ui("co_dry_run", branch=branch, folder=f"specs/{folder}")] + rm_lines
             + orphan_cleanup(args, root, (folder,), data))
        return 0
    cleaned = orphan_cleanup(args, root, (folder,), data)
    if isinstance(cleaned, int):
        return cleaned
    exists = out(["rev-parse", "--verify", "--quiet", f"refs/heads/{branch}"], root)
    r = git(["switch", branch] if exists else ["switch", "-c", branch], root)
    if r is None or r.returncode != 0:
        err = ((r.stderr if r is not None else "") or "").strip()
        return fail(args, 1, "\n".join(cleaned + [ui("co_switch_failed", branch=branch,
                                                      error=err[-300:] or "git switch")]), data)
    data["created_branch"] = not exists
    data["resumed"] = bool(exists)
    (root / "specs" / folder).mkdir(parents=True, exist_ok=True)
    write_roadmap()
    emit(args, data, warnings + cleaned + [ui("co_created" if not exists else "co_switched",
                                               branch=branch, folder=f"specs/{folder}")] + rm_lines)
    return 0


if __name__ == "__main__":
    sys.exit(main())
