#!/usr/bin/env python3
"""A fázis belépője — a közös `context-check` blokk hívja minden fázis-skill elején,
LLM nélkül, egyetlen hívással. Hét vizsgálat, ebben a sorrendben:

  0. a plugin-példányok saját `conventions.md`-sorai (a példány `to-conventions.json`-ja: LLD / HLD,
     céges tudásbázis, a generált dokumentumok mappája): ha egy sor hiányzik a `conventions.md`-ből,
     vagy eltér a példányokétól → `exit 1`, a `./alespec plugin conventions` paranccsal (a kötött
     mezők után). Kivétel az `as-project-setup` (ő írja be), az `as-help`, a hibajelentés és a
     szinkron; az `as-cycle-status` csak figyelmeztet;
  1. a `conventions.md` formátum-jelölője (`Konvenciók formátuma: 5`): hiányzik vagy
     régebbi → `exit 1`, a `/as-project-setup frissítés` (en: `update`) paranccsal.
     Kivétel az `as-project-setup` és az `as-synchronize` (a fő ág frissített
     `conventions.md`-jét épp ő hozza át; utána a következő fázis belépője újra mér); az
     `as-cycle-status` csak figyelmeztet.
     Ez a lépés minden más kivétel ELŐTT fut (CI-ben, No-VCS-ben, a fő ágon is);
  1b. a kötött értékű mezők értéke (`doc_parsers.BOUND_FIELDS` — `Merge típusa`, `PR submission`,
     a deploy állapota …): egy nem megengedett érték (például egy magyarázó farok a mezőben)
     → `exit 1`, mezőnként egy sorral (a hely, a talált érték, a megengedett készlet, a
     javasolt érték) és a `/as-project-setup <szakasz>` paranccsal. Ha az 1. vagy az 1b.
     lépés megáll, és a `/as-project-setup` egy javaslata jóváhagyásra vár
     (`.alespec-requests/conventions-pending.md`), az üzenet első sora ezt mondja, a
     jóváhagyás parancsával. Kivétel az
     `as-project-setup` (ő javítja), az `as-report-bug` (a hibát akkor is rögzíteni kell, ha
     a konvenció hibás) és az `as-synchronize` (a fő ág `conventions.md`-jét hozza át); az
     `as-cycle-status` csak figyelmeztet. Ugyanaz a szabály, mint a
     `conventions-check.py values`-é;
  2. a felfüggesztett ciklus (`suspended.md` a ciklus mappájában) — ha a mappa ismert
     (`--cycle`, vagy az ág nevéből) → `exit 1`, a `/as-synchronize` paranccsal.
     Kivétel: `synchronize`, `report-bug`, `add-cycle-before-current`; a
     `cycle-status` csak figyelmeztet. A `--suspension` a felfüggesztést okozó ciklust a
     `Hibajavító ciklus` vagy az `Előrevett ciklus` mezőből olvassa. CI-ben és
     No-VCS-ben is fut;
  3. a skill szükséges nem-mag mezői (`doc_parsers.SKILL_REQUIRED_FIELDS`): egy
     `undecided` szükséges mező → `exit 1`, a mezővel, a javaslattal és a
     `/as-project-setup <szakasz>` paranccsal. A deploy nem állít meg: a `write-spec`
     a nem kész deploy-állapotra (`undecided` · `needed` · `planned`) egy figyelmeztető
     sort ír (`exit 0`), amelyet a `02` a kérdezési körébe visz;
  4. csak az `as-quick-flow`-nál, és csak VISSZATÉRÉSKOR (a ciklus mappájában már áll
     `spec-plan.md` — egy régi ciklusban `spec.md`): a ciklus állapota egy `RESUME:` sorban
     (a `spec-plan.md` és a `tasks.md` státuszából: melyik fázis jön — a skill ebből folytat,
     nem a kérés szövegéből), és amíg a `tasks.md` egyik saját commitban sem szerepel a
     ciklus ágán (a 3. fázis még nem indult), az írási határ: a ciklus mappáján kívül
     módosított vagy új fájl → `exit 1` a fájlokkal és három úttal (a felhasználó saját
     munkája → commit a cikluson kívül vagy félretéve · a felhasználó fájlja, amely maradjon
     → újrahívás `--keep <fájl>`-lal · az ágensé → visszaállítás az alapra). A mérés a
     `write-scope-check.py` tervezési módja (a fázis-commit szabálya); annak `exit 2`-je itt is
     `exit 2`. CI-ben elmarad, No-VCS-ben csak a `RESUME:` sor fut;
  4a. a külső review alatt álló ciklus zárja — minden parancs belépőjén (a `LOCK_EXEMPT`
     kivételével; az `as-report-bug`-én is; a tervezési fázis csak a saját tárgya review-jánál
     megy át — `lock --phase`): élő review (eredményfájl, review-ág
     vagy `PR feldolgozás alatt` státusz) → `exit 1` a PR-rel és a process parancsával
     (`external-review-check.py lock`, szolgáltató-hívás nélkül); eredményfájl nélkül a
     félbemaradt kérés (a dokumentum a levétel commitjával már lekerült a ciklus ágáról)
     minden parancsot megállít, a tárgy fázisát is, az `/as-external-review-create`
     újrahívásával. CI-ben elmarad;
  4b. csak a `02` / `03a` / `03b` belépőjén (a skill nevéből): a tárgy (spec · a teljes terv)
     külső review-ja — `external-review-check.py status --phase <fázis>`, szolgáltató-hívás
     nélkül: eredményfájl nélkül, vagy lezárt kör mellett kimenet nélkül tovább; élő review
     nyitott tétellel `exit 0` és ⚠ (bedolgozás a review-ágon), anélkül `exit 1` → STOP a
     process parancsával; elutasított kör nyitott tétellel `exit 0` és ⚠ (bedolgozás a ciklus
     ágán); `exit 2` → STOP. CI-ben elmarad. Az `as-external-review-process` a fő ág
     előresietését nem nézi (a review-ágon fut, az eredményfájl a PR-ről szól);
  5. csak ezek után a fő branch előresietése (a lenti `EXEMPT`, CI-, No-VCS- és
     fő-ág-kilépéssel).

Az `as-report-bug` csak az 1. lépést futtatja (egy felfüggesztett ciklusra is
bejelenthető második hiba; a kötött mezők hibája sem állítja meg). Az 1–3. lépés a `--conventions` alapján fut (alap: a git
gyökér, git nélkül a munkakönyvtár `conventions.md`-je).

Az 5. lépés — előrébb jár-e a fő branch a ciklus ágánál:

Miért kell: ha a fő branch a ciklus futása közben előrement (egy másik ciklus
beolvadt), a ciklus terve és kódja a régi alapon készül tovább, és a különbség
csak a ciklusvégen derül ki (a PR-es ágon a fő branch behozásakor, a PR nélküli
ágon a ciklusvég saját fő ág-ellenőrzésénél, `pr-round.py fresh`). A script ezt a fázis
belépőjénél jelzi, és kiírja a szinkronizálás kimásolható parancsát.

Használat:

  main-ahead-check.py --skill <a skill neve> [--cycle specs/<ciklus>]
                      [--conventions conventions.md] [--main <ág>] [--ci] [--keep <fájl>]…
  main-ahead-check.py --format-only [--conventions conventions.md]

  --skill   a hívó skill neve (`as-write-spec`, `as-05-analyze`, `05-analyze`
            egyaránt jó: az `as-` előtag és a fázisszám elhagyható). A
            kivételeket a script ebből ismeri (lásd `EXEMPT`, `WARN_ONLY`).
  --cycle   a ciklus mappája a kiírt parancshoz; ha hiányzik, a script az ág
            nevéből keresi meg a `specs/cycle-*` mappák közül.
  --main    a fő branch neve (alap: a `conventions.md` `Fő branch` mezője,
            különben `main`, majd `master`).
  --keep    (csak a quick-flow visszatérésénél) a felhasználó saját fájlja a ciklus mappáján
            kívül, amely maradjon — a 4. lépés nem áll meg rajta; nem tartós.
  --ci      CI-futás (a fő branch épp előtte jött be) — ugyanez, ha az
            `AS_CI_RUN` env var be van állítva (a `ci-run-skill.sh` állítja),
            vagy a futtató szabványos CI env varjai közül valamelyik.

Menete: `git fetch origin <fő branch>`, majd `git log HEAD..origin/<fő branch>`.
Remote nélkül a helyi fő branch-csel vet össze (párhuzamos ciklusok
worktree-ben).

Felfüggesztés-mód (az `as-synchronize` A ága hívja, a jelölő törlése előtt):

  main-ahead-check.py --suspension specs/<ciklus> [--main <ág>]

  A ciklus `suspended.md`-jéből kiolvassa a hibajavító ciklust (a `Hibajavító
  ciklus` mező, régi jelölőben a `Miért` sor `cycle-…` neve), és megnézi, hogy a fő
  branch `specs/roadmap.md`-jében a címsora `✅`-tel lezárt-e (a `09b` a beolvasztás
  előtt, a ciklus ágán zárja le — a `main`-re a beolvasztással kerül). A címsort a pontos
  azonosítóval illeszti (`cycle_ids`: a `12` lezárt címsora nem zárja a `12.1`-et). Ha a
  jelölő ciklusa beolvadt, minden ágon (a `cycle-open.py --list-open` adataival) megnézi, áll-e
  még nyitott hibajavító ciklus a felfüggesztett ciklus előtt (`12.1`, `12.2`, …) — amíg áll,
  a felfüggesztés marad. Remote nélkül és No-VCS projektben a helyi fő branch, illetve a munkafa
  roadmapja számít; verziókezelés nélkül csak a jelölő mérhető.
    0 = a hibajavító ciklus a fő branch-en lezárva, és más nyitott hibajavító ciklus sem áll
        előtte — a felfüggesztés feloldható
    1 = még nincs lezárva a fő branch-en, vagy egy másik nyitott hibajavító ciklus áll a
        felfüggesztett előtt — STOP, előbb a beolvasztásuk
    3 = nem dönthető el (nincs `suspended.md`, nincs benne ciklusnév, nincs roadmap)

Formátum-mód (a CI-belépő `CE-PRE`-je hívja, a drága ágens-futás előtt):

  main-ahead-check.py --format-only [--conventions conventions.md]

  Önálló mód, `--skill` nélkül: a
  formátum-jelölőt és a kötött mezők értékét nézi (ugyanaz
  az összevetés, mint az 1. és az 1b. lépésé), kivétel nélkül — a felfüggesztést, az
  `undecided` mezőket, a quick-flow-t és a fő ág előresietését nem. Sikerkor egy sorban a
  talált jelölő-értéket írja ki; régi vagy hiányzó jelölőnél, illetve hibás kötött mezőnél a
  CI-re szabott szöveget (a tény, és hogy a fejlesztő a saját gépén a `/as-project-setup
  frissítés`, illetve `/as-project-setup <szakasz>` után commitol és push-ol a PR ágára).
    0 = a jelölő a mai (vagy újabb), és a kötött mezők értéke megengedett
    1 = régi vagy hiányzó jelölő, vagy nem megengedett kötött érték
    2 = nincs `conventions.md` (használati hiba, nem csendes átengedés)

Kilépő kódok:
  0 = rendben (a 3. lépés deploy-figyelmeztetése mellett is) · nem jár előrébb · kivételes skill · CI-futás · No-VCS · a fő branch
      nem található · a `fetch` nem sikerült (figyelmeztetéssel) · az
      `as-cycle-status` (ott csak figyelmeztet)
  1 = a példányok sora hiányzik a `conventions.md`-ből vagy eltér · régi formátumú `conventions.md` · nem megengedett kötött érték · felfüggesztett ciklus · el nem döntött szükséges
      mező · a quick-flow visszatérésekor a ciklus mappáján kívüli változás · a fő branch
      előrébb jár: a kimenet a tény, a javaslat és a parancs
  2 = használati hiba (a quick-flow írási határának mérése sem futott le)
"""
import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from lang_keys import commands, fld, load_keys, st, ui  # noqa: E402
from doc_parsers import (CONVENTIONS_FORMAT, SKILL_REQUIRED_FIELDS,  # noqa: E402
                         UNDECIDED_FIELDS, bound_error_line, bound_field_errors, deploy_state, lld_pointer,
                         test_conventions_state, undecided_fields)

# a példányok sorai nélkül is futhat: ő írja be · a súgó · a hibát akkor is rögzíteni kell · a szinkron hozza át
INSTANCE_LINES_EXEMPT = {"project-setup", "help", "report-bug", "synchronize"}

# ő vezeti át a régi formátumot · a szinkron hozza át a fő ág frissített `conventions.md`-jét (a jelölőt
# és a kötött mezőket nem használja; ha utána is régi, a következő fázis belépője megáll)
FORMAT_EXEMPT = {"project-setup", "synchronize"}
# ő javítja · a hibát akkor is rögzíteni kell · a szinkron hozza át a fő ág `conventions.md`-jét
VALUES_EXEMPT = {"project-setup", "report-bug", "synchronize"}
# ő oldja fel · a hibát akkor is rögzíteni kell · épp egy futó ciklus mellett, annak ágán fut
SUSPENSION_EXEMPT = {"synchronize", "report-bug", "add-cycle-before-current"}

# A külső review terelése a tervezési fázisok belépőjén: a skill normalizált neve → a fázis.
REVIEW_PHASE = {"write-spec": "02", "write-code-plan": "03a", "write-test-plan": "03b"}
# The cycle under external review is locked: no other command runs in it (only processing the review, its
# subject's phase for the incorporation — above —, and the commands that do not touch the cycle).
LOCK_EXEMPT = {"external-review-process", "external-review-create", "help", "cycle-status", "brainstorm",
               "add-cycles", "project-setup", "small-change", "export-doc", "run-tests"}

# A kivételek a skill normalizált nevével (`as-` és a fázisszám nélkül):
EXEMPT = {
    "synchronize",                          # ő oldja fel
    "merge",                                # a PR-es ciklusvég maga hozza be
    "finish-pr",                            # a beolvasztott PR után a fő ág épp ezért jár előrébb:
                                            # ő hozza be (a `finish-pr.py`)
    "merge-deploy-test",                    # a PR nélküli ciklusvég nem hoz be: a saját
                                            # `pr-round.py fresh`-ével méri, és a szinkronra küld
    "project-setup", "add-cycles",           # a branch-nyitó preflight méri
    "brainstorm", "report-bug", "export-doc", "run-tests", "help",  # cikluson kívül
    "add-cycle-before-current",             # a futó ciklus ágán indul, az elé szúrt ciklus a fő ágról
    "small-change",                         # cikluson kívül, a fő branch-ről indul
    "external-review-process",              # a review-ágon is fut: az eredményfájl a PR-ről szól, nem a fő ágról
}
WARN_ONLY = {"cycle-status"}                # nem áll meg, csak kijelzi

CI_ENV = ("AS_CI_RUN", "GITHUB_ACTIONS", "TF_BUILD", "GITLAB_CI", "JENKINS_URL",
          "BUILDKITE", "CIRCLECI")


def normalize(skill):
    s = skill.strip().lstrip("/").lower()
    s = re.sub(r"^as-", "", s)
    return re.sub(r"^\d{2}[a-z]?-", "", s)


def git(args, cwd=None, timeout=None):
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    try:
        return subprocess.run(["git"] + args, cwd=cwd, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=timeout, env=env)
    except FileNotFoundError:
        return None
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(args, 124, "", "timeout")


def out(args, cwd):
    r = git(args, cwd)
    return r.stdout.strip() if r is not None and r.returncode == 0 else None


def field(conventions, key):
    try:
        text = Path(conventions).read_text(encoding="utf-8")
    except OSError:
        return None
    rx = re.compile(r"^\s*[-*]?\s*\*\*" + re.escape(fld(key)) + r":\*\*[ \t]*(.+)$")
    for line in text.splitlines():
        m = rx.match(line)
        if m:
            return m.group(1).strip()
    return None


def is_no_vcs(conventions):
    value = field(conventions, "f_vcs")
    if not value:
        return False
    value = value.strip("_*`\"„” ").lower()
    return value.startswith("nincs") or value.startswith("no ") or value == "no"


def main_name(explicit, conventions):
    if explicit:
        return explicit
    value = field(conventions, "f_main_branch")
    if value:
        m = re.match(r"[\w./-]+", value.strip("`").strip())
        if m:
            return m.group(0)
    return None


def in_ci(flag):
    if flag:
        return True
    if any(os.environ.get(k) for k in CI_ENV):
        return True
    return os.environ.get("CI", "").lower() in ("true", "1", "yes")


def resolve_cycle(explicit, root, branch):
    if explicit:
        p = Path(explicit)
        try:
            p = p.resolve().relative_to(root)
        except ValueError:
            pass
        return p.as_posix().rstrip("/")
    specs = root / "specs"
    if branch and specs.is_dir():
        hits = [d.name for d in specs.iterdir()
                if d.is_dir() and d.name.startswith("cycle-") and d.name in branch]
        if len(hits) == 1:
            return f"specs/{hits[0]}"
        if hits:   # a leghosszabb illeszkedés (cycle-1 vs. cycle-12-…)
            return f"specs/{max(hits, key=len)}"
    return "specs/" + ui("mac_cycle_placeholder")


def bugfix_cycle_of(cycle_dir):
    """A felfüggesztett ciklus `suspended.md`-jéből a felfüggesztést okozó ciklus neve — a
    `Hibajavító ciklus` vagy az `Előrevett ciklus` mezőből (pontosan az egyik áll) —, vagy None."""
    try:
        text = (Path(cycle_dir) / "suspended.md").read_text(encoding="utf-8")
    except OSError:
        return None
    names = [fld("f_bugfix_cycle"), "Hibajavító ciklus", "Bugfix cycle",
             fld("f_priority_cycle"), "Előrevett ciklus", "Priority cycle"]
    rx = re.compile(r"^\s*\*\*(?:" + "|".join(re.escape(n) for n in names) + r"):\*\*(.*)$", re.MULTILINE)
    m = rx.search(text)
    pool = [m.group(1)] if m else []
    pool.append(text)          # régi jelölő: a `Miért` sor neve
    for chunk in pool:
        hit = re.search(r"\b(cycle-\d+(?:\.\d+)?[\w.-]*)", chunk)
        if hit:
            return hit.group(1).rstrip(".-")
    return None


def roadmap_closed(roadmap_text, cycle_name):
    """A roadmapban a ciklus címsora `✅`-tel lezárt-e (None: nincs ilyen címsor). A címsort a
    pontos azonosítóval illeszti (`cycle_ids`): a `12` lezárt címsora nem zárja a `12.1`-et."""
    from cycle_ids import heading_matches, parse
    cid = parse(cycle_name)
    if not cid:
        return None
    for line in roadmap_text.splitlines():
        if line.lstrip().startswith("#") and heading_matches(line.strip(), cid):
            return "✅" in line or re.search(r"\((?:kész|done|lezárva|closed)\)", line, re.IGNORECASE) is not None
    return None


def open_bugfix_before(root, conventions, cycle_name):
    """A felfüggesztett ciklus ELŐTT álló, még nyitott hibajavító ciklusok minden ágon (a
    `cycle-open.py --list-open` adataival): [név]. Verziókezelés nélkül üres (ott csak a jelölő
    mérhető)."""
    import importlib.util
    from cycle_ids import parse
    suspended = parse(cycle_name)
    if not suspended:
        return []
    spec = importlib.util.spec_from_file_location("_cycle_open", Path(__file__).resolve().parent / "cycle-open.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    text = mod.conv_text(conventions)
    vcs = not mod.is_no_vcs(text)
    _main, items = mod.list_open(root, text, vcs)
    out_names = []
    for item in items:
        if not item.get("bugfix"):
            continue
        name = (item.get("folder") or item["branch"]).split("/")[-1]
        cid = parse(name)
        if cid and cid < suspended:
            out_names.append(name)
    return sorted(set(out_names))


def main_ref(root, name, fetch_timeout):
    """A fő branch hivatkozása (`origin/<név>` vagy a helyi név), vagy None."""
    has_origin = out(["remote"], root)
    has_origin = bool(has_origin) and "origin" in has_origin.split()
    candidates = [name] if name else ["main", "master"]
    if has_origin:
        for cand in candidates:
            r = git(["fetch", "--quiet", "origin", cand], root, timeout=fetch_timeout)
            if r is not None and r.returncode == 0:
                return f"origin/{cand}"
    for cand in candidates:
        if out(["rev-parse", "--verify", "--quiet", f"{cand}^{{commit}}"], root):
            return cand
    return None


def check_suspension(args):
    cycle = Path(args.suspension)
    if not (cycle / "suspended.md").is_file():
        print(ui("mac_susp_none", cycle=cycle.as_posix()))
        return 3
    fix = bugfix_cycle_of(cycle)
    if not fix:
        print(ui("mac_susp_unknown"))
        return 3
    top = out(["rev-parse", "--show-toplevel"], None)
    text, where = None, None
    if top:
        root = Path(top)
        conventions = Path(args.conventions) if args.conventions else root / "conventions.md"
        if not is_no_vcs(conventions):
            ref = main_ref(root, main_name(args.main, conventions), args.fetch_timeout)
            if ref:
                text, where = out(["show", f"{ref}:specs/roadmap.md"], root), ref
    if text is None and Path("specs/roadmap.md").is_file():
        text, where = Path("specs/roadmap.md").read_text(encoding="utf-8"), "specs/roadmap.md"
    state = roadmap_closed(text or "", fix)
    if state is None:
        print(ui("mac_susp_no_roadmap", fix=fix, where=where or "specs/roadmap.md"))
        return 3
    if state:
        # a jelölő hibajavító ciklusa beolvadt — de egy másik, közben nyitott hibajavító ciklus is
        # állhat a felfüggesztett ciklus előtt (más ágon): amíg az nyitott, a felfüggesztés marad
        others = [n for n in open_bugfix_before(Path(top), conventions, cycle.name) if n != fix] if top else []
        if others:
            print(ui("mac_susp_other_bugfix", fix=fix, names=", ".join(f"`{n}`" for n in others),
                     cycle=cycle.name))
            return 1
        print(ui("mac_susp_landed", fix=fix, where=where))
        return 0
    print(ui("mac_susp_pending", fix=fix, where=where))
    return 1


def conventions_path(explicit):
    """A `conventions.md` útja: a `--conventions`, a git gyökér, vagy a munkakönyvtár."""
    if explicit:
        return Path(explicit)
    top = out(["rev-parse", "--show-toplevel"], None)
    return (Path(top) if top else Path.cwd()) / "conventions.md"


def format_value(conventions):
    """(a jelölő mezőjének nyers értéke, a száma vagy None, a mai-e) — a `format_gate` és a
    `--format-only` közös összevetése."""
    value = field(conventions, "f_conventions_format")
    m = re.match(r"`?(\d+)", (value or "").strip())
    number = int(m.group(1)) if m else None
    return value, number, number is not None and number >= CONVENTIONS_FORMAT


def instance_lines_gate(skill, root):
    """0. lépés — a plugin-példányok saját `conventions.md`-sorai (`plugin_conventions`): hiányzó vagy eltérő
    sor → megállás a pótlás parancsával. (kilépő kód | None a folytatáshoz)."""
    if skill in INSTANCE_LINES_EXEMPT:
        return None
    try:
        items = __import__("plugin_conventions").state(root) or []
    except Exception:       # egy hibás példányt a `plugin check` jelez, nem a belépő
        return None
    bad = [it for it in items if it["status"] != "same"]
    if not bad:
        return None
    warn_only = skill in WARN_ONLY
    print(("⚠ " if warn_only else "⛔ ") + ui("mac_instance_lines", n=len(bad)))
    for it in bad:
        print("  · " + ui("pcv_state_" + it["status"], label=it["label"], have=", ".join(it["have"]) or "—",
                          want=", ".join(it["want"]), names=", ".join(it["owners"])))
    print(ui("mac_instance_lines_fix", cmd=commands("./alespec plugin conventions")))
    return 0 if warn_only else 1


def check_format_only(args):
    """`--format-only` — a CI-belépő formátum-próbája: kivétel nélkül a félkész állapot és a jelölő."""
    conventions = conventions_path(args.conventions)
    if not conventions.is_file():
        print(ui("rt_no_conventions", conventions_path=conventions), file=sys.stderr)
        return 2
    value, number, current = format_value(conventions)
    if not current:
        print(ui("mac_old_format_ci", v1=fld("f_conventions_format"), v2=CONVENTIONS_FORMAT,
                 found=value or "—"))
        return 1
    errors = bound_field_errors(conventions) or []
    if errors:
        print("\n".join([ui("mac_bad_values_ci", n=len(errors))]
                        + ["    - " + bound_error_line(e) for e in errors]
                        + ["    " + ui("mac_bad_values_ci_tail")]))
        return 1
    print(number)
    return 0


PENDING = Path(".alespec-requests") / "conventions-pending.md"


def pending_line(conventions):
    """A `/as-project-setup` jóváhagyásra váró javaslata (`.alespec-requests/conventions-pending.md`):
    egy sor a dátummal és a jóváhagyás parancsával, vagy None. A CI-ben a fájl nincs (gitignore-olt)."""
    path = conventions.parent / PENDING
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return None
    m = re.search(r"\*\*(?:Dátum|Date):\*\*[ \t]*(.+)", text)
    return ui("mac_pending_proposal", date=(m.group(1).strip() if m else "—"))


def format_gate(skill, conventions):
    """1. lépés — a formátum-jelölő. (kilépő kód | None a folytatáshoz)."""
    if skill in FORMAT_EXEMPT or not conventions.is_file():
        return None
    value, _number, current = format_value(conventions)
    if current:
        return None
    warn_only = skill in WARN_ONLY
    pending = pending_line(conventions)
    if pending:
        print(pending)
    print(("⚠ " if warn_only else "⛔ ") + ui("mac_old_format", v1=fld("f_conventions_format"),
                                              v2=CONVENTIONS_FORMAT, found=value or "—"))
    return 0 if warn_only else 1


def values_gate(skill, conventions):
    """1b. lépés — a kötött értékű mezők értéke. (kilépő kód | None)."""
    if skill in VALUES_EXEMPT or not conventions.is_file():
        return None
    errors = bound_field_errors(conventions) or []
    if not errors:
        return None
    warn_only = skill in WARN_ONLY
    pending = pending_line(conventions)
    lines = ([pending] if pending else []) + [("⚠ " if warn_only else "⛔ ") + ui("mac_bad_values", n=len(errors))]
    lines += ["  - " + bound_error_line(e) for e in errors]
    lines += ["", ui("mac_bad_values_tail")]
    print("\n".join(lines))
    return 0 if warn_only else 1


def suspension_gate(skill, cycle_rel, root):
    """2. lépés — a felfüggesztett ciklus. (kilépő kód | None)."""
    if skill in SUSPENSION_EXEMPT or not cycle_rel:
        return None
    if not (root / cycle_rel / "suspended.md").is_file():
        return None
    warn_only = skill in WARN_ONLY
    print(("⚠ " if warn_only else "⛔ ") + ui("mac_suspended", cycle=cycle_rel)
          + "\n\n" + commands(f"    /as-synchronize input: @{cycle_rel}"))
    return 0 if warn_only else 1


def fields_gate(skill, conventions):
    """3. lépés — a skill szükséges nem-mag mezői; a `write-spec` deploy-figyelmeztetése."""
    if not conventions.is_file():
        return None
    text = conventions.read_text(encoding="utf-8")
    if skill == "write-spec":
        for name, value in deploy_state(text)["open"]:
            print("⚠ " + ui("mac_deploy_open", v1=name, v2=value))
    needed = SKILL_REQUIRED_FIELDS.get(skill, ())
    hits = undecided_fields(text)
    stops = [(k, hits[k]) for k in needed if k in hits]
    if skill in CYCLE_PREREQ_SKILLS:
        return cycle_prereq_gate(skill, stops, conventions.parent)
    if not stops:
        return None
    lines = ["⛔ " + ui("mac_undecided", skill=skill)]
    for key, (name, cmd) in stops:
        lines.append("  - " + ui("mac_undecided_item", v1=name,
                                 cmd=f"/as-project-setup {UNDECIDED_FIELDS[key][0]}"))
    lines += ["", ui("mac_undecided_tail")]
    print("\n".join(lines))
    return 1


# A ciklusok előfeltétele (a `00` kötelező bemenetei): az architektúra, a projekt-dokumentációk
# (`## Referenciák`) és a teszt-konvenciók (`specs/test-conventions.md`) — megadva, vagy kimondva,
# hogy még nem. Hiányzáskor a megállás a pótlás parancsait példákkal adja.
CYCLE_PREREQ_SKILLS = {"add-cycles", "add-cycle-before-current"}


def cycle_prereq_gate(skill, stops, root):
    """Az architektúra (`undecided` nem lehet), a projekt-dokumentációk — **legalább az LLD mutatója** (a
    ciklusok tervezése ebből indul; `még nincs` itt nem elég) — és a teszt-konvenciók."""
    keys = [key for key, _ in stops if key != "references"]
    try:
        text = (Path(root) / "conventions.md").read_text(encoding="utf-8")
    except OSError:
        text = ""
    if "references" in dict(stops) or not lld_pointer(text):
        keys.append("references")
    items = [ui("mac_prereq_item_" + key, cmd=commands(f"/as-project-setup {UNDECIDED_FIELDS[key][0]}"))
             for key in keys]
    if test_conventions_state(root) == "missing":
        items.append(ui("mac_prereq_item_test_conventions", cmd=commands("/as-project-setup test-conventions")))
    if not items:
        return None
    print("\n".join(["⛔ " + ui("mac_prereq_head", skill=skill), ""] + items + ["", ui("mac_prereq_tail")]))
    return 1


QF_STATUSES = ("draft", "ready_for_tasks", "ready_for_implement", "ready_for_validate", "done")


def doc_status(path):
    """A dokumentum fejlécének státusza státusz-kulcsként (`draft` …), `?`, ha nem
    olvasható; None, ha a fájl nincs."""
    try:
        text = Path(path).read_text(encoding="utf-8")
    except OSError:
        return None
    # a gyakorló mód figyelmeztetése (`training_banner.py`) nem tolhatja ki a fejlécet az ablakból
    from training_banner import strip_banner
    head = "\n".join(strip_banner(text).splitlines()[:25])
    m = re.search(r"\*\*" + re.escape(fld("f_status")) + r":\*\*[ \t]*(.+)", head)
    if not m:
        return "?"
    value = re.sub(r"\[[^\]]*\]", "", m.group(1)).replace("`", "").strip().lower()
    best = None
    for key in QF_STATUSES:
        lit = st(key).lower()
        if value.startswith(lit) and (best is None or len(lit) > len(st(best))):
            best = key
    return best or "?"


def resume_key(sp, tk):
    """A quick-flow ciklus állapota → a `RESUME:` sor `ui` kulcsa."""
    if sp == "draft":
        if tk == "ready_for_implement":
            return "mac_qf_back_from_3"
        if tk == "done":
            return "mac_qf_reopened"
        return "mac_qf_back_from_2" if tk == "draft" else "mac_qf_phase1"
    if tk in (None, "draft"):
        return "mac_qf_phase2" if sp == "ready_for_tasks" else "mac_qf_unknown"
    return {"ready_for_implement": "mac_qf_phase3", "ready_for_validate": "mac_qf_validate",
            "done": "mac_qf_done"}.get(tk, "mac_qf_unknown")


def local_main_ref(root, conventions, explicit):
    for cand in [main_name(explicit, conventions)] if main_name(explicit, conventions) else ["main", "master"]:
        for ref in (f"origin/{cand}", cand):
            if out(["rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}"], root):
                return ref
    return None


def quick_flow_gate(skill, args, root, conventions):
    """4. lépés — a quick-flow visszatérése egy meglévő ciklusba. (kilépő kód | None)."""
    if skill != "quick-flow" or in_ci(args.ci):
        return None
    cycle_rel = known_cycle(args.cycle, root)
    if not cycle_rel:
        return None
    cdir = root / cycle_rel
    sp = next((cdir / n for n in ("spec-plan.md", "spec.md") if (cdir / n).is_file()), None)
    if sp is None:
        return None            # új ciklus: a mappa áll, a spec-plan.md még nincs
    sp_st, tk_st = doc_status(sp), doc_status(cdir / "tasks.md")
    shown = lambda k: st(k) if k in QF_STATUSES else (k or "—")  # noqa: E731
    print("RESUME: " + ui(resume_key(sp_st, tk_st), cycle=cycle_rel, sp=shown(sp_st), tk=shown(tk_st)))
    top = out(["rev-parse", "--show-toplevel"], None)
    if not top or is_no_vcs(conventions):
        return None
    mref = local_main_ref(root, conventions, args.main)
    if mref and out(["log", "--no-merges", "--format=%H", f"{mref}..HEAD", "--",
                     f"{cycle_rel}/tasks.md"], root):
        return None            # a 3. fázis már indult: a kód a ciklus része
    here = Path(__file__).resolve().parent
    argv = [sys.executable, str(here / "write-scope-check.py"), cycle_rel, "--phase", "quick-flow",
            "--conventions", str(conventions)]
    if args.main:
        argv += ["--main", args.main]
    for k in args.keep:
        argv += ["--keep", k]
    try:
        r = subprocess.run(argv, cwd=root, capture_output=True, text=True, encoding="utf-8",
                           errors="replace")
    except OSError as exc:
        print(ui("mac_qf_scope_error", v1=str(exc)), file=sys.stderr)
        return 2
    if r.returncode == 0:
        return None
    print(r.stdout.rstrip())
    if r.returncode == 1:
        cmd = " ".join(["main-ahead-check.py", "--skill", args.skill, "--cycle", cycle_rel]
                       + [f"--keep {k}" for k in args.keep])
        print("⛔ " + ui("mac_qf_outside", cycle=cycle_rel, cmd=cmd))
        return 1
    print(ui("mac_qf_scope_error", v1=(r.stderr or "").strip()[-300:]), file=sys.stderr)
    return 2


def lock_gate(skill, args, root, conventions):
    """4a. lépés — a külső review alatt álló ciklus zárja (`external-review-check.py lock`): minden
    parancs megáll, amely nem a review feldolgozása, nem a tárgy fázisa és nem a cikluson kívüli.
    Szolgáltató-hívás nélkül. (kilépő kód | None)."""
    if skill in LOCK_EXEMPT or in_ci(args.ci):
        return None
    cycle = known_cycle(args.cycle, root)
    if not cycle or not (root / cycle).is_dir():
        return None
    script = Path(__file__).resolve().parent / "external-review-check.py"
    if not script.is_file():
        return None
    # the subject's phase may run (the incorporation): `--phase` lets through only the live review's own
    phase = ["--phase", REVIEW_PHASE[skill]] if skill in REVIEW_PHASE else []
    r = subprocess.run([sys.executable or "python3", str(script), "lock", "--cycle", cycle, *phase,
                        "--conventions", str(conventions)], cwd=root, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=120)
    text = "\n".join(x for x in ((r.stdout or "").rstrip(), (r.stderr or "").rstrip()) if x)
    if r.returncode == 1:
        print(text)
        return 1
    if r.returncode != 0:
        print(ui("mac_review_failed", error=text[-300:] or str(r.returncode)))
        return 2
    return None


def review_gate(skill, args, root, conventions):
    """6. lépés — a `02` / `03a` / `03b` külső review-ja (`external-review-check.py status`). A fázis
    eredményfájlja nélkül kimenet és szolgáltató-hívás nélkül megy tovább. (kilépő kód | None)."""
    phase = REVIEW_PHASE.get(skill)
    if not phase or in_ci(args.ci):
        return None
    cycle = known_cycle(args.cycle, root)
    if not cycle or not (root / cycle).is_dir():
        return None
    script = Path(__file__).resolve().parent / "external-review-check.py"
    if not script.is_file():
        print(ui("mac_review_script_missing"))
        return 2
    try:
        r = subprocess.run([sys.executable or "python3", str(script), "status", "--cycle", cycle, "--phase", phase,
                            "--conventions", str(conventions)], cwd=root, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=300)
    except subprocess.TimeoutExpired:
        print(ui("mac_review_failed", error="timeout"))
        return 2
    text = "\n".join(x for x in ((r.stdout or "").rstrip(), (r.stderr or "").rstrip()) if x)
    if text:
        print(text)
    if r.returncode == 1:
        return 1
    if r.returncode != 0:
        return 2
    return None


def known_cycle(explicit, root):
    """A ciklus mappája a gyökérhez képest, ha ismert (a `--cycle`, vagy az ág neve)."""
    if explicit:
        return resolve_cycle(explicit, root, None)
    branch = out(["rev-parse", "--abbrev-ref", "HEAD"], root)
    rel = resolve_cycle(None, root, branch)
    return None if rel.endswith(ui("mac_cycle_placeholder")) else rel


def open_branches(root):
    """On the main branch the status call lists the open cycle branches (`cycle-open.py --list-open`)."""
    import importlib.util
    try:
        spec_ = importlib.util.spec_from_file_location("cycle_open", Path(__file__).resolve().parent / "cycle-open.py")
        co = importlib.util.module_from_spec(spec_)
        spec_.loader.exec_module(co)
        text = co.conv_text(Path(root) / "conventions.md")
        opens = co.list_open(Path(root), text, not co.is_no_vcs(text))[1]
    except Exception:  # noqa: BLE001 — an aid, never a stop
        return
    if opens:
        print(ui("mac_open_branches", v1=", ".join(f"`{o['branch']}` ({(o.get('folder') or '—').split('/', 1)[-1]})"
                                                    for o in opens)))


def main():
    ap = argparse.ArgumentParser(description=ui("mah_h084"))
    ap.add_argument("--skill", help=ui("mah_h085"))
    ap.add_argument("--suspension", help=ui("mah_h086"))
    ap.add_argument("--cycle", help=ui("mah_h087"))
    ap.add_argument("--conventions", help=ui("mah_h088"))
    ap.add_argument("--main", help=ui("mah_h089"))
    ap.add_argument("--ci", action="store_true", help=ui("mah_h090"))
    ap.add_argument("--fetch-timeout", type=int, default=60)
    ap.add_argument("--keep", action="append", default=[], help=ui("mah_h_keep"))
    ap.add_argument("--format-only", action="store_true", help=ui("mah_h_format_only"))
    args = ap.parse_args()
    if args.suspension:
        return check_suspension(args)
    if args.format_only:
        return check_format_only(args)
    if not args.skill:
        print(ui("mah_skill_required"), file=sys.stderr)
        return 2

    skill = normalize(args.skill)
    if not skill:
        print(ui("mah_empty_skill"), file=sys.stderr)
        return 2

    # 1–3. lépés (az 1b-vel): a belépő vizsgálatai — a kivételek, a CI és a No-VCS előtt.
    conventions = conventions_path(args.conventions)
    top = out(["rev-parse", "--show-toplevel"], None)
    root = Path(top) if top else Path.cwd()
    rc = format_gate(skill, conventions)
    if rc:
        return rc
    rc = values_gate(skill, conventions)
    if rc:
        return rc
    rc = instance_lines_gate(skill, root)
    if rc:
        return rc
    rc = lock_gate(skill, args, root, conventions)
    if rc:
        return rc
    if skill == "report-bug":
        print(ui("mac_exempt", skill=args.skill))
        return 0
    rc = suspension_gate(skill, known_cycle(args.cycle, root), root)
    if rc:
        return rc
    rc = fields_gate(skill, conventions)
    if rc:
        return rc
    rc = quick_flow_gate(skill, args, root, conventions)
    if rc:
        return rc
    rc = review_gate(skill, args, root, conventions)
    if rc:
        return rc

    # 5. lépés: a fő branch előresietése.
    if skill in EXEMPT:
        print(ui("mac_exempt", skill=args.skill))
        return 0
    if in_ci(args.ci):
        print(ui("mac_ci"))
        return 0

    top = out(["rev-parse", "--show-toplevel"], None)
    if not top:
        print(ui("mac_no_vcs"))
        return 0
    root = Path(top)
    conventions = Path(args.conventions) if args.conventions else root / "conventions.md"
    if is_no_vcs(conventions):
        print(ui("mac_no_vcs"))
        return 0

    name = main_name(args.main, conventions)
    branch = out(["rev-parse", "--abbrev-ref", "HEAD"], root)
    has_origin = out(["remote"], root)
    has_origin = bool(has_origin) and "origin" in has_origin.split()

    candidates = [name] if name else ["main", "master"]
    ref = None
    if has_origin:
        for cand in candidates:
            r = git(["fetch", "--quiet", "origin", cand], root, timeout=args.fetch_timeout)
            if r is None:
                print(ui("mac_no_vcs"))
                return 0
            if r.returncode != 0:
                if "couldn't find remote ref" in r.stderr:
                    continue   # ez a név nincs a remote-on — a következő jelölt
                err = (r.stderr.strip().splitlines() or ["?"])[-1]
                print(ui("mac_fetch_failed", error=err))
                return 0
            ref = f"origin/{cand}"
            break
    if ref is None:
        for cand in candidates:
            if out(["rev-parse", "--verify", "--quiet", f"{cand}^{{commit}}"], root):
                ref = cand
                break
    if ref is None:
        print(ui("mac_no_main", main=" / ".join(candidates)))
        return 0
    main_short = ref.split("/", 1)[1] if ref.startswith("origin/") else ref
    if branch == main_short:
        print(ui("mac_on_main", main=main_short))
        if skill in WARN_ONLY:
            open_branches(root)
        return 0

    count = out(["rev-list", "--count", f"HEAD..{ref}"], root)
    n = int(count) if count and count.isdigit() else 0
    if n == 0:
        print(ui("mac_ok", main=ref))
        return 0

    cycle = resolve_cycle(args.cycle, root, branch)
    log = out(["log", "--oneline", "-5", f"HEAD..{ref}"], root) or ""
    warn_only = skill in WARN_ONLY
    lines = [("⚠ " if warn_only else "⛔ ") + ui("mac_ahead", main=ref, n=n)]
    lines += [f"  - {l}" for l in log.splitlines()]
    if n > 5:
        lines.append(f"  - … (+{n - 5})")
    lines += ["", ui("mac_recommend"), "", commands(f"    /as-synchronize input: @{cycle}"), ""]
    lines.append(ui("mac_warn_only") if warn_only else ui("mac_offer"))
    print("\n".join(lines))
    return 0 if warn_only else 1


if __name__ == "__main__":
    sys.exit(main())
