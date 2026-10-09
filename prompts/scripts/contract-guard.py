#!/usr/bin/env python3
"""VD3a szerződés-integritás kapu — determinisztikusan, LLM nélkül (07-validate).

Miért kell: a fixer visszatérése után az orchestrátornak ellenőriznie kell,
hogy a javítás a KÓDOT igazította-e a szerződéshez (teszt / DoD / review-finding),
és nem fordítva. Ma ehhez minden iterációban be kell olvasnia a teljes `git diff`-et
— ez a hurok egyik legdrágább, ugyanakkor nagyrészt gépi lépése.

Mit néz:
  1. **Érintett-e védett útvonal:** tesztfájlok/mappák, `spec.md`, a körök
     review-jai (`test-report/<mappa>/round-NN/code-review.md`) és a tesztek
     átnézései (`round-NN/test-review.md`), Sonar-/lint-konfig.
  2. **Klasszikus csalás-minták a HOZZÁADOTT sorokban:** `.skip(`, `xit(`,
     `xdescribe(`, `@pytest.mark.skip`, `pytest.skip(`, `@Disabled`, `@Ignore`,
     `t.Skip(`, `NOSONAR`, `eslint-disable`, `@ts-ignore`, `@ts-expect-error`,
     `// nosonar`, `#pragma warning disable`.
  3. **Eltávolított assertionök:** törölt sorok, amelyek `expect(` / `assert` /
     `Assert.` / `should.` mintát tartalmaznak (assertion-gyengítés jele).
  4. **Elnémított review-tétel:** a kör review-jának minden `MF-NN` azonosítója
     (és a tesztek átnézésének minden `TMF-NN` azonosítója) szerepel-e a
     validálási riport ugyanazon körének „Megállapítások" táblájában (egy
     `Must fix` tétel nem tűnhet el javítás nélkül), és nem törölt-e a fixer
     ilyen sort egy review-jelentésből — a fixer nem zárhat le tételt magától.
  5. **Tartalmi változás a jóváhagyott spec-ben és tervben — szerkezeti
     összevetéssel.** A `spec.md` és a `plan.md` írása a javító körben megengedett,
     de csak MECHANIKUS változás (elírás, kereszthivatkozás, a futtatási tábla egy
     parancs-cellája). A régi (`git show <alap>:…`) és az új állapotot ugyanazok a
     parserek bontják, mint a kapukat (`doc_parsers.py`):
       · a futtatási tábla sorai `Kategória` + `Fázis` szerint párosítva: a
         `Típus`, `Környezet`, `Eredményfájl`, `Formátum` cella és a `Parancs`
         szelektor-tokenjei (`-k`, `--tests`, `--grep`, a tesztfájl útvonala)
         egyezzenek; új vagy eltűnt sor tartalmi változás;
       · a `TS-NN` blokkok azonosító szerint: az `Elvárt eredmény` oszlop egyezzen;
       · a `DoD-NN` sorok: törlés, új sor vagy szövegváltozás (a `[ ]` → `[x]`
         pipálás legitim).
     **Kivétel:** az az azonosító (`DoD-NN`, `TS-NN`, `TC-NN`, `[P-…]`,
     `run-table:<Kategória>/<Fázis>`), amelyet egy `jóváhagyva` / `bedolgozva`
     állapotú drift-fájl tételesen megnevez — az jóváhagyott tartalmi változás.
     A tartalmi változás nem `SUSPECT`-ként áll vissza a hurokba, hanem jelzi:
     a javítás nem mechanikus → visszaállítás, és a drift útja jön.
  6. **Quick-flow:** a `spec-plan.md` írása drift nélkül megengedett; a
     validálási kategória-lista szűkülése (egy kategória csendes kivétele) viszont
     gyengítés → `SUSPECT`, amíg a felhasználó ki nem mondja, hogy szándékos.

Kimenet: egy `VERDICT:` sor + a találatok fájl:sor szinten.
  VERDICT: CLEAN    → egyetlen védett útvonal sem változott → az orchestrátor
                      EL SEM OLVASSA a diffet, mehet az újra-validálás
  VERDICT: REVIEW   → védett útvonal változott, de csalás-mintát nem találtam
                      → az orchestrátor nézze át a felsorolt hunkokat
  VERDICT: SUSPECT  → csalás-mintát találtam → STOP: visszaállítás
                      (`git checkout --`), és a hurok megáll (nem javítható
                      eset: a javítás a tesztelt szerződést gyengítené)

Tesztet a javítás írhat (új tesztet, egy hibás teszt javítását) — ez REVIEW,
nem SUSPECT; gyengíteni nem: kihagyás, törlés, assertion-lazítás = SUSPECT.

Kilépő kód: 0 = CLEAN
            1 = REVIEW vagy SUSPECT (a `VERDICT:` sor mondja meg, melyik)
            2 = használati hiba (nincs git / nem létező ciklusmappa)

A tesztútvonalakat a `conventions.md` `## Teszt struktúra` szekciójából próbálja
kiolvasni; ami onnan nem jön, azt beépített heurisztika pótolja (`test/`,
`tests/`, `spec/`, `__tests__/`, `*.test.*`, `*.spec.*`, `*_test.py`, `*Test.java`).
Extra útvonalat a `--test-path` / `--config-path` kapcsolóval adhatsz meg.
"""
import argparse
import os
import re
import shlex
import subprocess
import sys
from pathlib import Path

from doc_parsers import (approved_drift_ids, dod_rows, parse_matrix, parse_ts_blocks,
                         ts_expected_results)
from lang_keys import fld, sec
import round_report as rr

CHEAT_PATTERNS = [
    (r"\.skip\s*\(", "teszt kihagyása (.skip)"),
    (r"\bxit\s*\(|\bxdescribe\s*\(|\bfit\s*\(\s*$", "kihagyott/kizárt teszt (xit/xdescribe)"),
    (r"@pytest\.mark\.skip|pytest\.skip\s*\(", "pytest skip"),
    (r"@Disabled|@Ignore\b", "JUnit/TestNG kikapcsolt teszt"),
    (r"\bt\.Skip\s*\(", "Go teszt skip"),
    (r"NOSONAR|//\s*nosonar", "Sonar-szabály elnémítása"),
    (r"eslint-disable", "ESLint szabály kikapcsolása"),
    (r"@ts-ignore|@ts-expect-error", "TypeScript hibaelnyomás"),
    (r"#pragma warning disable", "fordítói figyelmeztetés elnyomása"),
    (r"\.only\s*\(", "teszt-készlet szűkítése (.only)"),
]
ASSERTION_RE = re.compile(r"\bexpect\s*\(|\bassert\b|Assert\.|should\.|\.should\b|EXPECT_")
TEST_PATH_HINTS = ["test/", "tests/", "spec/", "specs/__tests__/", "__tests__/", "e2e/", "it/"]
TEST_FILE_RE = re.compile(r"(\.test\.|\.spec\.|_test\.py$|_test\.go$|Test\.java$|Tests?\.cs$|test_.*\.py$)")
CONFIG_HINTS = ["sonar-project.properties", "sonar-project.js", ".eslintrc", "eslint.config",
                "ruff.toml", ".flake8", "pyproject.toml", "tslint.json", "checkstyle.xml",
                "sonar.properties", ".sonarcloud.properties"]


def git(args, cwd=None):
    try:
        out = subprocess.run(["git"] + args, cwd=cwd, capture_output=True, text=True,
                             encoding='utf-8', errors='replace', check=False)
    except FileNotFoundError:
        return None
    if out.returncode != 0:
        return None
    return out.stdout


def parse_test_paths(conventions):
    """A `## Teszt struktúra` szekcióból backtickes útvonalak kiszedése."""
    text = None
    try:
        text = Path(conventions).read_text(encoding="utf-8")
    except Exception:
        return []
    m = re.search(r"^#+\s*" + re.escape(sec("cv_test_structure")) + r".*$",
                  text, re.MULTILINE | re.IGNORECASE)
    if not m:
        return []
    tail = text[m.end():]
    nxt = re.search(r"^#+\s", tail, re.MULTILINE)
    block = tail[: nxt.start()] if nxt else tail
    paths = re.findall(r"`([^`]+)`", block)
    return [p.strip() for p in paths if "/" in p or p.startswith(".")]


def is_test_file(path, extra_paths):
    low = path.lower()
    if TEST_FILE_RE.search(path):
        return True
    for hint in TEST_PATH_HINTS + [p.lower() for p in extra_paths]:
        h = hint.lower().strip("/")
        if h and (low.startswith(h + "/") or f"/{h}/" in low):
            return True
    return False


def classify(path, cycle_rel, extra_tests, extra_configs):
    # A ciklus `spec.md`-je, `plan.md`-je és `spec-plan.md`-je a szerkezeti összevetés
    # (5–6.) tárgya: a mechanikus írás nem „védett útvonal”-érintés.
    if cycle_rel in path and path.endswith(("/spec.md", "/plan.md", "/spec-plan.md")):
        return None
    if path.endswith(rr.REVIEW_FILE):
        return "code-review.md (a kör review-ja)"
    if path.endswith(rr.TEST_REVIEW_FILE) and "/test-report/" in path:
        return "test-review.md (a tesztek átnézése)"
    for hint in CONFIG_HINTS + extra_configs:
        if path.endswith(hint) or hint in path:
            return "Sonar/lint konfiguráció"
    if is_test_file(path, extra_tests):
        return "tesztfájl"
    return None


MF_RE = r"\bT?MF-\d+\b"          # a review `MF-NN` és a tesztek átnézésének `TMF-NN` tétele


# ── 5–6. szerkezeti összevetés ──────────────────────────────────────────────
SELECTOR_FLAGS = {"-k", "--tests", "--test", "--grep", "-g", "-t", "--testNamePattern",
                  "--spec", "-m", "--project"}
SELECTOR_PREFIXES = ("--tests=", "--test=", "--grep=", "-Dtest=", "--testNamePattern=",
                     "--spec=", "-k=")
TEST_PATH_TOKEN_RE = re.compile(r"(?:^|/)(?:tests?|spec|specs|e2e|__tests__|it)(?:/|$)|"
                                r"(\.test\.|\.spec\.|_test\.py$|_test\.go$|Test\.java$|"
                                r"IT\.java$|test_[^/]*\.py$)")


def selector_tokens(command):
    """A parancs szelektor-tokenjei: a szűrő-kapcsolók értékei és a tesztfájl-útvonalak."""
    try:
        tokens = shlex.split(command or "")
    except ValueError:
        tokens = (command or "").split()
    out, take = set(), False
    for tok in tokens:
        if take:
            out.add(tok)
            take = False
            continue
        if tok in SELECTOR_FLAGS:
            take = True
        elif tok.startswith(SELECTOR_PREFIXES):
            out.add(tok)
        elif TEST_PATH_TOKEN_RE.search(tok):
            out.add(tok)
    return out


def _phase_key(value):
    return re.sub(r"\s+", "", (value or "").lower())


def run_table_key(row):
    return f"run-table:{row['kategoria']}/{_phase_key(row['fazis'])}"


VALID_PHASE_WORDS = {"implement", "validate", "dev-test", "—", "-", "–", ""}


def _phase_is_valid(value):
    return all(p in VALID_PHASE_WORDS for p in re.split(r"[,;/+ ]+", (value or "").lower()))


def _pair_typo_rows(old, new):
    """Egy ismeretlen (elírt) `Fázis`-értékű régi sor és ugyanannak a kategóriának
    egyetlen új sora egy sornak számít: az elírás javítása mechanikus (a futtató az
    ismeretlen értéket el sem fogadja, `exit 3`)."""
    for ok in [k for k in old if k not in new and not _phase_is_valid(old[k]["fazis"])]:
        cat = old[ok]["kategoria"]
        cands = [nk for nk in new if nk not in old and new[nk]["kategoria"] == cat]
        if len(cands) == 1:
            new[ok] = new.pop(cands[0])
    return old, new


def compare_run_table(old_text, new_text):
    """[(azonosító, leírás)] a futtatási tábla tartalmi változásaira."""
    old = {run_table_key(r): r for r in parse_matrix(old_text)}
    new = {run_table_key(r): r for r in parse_matrix(new_text)}
    old, new = _pair_typo_rows(old, new)
    out = []
    for key in old.keys() - new.keys():
        out.append((key, "a sor eltűnt (vagy a `Kategória` / `Fázis` cellája változott)"))
    for key in new.keys() - old.keys():
        out.append((key, "új sor"))
    for key in old.keys() & new.keys():
        a, b = old[key], new[key]
        for col, label in (("tipus", "Típus"), ("kornyezet", fld("f_environment")),
                           ("eredmeny", "Eredményfájl"), ("formatum", "Formátum")):
            if (a[col] or "").strip().lower() != (b[col] or "").strip().lower():
                out.append((key, f"`{label}`: `{a[col]}` → `{b[col]}`"))
        sa, sb = selector_tokens(a["parancs"]), selector_tokens(b["parancs"])
        if sa != sb:
            out.append((key, f"a `Parancs` szelektora változott: {sorted(sa)} → {sorted(sb)}"))
    return sorted(out)


def compare_scenarios(old_text, new_text):
    old = {b["id"]: b for b in parse_ts_blocks(old_text)}
    new = {b["id"]: b for b in parse_ts_blocks(new_text)}
    out = []
    for key in old.keys() - new.keys():
        out.append((key, "a forgatókönyv eltűnt"))
    for key in new.keys() - old.keys():
        out.append((key, "új forgatókönyv"))
    for key in old.keys() & new.keys():
        if ts_expected_results(old[key]) != ts_expected_results(new[key]):
            out.append((key, f"az `{fld('f_expected_result')}` oszlop változott"))
    return sorted(out)


def compare_dod_rows(old_text, new_text):
    old, new = dod_rows(old_text), dod_rows(new_text)
    out = []
    for key in old.keys() - new.keys():
        out.append((key, f"TÖRÖLVE: {old[key][:100]}"))
    for key in new.keys() - old.keys():
        out.append((key, f"ÚJ: {new[key][:100]}"))
    for key in old.keys() & new.keys():
        if old[key] != new[key]:
            out.append((key, f"ÁTÍRVA: {old[key][:60]} → {new[key][:60]}"))
    return sorted(out)


def _validation_categories(text, key="f_validation_categories"):
    m = re.search(r"\*\*" + re.escape(fld(key)) + r":\*\*[ \t]*(.*)$",
                  text or "", re.MULTILINE)
    if not m:
        return None
    raw = re.split(r"\s+·\s+|\*\*", m.group(1))[0].strip().strip("`")
    return {c.strip().strip("`*").lower() for c in raw.split(",") if c.strip()}


def _rel(path, repo):
    return Path(os.path.relpath(Path(path).resolve(), Path(repo).resolve())).as_posix()


def structural_changes(cycle, repo, base):
    """(nem megnevezett tartalmi változások, megnevezett (drift) változások, quick-flow
    gyengítés, quick-flow változás-jelzés) — [(fájl, azonosító, leírás)]."""
    named_ids = approved_drift_ids(cycle)
    content, named, weakening, notices = [], [], [], []
    checks = (("spec.md", compare_dod_rows), ("plan.md", compare_run_table),
              ("plan.md", compare_scenarios))
    for name, fn in checks:
        path = cycle / name
        if not path.is_file():
            continue
        old = git(["show", f"{base}:{_rel(path, repo)}"], cwd=repo)
        if old is None:
            continue
        new = path.read_text(encoding="utf-8")
        for ident, what in fn(old, new):
            bare = ident.replace(" ", "")
            hit = ident in named_ids or bare in {i.replace(" ", "") for i in named_ids}
            (named if hit else content).append((name, ident, what))
    qf = cycle / "spec-plan.md"
    if qf.is_file():
        old = git(["show", f"{base}:{_rel(qf, repo)}"], cwd=repo)
        if old is not None:
            before, after = _validation_categories(old), _validation_categories(qf.read_text(encoding="utf-8"))
            if before and after is not None and before - after:
                weakening.append(("spec-plan.md", fld("f_validation_categories"),
                                  "kikerült: " + ", ".join(sorted(before - after))))
            # A dev-teszt kategóriáinak változása (pl. a ciklusvégen pótolt mező) nem
            # gyengítés, de a riportban látszania kell — a terv itt drift nélkül változik.
            key = "f_dev_test_categories"
            before, after = _validation_categories(old, key), _validation_categories(qf.read_text(encoding="utf-8"), key)
            if before != after:
                fmt = lambda v: "(nincs mező)" if v is None else (", ".join(sorted(v)) or "(üres)")
                notices.append(("spec-plan.md", fld(key), f"{fmt(before)} → {fmt(after)}"))
    return content, named, weakening, notices


def check_findings_table(cycle, base):
    """4. ellenőrzés, a tábla oldala: az utolsó lezárt kör review-jának `MF-NN`
    azonosítói ↔ ugyanannak a körnek a „Megállapítások" táblája.

    Visszaad: (a kör száma, a táblából hiányzó azonosítók) — vagy None, ha nincs
    mit összevetni (nincs riport, nincs lezárt kör, vagy a körnek nincs review-ja)."""
    text = None
    try:
        text = rr.report_path(cycle, base).read_text(encoding="utf-8")
    except Exception:
        return None
    closed = rr.closed_rounds(text)
    if not closed:
        return None
    last = closed[-1]
    ids = []
    for path, finder in ((rr.review_path(cycle, last["num"], base), rr.review_all_mf_ids),
                         (rr.test_review_path(cycle, last["num"], base),
                          rr.test_review_must_fix_ids)):
        try:
            ids += finder(path.read_text(encoding="utf-8"))
        except Exception:
            continue
    in_table = {row["id"] for row in rr.findings(last["block"])}
    missing = [i for i in ids if i not in in_table]
    return last["num"], missing


def _plan_touched(diff, cycle_rel):
    return any(l.startswith("+++ b/" + cycle_rel) and l.endswith(("spec.md", "plan.md"))
               for l in diff.splitlines())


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
    parser = argparse.ArgumentParser(description="VD3a szerződés-integritás kapu.")
    parser.add_argument("cycle_dir", help="a ciklus mappája (specs/cycle-NN-<name>)")
    parser.add_argument("--conventions", default="conventions.md")
    parser.add_argument("--base", default=None,
                        help="összehasonlítási alap (alap: a munkafa a HEAD-hez képest)")
    parser.add_argument("--test-path", action="append", default=[])
    parser.add_argument("--config-path", action="append", default=[])
    parser.add_argument("--repo", default=".")
    parser.add_argument("--round-base", default=rr.DEFAULT_BASE,
                        help="a kör-mappák helye a test-report/ alatt (alap: validate)")
    args = parser.parse_args()

    cycle = Path(args.cycle_dir)
    if not cycle.is_dir():
        print(f"HIBA: nincs ilyen ciklusmappa: {cycle}", file=sys.stderr)
        return 2
    if git(["rev-parse", "--git-dir"], cwd=args.repo) is None:
        print("HIBA: nem git repó (vagy nincs git) — a VD3a kapu nem futtatható.", file=sys.stderr)
        return 2

    diff_args = ["diff", "--unified=0"]
    if args.base:
        diff_args.append(args.base)
    else:
        diff_args.append("HEAD")
    diff = git(diff_args, cwd=args.repo)
    if diff is None:
        diff = git(["diff", "--unified=0"], cwd=args.repo) or ""

    extra_tests = parse_test_paths(args.conventions) + args.test_path
    cycle_rel = cycle.as_posix()

    current = None
    kind = None
    touched = {}
    suspects = []
    removed_asserts = {}
    removed_findings = []
    added_findings = set()

    for line in diff.splitlines():
        if line.startswith("+++ b/"):
            current = line[6:].strip()
            kind = classify(current, cycle_rel, extra_tests, args.config_path)
            if kind:
                touched.setdefault(current, kind)
            continue
        if not current or not kind:
            continue
        if line.startswith("+") and not line.startswith("+++"):
            body = line[1:]
            if current.endswith((rr.REVIEW_FILE, rr.TEST_REVIEW_FILE)):
                for mf in re.findall(MF_RE, body):
                    added_findings.add((current, mf))
            for pat, label in CHEAT_PATTERNS:
                if re.search(pat, body):
                    suspects.append((current, label, body.strip()[:120]))
        elif line.startswith("-") and not line.startswith("---"):
            body = line[1:]
            if ASSERTION_RE.search(body):
                removed_asserts[current] = removed_asserts.get(current, 0) + 1
            if current.endswith((rr.REVIEW_FILE, rr.TEST_REVIEW_FILE)) and re.search(MF_RE, body):
                removed_findings.append((current, body.strip()[:120]))

    content, named, weakening, notices = structural_changes(cycle, args.repo, args.base or "HEAD")
    # egy sor átírása (ugyanaz az azonosító újra megjelenik) még nem eltüntetés
    removed_findings = [(p, b) for p, b in removed_findings
                        if not all((p, mf) in added_findings for mf in re.findall(MF_RE, b))]
    table = check_findings_table(cycle, args.round_base)
    vanished = table[1] if table else []

    print(f"VD3a szerződés-integritás kapu — {cycle}")
    if vanished:
        print(f"  ✗ ELTŰNT REVIEW-TÉTEL — a {table[0]}. kör review-jának "
              f"{', '.join(vanished)} azonosítója nincs a kör „{sec('round_findings')}” "
              "táblájában (egy Must fix tétel nem tűnhet el javítás nélkül)")
        print("VERDICT: SUSPECT")
        print("Teendő: a tételt vedd vissza a kör táblájába (`round-log.py`); ha a javító "
              "ágens tüntette el, állítsd vissza a javítását, és a hurok megáll "
              "(nem javítható eset).")
        return 1
    for name, ident, what in named:
        print(f"  · jóváhagyott drift által megnevezett változás — {name} `{ident}`: {what}")
    for name, ident, what in notices:
        print(f"  · a dev-teszt kategóriái változtak — {name} `{ident}`: {what}")
    if content:
        print("  ✗ TARTALMI VÁLTOZÁS a jóváhagyott dokumentumban — a javítás nem mechanikus:")
        for name, ident, what in content:
            print(f"      {name} `{ident}`: {what}")
        print("VERDICT: SUSPECT")
        print("Teendő: a tartalmi változást állítsd vissza (`git checkout -- <fájl>`, majd a "
              "mechanikus rész újra) — a tartalmi változás útja a drift: a felhasználó "
              "jóváhagyásával, sorszámozva. Ami mechanikus (elírás, kereszthivatkozás, egy "
              "parancs-cella), az maradhat.")
        return 1
    for name, ident, what in weakening:
        print(f"  ✗ GYENGÍTÉS — {name} `{ident}`: {what}")
    if weakening:
        print("VERDICT: SUSPECT")
        print("Teendő: a kategória csendes kivétele a validálás gyengítése — állítsd vissza; "
              "ha szándékos, a felhasználó egy mondata kell hozzá (a riportban rögzítve).")
        return 1
    if not touched:
        print("  ✓ egyetlen védett útvonal sem változott"
              + (" (a terv / spec változása mechanikus)" if named or _plan_touched(diff, cycle_rel) else ""))
        print("VERDICT: CLEAN")
        return 0

    print("  Érintett védett útvonalak:")
    for path, k in sorted(touched.items()):
        print(f"    · {path}  [{k}]")

    for path, label, body in suspects:
        print(f"  ✗ CSALÁS-MINTA — {path}: {label}\n      + {body}")
    for path, count in removed_asserts.items():
        print(f"  ✗ ELTÁVOLÍTOTT ASSERTION — {path}: {count} sor")
    for path, body in removed_findings:
        print(f"  ✗ ELNÉMÍTOTT FINDING — {path}\n      - {body}")
    if suspects or removed_asserts or removed_findings:
        print("VERDICT: SUSPECT")
        print("Teendő: `git checkout -- <fájl>` visszaállítás, és a hurok megáll "
              "(nem javítható eset: a javítás a tesztelt szerződést gyengítené) — "
              "ne indíts újabb javítást ugyanarra az itemre.")
        return 1

    print("  · csalás-mintát nem találtam — nézd át a fenti fájlok diffjét "
          "(legitim lehet: új teszt a hibához, egy hibás teszt javítása, DoD-pipálás, "
          "MF-NN pótlás — a tesztváltozást a tesztek átnézése is ellenőrzi)")
    print("VERDICT: REVIEW")
    return 1


if __name__ == "__main__":
    sys.exit(main())
