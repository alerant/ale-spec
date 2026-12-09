#!/usr/bin/env python3
"""DoD ↔ bizonyíték összevetés — a Definition of done gépi kiértékelése
(07-validate, DI1).

Miért kell: a DoD-pontok teljesülése ma a 07 egyetlen olyan lépése, ahol az
orchestrátornak „bele kell néznie" a megvalósításba. Ha viszont a `spec.md`
DoD-pontja megnevezi a **bizonyítékát** (egy teszt vagy egy parancs), akkor a
kiértékelés egy join a kör futási eredményeivel — LLM nélkül, és sokkal
megbízhatóbban, mint egy emlékezetből adott ✓.

A spec.md várt alakja (a `· _bizonyíték:_` rész opcionális, de PASS-hoz ajánlott):

  - [ ] **DoD-01** — a token-csere 200-at ad a `<scope>` scope-pal
        · _bizonyíték:_ `auth.spec.ts > token exchange`
  - [ ] **DoD-02** — a /verify válasz tartalmaz correlationId-t
        · _bizonyíték:_ `cmd: npm run smoke:verify`
  - [ ] **DoD-03** — a hibaüzenet magyar nyelvű a UI-on
        · _bizonyíték:_ `manual: kézi ellenőrzés a UI-on`

Bizonyíték-típusok:
  · **tesztnév** (alap) — a kör-mappa JUnit XML-jeiben és a `results.json` szöveges
    kategóriáinak tesztenkénti soraiban (`cases`: a `unittest -v`/`pytest -v` kimenetéből)
    keresi (részszöveg, kis/nagybetű-érzéketlen). Ha a bizonyíték nem egy lefutott teszt
    neve (a `02` viselkedés-szintű megnevezést ír, a tesztfüggvény neve ekkor még nem
    létezik), a pont a terven át oldódik fel: a `Spec-lefedettség` tábla a `DoD-NN`-hez
    `TC-NN`/`TS-NN`-t rendel, az adatlap `Teszt-esetek` sora ezekhez a teszt-függvényt —
    ezek eredménye dönt. Ha így sem oldható fel: a leírás-alakú bizonyíték (szóköz vagy
    `[`) `?`, kézi ítéletre; egy azonosító-alakú, de le nem futott tesztnév ✗. Megvan és zöld → ✓; megvan és bukott → ✗;
    megvan, de `skipped` → `?` (SK1: a némán kihagyott teszt NEM bizonyíték —
    a pont bizonyíték nélkül marad); nincs ilyen teszt → ✗ (a spec olyan
    tesztre hivatkozik, ami nem futott).
  · **`cmd: <parancs>`** — a `results.json`-ban keresi a kategóriát/parancsot;
    zöld futás → ✓.
  · **`manual: <mit>`** — szándékosan kézi: `?`, az orchestrátor ítéli meg.
  · **nincs bizonyíték** — `?`, az orchestrátor ítéli meg (és ez egyben
    spec-minőségi jelzés a 02/05 felé).

Kilépő kód: 0 = minden bizonyítékkal bíró DoD-pont ✓, és nincs `?`
            1 = legalább egy DoD-pont ✗ (a kör FAIL — a `--failed-item`
                értéke pontosan a kiírt `DoD-NN`)
            3 = nincs ✗, de van `?` (kézi ítélet szükséges) — a hívó dönt
            2 = használati hiba (nincs spec.md / DoD-pont)

Minden `?` ponthoz a táblázat után kitöltendő sablonsor jön a kézi ítélethez
(`| DoD-NN | <ítélet: ✓ / ✗> | <bizonyíték: fájl / parancs / kör> | <ki ítélte> |`).

`--apply` esetén a bizonyítottan ✓ pontokat kipipálja a `spec.md`-ben
(`- [ ]` → `- [x]`) — a ✗ és `?` pontokhoz nem nyúl.
"""
import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from lang_keys import ui  # noqa: E402
from doc_parsers import (inventory_selectors, plan_dod_test_ids, plan_test_case_map, read_inventory,  # noqa: E402
                         ts_scenarios)

DOD_LINE_RE = re.compile(r"^(?P<prefix>\s*- \[)(?P<mark>[ xX])(?P<mid>\]\s*\**\s*)(?P<id>DoD-\d+)",
                         re.MULTILINE)
# A bizonyíték-címke a PROMPT nyelvén kerül a spec-be (a `02` sablonja): magyar promptból
# `_bizonyíték:_`, angolból `_evidence:_` — a projekt nyelvétől függetlenül; mindkettő érvényes.
EVIDENCE_RE = re.compile(r"_?(?:bizonyíték|evidence):?_?\s*[:：]?\s*`([^`]+)`", re.IGNORECASE)


def collect_dod(text):
    """[(DoD-NN, kipipálva?, sorindex, bizonyíték|None)] a spec.md-ből."""
    lines = text.splitlines()
    items = []
    for idx, line in enumerate(lines):
        m = DOD_LINE_RE.match(line)
        if not m:
            continue
        dod_id = m.group("id")
        checked = m.group("mark").lower() == "x"
        # a bizonyíték a saját sorában vagy a következő behúzott sorokban lehet
        chunk = line
        j = idx + 1
        while j < len(lines) and lines[j].strip() and not DOD_LINE_RE.match(lines[j]) \
                and (lines[j].startswith(" ") or lines[j].startswith("\t")):
            chunk += "\n" + lines[j]
            j += 1
        ev = EVIDENCE_RE.search(chunk)
        items.append((dod_id, checked, idx, ev.group(1).strip() if ev else None))
    return items


# A teszt-eset HÁROM állapotú, nem kettő (SK1). A `<skipped>` eset korábban
# `PASS`-ként került az indexbe — így egy `pytest.skip(...)` a teszt elejére
# elég volt ahhoz, hogy a `DoD-NN` bizonyítékot kapjon. A rangsor: a rosszabb
# nyer (`FAIL` > `SKIP` > `PASS`), és a `SKIP` NEM bizonyíték.
_STATE_RANK = {"PASS": 0, "SKIP": 1, "FAIL": 2}


def _worse(a, b):
    return a if _STATE_RANK[a] >= _STATE_RANK[b] else b


def index_tests(round_dir):
    """{tesztnév: 'PASS'|'SKIP'|'FAIL'} a kör-mappa JUnit XML-jeiből (SK1)."""
    index = {}
    for xml in sorted(Path(round_dir).rglob("*.xml")):
        try:
            root = ET.parse(xml).getroot()
        except Exception:
            continue
        suites = [root] if root.tag == "testsuite" else root.iter("testsuite")
        for suite in suites:
            for case in suite.iter("testcase"):
                cls = case.get("classname", "")
                name = case.get("name", "")
                failed = case.find("failure") is not None or case.find("error") is not None
                skipped = case.find("skipped") is not None
                state = "FAIL" if failed else ("SKIP" if skipped else "PASS")
                for key in filter(None, [name, f"{cls} > {name}".strip(" >"), cls]):
                    prev = index.get(key)
                    index[key] = state if prev is None else _worse(prev, state)
    return index


def index_text_cases(results, index):
    """A `results.json` szöveges kategóriáinak tesztenkénti sorai (`cases`) az indexbe —
    egy riport-eszköz nélküli projektben ez a tesztnév-bizonyíték forrása."""
    for r in results:
        for case in r.get("cases") or []:
            name, cls, state = case.get("name", ""), case.get("classname", ""), case.get("status", "FAIL")
            for key in filter(None, [name, f"{cls} > {name}".strip(" >"), cls]):
                prev = index.get(key)
                index[key] = state if prev is None else _worse(prev, state)
    return index


def plan_tests_for(dod_id, plan_text, index, project_root="."):
    """[(teszt-függvény, állapot)] a terv láncán (DoD → TC/TS → teszt-függvény), a kör
    indexében megtalált függvényekre."""
    ids = plan_dod_test_ids(plan_text).get(dod_id, set())
    if not ids:
        return []
    out = []
    for fn, tids in plan_test_case_map(plan_text).items():
        if ids & set(tids):
            found, state = match_test(fn, index)
            if found:
                out.append((fn, state))
    # egy meglévő, újrahasznált teszt (`TI-…`): a leltár-tétel futtató parancsának szelektora a tesztnév
    tis = sorted(i for i in ids if i.startswith("TI-"))
    if tis:
        items = {it["id"]: it for it in (read_inventory(project_root) or [])}
        for ti in tis:
            for name in inventory_selectors(items.get(ti) or {}):
                found, state = match_test(name, index)
                if found:
                    out.append((f"{ti}: {found}", state))
                    break
    return out


def _cmd_key(cmd):
    """Egy parancs összevetési kulcsa: a tokenek a kapcsolók (`-x`, `--x`) és a `clean` nélkül —
    `./mvnw -B -ntp clean verify` és `./mvnw -B verify` ugyanaz a futás."""
    import shlex
    try:
        toks = shlex.split(str(cmd or "").strip().strip("`"))
    except ValueError:
        toks = str(cmd or "").split()
    return tuple(t for t in toks if not t.startswith("-") and t != "clean")


def plan_cmds_for(dod_id, plan_text, results):
    """(parancs, állapot) a terv láncán egy leírás-alakú `cmd:` bizonyítékhoz: a `Spec-lefedettség` a
    `DoD-NN`-hez `TS-NN`-t rendel, a forgatókönyv lépésének parancsa egy lefutott kategória parancsával
    egyenértékű (`_cmd_key`) → annak az állapota; nincs ilyen → None."""
    ids = {i for i in plan_dod_test_ids(plan_text).get(dod_id, set()) if i.startswith("TS-")}
    if not ids or not results:
        return None
    runs = {}
    for r in results:
        for part in re.split(r"\s*(?:&&|;)\s*", r.get("parancs", "") or ""):
            k = _cmd_key(part)
            if k:
                runs.setdefault(k, (r.get("parancs", ""), r.get("status", "FAIL")))
    hits = []
    for scn in ts_scenarios(plan_text):
        if scn.get("id") not in ids:
            continue
        for stp in scn.get("steps") or []:
            for call in re.findall(r"`([^`]+)`", stp.get("call") or "") or [stp.get("call") or ""]:
                k = _cmd_key(call)
                if k and k in runs:
                    hits.append(runs[k])
    if not hits:
        return None
    status = "PASS"
    for _c, stt in hits:
        status = _worse(status, stt if stt in _STATE_RANK else "FAIL")
    return hits[0][0], status


def looks_descriptive(evidence):
    """Leírás, nem tesztnév: szóköz vagy `[` van benne (a `02` sablonjának alakja)."""
    return bool(re.search(r"\s|\[", evidence.strip()))


def load_results(round_dir, explicit):
    path = Path(explicit) if explicit else Path(round_dir) / "results.json"
    if not path.exists():
        return []
    try:
        return json.loads(path.read_text(encoding="utf-8")).get("results", [])
    except Exception:
        return []


def match_test(evidence, index):
    ev = evidence.lower()
    exact = [k for k in index if k.lower() == ev]
    if exact:
        return exact[0], index[exact[0]]
    partial = [k for k in index if ev in k.lower()]
    if partial:
        worst = "PASS"
        for k in partial:
            worst = _worse(worst, index[k])
        return partial[0] + (ui("dod_more_matching", n=len(partial) - 1) if len(partial) > 1 else ""), worst
    return None, None


def match_cmd(evidence, results):
    needle = evidence.lower().strip()
    for r in results:
        if needle in (r.get("parancs", "") or "").lower() or needle == (r.get("kategoria", "") or "").lower():
            return r.get("parancs", r.get("kategoria", "")), r.get("status", "FAIL")
    return None, None


# ── KT6/b — BIZONYÍTÉK-TŰZFAL ──────────────────────────────────────────
# A `test-runs/` a `/as-run-tests` cikluson kívüli, kényelmi futtatásának
# gyökere. Az ott keletkező eredmény SOHA nem ciklus-bizonyíték: a keret
# bizonyíték-logikája `DoD-NN`/`TS-NN` joinra, TR7 frissességre és RUN1
# kör-lefedettségre épül — egy cikluson kívüli futásnak nincs mihez joinolnia.
# Enélkül az első dolog, amit egy gyengébb modell tenni fog: lefuttatja a
# központi szvitet, és ráállítja ezt a kaput. Ezért a kapu itt `exit 2`-vel
# MEGÁLL, nem FAIL-t ad: ez használati hiba, nem bukott teszt.
CENTRAL_RUN_ROOT = "test-runs"


def reject_central_run(raw, flag):
    """`True`, ha a kapott útvonal a `test-runs/` fa alá mutat."""
    parts = [x for x in str(raw or "").replace("\\", "/").strip("/").split("/")
             if x and x != "."]
    if not parts or CENTRAL_RUN_ROOT not in parts:
        return False
    print(ui("dod_central_run_root", flag=flag, CENTRAL_RUN_ROOT=CENTRAL_RUN_ROOT, raw=raw), file=sys.stderr)
    return True


def _force_utf8_output():
    """Windows-kompatibilitás: a konzol örökölt kódlapja (cp852 / cp1250 / cp1252)
    nem tudja megjeleníteni a kimenet tipográfiai és ékezetes karaktereit (✓, ✗, —, ő),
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
    parser = argparse.ArgumentParser(description=ui("dod_h027"))
    parser.add_argument("cycle_dir")
    parser.add_argument("--round-dir", required=True,
                        help=ui("dod_h028"))
    parser.add_argument("--results", default=None)
    parser.add_argument("--apply", action="store_true",
                        help=ui("dod_h029"))
    args = parser.parse_args()

    if reject_central_run(args.round_dir, "--round-dir"):
        return 2

    cycle = Path(args.cycle_dir)
    # a projekt gyökere (a leltár ott): `specs/cycle-NN-…` → két szinttel feljebb
    project_root = cycle.resolve().parents[1] if cycle.resolve().parent.name == "specs" else Path(".")
    spec = cycle / "spec.md"
    if not spec.exists():
        print(ui("dod_no_spec", spec=spec), file=sys.stderr)
        return 2
    text = spec.read_text(encoding="utf-8")
    items = collect_dod(text)
    if not items:
        print(ui("dod_no_dod_ids"), file=sys.stderr)
        return 2

    index = index_tests(args.round_dir)
    results = load_results(args.round_dir, args.results)
    index_text_cases(results, index)
    plan_path = next((cycle / n for n in ("plan.md", "spec-plan.md") if (cycle / n).is_file()), None)
    plan_text = plan_path.read_text(encoding="utf-8") if plan_path else ""

    print(ui("dod_title", cycle=cycle, round_dir=args.round_dir, v1=len(index), v2=len(results)))
    print(ui("dod_table_head"))
    print("|---|---|---|")

    failed, manual, ok_ids = [], [], []
    from doc_parsers import dod_outside_cycle
    outside = dod_outside_cycle(text)
    for dod_id, checked, _idx, evidence in items:
        if dod_id in outside:
            # a „cikluson kívül” pont a beolvasztás / a deploy után igazolható: a ciklus nem kér rá bizonyítékot
            print(ui("dod_row_outside", dod_id=dod_id, who=outside[dod_id] or "—"))
            continue
        if evidence is None:
            manual.append(dod_id)
            print(ui("dod_row_no_evidence", dod_id=dod_id))
            continue
        low = evidence.lower()
        if low.startswith("manual:"):
            manual.append(dod_id)
            print(ui("dod_row_manual", dod_id=dod_id, v1=evidence.split(':', 1)[1].strip()))
            continue
        if low.startswith("cmd:"):
            needle = evidence.split(":", 1)[1].strip()
            found, status = match_cmd(needle, results)
            label = f"parancs: `{found}`" if found else ui("dod_w_not_run", needle=needle)
            if not found:
                via = plan_cmds_for(dod_id, plan_text, results)
                if via:
                    found, status = via
                    label = ui("dod_via_plan_cmd", cmd=found)
        else:
            found, status = match_test(evidence, index)
            label = f"teszt: `{found}`" if found else ui("dod_w_no_test", evidence=evidence)
            if not found:
                via = plan_tests_for(dod_id, plan_text, index, project_root)
                if via:
                    status = "PASS"
                    for _fn, state in via:
                        status = _worse(status, state)
                    label = ui("dod_via_plan", tests=", ".join(f"`{fn}`" for fn, _ in via))
                elif looks_descriptive(evidence):
                    manual.append(dod_id)
                    print(ui("dod_row_descriptive", dod_id=dod_id, evidence=evidence))
                    continue
        if status == "PASS":
            ok_ids.append(dod_id)
            print(f"| {dod_id} | ✓ | {label} |")
        elif status == "SKIP":
            # SK1 — a némán kihagyott teszt NEM bizonyíték. Nem ✗ (a teszt nem
            # bukott), de nem is ✓: a pont bizonyíték NÉLKÜL marad, kézi ítéletre.
            manual.append(dod_id)
            print(ui("dod_row_skipped", dod_id=dod_id, label=label))
        else:
            failed.append(dod_id)
            print(f"| {dod_id} | ✗ | {label} |")

    if manual:
        # Kitöltendő sablon a `?` pontokhoz: a kézi ítélet is bizonyítékot és
        # felelőst kap, nem csak egy emlékezetből adott ✓-t.
        print()
        print(ui("dod_manual_template"))
        print(ui("dod_manual_head"))
        print("|---|---|---|---|")
        for dod_id in manual:
            print(ui("dod_row_template", dod_id=dod_id))
        print()

    if args.apply and ok_ids:
        lines = text.splitlines()
        changed = 0
        for dod_id, checked, idx, _ev in items:
            if dod_id in ok_ids and not checked:
                lines[idx] = DOD_LINE_RE.sub(
                    lambda m: m.group("prefix") + "x" + m.group("mid") + m.group("id"),
                    lines[idx], count=1)
                changed += 1
        if changed:
            with open(spec, "w", encoding="utf-8", newline="\n") as fh:
                fh.write("\n".join(lines) + ("\n" if text.endswith("\n") else ""))
            print(ui("dod_ticked", changed=changed))

    print(ui("dod_summary", v1=len(ok_ids), v2=len(failed), v3=len(manual)))
    if failed:
        print(ui("dod_verdict_fail") + " ".join(failed))
        return 1
    if manual:
        print(ui("dod_verdict_manual") + " ".join(manual)
              + ui("dod_manual_note"))
        return 3
    print(ui("dod_verdict_pass"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
