#!/usr/bin/env python3
"""Teszt-futtató a plan.md gépi táblájából — a nyers teszt-log soha nem kerül
LLM-kontextusba (07-validate, TR1/TR2).

Miért kell: ma a `test-runner` subagent minden körben újraolvassa a `plan.md`-t
(több száz sor) ÉS a nyers teszt-kimenetet (E2E-nél tíz-százezres nagyságrend),
hogy a végén egyetlen `X passed / Y failed / Z skipped` sort adjon vissza.
A futtatás és a számlálás gépi munka: ez a szkript elvégzi, és 10-20 sorban
válaszol. A bizonyíték (JUnit XML, HTML-riport) a kör-mappába kerül.

A parancsok forrása a `plan.md` `## Tesztelési stratégia` szekciójában lévő
**gépi futtatási tábla** — a leírás megmarad embernek, ez a szkriptnek:

  ### Gépi futtatási tábla (run-tests.py)

  | Kategória | Típus | Előfeltétel | Parancs | Eredményfájl | Formátum | Takarítás | Környezet |
  |---|---|---|---|---|---|---|---|
  | unit | gyors | — | `npm test -- --run --reporter=junit --outputFile=junit.xml` | `junit.xml` | junit | — | lokális |
  | e2e  | nehéz | `curl -fsS https://app.remote.example/health` | `npx playwright test --reporter=junit` | `results.xml` | junit | `docker compose ... down -v` | remote |

  · **Környezet:** hol fut a kategória (`lokális` vagy `remote` — a
    szabad szöveg megmarad, de az ajánlott címke a `remote`). A
    szkript naplózza a `results.json`-ba és a kimenetbe — így a bizonyítékból
    utólag is látszik, HOL volt zöld —, és megáll (exit 4), ha egy nem-lokális
    kategória lokális célra mutat. Régi, 7 oszlopos tábla változatlanul fut.

  · **Típus:** `gyors` (unit/integration/typecheck — könnyű körben is fut) vagy
    `nehéz` (E2E/regresszió — csak teljes körben, VD10).
  · **Fázis (PH1, 9. oszlop):** `implement` · `validate` · `dev-test`,
    vesszős felsorolásban. Megmondja, MELYIK FÁZIS futtatja a kategóriát: a 06
    `--phase implement`-tel, a 07 `--phase validate`-tel hívja a szkriptet (a PR
    köre is a `validate` sorokat futtatja), a PR nélküli ciklusvég a deploy után
    `--phase dev-test`-tel. A `dev-test` érték CSAK akkor érvényes, ha a
    `conventions.md` deploy-szekciója ki van töltve (van build és deploy
    parancs); különben `exit 3`, futtatás nélkül — ugyanígy a `--phase dev-test`
    hívás is. A megszűnt `post-merge` érték egy régi
    tábla sorában nem állít meg: a szkript figyelmeztet, az értéket figyelmen
    kívül hagyja, és ha a sornak más fázisa nincs, a sort kihagyja. A `—` a nem fázis-kötött sor
    kimondott jelölése (projekt-szintű tábla). Az üres cella és a `mindkettő`
    LEGACY (`implement` + `validate`, WARN-nal); egy régi, 7-8 oszlopos
    tábla így változatlanul fut. **Az ISMERETLEN érték — például egy elgépelés —
    nem esik vissza semmire: `exit 3`**, a cella értékével, futtatás nélkül.
  · **Előfeltétel / Takarítás:** `;`-vel több parancs is megadható (az idézőjelen
    belüli `;` nem vág). A takarítás akkor is lefut, ha a futtatás elszállt.
  · **Csak parancs:** az `Előfeltétel`, a `Parancs` és a `Takarítás` cellában
    csak shell-parancs állhat; a parancsban álló pipe `\\|` alakban íródik (a
    markdown-tábla különben cellahatárnak venné). A `--lint` ezt minden soron
    ellenőrzi (a közös `doc_parsers.py` szabályai: `G1`–`G7`, `S1`).
  · **Változók:** a cellák `${VAR}` hivatkozásait a szkript a környezetből és a
    `.alespec-secrets/` mappából (`secrets_env.py`) oldja fel; ami egyikben sincs, az a
    futtatás ELŐTT állít meg (exit 4), név szerint.
  · **Eredményfájl:** a repóhoz képest relatív; a szkript a kör-mappába másolja.
  · **Formátum:** `junit` (alap) vagy `text` (a stdout-ból regexszel számol).
  · A `{round}` helyőrző a parancsban és az eredményfájlban a kör-mappára cserélődik.

Mit ad vissza: kategóriánként a **ténylegesen kiadott parancs** és a
`X passed / Y failed / Z skipped` darabszámok + a bukott tesztek nevei — pont
az, amit a TR1 bizonyíték-kötelezettség megkövetel, és amit a
`failure-counter.py --failed-item` szó szerint vár. A `--json` a `round-log.py`
és a hurok további lépéseinek gépi bemenete.

APPEND MÓD (`--append`): a validálás egy köre a teszteket két menetre
bontja (gyors → statikus réteg → nehéz, a VD13 rendje). A második teszt-menet
`--append`-del a meglévő `results.json`-hoz fűz — a fájl alakja nem változik, a
`started_at` a legkorábbi marad (TR7), eltérő `cycle`/`table_source`/`commit`/`dirty`
esetén exit 2.

LINT MÓD (`--lint`): a tábla MINDEN sorának statikus ellenőrzése, futtatás
nélkül, a `--phase`/`--type` szűrés előtt — exit 0 tiszta, 1 kötelező javítás
(a `G3`–`G5` heurisztika és az EV7 csak javaslat). A `--require-env` mellett a
be nem állított `${VAR}` is hiba. A `--round-dir` itt nem kell. PS1: ha a
`conventions.md` deploy-szakasza `kész`, a táblában (vagy a projekt-táblában)
`package-smoke` sor kell — a csomag a cél-környezet konfigurációjával a ciklusvégi
deploy előtt is elinduljon —, vagy a szakaszban kimondott kivétel
(`package-smoke: none — <ki, mikor, miért>`; indok nélkül a `--deploy-state` hibája).

DEPLOY-ÁLLAPOT: `--deploy-state` a szakasz állapota, a `Csomag tárolója`, a
`Hiba-diagnosztika` és az utolsó sikeres deploy nyoma (`.alespec-env/deploy.env`
`DEPLOY_LAST_SUCCESS`; hiányzó érték = a lánc még nem futott, nem hiba), a
`Telepítési fájlok` mintái, a `Próba-telepítés` módja és a `.alespec-hooks/sandbox.sh`
állapota (kitöltve · váz · hiányzik) — `kész` deploy mellett a két mező hiánya, és
`homokozó` / `helyi klaszter` módnál a váz-hook `exit 2`;
`--deploy-success <verzió>` ezt a nyomot írja; `--deploy-failure <mappa>` a bukás-ág
gépi része: előbb a diagnosztika (`diagnostics.log`), utána a visszaállítás.

KÓDÁLLAPOT: a `results.json` rögzíti, MILYEN KÓDON futott a kör — `commit`
(a `git rev-parse HEAD` a kör indításakor) és `dirty` (`true`, ha egy KÖVETETT fájlon
commitolatlan változás volt: `git status --porcelain --untracked-files=no`). Az
untracked fájlok szándékosan kimaradnak: a kör saját riportjai, a build- és a
Sonar-kimenet különben a második menettől mindent `dirty`-vé tennének. No-VCS
projektben (vagy ha a `git` nem érhető el) mindkettő `null`. Kapu nem ítél belőle —
audit-nyom; a cikluson kívüli futás (`"cycle": null`) ugyanígy rögzíti.

Kilépő kód: 0 = minden futtatott kategória zöld
            1 = legalább egy kategória bukott (vagy 0 tesztet futtatott — TR2)
            2 = használati hiba: nincs gépi tábla a planban, vagy a megadott
                kategória nem szerepel benne → **ilyenkor a hívó a `test-runner`
                subagentre esik vissza**, és jelzi a 03-nak a hiányzó táblát
            4 = KÖRNYEZET-hiba: egy nem-lokálisnak deklarált kategória
                lokális célra mutat (EV5) → **NEM szabad futtatni**: a zöld
                eredmény ilyenkor nem a telepített komponensről szólna; vagy egy
                cella `${VAR}` hivatkozása sehol nincs beállítva (semmi nem futott)
            3 = a tábla CELLA-hibás: a behelyettesítés dupla útvonal-prefixet
                ad (`test-report/test-report/…` vagy `test-report/specs/…`,
                TR5/c), vagy egy `Fázis` cella ismeretlen értéket hordoz
                → **NEM szabad futtatni és NEM szabad subagentre visszaesni**, a
                `plan.md` táblája javítandó

HELYŐRZŐK a táblában (TR5/c) — kettő van, két különböző bázissal:

  {round} → a repó gyökeréhez relatív TELJES kör-mappa
            (`specs/cycle-NN-<name>/test-report/validate/round-02`)
  {phase} → a `test-report/`-hoz relatív FÁZIS-mappa (`validate/round-02`) —
            ezt várják a projekt riport-parancsai `REPORT_PHASE_DIR` /
            `<phase-dir>` néven

A kettő összekeverése (`…/test-report/{round}`) rekurzív riport-fát épít; a
szkript ezt a futtatás ELŐTT megfogja és exit 3-mal megáll.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

from lang_keys import fld, sec, st

# A tábla bontása, a cellák `;`-darabolása és a lint a közös parser-modulban él:
# a kapu (`analyze-gate-check.py`) és ez a futtató UGYANAZT a cellát látja.
from doc_parsers import (EMPTY, MUST, SANDBOX_HOOK, builds_deployer, cell_variables, deploy_state,
                         sandbox_hook_state,
                         format_finding, is_empty, lint_run_table, parse_matrix,
                         split_commands, unresolved_variables)
from secrets_env import load_secrets


PHASE_ALIASES = {
    "implement": "implement", "implementáció": "implement", "implementacio": "implement",
    "06": "implement",
    "validate": "validate", "validálás": "validate", "validalas": "validate", "07": "validate",
    "dev-test": "dev-test", "dev_test": "dev-test", "devtest": "dev-test",
}
# A `—` (nem fázis-kötött) sor minden fázisra illeszkedik — a dev-tesztre is: a
# quick-flow ciklus dev-tesztje a projekt-szintű táblából fut, kategória-szűrővel.
ALL_PHASES = {"implement", "validate", "dev-test"}
# A MEGSZŰNT `post-merge` érték: a PR köre a `validate` sorokat futtatja, a PR
# nélküli ágon nincs merge előtti tesztkör. Egy futó projekt régi táblája ne
# törjön el (nem `exit 3`): WARN, az érték kiesik, a csak így jelölt sor kimarad.
RETIRED_PHASE_WORDS = {"post-merge", "post_merge", "postmerge"}
_RETIRED_PHASE_CELLS = set()

# LEGACY értékek (PH1): az üres cella és a `mindkettő`/`both`
# a régi séma szerint `implement + validate`-et jelentett. Olvasáskor ezt még
# elfogadjuk — de WARN-nal, mert egy futó ciklus közepén nem buktatunk el
# valamit, ami a régi szabály szerint helyes volt. ÍRÁSKOR (a `03b` lezáró
# kapuja, `analyze-gate-check.py --plan-only`) viszont már tiltott: így a WARN
# lejáró, nem örök.
PHASE_LEGACY_WORDS = {"", "mindkettő", "mindketto", "both", "mind", "all"}
# KIMONDOTT jelölés (nem legacy): „nem fázis-kötött". A `conventions.md`
# projekt-szintű táblájának minden sora ilyen — a cikluson kívüli futásnak
# nincs fázisa —, ezért a fázis-szűrő nem tüntetheti el.
PHASE_ANY_WORDS = {"—", "-", "–", "n/a", "na"}

_LEGACY_PHASE_CELLS = set()
# Az ISMERETLEN `Fázis` értékek: ezek nem esnek vissza a legacy
# jelentésre — egy maradvány dev-teszt cella vagy egy elgépelés különben
# csendben a `07`-be tenne egy kategóriát. A `main` futtatás előtt megáll.
_UNKNOWN_PHASE_CELLS = set()


def row_phases(row):
    """A sor FÁZIS cellája → a fázisok halmaza, amelyekben a kategória fut.

    Három érvényes érték: `implement` · `validate` · `dev-test` (ez utóbbi csak
    deploy-szekció mellett — a `main` ellenőrzi), tetszőleges kombinációban, `,` / `/` / `+` elválasztóval. A megszűnt
    `post-merge` érték kiesik (WARN, `_RETIRED_PHASE_CELLS`).
    A `—` a „nem fázis-kötött" KIMONDOTT jelölése (a projekt-szintű tábla),
    az üres cella és a `mindkettő`/`both` pedig LEGACY: a régi jelentéssel
    (`implement` + `validate`) fogadjuk el, WARN-nal. Minden más
    érték ISMERETLEN: a sor üres halmazt kap, és a cella az
    `_UNKNOWN_PHASE_CELLS`-be kerül."""
    raw = (row.get("fazis") or "").strip().lower()
    if raw in PHASE_ANY_WORDS:
        return set(ALL_PHASES)
    if raw in PHASE_LEGACY_WORDS:
        _LEGACY_PHASE_CELLS.add(f'{row.get("kategoria") or "?"}: '
                                f'{"<üres>" if not raw else raw}')
        return {"implement", "validate"}
    out = set()
    unknown = []
    for part in re.split(r"[,;/+ ]+", raw):
        if not part:
            continue
        mapped = PHASE_ALIASES.get(part)
        if mapped:
            out.add(mapped)
        elif part in RETIRED_PHASE_WORDS:
            _RETIRED_PHASE_CELLS.add(f'{row.get("kategoria") or "?"}: `{raw}`')
        else:
            unknown.append(part)
    if unknown:
        _UNKNOWN_PHASE_CELLS.add(f'{row.get("kategoria") or "?"}: `{raw}` '
                                 f'(ismeretlen: {", ".join(unknown)})')
        return set()
    return out


def warn_retired_phases():
    """Egyszeri WARN a megszűnt `post-merge` értékről."""
    if not _RETIRED_PHASE_CELLS:
        return
    print("WARN (PH1): a `post-merge` `Fázis`-érték megszűnt — a PR köre a `validate` "
          "sorokat futtatja. Az értéket figyelmen kívül hagyom, és a csak `post-merge`-ként "
          "jelölt sor kimarad. Érintett sorok: " + "; ".join(sorted(_RETIRED_PHASE_CELLS))
          + ". A plan-ben írd át a cellát (`validate`, ha a sornak a validálásban a helye).",
          file=sys.stderr)


def warn_legacy_phases():
    """Egyszeri WARN a legacy `Fázis` cellákról."""
    if not _LEGACY_PHASE_CELLS:
        return
    print("WARN (PH1): legacy `Fázis` cella a táblában — a régi jelentéssel "
          "(`implement` + `validate`) futtatom: "
          + "; ".join(sorted(_LEGACY_PHASE_CELLS))
          + ". Új plan-ben az érték KÖTELEZŐ és explicit "
            "(`implement` / `validate` / `dev-test`, vesszős felsorolásban) — "
            "a `03b` lezáró kapuja már nem engedi át az üres cellát.", file=sys.stderr)


# A build-eszköz jelzése, hogy a teszt-task nem futott, hanem a gyorsítótárból jött
# (Gradle: `> Task :test UP-TO-DATE` / `FROM-CACHE`).
CACHE_RE = re.compile(r"^>?\s*Task\s+\S*test\S*\s+(UP-TO-DATE|FROM-CACHE)\s*$", re.MULTILINE | re.IGNORECASE)


def deploy_command(conventions_path):
    """A `conventions.md` deploy-szakaszának parancsa, ha az állapota `kész`; különben None.

    A `dev-test` fázis CSAK e mellett fut: `under construction` vagy `nincs` deploy
    mellett nincs mire futtatni a dev-tesztet. Az olvasás a közös `deploy_state`-é."""
    try:
        text = Path(conventions_path).read_text(encoding="utf-8")
    except OSError:
        return None
    return deploy_state(text)["command"]


def explicit_dev_test_rows(matrix):
    """A sorok, amelyek a `Fázis` cellában KIMONDVA felsorolják a `dev-test`-et
    (a `—` nem fázis-kötött sor nem ilyen)."""
    out = []
    for row in matrix:
        raw = (row.get("fazis") or "").strip().lower()
        if raw not in PHASE_ANY_WORDS and "dev-test" in row_phases(row):
            out.append(row.get("kategoria") or "?")
    return out


def subst(value, round_dir, phase_dir=""):
    """Helyőrző-behelyettesítés (TR5/c) — KÉT helyőrző, két bázissal:

      {round} → a repó gyökeréhez relatív teljes kör-mappa
                (`specs/cycle-NN-<name>/test-report/validate/round-02`)
      {phase} → a `test-report/`-hoz relatív fázis-mappa (`validate/round-02`),
                azaz amit a projekt riport-parancsai `REPORT_PHASE_DIR` /
                `<phase-dir>` néven várnak

    A kettő összekeverése rekurzív `test-report/test-report/…` és
    `test-report/specs/…` fát hoz létre — ezt a `check_placeholder_collision`
    fogja meg, mielőtt bármi lefutna."""
    out = (value or "").replace("{round}", str(round_dir).replace("\\", "/"))
    return out.replace("{phase}", phase_dir)


COLLISION_RE = re.compile(r"test-report/(test-report|specs)/")
LOCAL_HOST_RE = re.compile(r"\b(?:localhost|127\.0\.0\.1|0\.0\.0\.0|\[::1\])\b")
LOCAL_ENV_WORDS = {"lokális", "lokalis", "local", "localhost", "helyi", "—", "-", "n/a", "na"}


def env_is_local(value):
    v = (value or "").strip().lower().strip("`*")
    return (not v) or all(w in LOCAL_ENV_WORDS for w in re.split(r"[,;/+ ]+", v) if w)


def check_environment_mismatch(rows):
    """EV5 futásidejű védőháló — nem-lokális kategória lokális célra mutat.

    Ez az a hibaosztály, ahol MINDEN teszt zöld lesz, miközben a telepített
    komponenst senki nem szólította meg: egy `…:dev-e2e` nevű script configjában
    `baseURL: "http://127.0.0.1:5178"` áll. A név nem bizonyíték, a cím az."""
    bad = []
    for row in rows:
        if env_is_local(row.get("kornyezet")):
            continue
        for field in ("parancs", "elofeltetel"):
            m = LOCAL_HOST_RE.search(row.get(field) or "")
            if m:
                bad.append((row["kategoria"], row["kornyezet"], field, m.group(0)))
    return bad


# ── EV7 — a parancs env-változói nem DEKORÁCIÓK ─────────────────────────────
# Miért kell: egy éles ciklus dev-kategóriájának parancsa `TEST_ENV=dev
# DEV_BASE_URL=…`-t állított. Mindkét változó NULLA találat volt a célprojekt
# `test/` fájában — a kód `TMP_BASE_URL`-t és `RUN_DEV_E2E`-t olvasott. Vagyis a
# „dev" futás bájtra ugyanaz volt, mint a lokális, miközben minden bizonyíték
# (a parancs, a `results.json` `kornyezet` mezője, a napló) devnek látszott.
# Az EV3 a cél-HOSTot méri a parancsban — az ott volt; ami hiányzott, az a
# változó és a KÓD közti kötés.
ENV_ASSIGN_RE = re.compile(r"(?:^|[\s;&|(])([A-Z][A-Z0-9_]{2,})=")
PATH_TOKEN_RE = re.compile(r"[\w.\-/]*[\w\-]/[\w.\-/]*|[\w.\-/]+\.(?:py|ts|tsx|js|mjs|cjs|jsx)")
CODE_SUFFIXES = {".py", ".ts", ".tsx", ".js", ".mjs", ".cjs", ".jsx", ".json",
                 ".yaml", ".yml", ".ini", ".cfg", ".toml"}
MAX_SCANNED_FILES = 400


def _code_candidates(parancs, repo_root):
    """A parancs által futtatott ÚTVONAL-jelöltek, amelyek léteznek is."""
    out = []
    for token in PATH_TOKEN_RE.findall(parancs or ""):
        token = token.strip("`\"'").rstrip("/")
        if not token or token.startswith("-"):
            continue
        path = Path(repo_root) / token
        if path.exists() and path not in out:
            out.append(path)
    return out


def _scan_files(candidates):
    """A jelölt fájlok/könyvtárak olvasandó szöveges állományai."""
    files = []
    for path in candidates:
        if path.is_file():
            if path.suffix.lower() in CODE_SUFFIXES or path.name.startswith(".env"):
                files.append(path)
            continue
        for sub in sorted(path.rglob("*")):
            if not sub.is_file():
                continue
            if sub.suffix.lower() in CODE_SUFFIXES or sub.name.startswith(".env"):
                files.append(sub)
            if len(files) >= MAX_SCANNED_FILES:
                return files
    return files


def check_env_binding(rows, repo_root):
    """EV7 — a NEM-lokális kategóriák parancsában beállított env-változók
    megjelennek-e a futtatott teszt-kódban.

    Visszaad: [(kategória, környezet, [nem kötött változók], típus, hány fájlt néztünk)]
    és külön a KIHAGYOTT sorok listáját (nem tudjuk, mit futtat a parancs)."""
    findings, skipped = [], []
    for row in rows:
        if env_is_local(row.get("kornyezet")):
            continue
        parancs = row.get("parancs") or ""
        variables = list(dict.fromkeys(ENV_ASSIGN_RE.findall(parancs)))
        if not variables:
            continue                # a cél-host kapcsolóban is lehet — azt az EV3 méri
        candidates = _code_candidates(parancs, repo_root)
        files = _scan_files(candidates)
        if not files:
            skipped.append((row["kategoria"], variables))
            continue
        blobs = []
        for path in files:
            try:
                blobs.append(path.read_text(encoding="utf-8", errors="ignore"))
            except OSError:
                continue
        haystack = "\n".join(blobs)
        unbound = [v for v in variables if v not in haystack]
        if unbound:
            findings.append((row["kategoria"], (row.get("kornyezet") or "—").strip(),
                             unbound, row.get("tipus", ""), len(files)))
    return findings, skipped


# ── EV6 (F3) — FORGALMI bizonyíték nem-lokális kategóriánál ─────────────────
# Az EV1–EV5 a CÉLPONTOT védi a futtatás ELŐTT (host a parancsban, elérhetőségi
# probe, localhost-tilalom). A lánc viszont egy lépéssel korábban is elszakad:
# ott nem az volt a kérdés, HOL futott a teszt, hanem hogy FUTOTT-E EGYÁLTALÁN
# forgalom. Egy éles ciklusban a dev E2E tesztek egyetlen dev kérést sem
# indítottak (a teszt-törzsek `assert True` vázak voltak), a kör mappájában mégis
# 50 REST-napló állt — mind korábbi körből örökölt, mind `127.0.0.1`-es.
# Ezért a futtatás UTÁN megnézzük: a körben KELETKEZETT bizonyítékok közt van-e
# olyan, amely a CÉL-HOSTot tartalmazza.
HOST_RE = re.compile(r"https?://([A-Za-z0-9._-]+(?::\d+)?)")
AUDIT_TEXT_SUFFIXES = {".log", ".txt", ".json", ".jsonl", ".ndjson", ".har", ".http", ".md",
                       ".xml", ".yaml", ".yml", ".csv"}


def _load_report_gate_module():
    """A `report-gate-check.py` betöltése modulként (a kötőjeles név miatt importlib).

    A TR3 tábla parse-olója ott él; **szándékosan nem írjuk meg másodszor** —
    egy harmadik táblaalak-értelmezés a két kapu csendes szétcsúszását adná.
    """
    import importlib.util
    path = Path(__file__).resolve().parent / "report-gate-check.py"
    if not path.exists():
        return None
    spec = importlib.util.spec_from_file_location("_report_gate_check", path)
    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    except Exception:
        return None
    return module


def audit_artifacts(conventions_path):
    """A TR3 táblában deklarált artefaktum-útvonalak (kör-mappán belüli relatív alakok).

    Visszatérés: (útvonalak listája, hiba-ok). Ha a `conventions.md` nincs meg vagy
    nincs benne TR3 tábla, `(None, ok)` — az EV6 ilyenkor KIMARAD (nem bukat).
    """
    if not conventions_path or not Path(conventions_path).exists():
        return None, f"nincs {conventions_path or 'conventions.md'}"
    module = _load_report_gate_module()
    if module is None:
        return None, "a report-gate-check.py nem betölthető (a TR3 parse-oló ott él)"
    section = module.extract_section(Path(conventions_path).read_text(encoding="utf-8"))
    if not section:
        return None, "a conventions.md-ben nincs teszt-riportolási (TR3) szekció"
    rows = module.parse_rows(section)
    paths = [r[3] for r in rows if r[3].lower() not in module.EMPTY_VALUES]
    if not paths:
        return None, "a TR3 tábla nem deklarál artefaktumot"
    return paths, None


def target_hosts(row):
    """A kategória cél-hostjai a `Parancs` és az `Előfeltétel` cellából (EV3 mintája)."""
    hosts = set()
    for field in ("parancs", "elofeltetel"):
        for host in HOST_RE.findall(row.get(field) or ""):
            if not LOCAL_HOST_RE.search(host):
                hosts.add(host.split(":")[0])
    return sorted(hosts)


def check_traffic_evidence(rows, round_dir, audit_paths, since):
    """EV6 — a körben keletkezett bizonyíték tartalmazza-e a cél-hostot.

    [(kategória, host, indoklás, erős-e)] a gyanús kategóriákra.

    A cél-host **hiánya önmagában gyenge jel**: sok projekt artefaktuma (Allure
    JSON, JUnit XML, Playwright trace) egyáltalán nem rögzít hostot — egy lezárt,
    rendben lévő ciklus is „hiányzó forgalomnak" tűnne, és egy kapu, ami a jó
    ciklust is bukatja, használhatatlan. Ezért:

      · a cél-host megvan a körben keletkezett audit-fájlban  → rendben;
      · nincs meg, DE a körben keletkezett bizonyíték **lokális** hostot
        tartalmaz (`localhost`, `127.0.0.1`) → **erős** jel: a forgalom máshová
        ment, mint a deklarált környezet → FAIL (ez a `cycle-30` szignatúrája:
        `rest-logs` tele `127.0.0.1:3028`-cal, dev kategóriánál);
      · nincs meg, és host egyáltalán nem szerepel → **javaslat** (BD5 óvatossági
        ág szellemében): az artefaktum nem rögzít hostot, ezt nem bukatjuk meg.

    `audit_paths` `None` (a TR3 tábla nem deklarál audit-artefaktumot) → minden
    találat javaslat.
    """
    problems = []
    for row in rows:
        if env_is_local(row.get("kornyezet")):
            continue
        hosts = target_hosts(row)
        if not hosts:
            continue                     # nincs miből host-ot kinyerni — nem találgatunk
        candidates = []
        for rel in (audit_paths or []):
            target = round_dir / rel
            if target.is_dir():
                candidates += [p for p in target.rglob("*") if p.is_file()]
            elif target.is_file():
                candidates.append(target)
        fresh = [p for p in candidates
                 if since is None or p.stat().st_mtime >= since]
        hit, local_hit = None, None
        for path in fresh:
            if path.suffix.lower() not in AUDIT_TEXT_SUFFIXES:
                continue
            try:
                text = path.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            if any(h in text for h in hosts):
                hit = path
                break
            if local_hit is None and LOCAL_HOST_RE.search(text):
                local_hit = path
        if hit is None:
            if local_hit is not None:
                detail = (f"{len(fresh)} friss audit-fájl a körben; a cél-host egyikben sem "
                          f"szerepel, viszont a(z) `{local_hit.name}` LOKÁLIS címet tartalmaz "
                          "— a forgalom máshová ment")
                strong = True
            else:
                detail = (f"{len(fresh)} friss audit-fájl a körben, egyikben sem szerepel a "
                          "cél-host (és lokális cím sem — lehet, hogy ez az artefaktum nem "
                          "rögzít hostot)")
                strong = False
            problems.append((row["kategoria"], ", ".join(hosts), detail, strong))
    return problems


def check_placeholder_collision(rows, round_dir, phase_dir):
    """Dupla útvonal-prefix a behelyettesített parancsokban (TR5/c) → hibalista.

    Tipikus eset: a plan táblája `…/test-report/{round}`-ot ír, de a `{round}`
    már tartalmazza a `test-report/`-ot is. Ilyenkor `{phase}` a helyes helyőrző."""
    bad = []
    for row in rows:
        for field in ("parancs", "eredmeny", "elofeltetel", "takaritas"):
            text = subst(row.get(field), round_dir, phase_dir)
            if COLLISION_RE.search(text):
                bad.append((row["kategoria"], field, text))
    return bad


# A központi (cikluson kívüli) futás gyökere — NYELVFÜGGETLEN literál. A
# név szándékosan nem `test-results/`: az a `test-report/`-tól egy betűben térne
# el, és az egy-fogalom-egy-útvonal-alak elve pont az ilyen útvonal-összekeverésekből született.
CENTRAL_RUN_ROOT = "test-runs"


def is_central_run(raw):
    """A `--round-dir` a `test-runs/` fa alá mutat-e (KT5/KT6)."""
    parts = [x for x in str(raw).replace("\\", "/").strip("/").split("/") if x and x != "."]
    return bool(parts) and parts[0] == CENTRAL_RUN_ROOT


def cycle_of_round_dir(raw):
    """A `--table-source conventions` futás ciklusa a kör-mappából, vagy None.

    A projekt-szintű tábla két helyről fut: cikluson kívül (`/as-run-tests`, a
    `test-runs/` fába — sosem ciklus-bizonyíték), és a quick-flow ciklus
    validálásában, a ciklus saját körébe (`specs/<ciklus>/test-report/<mappa>/round-NN`).
    Az utóbbinál a ciklus ismerete kell a `{phase}` helyőrzőhöz és a `results.json`
    `cycle` mezőjéhez; ciklus nélkül a fázis-mappa a teljes útvonal lenne."""
    parts = [x for x in str(raw).replace("\\", "/").strip("/").split("/") if x and x != "."]
    if len(parts) >= 3 and parts[0] == "specs" and parts[2] == "test-report":
        return Path(parts[0]) / parts[1]
    return None


def normalize_round_dir(raw, cycle):
    """A kör-mappa háromféle alakját egyre hozza (TR5/c) → (teljes útvonal, fázis-mappa).

    Ugyanannak a fogalomnak három bázisa van a rendszerben, és a leggyakoribb hiba
    a bázisok összekeverése — a másik alak beragasztása rekurzív `test-report/…`
    fát hoz létre. Ezért mind a hármat elfogadjuk:

        specs/cycle-NN-<name>/test-report/validate/round-02   (repó-gyökér bázis)
        test-report/validate/round-02                         (ciklus-mappa bázis)
        validate/round-02                                     (test-report bázis — ez a fázis-mappa)

    A `teljes útvonal` a repó gyökeréhez relatív (ide írunk és ezt kapja a `{round}`),
    a `fázis-mappa` pedig az az alak, amit a projekt riport-parancsai várnak
    (`REPORT_PHASE_DIR` / `<phase-dir>` helyőrző)."""
    parts = [x for x in str(raw).replace("\\", "/").strip("/").split("/") if x and x != "."]
    # KÖZPONTI FUTÁS (KT5): a `test-runs/…` NEM ciklus-relatív, és nincs
    # `test-report/` szintje — a mappa szó szerint az, amit a hívó megadott.
    # A `{phase}` helyőrző itt ugyanezt az útvonalat kapja: fázis-fogalom
    # cikluson kívül nincs, viszont a projekt riport-parancsai a helyőrzőt
    # akkor is behelyettesíthetik.
    if parts and parts[0] == CENTRAL_RUN_ROOT:
        joined = "/".join(parts)
        return Path(joined), joined
    if cycle is not None and cycle.name in parts:
        parts = parts[parts.index(cycle.name) + 1:]
    if parts and parts[0] == "test-report":
        parts = parts[1:]
    phase_dir = "/".join(parts) or "validate/round-01"
    if cycle is None:
        return Path(phase_dir), phase_dir
    return cycle / "test-report" / phase_dir, phase_dir


def run_shell(cmd, cwd, timeout):
    started = time.time()
    try:
        # Az explicit utf-8 + errors='replace' azért kell, mert Windowson a
        # text=True a konzol kódlapjával dekódolna: egy UTF-8-at kiíró teszt-
        # futtató kimenete vagy elromlana, vagy UnicodeDecodeError-t dobna.
        proc = subprocess.run(cmd, cwd=cwd, shell=True, capture_output=True,
                              text=True, encoding='utf-8', errors='replace',
                              timeout=timeout)
        return proc.returncode, proc.stdout + proc.stderr, time.time() - started
    except subprocess.TimeoutExpired:
        return 124, f"IDŐTÚLLÉPÉS ({timeout}s) — a parancs nem fejeződött be.", time.time() - started


def parse_junit(path):
    """(passed, failed, skipped, [bukott tesztnevek]) egy JUnit XML-ből."""
    try:
        root = ET.parse(path).getroot()
    except Exception:
        return None
    suites = [root] if root.tag == "testsuite" else root.iter("testsuite")
    total = failures = errors = skipped = 0
    failed_names = []
    for suite in suites:
        total += int(suite.get("tests", 0) or 0)
        failures += int(suite.get("failures", 0) or 0)
        errors += int(suite.get("errors", 0) or 0)
        skipped += int(suite.get("skipped", 0) or 0)
        for case in suite.iter("testcase"):
            if case.find("failure") is not None or case.find("error") is not None:
                cls = case.get("classname", "")
                name = case.get("name", "")
                failed_names.append(f"{cls} > {name}".strip(" >") if cls else name)
    failed = failures + errors
    passed = max(total - failed - skipped, 0)
    return passed, failed, skipped, failed_names


def junit_zero_time(path):
    """(minden eset 0.000 s alatt futott?, esetek száma) egy JUnit XML-ből — TB3.

    KÜLÖN segédfüggvény, nem a `parse_junit()` visszatérési értékének bővítése:
    a `results.json` szerkezetét és a meglévő fogyasztókat (`dod-check.py`,
    `round-log.py`) nem törjük el egy heurisztika kedvéért.
    """
    try:
        root = ET.parse(path).getroot()
    except Exception:
        return None, 0
    cases = list(root.iter("testcase"))
    if not cases:
        return None, 0
    def zero(case):
        raw = case.get("time")
        if raw in (None, ""):
            return True
        try:
            return float(raw) == 0.0
        except ValueError:
            return False
    return all(zero(c) for c in cases), len(cases)


TEXT_PATTERNS = [
    (r"(\d+)\s+passed", "passed"),
    (r"(\d+)\s+failed", "failed"),
    (r"(\d+)\s+skipped", "skipped"),
    (r"Tests run:\s*(\d+)", "total"),
    (r"Failures:\s*(\d+)", "failed"),
    (r"ok\s+(\d+)", None),
    # Python `unittest`: `Ran 3 tests in 0.01s` + `FAILED (failures=1, errors=1, skipped=2)`
    (r"Ran\s+(\d+)\s+tests?\b", "total"),
    (r"FAILED\s*\([^)]*?failures=(\d+)", "failed"),
    (r"FAILED\s*\([^)]*?errors=(\d+)", "errors"),
    (r"(?:OK|FAILED)\s*\([^)]*?skipped=(\d+)", "skipped"),
]


def parse_text(output):
    got = {}
    for pattern, kind in TEXT_PATTERNS:
        if not kind:
            continue
        m = re.search(pattern, output, re.IGNORECASE)
        if m:
            got[kind] = int(m.group(1))
    if "errors" in got:
        got["failed"] = got.get("failed", 0) + got.pop("errors")
    if "total" in got and "passed" not in got:
        got["passed"] = got["total"] - got.get("failed", 0) - got.get("skipped", 0)
    if not got:
        return None
    return got.get("passed", 0), got.get("failed", 0), got.get("skipped", 0), []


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

def code_state(repo):
    """(commit, dirty) a kör indításakor; No-VCS / nincs `git` → (None, None).

    A `dirty` csak a KÖVETETT fájlokat nézi (`--untracked-files=no`): a kör saját
    artefaktumai, a build- és a Sonar-kimenet untracked — ha beszámítanának, a
    a validálási kör második (`--append`) menete mindig eltérő `dirty`-t látna."""
    try:
        head = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"],
                              capture_output=True, text=True, timeout=30)
        if head.returncode != 0:
            return None, None
        status = subprocess.run(["git", "-C", str(repo), "status", "--porcelain",
                                 "--untracked-files=no"],
                                capture_output=True, text=True, timeout=60)
        if status.returncode != 0:
            return head.stdout.strip() or None, None
    except (OSError, subprocess.SubprocessError):
        return None, None
    return head.stdout.strip() or None, bool(status.stdout.strip())


def append_results(out_json, payload):
    """A `--append` mód: a meglévő `results.json`-hoz fűzi a mostani menetet.

    A fájl ALAKJA nem változik — a fogyasztók (`dod-check.py`, `report-gate-check.py`,
    `RUN1`) ezért érintetlenek. Három szabály:
      · `started_at` a LEGKORÁBBI marad — különben a TR7 frissességi padló a második
        menet idejére ugrana, és az első menet artefaktumai „a körnél régebbinek"
        látszanának;
      · az ugyanolyan nevű kategória sora CSERÉLŐDIK (egy menet újrafuttatása ne
        duplikáljon), a többi sor sorrendje megmarad;
      · eltérő `cycle`, `table_source`, `commit` vagy `dirty` → None (a hívó exit
        2-vel áll meg): két különböző kör — vagy két különböző kódállapot —
        bizonyítéka nem keveredhet."""
    try:
        prev = json.loads(out_json.read_text(encoding="utf-8"))
    except Exception as exc:                            # noqa: BLE001
        print(f"HIBA (--append): a meglévő {out_json} nem olvasható ({exc}) — "
              "nem fűzök hozzá egy sérült bizonyítékhoz.", file=sys.stderr)
        return None
    for key in ("cycle", "table_source", "commit", "dirty"):
        if prev.get(key) != payload.get(key):
            print(f"HIBA (--append): a meglévő {out_json} `{key}` mezője "
                  f"`{prev.get(key)!r}`, a mostani menet `{payload.get(key)!r}` — két "
                  "különböző kör bizonyítéka nem keveredhet.", file=sys.stderr)
            return None
    new_cats = {e["kategoria"] for e in payload["results"]}
    results = [e for e in prev.get("results", []) if e.get("kategoria") not in new_cats]
    results.extend(payload["results"])
    suggestions = list(prev.get("suggestions", []))
    suggestions.extend(m for m in payload["suggestions"] if m not in suggestions)
    started = prev.get("started_at")
    if not isinstance(started, (int, float)):
        started = payload["started_at"]
    return {"started_at": min(started, payload["started_at"]),
            "cycle": payload["cycle"],
            "table_source": payload["table_source"],
            "commit": payload["commit"],
            "dirty": payload["dirty"],
            "results": results,
            "suggestions": suggestions}


def deploy_state_main(conventions_path):
    """`--deploy-state`: a deploy-szakasz állapota, egy helyről olvasva."""
    from lang_keys import st
    try:
        text = Path(conventions_path).read_text(encoding="utf-8")
    except OSError:
        print(f"HIBA: nincs ilyen conventions.md: {conventions_path}", file=sys.stderr)
        return 2
    from lang_keys import ui
    info = deploy_state(text)
    print(f"{fld('f_deploy_state')}: {st(info['state'])}"
          + ("" if info["declared"] else " (a mező hiányzik — a parancsból kikövetkeztetve)"))
    if info["command"]:
        print(f"{fld('f_deploy_command')}: {info['command']}")
    if info["state"] == "deploy_ready":
        if info["registry"]:
            print(f"{fld('f_deploy_registry')}: {info['registry']}")
        print(f"{fld('f_deploy_diagnostics')}: {info['diagnostics'] or ui('ds_diagnostics_none')}")
        last = last_deploy_success(conventions_path)
        print(f"{ui('ds_last_success')}: {last or ui('ds_first_run')}")
        if info["package_smoke_none"]:
            print(f"{fld('f_package_smoke')}: {info['package_smoke_none']}")
    errors = list(info["errors"])
    from doc_parsers import https_everywhere
    https = https_everywhere(text)
    errors.extend(https["errors"])
    if https["value"]:
        print(f"{fld('f_https_everywhere')}: {'igen' if https['value'] == 'yes' else 'nem'}"
              + (f" — {https['reason']}" if https["reason"] else ""))
    if info["deploy_files"]:
        print(f"{fld('f_deploy_files')}: " + ", ".join(f"`{g}`" for g in info["deploy_files"]))
    if info["trial_deploy_raw"]:
        print(f"{fld('f_trial_deploy')}: {info['trial_deploy_raw']}")
    hook = sandbox_hook_state(_project_root(conventions_path))
    print(f"{ui('ds_hook')} (`{SANDBOX_HOOK.as_posix()}`): {ui('ds_hook_' + hook)}")
    if info["trial_deploy"] in ("trial_sandbox", "trial_local_cluster") and hook != "filled":
        errors.append(f"`{fld('f_trial_deploy')}: {st(info['trial_deploy'])}`, de a hook "
                      f"(`{SANDBOX_HOOK.as_posix()}`) {ui('ds_hook_' + hook)} — a projekt-beállítás "
                      "befejezetlen: `/as-project-setup deploy`")
    if info["trial_deploy"] in ("trial_sandbox", "trial_local_cluster"):
        # a próba-telepítés a `sandbox` kategóriájú sor: ha a szótárban nincs, a terv
        # `sandbox` sorát a kapu (KT2) elutasítaná, és ezt a tervezési hurok nem javíthatja
        from doc_parsers import section_body
        body = section_body(text, sec("cv_test_execution")) or ""
        m = re.search(r"^\s*\**\s*" + re.escape(fld("f_test_categories")) + r"\s*:?\s*\**\s*:?\s*(.*)$",
                      body, re.MULTILINE)
        if m:
            cats = {c.strip().strip("`*_").lower() for c in re.split(r"[,;/]+", m.group(1)) if c.strip()}
            if SANDBOX_CATEGORY not in cats:
                errors.append(f"`{fld('f_trial_deploy')}: {st(info['trial_deploy'])}`, de a "
                              f"`{fld('f_test_categories')}` szótárában nincs `{SANDBOX_CATEGORY}` — a próba-"
                              f"telepítés sora ezzel a kategóriával fut: `/as-project-setup deploy`")
    for err in errors:
        print(f"HIBA: {err}", file=sys.stderr)
    return 2 if errors else 0


DEPLOY_ENV_FILE = Path(".alespec-env") / "deploy.env"
DEPLOY_LAST_KEY = "DEPLOY_LAST_SUCCESS"


def _project_root(conventions_path):
    from secrets_env import find_root
    return find_root(Path(conventions_path).resolve().parent) or Path(conventions_path).resolve().parent


def last_deploy_success(conventions_path):
    """Az utolsó sikeres deploy nyoma (`.alespec-env/deploy.env` `DEPLOY_LAST_SUCCESS`),
    vagy None — hiányzó fájl vagy érték: a lánc még nem futott (nem hiba)."""
    from secrets_env import read_folder
    for name, value in read_folder(_project_root(conventions_path) / ".alespec-env"):
        if name == DEPLOY_LAST_KEY and value:
            return value
    return None


def deploy_success_main(conventions_path, version):
    """`--deploy-success <verzió>`: a sikeres deploy nyoma a `.alespec-env/deploy.env`-be
    (`DEPLOY_LAST_SUCCESS=<dátum> <verzió>`; a fájl többi sora marad). A `conventions.md`
    ember által szerkesztett szabály — ide a keret nem ír állapotot."""
    import datetime
    path = _project_root(conventions_path) / DEPLOY_ENV_FILE
    path.parent.mkdir(parents=True, exist_ok=True)
    kept = []
    if path.is_file():
        kept = [l for l in path.read_text(encoding="utf-8").splitlines()
                if not re.match(r"^\s*(?:export\s+)?" + DEPLOY_LAST_KEY + r"\s*=", l)]
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")
    line = f"{DEPLOY_LAST_KEY}={stamp} {version}"
    path.write_text("\n".join(kept + [line]) + "\n", encoding="utf-8")
    print(f"✓ {path.relative_to(_project_root(conventions_path))}: {line}")
    return 0


DEPLOY_SKIP_MARK = "deploy-skip"


def deploy_skip_main(conventions_path, out_dir, reason):
    """`--deploy-skip <ok>`: a `09` 3/a harmadik választása — a deploy kimarad, a dev-teszt
    a már futó példányon fut. A `<MAPPA>/deploy-log.md`-be a kihagyás sora kerül (az ok, a
    futó verzió a `Futó verzió lekérdezése` parancsából, a dátum); a `DEPLOY_LAST_SUCCESS`
    NEM íródik — a léptetett verzió nem települt. Exit 0: a sor megvan; 2: üres ok."""
    import datetime
    from lang_keys import ui
    if not reason.strip():
        print("HIBA: a --deploy-skip oka üres — a terv mezője vagy a felhasználó döntése", file=sys.stderr)
        return 2
    text = Path(conventions_path).read_text(encoding="utf-8")
    info = deploy_state(text)
    root = _project_root(conventions_path)
    running = ui("ds_running_unknown")
    cmd = info.get("running_version")
    if cmd:
        proc = subprocess.run(cmd, shell=True, cwd=root, capture_output=True, text=True)
        out = (proc.stdout or "").strip().splitlines()
        running = (out[-1].strip() if out and proc.returncode == 0
                   else f"{ui('ds_running_failed')} (exit {proc.returncode})")
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    log = out_dir / "deploy-log.md"
    stamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    line = (f"| **{ui('ds_skip_label')}** | {stamp} · {ui('ds_skip_reason')}: {reason.strip()} · "
            f"{ui('ds_running_version')}: `{running}` <!-- {DEPLOY_SKIP_MARK} --> |\n")
    prev = log.read_text(encoding="utf-8") if log.is_file() else f"# {ui('ds_skip_title')}\n\n| | |\n|---|---|\n"
    log.write_text(prev.rstrip("\n") + "\n" + line, encoding="utf-8")
    print(f"✓ {log}: {ui('ds_skip_label')} — {reason.strip()} · {ui('ds_running_version')}: {running}")
    print(f"  {DEPLOY_LAST_KEY}: {ui('ds_skip_no_success')}")
    return 0


def deploy_failure_main(conventions_path, out_dir):
    """`--deploy-failure <dev-test mappa>`: a bukás-ág gépi része, rögzített sorrendben —
    (1) a `Hiba-diagnosztika` parancsai a `diagnostics.log`-ba, MIELŐTT bármi
    visszaállna (a futó példány logja, a cél-környezet eseményei a rollback után
    elvesznek); (2) a `Visszaállító parancs` a `rollback.log`-ba. Kiírja, amit a
    hibaleírásnak tudnia kell: a diagnosztika helye (vagy hogy nincs), első futás-e
    a lánc, a visszaállítás kilépő kódja. Exit 0: a visszaállítás zöld; 1: bukott;
    2: nincs visszaállító parancs."""
    from lang_keys import ui
    text = Path(conventions_path).read_text(encoding="utf-8")
    info = deploy_state(text)
    root = _project_root(conventions_path)
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    if info["diagnostics"]:
        with open(out / "diagnostics.log", "w", encoding="utf-8") as log:
            log.write(f"$ {info['diagnostics']}\n")
            log.flush()
            # a diagnosztika a bizonyíték-mappába a `deploy-snapshot.md`-t is mentheti (a
            # környezeti változók és a csatolt források nevei és kulcsai, értékek nélkül)
            env = dict(os.environ, AS_DIAG_DIR=str(out.resolve()))
            proc = subprocess.run(info["diagnostics"], shell=True, cwd=root, env=env,
                                  stdout=log, stderr=subprocess.STDOUT)
            log.write(f"[exit {proc.returncode}]\n")
        print(f"{fld('f_deploy_diagnostics')}: {out / 'diagnostics.log'}")
    else:
        print(f"{fld('f_deploy_diagnostics')}: {ui('ds_diagnostics_none')}")
    last = last_deploy_success(conventions_path)
    print(f"{ui('ds_last_success')}: {last or ui('ds_first_run')}")
    if not info["rollback"]:
        print(f"HIBA: a `{fld('f_deploy_rollback_command')}` üres — a teszt-környezet nem állítható vissza",
              file=sys.stderr)
        return 2
    with open(out / "rollback.log", "w", encoding="utf-8") as log:
        log.write(f"$ {info['rollback']}\n")
        log.flush()
        proc = subprocess.run(info["rollback"], shell=True, cwd=root, stdout=log, stderr=subprocess.STDOUT)
    print(f"{fld('f_deploy_rollback_command')}: exit {proc.returncode} ({out / 'rollback.log'})")
    return 0 if proc.returncode == 0 else 1


# ── A próba-telepítés (`--sandbox`) ─────────────────────────────────────────────
# A validálás teljes körének utolsó tesztlépése, ha a ciklus a telepítést érinti: a
# projekt hookja (`.alespec-hooks/sandbox.sh`) a ciklus kódját egy próba-célba telepíti
# és smoke-teszteli — a közös fejlesztői környezet futó példányához nem nyúl. A sorrendet
# itt tartjuk, nem a hookban: `down` (a megszakadt futás maradéka) → `up` → `smoke` →
# (bukáskor) `diag` a lebontás ELŐTT → mindig `down`. A hook kódja: 0 rendben · 1 bukott
# (a javító hurokba megy) · 3 nincs kitöltve (kimondott kimaradás) · 4 környezeti hiba
# (`ENV`: megállás, nem javító ágens, nem számlálódik). Ismeretlen kód → exit 2.
SANDBOX_CATEGORY = "sandbox"
HOOK_CODES = {0, 1, 3, 4}


def cycle_tag(repo, cycle):
    """A ciklus-címke a validálás próba-telepítéséhez: `<VERSION>-cycle-NN-<rövid commit>`
    (a `VERSION` hiányában `0.0.0`, a commit hiányában `nogit`)."""
    root = Path(repo)
    version = "0.0.0"
    try:
        version = (root / "VERSION").read_text(encoding="utf-8").strip() or version
    except OSError:
        pass
    m = re.match(r"(cycle-\d+)", Path(cycle).name if cycle else "")
    num = m.group(1) if m else "cycle"
    try:
        sha = subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], cwd=root, capture_output=True,
                             text=True, timeout=30).stdout.strip() or "nogit"
    except (OSError, subprocess.SubprocessError):
        sha = "nogit"
    return f"{version}-{num}-{sha}"


def cycle_deploy_affected(cycle, conventions_path, repo="."):
    """(érinti-e, ok) — a ciklus a telepítést érinti-e. Teljes flow-ban a terv
    `Telepítést érint` mezője dönt (a kapu a két gépi jellel már összevetette); quick-flow
    ciklusban (nincs `plan.md`) a ciklus diffje és a `spec-plan.md` fájl-hivatkozásai a
    `Telepítési fájlok` mintáira."""
    from doc_parsers import deploy_affected_field
    cycle = Path(cycle) if cycle else None
    if cycle and (cycle / "plan.md").is_file():
        field = deploy_affected_field((cycle / "plan.md").read_text(encoding="utf-8"))
        return field["value"] == "yes", f"plan.md: {fld('f_deploy_affected')}: {field['raw'] or '—'}"
    return quick_flow_deploy_affected(cycle, conventions_path, repo)


def quick_flow_deploy_affected(cycle, conventions_path, repo="."):
    """Quick-flow: a fő branch óta változott fájlok és a `spec-plan.md` backtickes
    útvonalai közül illeszkedik-e bármelyik a `Telepítési fájlok` mintáira."""
    from doc_parsers import deploy_affected_by_paths
    try:
        info = deploy_state(Path(conventions_path).read_text(encoding="utf-8"))
    except OSError:
        return False, "nincs conventions.md"
    globs = info["deploy_files"]
    if not globs:
        return False, f"a `{fld('f_deploy_files')}` mező üres"
    paths = []
    base = None
    for ref in ("origin/main", "main", "origin/master", "master"):
        try:
            proc = subprocess.run(["git", "merge-base", "HEAD", ref], cwd=repo, capture_output=True,
                                  text=True, timeout=30)
        except (OSError, subprocess.SubprocessError):
            break
        if proc.returncode == 0 and proc.stdout.strip():
            base = proc.stdout.strip()
            break
    if base:
        try:
            out = subprocess.run(["git", "diff", "--name-only", base], cwd=repo, capture_output=True,
                                 text=True, timeout=60).stdout
            paths += [l.strip() for l in out.splitlines() if l.strip()]
        except (OSError, subprocess.SubprocessError):
            pass
    sp = Path(cycle) / "spec-plan.md" if cycle else None
    if sp and sp.is_file():
        paths += re.findall(r"`([^`\s]+)`", sp.read_text(encoding="utf-8"))
    hits = deploy_affected_by_paths(paths, globs)
    if hits:
        return True, "a változás telepítési fájlt érint: " + ", ".join(f"`{h}`" for h in hits[:6])
    return False, f"a változás nem érinti a `{fld('f_deploy_files')}` mintáit"


def _hook_call(root, sub, env, timeout, log):
    hook = root / SANDBOX_HOOK
    started = time.time()
    try:
        proc = subprocess.run(["bash", str(hook), sub], cwd=root, env=env, capture_output=True,
                              text=True, encoding="utf-8", errors="replace", timeout=timeout)
        code, out = proc.returncode, proc.stdout + proc.stderr
    except subprocess.TimeoutExpired:
        code, out = 1, f"IDŐTÚLLÉPÉS ({timeout}s)"
    except OSError as exc:
        code, out = 4, f"a hook nem indítható: {exc}"
    log.append((sub, code, round(time.time() - started, 1), out))
    return code


def sandbox_entry(conventions_path, round_dir, version, cycle, repo, timeout, ci=False):
    """A próba-telepítés lefuttatása → (results.json-bejegyzés, kilépő kód).
    Kilépő kód: 0 lefutott zölden vagy kimondottan kimaradt · 1 bukott · 4 környezeti hiba ·
    2 ellentmondás (a mód `homokozó` / `helyi klaszter`, a hook váz) vagy ismeretlen hook-kód."""
    from lang_keys import ui
    root = _project_root(conventions_path) if Path(conventions_path).exists() else Path(repo).resolve()
    entry = {"kategoria": SANDBOX_CATEGORY, "tipus": "nehez", "fazis": ["validate"],
             "forras": "sandbox", "parancs": f"{SANDBOX_HOOK.as_posix()} down|up|smoke|diag|down",
             "kornyezet": "—", "passed": 0, "failed": 0, "skipped": 0, "failed_items": [],
             "eredmeny": None, "status": "NOT_RUN"}

    def not_run(reason):
        entry["kimaradas"] = reason
        entry["megjegyzes"] = ui("sb_skipped").format(reason=reason)
        return entry, 0

    try:
        info = deploy_state(Path(conventions_path).read_text(encoding="utf-8"))
    except OSError:
        return not_run("nincs conventions.md")
    affected, why = cycle_deploy_affected(cycle, conventions_path, repo)
    if not affected:
        return not_run(ui("sb_not_affected") + f" ({why})")
    trial = info.get("trial_deploy")
    if trial not in ("trial_sandbox", "trial_local_cluster"):
        mode = info.get("trial_deploy_raw") or "—"
        return not_run(ui("sb_no_target").format(mode=mode))
    hook_state = sandbox_hook_state(root)
    if hook_state != "filled":
        print(f"HIBA: `{fld('f_trial_deploy')}: {st(trial)}`, de a hook (`{SANDBOX_HOOK.as_posix()}`) "
              f"{ui('ds_hook_' + hook_state)} — a projekt-beállítás befejezetlen: `/as-project-setup deploy`",
              file=sys.stderr)
        entry["status"] = "ERROR"
        return entry, 2

    round_dir = Path(round_dir)
    diag_dir = round_dir / "sandbox" / "diag"
    result_dir = round_dir / "sandbox" / "result"
    diag_dir.mkdir(parents=True, exist_ok=True)
    result_dir.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env.update({"AS_CYCLE": Path(cycle).name if cycle else "", "AS_VERSION": version,
                "AS_DIAG_DIR": str(diag_dir.resolve()), "AS_RESULT_DIR": str(result_dir.resolve()),
                "AS_CI_RUN": "1" if ci or os.environ.get("AS_CI_RUN") == "1" else "0"})
    log = []
    outcome = None          # None = zöld; ("FAIL"|"ENV"|"SKEL"|"UNKNOWN", alparancs, kód)
    for sub in ("down", "up", "smoke"):
        code = _hook_call(root, sub, env, timeout, log)
        if code == 0:
            continue
        if sub == "down" and code == 1:
            continue        # a maradék bontása nem a kör ítélete
        outcome = ({1: "FAIL", 3: "SKEL", 4: "ENV"}.get(code, "UNKNOWN"), sub, code)
        break
    if outcome and outcome[0] in ("FAIL", "UNKNOWN"):
        _hook_call(root, "diag", env, timeout, log)
    if not (outcome and outcome[0] == "SKEL" and outcome[1] == "down"):
        _hook_call(root, "down", env, timeout, log)

    lines = [f"# {ui('sb_log_title')}", "",
             f"- `AS_CYCLE`: `{env['AS_CYCLE']}` · `AS_VERSION`: `{version}` · `AS_CI_RUN`: `{env['AS_CI_RUN']}`",
             "", f"| {ui('sb_col_step')} | exit | s | {ui('sb_col_tail')} |", "|---|---|---|---|"]
    for sub, code, secs, out in log:
        tail = " ".join(out.strip().splitlines()[-3:]).replace("|", "\\|")[:300] or "—"
        lines.append(f"| `{sub}` | {code} | {secs} | {tail} |")
    (round_dir / "sandbox-log.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    full = round_dir / "sandbox" / "sandbox-full.log"
    full.write_text("\n\n".join(f"$ sandbox.sh {s}\n{o}\n[exit {c}]" for s, c, _, o in log),
                    encoding="utf-8")
    entry["eredmeny"] = str(round_dir / "sandbox-log.md")
    entry["sandbox_log"] = [{"alparancs": s, "exit": c} for s, c, _, _ in log]

    if outcome is None:
        parsed = None
        xmls = sorted(result_dir.glob("**/*.xml"))
        for x in xmls:
            r = parse_junit(x)
            if r:
                parsed = r if parsed is None else tuple(a + b if isinstance(a, int) else a + b
                                                       for a, b in zip(parsed, r))
        if parsed:
            entry.update(passed=parsed[0], failed=parsed[1], skipped=parsed[2], failed_items=parsed[3])
        else:
            entry["passed"] = 1
            entry["megjegyzes"] = ui("sb_no_junit")
        entry["status"] = "FAIL" if entry["failed"] else "PASS"
        return entry, 1 if entry["failed"] else 0
    kind, sub, code = outcome
    if kind == "SKEL":
        return not_run(ui("sb_skeleton"))
    if kind == "ENV":
        entry["status"] = "ENV"
        entry["failed_items"] = [ui("sb_env").format(sub=sub)]
        entry["log_tail"] = log[-2][3][-800:] if len(log) > 1 else ""
        return entry, 4
    if kind == "UNKNOWN":
        print(f"HIBA: a hook `{sub}` alparancsa ismeretlen kóddal tért vissza ({code}) — érvényes: "
              "0 · 1 · 3 · 4. Emberi döntés kell (a hook javítása).", file=sys.stderr)
        entry["status"] = "ERROR"
        entry["failed_items"] = [f"sandbox.sh {sub}: exit {code}"]
        return entry, 2
    entry["status"] = "FAIL"
    entry["failed"] = 1
    entry["failed_items"] = [ui("sb_failed").format(sub=sub, diag=diag_dir.as_posix())]
    entry["diagnosztika"] = str(diag_dir)
    fail_out = next((o for s, c, _, o in log if s == sub and c == code), "")
    entry["log_tail"] = fail_out[-1500:]
    return entry, 1


def sandbox_main(args):
    """`--sandbox`: a próba-telepítés mint a kör önálló lépése — a kör `results.json`-jához
    fűz (`sandbox` kategória), a `sandbox-log.md`-t a kör mappájába írja."""
    if not args.round_dir:
        print("HIBA: a --sandbox mellé a --round-dir kötelező", file=sys.stderr)
        return 2
    load_secrets()
    cycle = Path(args.plan_file).parent if args.plan_file else cycle_of_round_dir(args.round_dir)
    round_dir, _phase_dir = normalize_round_dir(args.round_dir, cycle)
    round_dir.mkdir(parents=True, exist_ok=True)
    version = args.version or cycle_tag(args.repo, cycle)
    started_at = time.time()
    commit, dirty = code_state(args.repo)
    entry, code = sandbox_entry(args.conventions, round_dir, version, cycle, args.repo, args.timeout)
    if entry["status"] == "ERROR":
        return 2
    out_json = Path(args.json) if args.json else round_dir / "results.json"
    payload = {"started_at": started_at, "cycle": cycle.name if cycle else None,
               "table_source": "plan" if args.plan_file else args.table_source,
               "commit": commit, "dirty": dirty, "results": [entry], "suggestions": []}
    if out_json.exists():
        merged = append_results(out_json, payload)
        if merged is None:
            return 2
        payload = merged
    with open(out_json, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=2)
    mark = {"PASS": "✓", "FAIL": "✗", "ENV": "⚠", "NOT_RUN": "·"}.get(entry["status"], "?")
    print(f"  {mark} sandbox — `{version}` — {entry['status']}"
          + (f": {entry.get('megjegyzes')}" if entry.get("megjegyzes") else ""))
    for item in entry["failed_items"]:
        print(f"      ✗ {item}")
    if entry["status"] in ("PASS", "FAIL"):
        print(f"  sandbox-log.md: {round_dir / 'sandbox-log.md'}")
    print("VERDICT: " + {"PASS": "PASS", "NOT_RUN": "PASS", "FAIL": "FAIL", "ENV": "ENV"}[entry["status"]])
    return code


def package_smoke_finding(conventions_path, rows):
    """PS1 — `kész` deploy mellett a csomagot a cél-környezet konfigurációjával a `09`
    előtt el kell indítani: `package-smoke` sor a táblában (vagy a projekt-táblában),
    vagy kimondott kivétel a deploy-szakaszban (`package-smoke: none — <ki, mikor, miért>`)."""
    try:
        text = Path(conventions_path).read_text(encoding="utf-8")
    except OSError:
        return None
    info = deploy_state(text)
    if info["state"] != "deploy_ready" or info["package_smoke_none"]:
        return None
    cats = {(r.get("kategoria") or "").strip().lower() for r in rows}
    cats |= {(r.get("kategoria") or "").strip().lower()
             for r in parse_matrix(text, sec("cv_test_execution"))}
    if "package-smoke" in cats:
        return None
    return {"sor": "—", "kategoria": "package-smoke", "oszlop": "Kategória", "szabaly": "PS1",
            "sulyossag": MUST,
            "uzenet": f"a deploy-szakasz `{st('deploy_ready')}`, de nincs `package-smoke` sor: a csomag "
                      "a cél-környezet konfigurációjával először a ciklusvégi deployban indulna el",
            "javaslat": "`package-smoke` sor (`Fázis: validate`) a tesztelési tervbe, vagy kimondott "
                        f"kivétel a deploy-szakaszban: `**{fld('f_package_smoke')}:** none — <ki, mikor, miért>`"}


def http_findings(conventions_path, plan_text, rows):
    """HT1 — `HTTPS mindenhol: igen` mellett a gépi tábla parancs-celláiban (előkészítés,
    előfeltétel, parancs, takarítás) álló `http://` cím `Must fix`, ha nem szerepel a terv
    `HTTP-kivételek` listáján — ugyanaz a szabály, mint az `analyze-gate-check.py` `HT1`-e."""
    from doc_parsers import http_exceptions, http_exempt, http_urls, https_everywhere
    try:
        conv = Path(conventions_path).read_text(encoding="utf-8")
    except OSError:
        return []
    if https_everywhere(conv)["value"] != "yes":
        return []
    exceptions = http_exceptions(plan_text)
    out = []
    for row in rows:
        for key, label in (("elokeszites", "Előkészítés"), ("elofeltetel", "Előfeltétel"),
                           ("parancs", "Parancs"), ("takaritas", "Takarítás")):
            for url, hostport, _ in http_urls(row.get(key) or ""):
                if http_exempt(hostport, exceptions):
                    continue
                out.append({"sor": row.get("_sor", "—"), "kategoria": row.get("kategoria", "—"),
                            "oszlop": label, "szabaly": "HT1", "sulyossag": MUST,
                            "uzenet": f"`{url}` — `{fld('f_https_everywhere')}: igen` mellett sima HTTP-cím",
                            "javaslat": "`https://` a cél tanúsítványával (helyben `local-tls.py`), vagy a "
                                        f"terv `{sec('plan_http_exceptions')}` listáján indokkal"})
    return out


def package_smoke_trial_finding(conventions_path, plan_text, rows):
    """PS1 (próba-cél nélkül) — ha a terv `Telepítést érint: igen`, és a projekt
    `Próba-telepítés` módja nem `homokozó` / `helyi klaszter`, a `package-smoke` sor a
    telepítéshez hasonló konfigurációval fut: a terv `Smoke-konfiguráció` mezője kell
    (a tartalmát az `analyze-gate-check.py` `DA3`-ja veti össze a KF1-gyel)."""
    from doc_parsers import deploy_affected_field, smoke_config_field
    try:
        info = deploy_state(Path(conventions_path).read_text(encoding="utf-8"))
    except OSError:
        return None
    if info.get("trial_deploy") in ("trial_sandbox", "trial_local_cluster", None):
        return None
    if deploy_affected_field(plan_text)["value"] != "yes":
        return None
    field = smoke_config_field(plan_text)
    if field and field["file"]:
        return None
    return {"sor": "—", "kategoria": "package-smoke", "oszlop": "—", "szabaly": "PS1",
            "sulyossag": MUST,
            "uzenet": f"a terv `{fld('f_deploy_affected')}: igen`, próba-cél nincs, de a `package-smoke` "
                      f"sor mellett nincs `{fld('f_smoke_config')}` — a helyi próba nem a telepítéshez "
                      "hasonló konfigurációval fut",
            "javaslat": f"`**{fld('f_smoke_config')}:** `<fájl>` — `<paraméter>`, …` a gépi tábla alá"}


def project_dev_test_rows(conventions_path, plan_rows):
    """A `conventions.md` projekt-szintű táblájának KIMONDOTT `dev-test` sorai — az
    állandó dev-teszt készlet, amely minden ciklusvégi telepítés után fut. A ciklus
    saját sora nyer, ha ugyanaz a kategória mindkettőben szerepel."""
    try:
        text = Path(conventions_path).read_text(encoding="utf-8")
    except OSError:
        return []
    own = {r["kategoria"].lower() for r in plan_rows}
    out = []
    for row in parse_matrix(text, sec("cv_test_execution")):
        raw = (row.get("fazis") or "").strip().lower()
        if raw in PHASE_ANY_WORDS or "dev-test" not in row_phases(row):
            continue
        if row["kategoria"].lower() in own:
            continue
        row["forras"] = "conventions"
        out.append(row)
    return out


def lint_main(args, table_file, table_text, table_section, cycle, from_secrets):
    """`--lint`: a tábla MINDEN sorának statikus ellenőrzése, futtatás nélkül.

    A tervezés végén (a `03b` lezárása, az `05` kapuja), a `06` futtatása előtt
    és a validálás belépőjénél fut: egy hibás cella így nem a saját fázisában,
    egy két másodperces kategória-bukásként derül ki. A fázis- és a
    típus-szűrés itt nem érvényes — épp a most nem futó sorok rejtett hibája a
    cél."""
    rows, findings = lint_run_table(table_text, table_section)
    for row in rows:
        row_phases(row)
    for cell in sorted(_UNKNOWN_PHASE_CELLS):
        findings.append({"sor": "—", "kategoria": cell.split(":")[0], "oszlop": "Fázis",
                         "szabaly": "PH1", "sulyossag": MUST,
                         "uzenet": f"ismeretlen `Fázis` érték — {cell}",
                         "javaslat": "érvényes: `implement` · `validate` · `dev-test`, `—`"})
    dev_rows = explicit_dev_test_rows(rows)
    try:
        conv_state = deploy_state(Path(args.conventions).read_text(encoding="utf-8"))["state"]
    except OSError:
        conv_state = "deploy_none"
    builder = (conv_state == "deploy_under_construction" and args.table_source == "plan"
               and builds_deployer(table_text))
    if dev_rows and not deploy_command(args.conventions) and not builder:
        for cat in dev_rows:
            findings.append({"sor": "—", "kategoria": cat, "oszlop": "Fázis", "szabaly": "PH1",
                             "sulyossag": MUST,
                             "uzenet": "`dev-test` fázisú sor, de a `conventions.md` deploy-szakasza "
                                       "nincs kitöltve",
                             "javaslat": "a deploy-szakasz kitöltése, vagy a `dev-test` érték elhagyása"})
    smoke = package_smoke_finding(args.conventions, rows)
    if smoke:
        findings.append(smoke)
    findings.extend(http_findings(args.conventions, table_text if args.table_source == "plan" else "", rows))
    # PS1 (frissesség) — a `package-smoke` egy helyben épített csomagot indít: az
    # `Előkészítés` építse meg (vagy egy frissességi próba igazolja, hogy a csomag újabb a
    # forrás utolsó változásánál) — különben egy régi csomag zöldje is átmegy.
    for row in rows:
        if (row.get("kategoria") or "").strip().lower() == "package-smoke" and row.get("_has_prep") \
                and is_empty(row.get("elokeszites") or ""):
            findings.append({"sor": row.get("_sor", "—"), "kategoria": "package-smoke", "oszlop": "Előkészítés",
                             "szabaly": "PS1", "sulyossag": MUST,
                             "uzenet": "a `package-smoke` sor `Előkészítés` cellája üres — semmi nem garantálja, "
                                       "hogy a csomag a mostani forrásból épült",
                             "javaslat": "az `Előkészítés` építse meg a csomagot, vagy egy frissességi próba "
                                         "igazolja, hogy újabb, mint a forrás legutolsó változása"})
    if args.table_source == "plan":
        smoke2 = package_smoke_trial_finding(args.conventions, table_text, rows)
        if smoke2:
            findings.append(smoke2)
    for kat, env, field, hit in check_environment_mismatch(rows):
        findings.append({"sor": "—", "kategoria": kat, "oszlop": field, "szabaly": "EV5",
                         "sulyossag": MUST,
                         "uzenet": f"a `{env}` környezetű sor lokális célra mutat (`{hit}`)",
                         "javaslat": "a célpont a deklarált környezethez igazítva, vagy a "
                                     "`Környezet` oszlop `lokális`"})
    lint_round = (cycle / "test-report" / "validate" / "round-01") if cycle else Path("validate/round-01")
    for kat, field, text in check_placeholder_collision(rows, lint_round, "validate/round-01"):
        findings.append({"sor": "—", "kategoria": kat, "oszlop": field, "szabaly": "TR5/c",
                         "sulyossag": MUST, "uzenet": f"dupla útvonal-prefix: {text}",
                         "javaslat": "`{round}` = teljes kör-mappa, `{phase}` = fázis-mappa"})
    env_findings, _ = check_env_binding(rows, args.repo)
    for kat, kornyezet, unbound, _tipus, n_files in env_findings:
        findings.append({"sor": "—", "kategoria": kat, "oszlop": "Parancs", "szabaly": "EV7",
                         "sulyossag": "suggested",
                         "uzenet": "a parancs " + ", ".join(f"`{v}=…`" for v in unbound)
                                   + f"-t állít, de a teszt-kód nem olvassa ({n_files} fájl)",
                         "javaslat": "a kód olvassa a változót, vagy a parancs a tényleges "
                                     "kapcsolót használja"})

    must = [f for f in findings if f["sulyossag"] == MUST]
    print(f"LINT — {table_file} `{table_section}`: {len(rows)} sor, "
          f"{len(findings)} megállapítás ({len(must)} kötelező javítás)")
    for item in findings:
        print("  " + ("✗ " if item["sulyossag"] == MUST else "· ") + format_finding(item))

    referenced = []
    for row in rows:
        for name in cell_variables(row):
            if name not in referenced:
                referenced.append(name)
    missing = unresolved_variables(rows)
    if referenced:
        print("Változók a cellákban:")
        for name in referenced:
            if name in missing:
                state = "NINCS BEÁLLÍTVA (" + ", ".join(f"`{c}`" for c in missing[name]) + ")"
            elif name in from_secrets:
                state = "a `.alespec-secrets/` mappából"
            else:
                state = "a környezetből"
            print(f"  {'✗' if name in missing and args.require_env else '·'} ${{{name}}} — {state}")
    env_fail = bool(missing) and args.require_env
    if env_fail:
        print("HIBA (környezet): a fenti változók se a környezetben, se a `.alespec-secrets/` mappában "
              "nincsenek — a kör nem indulhat. Állítsd be őket (`.alespec-secrets/<fájl>`: "
              "`NÉV=érték`, vagy env var).", file=sys.stderr)
    print("VERDICT: " + ("FAIL" if must or env_fail else "PASS"))
    return 1 if must or env_fail else 0


def main():
    _force_utf8_output()
    parser = argparse.ArgumentParser(
        description="Tesztek futtatása a plan.md gépi táblájából, gépi összegzéssel.")
    parser.add_argument("plan_file", nargs="?", default=None,
                        help="specs/cycle-NN-<name>/plan.md — a ciklus-szintű futtatás "
                             "tábla-forrása. `--table-source conventions` mellett elhagyható "
                             "(akkor a tábla a `--conventions` fájl `Teszt-futtatás` "
                             "szekciójából jön, KT3)")
    parser.add_argument("--table-source", default="plan", choices=["plan", "conventions"],
                        help="a gépi futtatási tábla FORRÁSA (KT3). `plan` (alap): a "
                             "`plan_file` `Gépi futtatási tábla` szekciója — a ciklus egy köre. "
                             "`conventions`: a `--conventions` fájl `Teszt-futtatás` szekciója "
                             "— a projekt-szintű, cikluson kívüli futtatás (`/as-run-tests`). "
                             "Az oszlop-séma a kettőben AZONOS, ezért ugyanaz a parser "
                             "olvassa mindkettőt")
    parser.add_argument("--round-dir", default=None,
                        help="a kör riport-mappája; mind a három útvonal-alak elfogadott "
                             "(TR5/c): `specs/cycle-NN-<name>/test-report/validate/round-NN`, "
                             "`test-report/validate/round-NN` vagy `validate/round-NN`")
    parser.add_argument("--type", default="all", choices=["gyors", "nehez", "all"],
                        help="mely típusú kategóriák fussanak (VD10 kör-típus)")
    parser.add_argument("--phase", default="all",
                        choices=["implement", "validate", "dev-test", "all"],
                        help="mely FÁZIS kategóriái fussanak (PH1) — a tábla `Fázis` oszlopa "
                             "alapján. A `06` `--phase implement`-tel, a `07` (és a PR köre) "
                             "`--phase validate`-tel, a PR nélküli ciklusvég a deploy után "
                             "`--phase dev-test`-tel hívja (csak deploy-szekció mellett). A `—` cella a nem fázis-kötött sor jelölése "
                             "(projekt-szintű tábla): MINDEN fázisra illeszkedik. Az üres "
                             "cella LEGACY (régi jelentés + WARN)")
    parser.add_argument("--only", action="append", default=[],
                        help="csak ezek a kategóriák fussanak (könnyű körben a bukott item)")
    parser.add_argument("--repo", default=".", help="a parancsok futtatási könyvtára")
    parser.add_argument("--conventions", default="conventions.md",
                        help="a projekt conventions.md-je — az EV6 forgalmi bizonyíték "
                             "checkhez (a TR3 tábla audit-artefaktumai). Ha nem létezik, "
                             "az EV6 kimarad egy `·` sorral (nem bukat)")
    parser.add_argument("--timeout", type=int, default=3600)
    parser.add_argument("--json", default=None, help="gépi eredmény ide (alap: <round-dir>/results.json)")
    parser.add_argument("--dry-run", action="store_true",
                        help="csak a futtatandó parancsokat listázza (az `Előfeltétel` és a "
                             "`Takarítás` parancsait is), futtatás nélkül")
    parser.add_argument("--lint", action="store_true",
                        help="a tábla MINDEN sorának statikus ellenőrzése futtatás nélkül, a "
                             "`--phase`/`--type` szűrés előtt: cella-szintaxis (G1–G7, S1), "
                             "környezet-eltérés (EV5), env-kötés (EV7), helyőrző-ütközés "
                             "(TR5/c), `Fázis`-érték (PH1), és a cellák `${VAR}` hivatkozásai. "
                             "exit 0 = tiszta, 1 = kötelező javítás")
    parser.add_argument("--deploy-state", action="store_true",
                        help="csak a `--conventions` deploy-szakaszának állapotát írja ki (`kész` · "
                             "`under construction` · `nincs`) és az ellentmondásait; exit 0 rendben, "
                             "2 ellentmondásos szakasz. A ciklusvég belépője és az `00` kapuja hívja")
    parser.add_argument("--deploy-success", metavar="VERZIÓ", default=None,
                        help="a sikeres deploy nyoma a `.alespec-env/deploy.env`-be "
                             "(`DEPLOY_LAST_SUCCESS=<dátum> <verzió>`) — a `09` 3/e lépése és az `00` "
                             "próba-deployja hívja")
    parser.add_argument("--deploy-failure", metavar="MAPPA", default=None,
                        help="a deploy / dev-teszt bukás-ága: előbb a `Hiba-diagnosztika` a "
                             "`<MAPPA>/diagnostics.log`-ba, utána a `Visszaállító parancs` "
                             "(`<MAPPA>/rollback.log`); exit 0 a visszaállítás zöld, 1 bukott, 2 nincs parancs")
    parser.add_argument("--deploy-skip", metavar="OK", default=None,
                        help="a `09` 3/a harmadik választása: a deploy kimarad, a dev-teszt a futó példányon "
                             "fut — a `--deploy-dir` `deploy-log.md`-jébe a kihagyás "
                             "sora (az ok, a futó verzió); a `DEPLOY_LAST_SUCCESS` nem íródik")
    parser.add_argument("--deploy-dir", metavar="MAPPA", default=None,
                        help="a `--deploy-skip` mappája (a ciklus `test-report/dev-test/`-je)")
    parser.add_argument("--sandbox", action="store_true",
                        help="a próba-telepítés a kör lépéseként: a projekt `.alespec-hooks/sandbox.sh` "
                             "hookja (`down` → `up` → `smoke` → bukáskor `diag` → `down`), ha a ciklus a "
                             "telepítést érinti és a `Próba-telepítés` `homokozó` / `helyi klaszter`; a kör "
                             "`results.json`-jához fűz (`sandbox` kategória), a `sandbox-log.md` a kör "
                             "mappájába. exit 0 zöld vagy kimondott kimaradás · 1 bukott · 4 környezeti "
                             "hiba · 2 ellentmondás / ismeretlen hook-kód")
    parser.add_argument("--deploy-affected", metavar="CIKLUS", default=None,
                        help="a ciklus érinti-e a telepítést: teljes flow-ban a terv `Telepítést érint` "
                             "mezője, quick-flow ciklusban a diff (a fő branch óta) és a `spec-plan.md` "
                             "útvonalai a `Telepítési fájlok` mintáira; exit 0 igen · 1 nem")
    parser.add_argument("--version", default=None,
                        help="a `--sandbox` telepítendő verziója (alap: ciklus-címke "
                             "`<VERSION>-cycle-NN-<rövid commit>`; a ciklusvég hurka a léptetett verziót adja)")
    parser.add_argument("--require-env", action="store_true",
                        help="a `--lint` mellett: a cellák olyan `${VAR}` hivatkozása, amely se a "
                             "környezetben, se a `.alespec-secrets/` mappában nincs, hiba (a validálás "
                             "belépője így a kör ELŐTT áll meg, név szerint)")
    parser.add_argument("--append", action="store_true",
                        help="a kör-mappa MEGLÉVŐ `results.json`-jához fűz, nem írja felül "
                             ": a validálási kör gyors és nehéz menetei így EGY "
                             "bizonyítékot adnak. A `started_at` a legkorábbi marad (TR7), "
                             "az ugyanolyan nevű kategória sora cserélődik (újrafuttatás), "
                             "eltérő `cycle`/`table_source`/`commit`/`dirty` esetén exit 2. Ha még nincs "
                             "`results.json`, a futás a szokásos módon ír")
    args = parser.parse_args()
    if args.deploy_state:
        return deploy_state_main(args.conventions)
    if args.deploy_success:
        return deploy_success_main(args.conventions, args.deploy_success)
    if args.deploy_skip is not None:
        target = args.deploy_dir
        if not target:
            print("HIBA: a --deploy-skip mellé a --deploy-dir <a ciklus test-report/dev-test/ mappája> kell",
                  file=sys.stderr)
            return 2
        return deploy_skip_main(args.conventions, target, args.deploy_skip)
    if args.deploy_failure:
        return deploy_failure_main(args.conventions, args.deploy_failure)
    if args.sandbox:
        return sandbox_main(args)
    if args.deploy_affected:
        yes, why = cycle_deploy_affected(args.deploy_affected, args.conventions, args.repo)
        from lang_keys import lang
        words = ("YES", "NO") if lang() == "en" else ("IGEN", "NEM")
        print(f"{words[0] if yes else words[1]}: {why}")
        return 0 if yes else 1
    if not args.round_dir and not args.lint:
        parser.error("a --round-dir kötelező (csak a --lint futhat nélküle)")
    # A `.alespec-secrets/` mappa titkai a cellák `${VAR}` hivatkozásaihoz — az env var nyer,
    # csak a név íródik ki (a `sonar-gate.py` / `static-checks.py` mintája).
    from_secrets = set(load_secrets())
    # A kör KEZDETE — a report-gate-check.py frissesség-padlója (TR7) ebből dolgozik:
    # a results.json a futás VÉGÉN íródik, tehát a saját mtime-ja padlóként
    # minden, a körben keletkezett artefaktumot elavultnak minősítene.
    started_at = time.time()
    commit, dirty = code_state(args.repo)

    if args.table_source == "conventions":
        table_file = Path(args.conventions)
        table_section = sec("cv_test_execution")
        # Cikluson kívüli futás (KT5) — nincs ciklus-mappa; KIVÉVE, ha a kör-mappa egy
        # ciklus `test-report/` fája alá mutat: a quick-flow ciklus validálása a
        # projekt-szintű táblából futtat, a saját körébe — az ciklus-bizonyíték.
        cycle = cycle_of_round_dir(args.round_dir)
        if not table_file.exists():
            print(f"HIBA: nincs ilyen conventions.md: {table_file}", file=sys.stderr)
            return 2
    else:
        if not args.plan_file:
            print("HIBA: `--table-source plan` mellett a plan.md útvonala kötelező "
                  "(pozicionális argumentum).", file=sys.stderr)
            return 2
        table_file = Path(args.plan_file)
        table_section = sec("machine_run_table")
        if not table_file.exists():
            print(f"HIBA: nincs ilyen plan: {table_file}", file=sys.stderr)
            return 2
        cycle = table_file.parent
    plan = table_file
    table_text = table_file.read_text(encoding="utf-8")
    matrix = parse_matrix(table_text, table_section)
    if args.lint and matrix:
        return lint_main(args, table_file, table_text, table_section, cycle, from_secrets)
    if not matrix:
        if args.table_source == "conventions":
            print(f"HIBA: a {table_file} nem tartalmaz `## {table_section}` szekciót "
                  f"projekt-szintű futtatási táblával (KT1). Ez a `00-project-setup` "
                  f"kötelező szekciója — pótold a felhasználóval egyeztetve, mielőtt "
                  f"cikluson kívül futtatnál.", file=sys.stderr)
        else:
            print(f"HIBA: a plan.md nem tartalmaz `### {table_section}` szekciót (TR4). "
                  "Ez a 03 fázis hiánya — essen vissza a hívó a `test-runner` subagentre, "
                  "és jelezze a plan kiegészítésének igényét.", file=sys.stderr)
        return 2

    matrix_all = matrix
    # A legacy `Fázis` cellák felderítése a WARN-hoz MINDEN soron megtörténik —
    # a fázis-szűrő ugyanis kiejtené azokat a sorokat, amelyekről épp szólni kell.
    for _row in matrix:
        row_phases(_row)
    warn_legacy_phases()
    warn_retired_phases()
    if _UNKNOWN_PHASE_CELLS:
        print("HIBA (PH1): ismeretlen `Fázis` érték a táblában — "
              + "; ".join(sorted(_UNKNOWN_PHASE_CELLS))
              + ". Az érvényes értékek: `implement` · `validate` · `dev-test` (vesszős "
                "felsorolásban), `—` = nem fázis-kötött. Ismeretlen értékre a szkript NEM "
                "találgat és nem esik vissza — javítsd a tábla cellát, és futtasd újra. "
                "Semmi nem futott.", file=sys.stderr)
        return 3
    # A `dev-test` csak deploy-szekció mellett érvényes — a tábla soraiban és a
    # `--phase` kapcsolóban is. Deploy nélkül egy ilyen sor soha nem futna le.
    dev_rows = explicit_dev_test_rows(matrix)
    if (dev_rows or args.phase == "dev-test") and not deploy_command(args.conventions):
        where = (f"a tábla sorai: {', '.join(f'`{c}`' for c in dev_rows)}" if dev_rows
                 else "a `--phase dev-test` kapcsoló")
        print(f"HIBA (PH1): a `dev-test` fázis csak akkor érvényes, ha a `{args.conventions}` "
              f"`## {sec('cv_deploy')}` szekciója ki van töltve (a `{fld('f_deploy_command')}` "
              f"mezőben valós parancs áll) — {where}. Deploy nélkül nincs mire futtatni a "
              "dev-tesztet. Vagy a deploy-szekciót töltsd ki, vagy a cellából vedd ki a "
              "`dev-test` értéket. Semmi nem futott.", file=sys.stderr)
        return 3
    # a csak `post-merge`-ként jelölt (megszűnt) sor semmilyen fázisban nem fut
    matrix = [r for r in matrix if row_phases(r)]
    # A dev-teszt két forrásból, egy körben: a ciklus saját `dev-test` sorai és a
    # `conventions.md` projekt-táblájának állandó `dev-test` készlete.
    if args.phase == "dev-test" and args.table_source == "plan":
        extra = project_dev_test_rows(args.conventions, matrix)
        if extra:
            print("· a dev-teszt a projekt állandó készletét is futtatja: "
                  + ", ".join(f"`{r['kategoria']}`" for r in extra))
        matrix = matrix + extra
    if args.phase != "all":
        matrix = [r for r in matrix if args.phase in row_phases(r)]
        if not matrix:
            print(f"MEGJEGYZÉS (PH1): a tábla egyetlen kategóriája sem fut a `{args.phase}` "
                  f"fázisban ({len(matrix_all)} sorból) — nincs mit futtatni.")
            return 0

    # A `sandbox` sor deklaráció: a próba-telepítés a kör külön, utolsó tesztlépése
    # (`--sandbox`), nem a tábla-futás része — itt nem futtatjuk a parancsát.
    if any(r["kategoria"].lower() == SANDBOX_CATEGORY for r in matrix):
        print("· a `sandbox` sor a próba-telepítés deklarációja — a kör utolsó tesztlépése "
              "futtatja (`run-tests.py --sandbox`), a tábla-futás nem")
        matrix = [r for r in matrix if r["kategoria"].lower() != SANDBOX_CATEGORY]
        if not matrix:
            return 0
    selected = matrix
    if args.only:
        wanted = {o.lower() for o in args.only}
        selected = [r for r in matrix if r["kategoria"].lower() in wanted]
        missing = wanted - {r["kategoria"].lower() for r in matrix}
        if missing:
            print(f"HIBA: ismeretlen kategória a táblában: {', '.join(sorted(missing))}",
                  file=sys.stderr)
            return 2
    elif args.type != "all":
        want = "gyors" if args.type == "gyors" else "nehéz"
        selected = [r for r in matrix
                    if r["tipus"].startswith(want[:4]) or r["tipus"].startswith("nehe" if want == "nehéz" else "gyor")]
    if not selected:
        print(f"HIBA: a táblában nincs `{args.type}` típusú kategória "
              f"(fázis-szűrő: {args.phase}).", file=sys.stderr)
        return 2

    round_dir, phase_dir = normalize_round_dir(args.round_dir, cycle)
    central = is_central_run(args.round_dir)
    if str(round_dir).replace("\\", "/") != str(args.round_dir).replace("\\", "/").strip("/"):
        print(f"MEGJEGYZÉS (TR5/c): a --round-dir értéke `{args.round_dir}` volt, "
              f"a szkript repó-relatív alakra normalizálta: `{round_dir}`.")
    round_dir.mkdir(parents=True, exist_ok=True)
    # --append: a keveredés-őr a futtatás ELŐTT fut, ne egy lefutott kör után
    # derüljön ki, hogy a bizonyítéka nem írható ki.
    if args.append and not args.dry_run:
        pre_json = Path(args.json) if args.json else round_dir / "results.json"
        if pre_json.exists() and append_results(pre_json, {
                "started_at": started_at,
                "cycle": None if central else (cycle.name if cycle else None),
                "table_source": args.table_source,
                "commit": commit, "dirty": dirty,
                "results": [], "suggestions": []}) is None:
            return 2
    print(f"REPORT_PHASE_DIR={phase_dir}   ← EZT az alakot várják a conventions.md "
          f"riport-parancsai (a `<phase-dir>` helyőrző / a környezeti változó); "
          f"soha ne a fenti teljes útvonalat.")

    sys.stdout.flush()
    # A statikus tábla-ellenőrzések a tábla MINDEN során futnak (a fázis- és a
    # típus-szűrés nem rejthet el egy hibás sort a következő fázis elől); megállítani
    # csak a most futó sorok hibája állít meg, a többi figyelmeztetés.
    selected_names = {r["kategoria"] for r in selected}
    # A cella-ellenőrzés (a `--lint` biztos szabályai) is minden soron: egy most nem
    # futó sor hibás cellája így már ebben a fázisban látszik.
    for item in lint_run_table(table_text, table_section)[1]:
        if item["sulyossag"] == MUST:
            later = "" if item["kategoria"] in selected_names else " (a sor most nem fut)"
            print(f"WARN (lint){later}: " + format_finding(item), file=sys.stderr)
    mismatch_all = check_environment_mismatch(matrix_all)
    mismatch = [m for m in mismatch_all if m[0] in selected_names]
    for kat, env, field, hit in mismatch_all:
        if kat not in selected_names:
            print(f"WARN (EV5): a most nem futó `{kat}` [{env}] sor {field} cellája lokális "
                  f"célra mutat (`{hit}`) — a saját fázisában meg fog állni; javítsd most.",
                  file=sys.stderr)
    if mismatch:
        print("HIBA (EV5) — nem-lokális kategória LOKÁLIS célra mutat:", file=sys.stderr)
        for kat, env, field, hit in mismatch:
            print(f"  ✗ {kat} [{env}] / {field}: `{hit}`", file=sys.stderr)
        print("\nEz az a hibaosztály, ahol minden teszt zöld lesz, miközben a telepített "
              "komponenst senki nem szólította meg. A parancs célpontját a deklarált "
              "környezethez kell igazítani (a plan.md gépi futtatási táblájában), vagy a "
              "kategória `Környezet` oszlopát kell `lokális`-ra javítani, ha tényleg ott fut.",
              file=sys.stderr)
        return 4

    # ── EV7 — env-változó kötés (JAVASLAT-szint, a futtatás ELŐTT) ──
    # A kilépő kódot SZÁNDÉKOSAN nem befolyásolja: egy szokatlan, de működő
    # kapcsoló-átadás (pl. `pytest.ini`-ből vagy conftest-ből olvasott név)
    # hamis pozitív lenne, és egy futást megállító hamis pozitív a legdrágább
    # hiba. A kimenetben viszont ott áll, és a `results.json` `suggestions`
    # tömbjébe is bekerül — a kör naplója így hordozza.
    env_findings, env_skipped = check_env_binding(selected, args.repo)
    ev7_notes = []
    for kat, kornyezet, unbound, tipus, n_files in env_findings:
        loud = len(unbound) == 1 and (tipus or "").startswith("neh")
        ev7_notes.append(
            ("🔴 " if loud else "") +
            f"[EV7] a `{kat}` ({kornyezet}) parancsa "
            + ", ".join(f"`{v}=…`" for v in unbound)
            + f"-t állít, de {'ez a változónév' if len(unbound) == 1 else 'ezek a változónevek'} "
              f"a futtatott teszt-kódban nem szerepel{'nek' if len(unbound) > 1 else ''} "
              f"({n_files} fájlt néztünk át) — a beállítás DEKORÁCIÓ: a futás ugyanaz, mint "
              f"lokálisan, miközben minden bizonyíték `{kornyezet}`-nek látszik. Vagy a kód "
              f"olvassa be a változót, vagy a parancs a TÉNYLEGES kapcsolót használja")
    for kat, variables in env_skipped:
        ev7_notes.append(
            f"[EV7] a `{kat}` parancsa " + ", ".join(f"`{v}`" for v in variables)
            + " változót állít, de a parancsból nem sikerült létező teszt-útvonalat "
              "kiolvasni — a kötés nem ellenőrizhető (a check kimarad)")
    for note in ev7_notes:
        print(f"  {'✗' if note.startswith('🔴') else '·'} {note}")
    sys.stdout.flush()

    collisions_all = check_placeholder_collision(matrix_all, round_dir, phase_dir)
    collisions = [c for c in collisions_all if c[0] in selected_names]
    for kat, field, text in collisions_all:
        if kat not in selected_names:
            print(f"WARN (TR5/c): a most nem futó `{kat}` sor {field} cellájában dupla "
                  f"útvonal-prefix: {text}", file=sys.stderr)
    if collisions:
        print("HIBA (TR5/c) — dupla útvonal-prefix a gépi futtatási tábla parancsaiban:",
              file=sys.stderr)
        for kat, field, text in collisions:
            print(f"  ✗ {kat} / {field}: {text}", file=sys.stderr)
        print("\nA `{round}` helyőrző a TELJES, repó-relatív kör-mappa "
              f"(`{round_dir}`) — nem szabad `test-report/` elé írni. Ha a parancs "
              "a `test-report/`-hoz relatív fázis-mappát várja, használd a `{phase}` "
              f"helyőrzőt (`{phase_dir}`). Javítsd a plan.md gépi tábláját, "
              "ne a szkriptet.", file=sys.stderr)
        return 3

    if args.dry_run:
        for row in selected:
            print(f"{row['kategoria']} [{row['tipus']}] @ {(row.get('kornyezet') or '—').strip()}: "
                  f"{subst(row['parancs'], round_dir, phase_dir)}")
            for label, key in (("előkészítés", "elokeszites"), ("előfeltétel", "elofeltetel"), ("takarítás", "takaritas")):
                if not is_empty(row[key]):
                    for part in split_commands(row[key]):
                        print(f"    {label}: {subst(part, round_dir, phase_dir)}")
        return 0

    # A cellák `${VAR}` hivatkozásai: ami se a környezetben, se a `.alespec-secrets/` mappában
    # nincs, az a kör ELŐTT állít meg, név szerint — nem a kategória bukásaként.
    missing_vars = unresolved_variables(selected)
    if missing_vars:
        print("HIBA (környezet): a gépi futtatási tábla cellái olyan változóra hivatkoznak, "
              "amely se a környezetben, se a `.alespec-secrets/` mappában nincs beállítva:",
              file=sys.stderr)
        for name, cats in missing_vars.items():
            print(f"  ✗ ${{{name}}} — {', '.join(f'`{c}`' for c in cats)}", file=sys.stderr)
        print("\nÁllítsd be a változót (`.alespec-secrets/<fájl>`: `NÉV=érték`, vagy env var), és "
              "futtasd újra. Semmi nem futott.", file=sys.stderr)
        return 4

    results = []
    any_fail = False
    any_env = False
    tb3_notes = []          # TB3 — futásidő-heurisztika, SOHA nem FAIL (BD12)
    for row in selected:
        cat = row["kategoria"]
        cmd = subst(row["parancs"], round_dir, phase_dir)
        entry = {"kategoria": cat, "tipus": row["tipus"], "fazis": sorted(row_phases(row)),
                 "forras": row.get("forras", args.table_source),
                 "parancs": cmd,
                 "kornyezet": (row.get("kornyezet") or "").strip() or "—",
                 "passed": 0, "failed": 0, "skipped": 0, "failed_items": [],
                 "eredmeny": None, "status": "FAIL"}

        # Az `Előkészítés` (stack-indítás, csomag-építés) és az `Előfeltétel` (elérhetőségi
        # próba) bukása KÖRNYEZETI hiba, nem tesztbukás: `ENV` státusz, a futás végén
        # `exit 4` — a hurok nem ad belőle javító tételt, és nem számolja. A `Takarítás`
        # ilyenkor is lefut, ha az előkészítés elindult.
        env_fail = None
        for label, key in (("előkészítés", "elokeszites"), ("előfeltétel", "elofeltetel")):
            if env_fail or is_empty(row.get(key) or ""):
                continue
            for pre in split_commands(row[key]):
                pre = subst(pre, round_dir, phase_dir)
                if not pre:
                    continue
                code, out, _ = run_shell(pre, args.repo, args.timeout)
                if code != 0:
                    env_fail = (label, pre, f"[exit {code}]\n" + out)
                    break
        if env_fail:
            label, pre, out = env_fail
            entry["status"] = "ENV"
            entry["failed_items"] = [f"{cat}: az {label} bukott (`{pre}`, {out.splitlines()[0].strip('[]')}) — környezeti hiba"]
            entry["log_tail"] = out[-800:]
            any_env = True
            if not is_empty(row.get("elokeszites") or "") and not is_empty(row["takaritas"]):
                for post in split_commands(row["takaritas"]):
                    post = subst(post, round_dir, phase_dir)
                    if post:
                        run_shell(post, args.repo, args.timeout)
            results.append(entry)
            continue

        row_started = time.time()
        code, output, elapsed = run_shell(cmd, args.repo, args.timeout)
        entry["exit_code"] = code
        entry["elapsed_s"] = round(elapsed, 1)
        cached = CACHE_RE.search(output or "")

        parsed = None
        stale_note = None
        result_file = subst(row["eredmeny"], round_dir, phase_dir)
        if not is_empty(result_file):
            src = Path(args.repo) / result_file
            if not src.exists():
                src = Path(result_file)
            if not src.exists():
                # a futtató a kör-mappán kívül írhat (a build saját mappájába): glob is lehet
                matches = sorted(Path(args.repo).glob(result_file)) if any(ch in result_file for ch in "*?[") else []
                fresh = [m for m in matches if m.stat().st_mtime >= row_started - 2]
                if matches and not fresh:
                    stale_note = (f"a `{result_file}` eredményfájl(ok) régebbi(ek) a futás kezdeténél — "
                                  "a teszt valószínűleg nem futott (gyorsítótárból jött)")
                src = fresh[-1] if fresh else Path("/nonexistent")
            elif src.stat().st_mtime < row_started - 2:
                stale_note = (f"a `{result_file}` eredményfájl régebbi a futás kezdeténél — a teszt "
                              "valószínűleg nem futott (gyorsítótárból jött); a darabszám nem ebből a futásból")
                src = Path("/nonexistent")
            if src.exists():
                dest = round_dir / Path(result_file).name
                if src.resolve() != dest.resolve():
                    try:
                        shutil.copy(src, dest)
                    except Exception:
                        dest = src
                entry["eredmeny"] = str(dest)
                if row["formatum"].startswith("junit"):
                    parsed = parse_junit(dest)
                    all_zero, n_cases = junit_zero_time(dest)
                    if all_zero and n_cases:
                        tb3_notes.append(
                            f"[TB3] javaslat: a `{cat}` kategória minden tesztje 0.000 s alatt "
                            f"futott le ({n_cases} eset) — ha a kategória hálózati hívást, "
                            "konkurenciát vagy I/O-t tesztel, ez üres vázra utalhat. "
                            "Nem blokkol; a TB1/TB2 kapu a mérvadó.")
        if parsed is None and not (stale_note or cached):
            parsed = parse_text(output)

        if stale_note or cached:
            note = stale_note or (f"a futtató kimenete szerint a teszt-task gyorsítótárból jött "
                                  f"(`{cached.group(0).strip()}`) — a teszt nem futott")
            entry["megjegyzes"] = note
        if (stale_note or cached) and parsed is None:
            # nincs friss darabszám: ez nem bizonyíték — a kör nem fogadja el zöldnek
            entry["status"] = "FAIL"
            entry["failed_items"] = [f"{cat}: {entry['megjegyzes']}"]
        elif parsed is None:
            entry["status"] = "PASS" if code == 0 else "FAIL"
            entry["megjegyzes"] = ("nem sikerült darabszámot kinyerni — "
                                   "csak a kilépő kód áll rendelkezésre (TR1 gyenge bizonyíték)")
            if code != 0:
                entry["failed_items"] = [f"{cat}: a parancs {code} kilépő kóddal bukott"]
        else:
            passed, failed, skipped, names = parsed
            entry.update(passed=passed, failed=failed, skipped=skipped, failed_items=names)
            if passed + failed + skipped == 0:
                entry["status"] = "FAIL"
                entry["failed_items"] = [f"{cat}: 0 teszt futott"]
                entry["megjegyzes"] = "TR2 — a 0 futtatott teszt FAIL, nem PASS"
            elif failed > 0 or code != 0:
                entry["status"] = "FAIL"
                if not names:
                    entry["failed_items"] = [f"{cat}: {failed} teszt bukott"]
            else:
                entry["status"] = "PASS"

        if entry["status"] == "FAIL":
            any_fail = True
            entry["log_tail"] = output[-1500:]

        if not is_empty(row["takaritas"]):
            for post in split_commands(row["takaritas"]):
                post = subst(post, round_dir, phase_dir)
                if post:
                    run_shell(post, args.repo, args.timeout)

        results.append(entry)

    # ── EV6 — forgalmi bizonyíték a futtatás UTÁN ──
    audit_paths, audit_skip = audit_artifacts(args.conventions)
    traffic = check_traffic_evidence(selected, round_dir, audit_paths, started_at)
    suggestions = list(ev7_notes) + list(tb3_notes)
    for kategoria, host, detail, strong in traffic:
        msg = (f"[EV6] a `{kategoria}` kategória nem-lokális környezetre szól, de a körben "
               f"keletkezett bizonyítékok egyike sem tartalmazza a `{host}` címet — "
               f"a teszt vagy nem futott, vagy nem oda futott ({detail})")
        if audit_paths is None or not strong:
            reason = audit_skip if audit_paths is None else "nincs ellenbizonyíték (lokális cím)"
            suggestions.append(msg + f" · a check csak JAVASLAT: {reason}")
        else:
            suggestions.append("[EV6-FAIL] " + msg)
            for entry in results:
                if entry["kategoria"] == kategoria:
                    entry["status"] = "FAIL"
                    entry.setdefault("failed_items", []).append(f"EV6: nincs forgalmi bizonyíték ({host})")
                    any_fail = True

    # KT6/a — BIZONYÍTÉK-TŰZFAL. A `test-runs/` alatti futás SOHA nem
    # ciklus-bizonyíték: nincs mihez joinolnia (`DoD-NN`/`TS-NN` lefedettség,
    # TR7 frissesség, RUN1 kör-lefedettség mind ciklus-fogalom). A jelölő
    # EXPLICIT `null`, nem hiányzó kulcs: a `dod-check.py` és a
    # `report-gate-check.py` így a bizonyíték-fájlból is látja, mit kapott.
    out_json = Path(args.json) if args.json else round_dir / "results.json"
    payload = {"started_at": started_at,
               "cycle": None if central else (cycle.name if cycle else None),
               "table_source": args.table_source,
               "commit": commit,
               "dirty": dirty,
               "results": results,
               "suggestions": suggestions}
    if args.append and out_json.exists():
        merged = append_results(out_json, payload)
        if merged is None:
            return 2
        payload = merged
    with open(out_json, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=2)

    print(f"Teszt-futtatás — kör-mappa: {round_dir}")
    for e in results:
        mark = {"PASS": "✓", "ENV": "⚠", "NOT_RUN": "·"}.get(e["status"], "✗")
        print(f"  {mark} {e['kategoria']} [{e['tipus']}] @ {e.get('kornyezet', '—')} · fázis: {', '.join(e.get('fazis') or []) or '—'} — `{e['parancs']}` → "
              f"{e['passed']} passed / {e['failed']} failed / {e['skipped']} skipped"
              + (f"  ({e['elapsed_s']}s)" if e.get("elapsed_s") else ""))
        if e.get("megjegyzes"):
            print(f"      megjegyzés: {e['megjegyzes']}")
        for name in e["failed_items"][:15]:
            print(f"      ✗ {name}")
    for msg in suggestions:
        if msg in ev7_notes:
            continue            # már kiírtuk a futtatás ELŐTT (EV7)
        print(f"  {'✗' if msg.startswith('[EV6-FAIL]') else '·'} {msg}")
    print(f"  results.json: {out_json}"
          + (f" (--append: {len(payload['results'])} kategória összesen)" if args.append else ""))
    if central:
        print("  🔴 KÖZPONTI FUTÁS: ez az eredmény NEM ciklus-bizonyíték — a "
              "`results.json` `cycle` mezője `null`, és a `07` kapui "
              "(`dod-check.py`, `report-gate-check.py`) a `test-runs/` alatti "
              "útvonalat visszautasítják.")
    if any_env:
        from lang_keys import ui
        print("  ⚠ ENV: " + ui("env_stop"))
        print("VERDICT: ENV")
        return 4
    print("VERDICT: " + ("FAIL" if any_fail else "PASS"))
    return 1 if any_fail else 0


if __name__ == "__main__":
    sys.exit(main())
