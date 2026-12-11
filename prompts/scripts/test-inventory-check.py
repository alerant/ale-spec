#!/usr/bin/env python3
"""LD5 kapu — determinisztikus, LLM-ítélet nélküli ellenőrzések a
`docs-generated/test-inventory/` teszt-leltárra (08-doc-sync fázis).

Miért kell: a `specs/test-conventions.md` (TC1–TC11) **promóció-alapú** — csak
az kerül bele, amit a felhasználó jóváhagy —, és arra válaszol, hogy „hogyan
futtatom". A `plan.md` `TS-NN` blokkjai és a `manual-test-plan.md` `TG-NN`
csoportjai **per-ciklus** élnek. Következmény: nincs egyetlen hely, ahol egy friss
kontextusú ágens vagy egy új kolléga végig tudja olvasni, MILYEN tesztek vannak
és MIT bizonyítanak. A teszt-leltár ez a hely, és mivel egy leltár értéke a
TELJESSÉGE, prompt-szintű ígéret helyett kemény kapu védi.

A szerkezet (LD1): kategóriánként egy mappa (`docs-generated/test-inventory/<kategória>/`), benne
tételenként egy fájl (`TI-<PREFIX>-NNNN.md`, `# TI-… — <cím>` + az adatlap) és a generált index
(`<kategória>-inventory.md`: azonosító, cím, cél, tesztfájl, állapot). A `PREFIX` a kategória rövid
neve a `conventions.md` `### Tesztfájl-helyek` táblájának `Prefix` oszlopából (a felhasználóval
megállapodva: csupa nagybetű, számjegy, kötőjel; egyedi), a sorszám kategóriánként `0001`-től.

A leltár hatóköre a `conventions.md` `## <Teszt-futtatás>` szekciójának
`### Tesztfájl-helyek` tábláját követi — ez az EGYETLEN szabályozott kiskapu:
`TI-EXEMPT` felmentő lista NINCS. Amit a projekt ott glob-bal deklarál, arra a
kapu leltár-tételt követel; amit nem deklarál, azt nem is keresi. A **minta nélküli
kategória kézi** (`manual`): fájlt nem keres hozzá, a tételeit a doc-sync a felhasználó
jóváhagyásával veszi fel a kézi tesztterv csoportjaiból (LD11), futtató parancs nem kell.

A check-ek:

  0. Prefixek — minden kategóriának van prefixe, helyes alakú, és nem ütközik.
  1. Felderítés ↔ leltár halmaz-egyezés (LD5/1) — a deklarált globokkal
     összeszedett minden tesztfájlhoz tartozik legalább egy tétel, és
     minden nem-`retired`, nem kézi tétel `Futtató parancs`-a létező fájlra mutat.
  2. Azonosító és számozás (LD5/2) — a fájl neve az azonosító, a prefix a kategóriáé,
     a sorszám kategóriánként hézagmentes és egyedi (soha nem újrahasznosított; a
     kivezetett tétel fájlja marad).
  3. Kötelező mezők (LD5/3, LD2) — a tétel adatlapja hiánytalan.
  4. Kategória-érvényesség (LD5/4) — a tétel mappája a `conventions.md`
     kategória-szótárából van.
  5. Környezet-érték (LD5/5, EV8) — pontosan `local` vagy `remote`.
  6. Kétirányú `R-NN` join (LD5/6, LD6) — ha egy tétel receptre hivatkozik, a
     `test-conventions.md` recept-adatlapja visszahivatkozik a tételre.
  7. Elavult cél-host (LD5/7, LD7) — **WARN**, nem bukás.
  8. Az index — a kategória `<kategória>-inventory.md` fájlja egyezik a tételekből
     generálttal (`--write-index` újraírja).
  9. A lépések és a tesztek (LD5/9) — a lépésenkénti alakban (minden lépés alatt saját
     `Elvárt eredmény` és `Ellenőrző tesztek` sor) a futtató parancs által kijelölt minden tesztmetódus
     valamelyik lépés `Ellenőrző tesztek` sorában áll, és a `Ellenőrző tesztek` sor csak létező metódust nevez (FAIL);
     a régi, egyetlen `Elvárt eredmény` mezős tétel WARN (a doc-sync átírja, amikor hozzányúl).

FAIL (blokkoló) vs WARN (informatív): a script csak ott ad FAIL-t, ahol a jel
egyértelmű. Bizonytalan esetben WARN — egy hamis blokkolás rosszabb, mint egy
emberi ránézés.

Kilépő kód: 0 = minden kemény check PASS (WARN megengedett),
            1 = legalább egy FAIL (tételes hiánylistával),
            2 = használati hiba.
A hiányzó (felderített, de leltár nélküli) tesztfájlokhoz a hibalista után
bemásolható vázat ír ki: a fájl útvonalát (a kategória következő szabad száma),
a tesztfájl útvonalát és a forrás-ciklust (a fájlt behozó commit tárgysorából).

A régi, egyfájlos leltár (`docs-generated/test-description.md`) **FAIL**: visszafelé
kompatibilitás nincs — a `--migrate` kategóriánként szétbontja (az új azonosítókkal, a
`specs/test-conventions.md` hivatkozásaival együtt), és törli. A nem létező leltár-mappa
**FAIL**, ha a `docs-generated/` létezik (LD8); ha az sem, „kihagyva" (`0`).
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

from lang_keys import fld, sec, st, ui, doc
from doc_parsers import (INVENTORY_DIR, LEGACY_INVENTORY, PREFIX_RE, TI_NUM_RE, inventory_categories,
                         inventory_index_name, inventory_selectors, item_paths, parse_inventory, read_inventory,
                         step_expected_complete, test_methods, ti_parts, QUICK_FLOW_TESTS, quick_flow_exempt)

# ── Szerkezet-felismerés ──────────────────────────────────────────────────────
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")
TABLE_ROW_RE = re.compile(r"^\s*\|(?P<cells>.+)\|\s*$")
SEPARATOR_ROW_RE = re.compile(r"^\s*\|[\s:|-]+\|\s*$")
RECIPE_HEADING_RE = re.compile(r"^###\s*(R\d+)\b")
RECIPE_REF_RE = re.compile(r"\bR\d+\b")
TI_REF_RE = TI_NUM_RE

# A `local`/`remote` NYELVFÜGGETLEN (EV8, `<env>` útvonal-szegmens) — a
# projekt-nyelvi „lokális" alakot tudatosan NEM fogadjuk el: a `test-runs/`
# útvonal két néven hasadna szét.
ENV_VALUES = ("local", "remote")

EMPTY = ("", "-", "–", "—", "n/a", "na", "nincs", "none", "tbd", "?")

HOST_RE = re.compile(r"https?://([A-Za-z0-9._\-]+(?::\d+)?)")
LOCAL_HOSTS = {"localhost", "127.0.0.1", "0.0.0.0", "[::1]", "::1"}


def is_empty(value):
    return (value or "").strip().strip("`*_").lower() in EMPTY


def strip_cell(cell):
    return cell.strip().strip("`").strip("*_").strip()


def section_body(text, title_substr, levels=(2, 3, 4)):
    """Egy címsor törzse a következő, azonos vagy magasabb szintű címsorig."""
    lines = text.splitlines()
    start = level = None
    for i, line in enumerate(lines):
        m = HEADING_RE.match(line)
        if not m:
            continue
        if start is None:
            if len(m.group(1)) in levels and title_substr in m.group(2):
                start, level = i + 1, len(m.group(1))
            continue
        if len(m.group(1)) <= level:
            return "\n".join(lines[start:i])
    return "" if start is None else "\n".join(lines[start:])


def tables(text):
    """A szöveg markdown tábláinak listája: (fejléc-cellák, [adatsorok])."""
    out, header, rows, prev = [], None, [], None
    for line in text.splitlines():
        m = TABLE_ROW_RE.match(line)
        if not m:
            if header is not None:
                out.append((header, rows))
            header, rows, prev = None, [], None
            continue
        if SEPARATOR_ROW_RE.match(line):
            if prev is not None:
                header, rows = [strip_cell(c).lower() for c in prev.split("|")], []
            prev = None
            continue
        if header is None:
            prev = m.group("cells")
            continue
        rows.append([strip_cell(c) for c in m.group("cells").split("|")])
    if header is not None:
        out.append((header, rows))
    return out


# ── A `conventions.md` oldala (KT1) ───────────────────────────────────────────
CATEGORY_SPLIT_RE = re.compile(r"[,;/]+")


def declared_categories(conventions_text):
    """A `Teszt-kategóriák` szótár (KT1). `None` = a mező nincs meg."""
    body = section_body(conventions_text, sec("cv_test_execution"))
    if not body:
        return None
    m = re.search(r"^\s*\**\s*" + re.escape(fld("f_test_categories")) +
                  r"\s*:?\s*\**\s*:?\s*(.*)$", body, re.MULTILINE)
    if not m:
        return None
    return [c for c in (x.strip().strip("`*_") for x in CATEGORY_SPLIT_RE.split(m.group(1)))
            if c and not is_empty(c)]


def declared_globs(conventions_text):
    """A `### Tesztfájl-helyek` tábla: kategória → [glob] (a kézi kategória üres listával)."""
    return {c: v["globs"] for c, v in inventory_categories(conventions_text).items()}


def declared_prefixes(conventions_text):
    """A `### Tesztfájl-helyek` tábla `Prefix` oszlopa: kategória → prefix ("" = hiányzik)."""
    return {c: v["prefix"] for c, v in inventory_categories(conventions_text).items()}


def declared_hosts(conventions_text):
    """A `conventions.md`-ben bárhol deklarált nem-lokális hostok (LD7)."""
    hosts = set()
    for m in HOST_RE.finditer(conventions_text):
        host = m.group(1)
        if host.split(":")[0] not in LOCAL_HOSTS:
            hosts.add(host.split(":")[0])
    return hosts


def discover(globs, project_root):
    """A deklarált globokkal felderített tesztfájlok (repo-relatív posix)."""
    found = {}
    for cat, patterns in globs.items():
        hits = set()
        for pattern in patterns:
            pattern = pattern.strip().lstrip("./")
            if not pattern:
                continue
            # A `**` a pathlib.glob-ban is működik; a nem-glob alak fájlként vagy
            # mappa-prefixként is értelmes (`test/unit/` → minden alatta).
            try:
                if any(ch in pattern for ch in "*?["):
                    for p in project_root.glob(pattern):
                        if p.is_file():
                            hits.add(p.relative_to(project_root).as_posix())
                else:
                    p = project_root / pattern
                    if p.is_file():
                        hits.add(p.relative_to(project_root).as_posix())
                    elif p.is_dir():
                        for q in p.rglob("*"):
                            if q.is_file():
                                hits.add(q.relative_to(project_root).as_posix())
            except (OSError, ValueError, IndexError):
                continue
        found[cat] = hits
    return found


# ── A leltár oldala (LD1/LD2) ─────────────────────────────────────────────────
def item_hosts(item):
    haystack = " ".join([item["fields"].get(fld("f_run_command"), "")] + item["steps"]
                        + [item["fields"].get(fld("f_expected_result"), "")])
    return {m.group(1).split(":")[0] for m in HOST_RE.finditer(haystack)} - LOCAL_HOSTS


# ── A `test-conventions.md` oldala (LD6) ──────────────────────────────────────
def recipe_backrefs(tc_text):
    """`R-NN` → a recept-adatlapján megnevezett `TI-NNN` azonosítók.

    Egy recept-blokk a `### R-NN` címsornál kezdődik, és a következő `###` vagy
    magasabb szintű címsornál véget ér — a blokkon belüli minden `TI-NNN`
    hivatkozás a recept VISSZA-hivatkozása (LD6)."""
    out, current = {}, None
    for line in tc_text.splitlines():
        m = RECIPE_HEADING_RE.match(line)
        if m:
            current = m.group(1)
            out.setdefault(current, set())
            continue
        h = HEADING_RE.match(line)
        if h and len(h.group(1)) <= 3:
            current = None
            continue
        if current:
            out[current].update(TI_REF_RE.findall(line))
    return out


MANDATORY_FIELDS = ("f_environment", "f_goal", "f_steps", "f_expected_result",
                    "f_run_command", "f_recipe", "f_last_run", "f_source_cycle")
RETIRED_MANDATORY_FIELDS = ("f_source_cycle",)
# a kézi tétel: nincs futtató parancs és recept (kézzel hajtják végre)
MANUAL_MANDATORY_FIELDS = ("f_environment", "f_goal", "f_steps", "f_expected_result", "f_last_run",
                           "f_source_cycle")


def field_present(item, key):
    """A mező KI VAN-e töltve. Három szabály, mert a három mező máshogy áll:

    · `f_steps` — a mezőnév után a számozott lépések KÖVETKEZŐ sorokban állnak,
      tehát az inline érték jogosan üres; a lépés-lista a valódi tartalom.
    · `f_recipe` — a `—` LEGITIM érték (nincs recept, LD2), nem hiány; csak a
      mező teljes hiánya baj.
    · minden más — nem lehet üres és nem lehet `—`."""
    name = fld(key)
    raw = item["fields"].get(name)
    if key == "f_steps":
        return bool(item["steps"]) or (raw is not None and not is_empty(raw))
    if key == "f_recipe":
        return raw is not None and raw.strip() != ""
    if key == "f_expected_result" and step_expected_complete(item):
        return True               # lépésenkénti elvárás: a tétel-szintű mező elhagyható
    return raw is not None and not is_empty(raw)


def step_format(item):
    """A tétel lépésenkénti alakú-e: legalább egy lépés alatt saját elvárás vagy `Ellenőrző tesztek` sor áll."""
    return any(d.get("expected") or d.get("tests") for d in item.get("step_details") or [])


def selected_methods(item, project_root):
    """{tesztfájl: [a futtató parancs által kijelölt tesztmetódusok]}: a fájl tesztjei, a parancs
    metódus-szelektora szerint szűkítve (osztályt nevező parancsnál a fájl összes tesztje)."""
    files, _ = item_paths(item, project_root)
    sels = set(inventory_selectors(item))
    out = {}
    for f in sorted(files):
        try:
            names = test_methods((project_root / f).read_text(encoding="utf-8", errors="replace"),
                                 Path(f).suffix)
        except OSError:
            continue
        if not names:
            continue
        # a metódus-szelektor pontosan, a név-minta (`--grep "…"`, `-k …`) részszövegként jelöl ki
        narrowed = [n for n in names if n in sels or any(len(s) >= 4 and s in n for s in sels)]
        out[f] = narrowed or names
    return out


def step_test_findings(items, project_root, manual, exempt_methods=None):
    """(fails, old): fails = [(tétel, fájl-útvonal, 'missing'|'unknown', [nevek])]; old = a régi alakú
    élő tételek azonosítói. Több, szelektor nélküli tétel egy fájlon (egy E2E-szkript forgatókönyvei):
    a fájl tesztjeit együtt fedik le, egy tételnek nem kell mindet neveznie."""
    live = [i for i in items if not i["retired"] and i["category"] not in manual]
    old = [i["id"] for i in items if not i["retired"] and not step_format(i)]
    fails, groups = [], {}
    for it in live:
        if not step_format(it):
            continue
        for f, names in selected_methods(it, project_root).items():
            groups.setdefault(f, []).append((it, names))
    for f, members in sorted(groups.items()):
        named_all = set()
        for it, names in members:
            named = {n for d in it["step_details"] for n in d.get("tests") or []}
            named_all |= named
            unknown = sorted(named - set(test_methods(
                (project_root / f).read_text(encoding="utf-8", errors="replace"), Path(f).suffix)))
            if unknown:
                fails.append((it, f, "unknown", unknown))
        want = set()
        for _, names in members:
            want |= set(names)
        own = (exempt_methods or {}).get(f, set())
        missing = [n for n in sorted(want) if n not in named_all and n not in own]
        if missing:
            owner = members[0][0] if len(members) == 1 else None
            fails.append((owner, f, "missing", missing))
    return fails, old


# ── Váz a hiányzó tesztfájlokhoz ──────────────────────────────────────────────
SOURCE_CYCLE_RE = re.compile(r"\bcycle-\d+(?:\.\d+)?(?![\d.]\d)")


def source_cycle(path, project_root):
    """A fájlt behozó commit tárgysorának `cycle-NN`-je, vagy None (nincs git,
    nincs commitolva, vagy a tárgysorban nincs ciklus)."""
    try:
        res = subprocess.run(
            ["git", "-C", str(project_root), "log", "--diff-filter=A",
             "--format=%s", "--", path],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            timeout=20)
    except (OSError, subprocess.SubprocessError):
        return None
    if res.returncode != 0:
        return None
    subjects = [s for s in res.stdout.splitlines() if s.strip()]
    # A legrégebbi (utolsó) behozás a forrás; átnevezés után újra „A" lehet.
    for subject in reversed(subjects):
        m = SOURCE_CYCLE_RE.search(subject)
        if m:
            return m.group(0)
    return None


def item_file(category, ti):
    return f"{INVENTORY_DIR}/{category}/{ti}.md"


def inventory_skeleton(ti, path, category, cycle, methods=()):
    """Egy bemásolható tétel-fájl (az LD2 adatlap mezőivel; a lépés `Ellenőrző tesztek` sorában a fájl
    tesztmetódusai, hogy a lépésekre szétosztásuk ne a találgatáson múljon)."""
    return [
        ui("ti_c207", path=item_file(category, ti)),
        ui("ti_c208", tl_id=ti),
        "",
        f"- **{fld('f_environment')}:** <local | remote>",
        ui("ti_c209", v1=fld('f_goal')),
        f"- **{fld('f_steps')}:**",
        ui("ti_c210"),
        ui("ti_c211", v1=fld('f_expected_result')),
        ui("ti_c215", v1=fld('f_step_tests'),
           names=", ".join(f"`{m}`" for m in methods) if methods else "`<a lépést ellenőrző teszt neve>`"),
        f"- **{fld('f_run_command')}:** `<parancs> {path}`",
        f"- **{fld('f_recipe')}:** —",
        f"- **{fld('f_last_run')}:** <YYYY-MM-DD> (<local | remote>)",
        f"- **{fld('f_source_cycle')}:** {cycle or 'cycle-NN'}",
    ]


def _cell(text):
    return re.sub(r"\s+", " ", str(text or "")).replace("|", "\\|").strip()


def index_text(category, items, project_root):
    """A kategória generált indexe: azonosító (link a tétel-fájlra), cím, cél, tesztfájl, állapot."""
    rows = []
    for it in sorted(items, key=lambda x: (ti_parts(x["id"]) or ("", 0))[1]):
        files = sorted(item_paths(it, project_root)[0])
        state = st("retired") if it["retired"] else ui("ti_idx_live")
        rows.append(f"| [{it['id']}]({it['id']}.md) | {_cell(it['title'])} | {_cell(it['fields'].get(fld('f_goal'), ''))} "
                    f"| {', '.join(f'`{f}`' for f in files) or '—'} | {state} |")
    return "\n".join([ui("ti_idx_title", category=category), "", ui("ti_idx_note"), "",
                      ui("ti_idx_head"), "|---|---|---|---|---|"] + rows) + "\n"


def migrate(legacy, project_root, conv_text, tc_path):
    """A régi, egyfájlos leltár szétbontása kategória-mappákra, az új azonosítókkal; a
    `test-conventions.md` hivatkozásai is átíródnak. (exit kód)"""
    text = legacy.read_text(encoding="utf-8")
    items = parse_inventory(text)
    prefixes = declared_prefixes(conv_text)
    missing = sorted({it["category"] or "?" for it in items if not prefixes.get(it["category"] or "")})
    if missing:
        print(ui("ti_migrate_no_prefix", cats=", ".join(f"`{c}`" for c in missing)))
        return 1
    counters, mapping = {}, {}
    for it in sorted(items, key=lambda x: int(x["id"].split("-")[1])):
        cat = it["category"]
        counters[cat] = counters.get(cat, 0) + 1
        mapping[it["id"]] = f"TI-{prefixes[cat]}-{counters[cat]:04d}"
    old_re = re.compile(r"\bT[IL]-\d{3}\b")

    def remap(t):
        return old_re.sub(lambda m: mapping.get(m.group(0), m.group(0)), t)

    base = project_root / INVENTORY_DIR
    for it in items:
        new = mapping[it["id"]]
        d = base / it["category"]
        d.mkdir(parents=True, exist_ok=True)
        head = f"# {new} — {remap(it['title'])}".rstrip(" —")
        (d / f"{new}.md").write_text(head + "\n" + remap("\n".join(it["body"])).rstrip() + "\n", encoding="utf-8")
    if tc_path.is_file():
        tc_path.write_text(remap(tc_path.read_text(encoding="utf-8")), encoding="utf-8")
    write_indexes(project_root)
    legacy.unlink()
    print(ui("ti_migrated", n=len(items), path=INVENTORY_DIR))
    for old, new in mapping.items():
        print(f"  {old} → {new}")
    return 0


def write_indexes(project_root):
    items = read_inventory(project_root) or []
    base = project_root / INVENTORY_DIR
    for d in sorted(p for p in base.iterdir() if p.is_dir()) if base.is_dir() else []:
        mine = [it for it in items if it["category"] == d.name]
        (d / inventory_index_name(d.name)).write_text(index_text(d.name, mine, project_root), encoding="utf-8")


# ── A quick-flow ciklus saját tesztjei (a leltáron kívül) ─────────────────────
def _git(project_root, *args):
    try:
        res = subprocess.run(["git", "-C", str(project_root), *args], capture_output=True, text=True,
                             encoding="utf-8", errors="replace", timeout=60)
    except (OSError, subprocess.SubprocessError):
        return None
    return res.stdout if res.returncode == 0 else None


def _main_branch(conv_text):
    m = re.search(r"\*\*" + re.escape(fld("f_main_branch")) + r":\*\*\s*(.*)$", conv_text, re.MULTILINE)
    value = m.group(1) if m else ""
    tick = re.search(r"`([^`]+)`", value)
    cand = (tick.group(1) if tick else (value.split() or [""])[0]).strip()
    return cand if cand and not cand.startswith("_") else "main"


def record_quick_flow(cycle_dir, project_root, conv_text, base=None):
    """A quick-flow ciklus saját tesztjei a ciklus diffjéből (a fő ág és a HEAD közös őse óta, a munkafával):
    az új, felderített, leltáron kívüli tesztfájl egészében, egy leltározott fájl új tesztmetódusai név
    szerint. A `<ciklus>/quick-flow-tests.md`-be írja (a teljes újraírás idempotens); a leltár-kapu ezeket
    nem követeli (LD5/1, LD5/9), mert a quick-flow a leltárba semmit nem visz."""
    cycle = cycle_dir if cycle_dir.is_absolute() else project_root / cycle_dir
    if "_quick-flow_" not in cycle.name or not cycle.is_dir():
        print(ui("ti_qf_not_quick", cycle=cycle_dir), file=sys.stderr)
        return 2
    main = _main_branch(conv_text)
    ref = base
    if not ref:
        for cand in (main, f"origin/{main}"):
            out = _git(project_root, "merge-base", "HEAD", cand)
            if out:
                ref = out.strip()
                break
    if not ref:
        print(ui("ti_qf_no_base", main=main), file=sys.stderr)
        return 2
    changed = {}
    for line in (_git(project_root, "diff", "--name-status", "--no-renames", ref) or "").splitlines():
        parts = line.split("\t")
        if len(parts) >= 2:
            changed[parts[-1]] = parts[0][:1]
    for path in (_git(project_root, "ls-files", "--others", "--exclude-standard") or "").splitlines():
        changed.setdefault(path.strip(), "A")
    cats = inventory_categories(conv_text)
    globs = {c: v["globs"] for c, v in cats.items() if v["globs"]}
    found = discover(globs, project_root)
    all_found = set().union(*found.values()) if found else set()
    inventoried = set()
    for it in read_inventory(project_root) or []:
        inventoried |= item_paths(it, project_root)[0]
    files, methods = [], {}
    for path, kind in sorted(changed.items()):
        if path not in all_found:
            continue
        if path not in inventoried:
            if kind == "A":
                files.append(path)
            continue
        if kind != "M":
            continue
        now = test_methods((project_root / path).read_text(encoding="utf-8", errors="replace"), Path(path).suffix)
        before = test_methods(_git(project_root, "show", f"{ref}:{path}") or "", Path(path).suffix)
        new = [n for n in now if n not in before]
        if new:
            methods[path] = new
    lines = [ui("ti_qf_file_title", cycle=cycle.name), "", ui("ti_qf_file_note"), ""]
    lines += [f"- `{f}`" for f in files]
    lines += [f"- `{f}` — " + ", ".join(f"`{n}`" for n in names) for f, names in sorted(methods.items())]
    if not files and not methods:
        lines.append(ui("ti_qf_file_none"))
    (cycle / QUICK_FLOW_TESTS).write_text("\n".join(lines) + "\n", encoding="utf-8")
    out = (cycle / QUICK_FLOW_TESTS).resolve()
    try:
        shown = out.relative_to(project_root.resolve()).as_posix()
    except ValueError:
        shown = str(out)
    print(ui("ti_qf_recorded", path=shown, files=len(files), methods=sum(len(v) for v in methods.values())))
    return 0


def _force_utf8_output():
    """Windows-kompatibilitás: a konzol örökölt kódlapja (cp852 / cp1250 / cp1252)
    nem tudja megjeleníteni a kimenet tipográfiai és ékezetes karaktereit (—, →, ő, ű),
    és a `print()` ilyenkor `UnicodeEncodeError`-t dob. Ez azért veszélyes, mert a
    kivétel AZUTÁN keletkezne, hogy a szkript a fájlműveletet már elvégezte: a hívó
    ágens hibás kilépő kódot látna egy sikeres művelet után. Ezért a kimenetet
    UTF-8-ra kapcsoljuk, hibatűrő módban (Python 3.7+; régebbin csendben kimarad)."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def main():
    _force_utf8_output()
    parser = argparse.ArgumentParser(description=doc(__doc__, "ti_doc"),
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("inventory", nargs="?", default=INVENTORY_DIR, help=ui("ti_h175"))
    parser.add_argument("--project-root", default=".", metavar=ui("ti_h176"), help=ui("ti_h177"))
    parser.add_argument("--conventions", default="conventions.md", metavar=ui("ti_h178"), help=ui("ti_h179"))
    parser.add_argument("--test-conventions", default="specs/test-conventions.md", metavar=ui("ti_h180"),
                        help=ui("ti_h181"))
    parser.add_argument("--write-index", action="store_true", help=ui("ti_h_write_index"))
    parser.add_argument("--migrate", action="store_true", help=ui("ti_h_migrate"))
    parser.add_argument("--record-quick-flow", metavar="CYCLE_DIR", help=ui("ti_h_record_qf"))
    parser.add_argument("--base", metavar="REF", help=ui("ti_h_base"))
    args = parser.parse_args()

    project_root = Path(args.project_root)
    if not project_root.is_dir():
        print(ui("ti_no_root", project_root=project_root), file=sys.stderr)
        return 2
    inv_path = Path(args.inventory)
    if not inv_path.is_absolute():
        inv_path = project_root / inv_path if not inv_path.exists() else inv_path
    conv_path = Path(args.conventions)
    tc_path = Path(args.test_conventions)

    print(ui("ti_title"))

    if not conv_path.is_file():
        print(ui("ti_no_conv", conv_path=conv_path), file=sys.stderr)
        return 2
    conv_text = conv_path.read_text(encoding="utf-8")

    if args.record_quick_flow:
        return record_quick_flow(Path(args.record_quick_flow), project_root, conv_text, args.base)

    legacy = project_root / LEGACY_INVENTORY
    if args.migrate:
        if not legacy.is_file():
            print(ui("ti_migrate_nothing", path=LEGACY_INVENTORY))
            return 0
        return migrate(legacy, project_root, conv_text, tc_path)
    if legacy.is_file():
        print(ui("ti_legacy", path=LEGACY_INVENTORY, dir=INVENTORY_DIR))
        print(ui("ti_overall_fail"))
        return 1

    if not inv_path.is_dir():
        if not inv_path.parent.is_dir():
            print(ui("ti_no_parent", parent=inv_path.parent))
            print(ui("ti_overall_skipped"))
            return 0
        print(ui("ti_no_inventory", td_path=INVENTORY_DIR, parent=inv_path.parent))
        print(ui("ti_overall_fail"))
        return 1

    if args.write_index:
        write_indexes(project_root)
    items, strays = read_inventory(project_root, with_strays=True)
    items = items or []
    cats = inventory_categories(conv_text)
    categories = declared_categories(conv_text)
    globs = {c: v["globs"] for c, v in cats.items() if v["globs"]}
    manual = {c for c, v in cats.items() if not v["globs"]}
    prefixes = {c: v["prefix"] for c, v in cats.items()}

    overall_pass = True
    warn_count = 0
    missing = []

    # ── 0. Prefixek ──────────────────────────────────────────────────────────
    print(ui("ti_s0"))
    seen, bad_prefix = {}, 0
    used = {c for c, v in cats.items() if v["globs"]} | {i["category"] for i in items}
    for cat, pre in sorted(prefixes.items()):
        if not pre and cat not in used:
            continue  # minta és tétel nélküli kategória (például `coverage`): nincs mihez prefix
        if not pre:
            bad_prefix += 1
            print(ui("ti_no_prefix", cat=cat, conv_path=conv_path))
        elif not PREFIX_RE.match(pre):
            bad_prefix += 1
            print(ui("ti_bad_prefix", cat=cat, prefix=pre))
        elif pre.upper() in seen:
            bad_prefix += 1
            print(ui("ti_prefix_clash", prefix=pre, a=seen[pre.upper()], b=cat))
        else:
            seen[pre.upper()] = cat
    if bad_prefix:
        overall_pass = False
    elif prefixes:
        print(ui("ti_prefixes_ok", v1=", ".join(f"`{c}` → `{p}`" for c, p in sorted(prefixes.items()))))
    print()

    # ── 1. Felderítés ↔ leltár halmaz-egyezés ────────────────────────────────
    print(ui("ti_s1"))
    found = {}
    if not cats:
        overall_pass = False
        print(ui("ti_no_glob_table", conv_path=conv_path, v1=sec('cv_test_execution')))
    else:
        found = discover(globs, project_root)
        all_found = set().union(*found.values()) if found else set()
        inventoried = set()
        broken = []
        for it in items:
            existing, candidates = item_paths(it, project_root)
            inventoried |= existing
            if it["retired"] or it["category"] in manual:
                continue
            if not existing:
                broken.append((it["id"], it["path"], sorted(candidates)[:3]))
        qf_files, _qf_methods = quick_flow_exempt(project_root)
        exempt = sorted((all_found - inventoried) & qf_files)
        missing = sorted(all_found - inventoried - qf_files)
        if exempt:
            print(ui("ti_qf_exempt", n=len(exempt), name=QUICK_FLOW_TESTS,
                     v1=", ".join(f"`{x}`" for x in exempt[:6]) + (" …" if len(exempt) > 6 else "")))
        for path in missing:
            overall_pass = False
            print(ui("ti_not_inventoried", path=path))
        for tl, line, cands in broken:
            overall_pass = False
            hint = (ui("ti_c212", v1=", ".join(f"`{c}`" for c in cands))) if cands else ""
            print(ui("ti_dangling", tl=tl, line=line, v1=fld('f_run_command'), hint=hint, v2=st('retired')))
        for cat, patterns in sorted(globs.items()):
            print(ui("ti_cat_count", cat=cat, v1=len(found.get(cat, ())), v2=', '.join(f'`{p}`' for p in patterns)))
        for cat in sorted(manual):
            print(ui("ti_manual_cat", cat=cat, v1=sum(1 for i in items if i["category"] == cat)))
        print(ui("ti_counts", v1=len(inventoried), v2=len(all_found)))
    print()

    # ── 2. Azonosító és számozás ─────────────────────────────────────────────
    print(ui("ti_s2"))
    bad_id = 0
    for path in strays:
        bad_id += 1
        print(ui("ti_stray", path=path))
    by_cat = {}
    for it in items:
        parts = ti_parts(it["id"])
        want = prefixes.get(it["category"] or "")
        if Path(it["path"]).stem != it["id"]:
            bad_id += 1
            print(ui("ti_name_mismatch", path=it["path"], ti=it["id"]))
        if parts and want and parts[0] != want:
            bad_id += 1
            print(ui("ti_prefix_mismatch", ti=it["id"], cat=it["category"], prefix=want))
        if parts and (not want or parts[0] == want):
            by_cat.setdefault(it["category"], []).append(parts[1])
    for cat, nums in sorted(by_cat.items()):
        pre = prefixes.get(cat) or "?"
        dupes = sorted({n for n in nums if nums.count(n) > 1})
        gaps = sorted(set(range(1, max(nums) + 1)) - set(nums))
        for n in dupes:
            bad_id += 1
            print(ui("ti_dup", ti=f"TI-{pre}-{n:04d}"))
        for n in gaps:
            bad_id += 1
            print(ui("ti_gap", ti=f"TI-{pre}-{n:04d}", v1=st('retired')))
        if not dupes and not gaps:
            print(ui("ti_numbering_ok", cat=cat, first=f"TI-{pre}-0001", last=f"TI-{pre}-{max(nums):04d}",
                     v2=len(nums), v3=sum(1 for i in items if i["category"] == cat and i["retired"]),
                     v4=st('retired')))
    if not items and globs and any(found.get(c) for c in globs):
        bad_id += 1
        print(ui("ti_empty"))
    if bad_id:
        overall_pass = False
    print()

    # ── 3. Kötelező mezők ────────────────────────────────────────────────────
    print(ui("ti_s3"))
    bad_fields = 0
    for it in items:
        required = (RETIRED_MANDATORY_FIELDS if it["retired"]
                    else MANUAL_MANDATORY_FIELDS if it["category"] in manual else MANDATORY_FIELDS)
        missing_f = [fld(k) for k in required if not field_present(it, k)]
        if missing_f:
            overall_pass = False
            bad_fields += 1
            print(ui("ti_field_missing", v1=it['id'], v2=it['path'])
                  + ", ".join(f"`{n}`" for n in missing_f)
                  + (ui("ti_retired_only", v1=st('retired'), v2=fld('f_source_cycle')) if it["retired"] else ""))
    if items and not bad_fields:
        print(ui("ti_fields_ok", v1=len(items)))
    print()

    # ── 4. Kategória-érvényesség ─────────────────────────────────────────────
    print(ui("ti_s4"))
    known = {c.lower() for c in (categories or [])} & {c.lower() for c in cats}
    bad_cat = 0
    for it in items:
        cat = (it["category"] or "").strip()
        if cat.lower() not in known:
            overall_pass = False
            bad_cat += 1
            print(ui("ti_bad_cat", v1=it['id'], v2=it['path'], v3=cat, v4=', '.join(f'`{c}`' for c in sorted(cats))))
    if categories is None:
        warn_count += 1
        print(ui("ti_no_field_warn", conv_path=conv_path, v1=fld('f_test_categories')))
    elif items and not bad_cat:
        print(ui("ti_cats_ok", v1=len(items), v2=', '.join(f'`{c}`' for c in sorted(cats))))
    print()

    # ── 5. Környezet-érték ───────────────────────────────────────────────────
    print(ui("ti_s5"))
    bad_env = 0
    for it in items:
        if it["retired"]:
            continue
        value = (it["fields"].get(fld("f_environment"), "") or "").strip().strip("`*_").lower()
        if value not in ENV_VALUES:
            overall_pass = False
            bad_env += 1
            print(ui("ti_bad_env", v1=it['id'], v2=it['path'], v3=fld('f_environment'), v4=value or ui("ti_c214")))
    live = [i for i in items if not i["retired"]]
    if live and not bad_env:
        print(ui("ti_env_ok", v1=len(live)))
    print()

    # ── 6. Kétirányú R-NN join ───────────────────────────────────────────────
    print(ui("ti_s6"))
    if not tc_path.is_file():
        warn_count += 1
        print(ui("ti_no_tc_warn", tc_path=tc_path, v1=fld('f_recipe')))
    else:
        backrefs = recipe_backrefs(tc_path.read_text(encoding="utf-8"))
        bad_join = 0
        for it in items:
            if it["retired"]:
                continue
            refs = RECIPE_REF_RE.findall(it["fields"].get(fld("f_recipe"), "") or "")
            for r in refs:
                if r not in backrefs:
                    overall_pass = False
                    bad_join += 1
                    print(ui("ti_no_recipe", v1=it['id'], v2=it['path'], r=r, tc_path=tc_path))
                elif it["id"] not in backrefs[r]:
                    overall_pass = False
                    bad_join += 1
                    print(ui("ti_one_way", v1=it['id'], r=r))
        joined = sum(1 for i in items
                     if not i["retired"] and RECIPE_REF_RE.findall(i["fields"].get(fld("f_recipe"), "") or ""))
        if not bad_join:
            print(ui("ti_joins_ok", joined=joined))
    print()

    # ── 7. Elavult cél-host (WARN) ───────────────────────────────────────────
    print(ui("ti_s7"))
    known_hosts = declared_hosts(conv_text)
    stale = []
    for it in items:
        if it["retired"]:
            continue
        for host in sorted(item_hosts(it)):
            if host not in known_hosts:
                stale.append((it["id"], it["path"], host))
    for tl, line, host in stale:
        warn_count += 1
        print(ui("ti_stale_host", tl=tl, line=line, host=host, conv_path=conv_path))
    if not stale:
        print(ui("ti_hosts_ok", conv_path=conv_path, v1=len(known_hosts)))
    print()

    # ── 8. Az index ──────────────────────────────────────────────────────────
    print(ui("ti_s8"))
    base = project_root / INVENTORY_DIR
    stale_idx = []
    for d in sorted(p for p in base.iterdir() if p.is_dir()):
        idx = d / inventory_index_name(d.name)
        want = index_text(d.name, [it for it in items if it["category"] == d.name], project_root)
        have = idx.read_text(encoding="utf-8") if idx.is_file() else None
        if have != want:
            stale_idx.append(idx.relative_to(project_root).as_posix())
    for path in stale_idx:
        overall_pass = False
        print(ui("ti_index_stale", path=path))
    if not stale_idx:
        print(ui("ti_index_ok"))
    print()

    # ── 9. A lépések és a tesztek ────────────────────────────────────────────
    print(ui("ti_s9"))
    step_fails, old_format = step_test_findings(items, project_root, manual, quick_flow_exempt(project_root)[1])
    for it, f, kind, names in step_fails:
        overall_pass = False
        listed = ", ".join(f"`{n}`" for n in names)
        if kind == "unknown":
            print(ui("ti_step_unknown", v1=it["id"], v2=it["path"], file=f, names=listed, v3=fld("f_step_tests")))
        else:
            who = it["id"] if it else ui("ti_step_items_of_file")
            print(ui("ti_step_missing", v1=who, file=f, names=listed, v3=fld("f_step_tests")))
    if old_format:
        warn_count += 1
        shown = ", ".join(old_format[:12]) + (" …" if len(old_format) > 12 else "")
        print(ui("ti_step_old_format", n=len(old_format), ids=shown, v1=fld("f_expected_result"),
                 v2=fld("f_step_tests")))
    if not step_fails and not old_format:
        print(ui("ti_steps_ok"))
    print()

    # ── Vázak a hiányzó tesztfájlokhoz ───────────────────────────────────────
    if missing:
        cat_of = {}
        for cat in sorted(found):
            for path in found[cat]:
                cat_of.setdefault(path, cat)
        nxt = {c: max(n) for c, n in by_cat.items()}
        print(ui("ti_skeletons", v1=len(missing)))
        print("```markdown")
        for k, path in enumerate(missing):
            if k:
                print()
            cat = cat_of.get(path, "?")
            nxt[cat] = nxt.get(cat, 0) + 1
            ti = f"TI-{prefixes.get(cat) or '<PREFIX>'}-{nxt[cat]:04d}"
            try:
                methods = test_methods((project_root / path).read_text(encoding="utf-8", errors="replace"),
                                       Path(path).suffix)
            except OSError:
                methods = []
            for row in inventory_skeleton(ti, path, cat, source_cycle(path, project_root), methods):
                print(row)
        print("```\n")

    print(ui("ti_overall", v1='PASS' if overall_pass else 'FAIL', warn_count=warn_count))
    return 0 if overall_pass else 1

if __name__ == "__main__":
    sys.exit(main())
