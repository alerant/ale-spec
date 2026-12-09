#!/usr/bin/env python3
"""Teszt-futtató a plan.md gépi táblájából — a nyers teszt-log soha nem kerül
LLM-kontextusba (07-validate, TR1/TR2).

Miért kell: ma az `as-test-runner` subagent minden körben újraolvassa a `plan.md`-t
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
`started_at` a legkorábbi marad (TR7), eltérő `cycle`/`table_source`/`commit`/`dirty`/
`code_fingerprint` esetén exit 2 (az ujjlenyomatnál a hiba sora megnevezi az eltérő
fájlokat, és a nem követett fájlnál a `.gitignore`-ba vételt javasolja).

LINT MÓD (`--lint`): a tábla MINDEN sorának statikus ellenőrzése, futtatás
nélkül, a `--phase`/`--type` szűrés előtt — exit 0 tiszta, 1 kötelező javítás
(a `G3`–`G5` heurisztika és az EV7 csak javaslat). A `--require-env` mellett a
be nem állított `${VAR}` is hiba. A `--round-dir` itt nem kell. PS1: ha a
`conventions.md` deploy-szakasza `ready`, a táblában (vagy a projekt-táblában)
`package-smoke` sor kell — a csomag a cél-környezet konfigurációjával a ciklusvégi
deploy előtt is elinduljon —, vagy a szakaszban kimondott kivétel
(`package-smoke: none — <ki, mikor, miért>`; indok nélkül a `--deploy-state` hibája).

TERMÉK-VÁLTOZÁS (`--product-change <ciklus> [--base <ref>]`): a ciklus fő ág óta változott fájljai
(a munkafával és a nem követett, nem gitignore-olt fájlokkal; a `specs/`, a `docs-generated/`, a
`test-runs/`, a `README*`, a `.gitignore`, a keret fájljai és a tisztán léptetett fájlok nélkül) a
`conventions.md` `## Tesztelési segédkód` globjaihoz mérve: `PRODUCT-CHANGE: yes|no — <ok>`, `no`-nál
alatta a segédkód-fájlok. `yes`: vegyes diff, telepítési `files` találat, a `conventions.md` a
segédkód-szakaszon kívül is változott, hiányzó / üres szakasz, üres diff, No-VCS. A `--base` nélkül a
`conventions.md` `Fő branch`-e (`origin/<név>`, majd `<név>`). `exit 0`; hiányzó vagy hibás
`conventions.md` → `exit 2`. A döntést a validálás belépője, a PR-kör, a ciklusvég léptetése és a
záró kapu is ezzel a függvénnyel (`cycle_product_change`) méri; a kapcsoló a kézi diagnózisé.

DEPLOY-ÁLLAPOT: `--deploy-state` a szakasz állapota, a `Csomag tárolója`, a
`Hiba-diagnosztika` és az utolsó sikeres deploy nyoma (`.alespec-env/deploy.env`
`DEPLOY_LAST_SUCCESS`; hiányzó érték = a lánc még nem futott, nem hiba), a
`Telepítést érintő változások` feltételei és két mezője (`Dev deploy a validálásban`,
`Dev deploy útvonala`), a próba-telepítés állapota és módja, és a
`.alespec-hooks/sandbox.sh` állapota (kitöltve · váz · hiányzik) — a hiányzó vagy
ellentmondásos mező, és a `ready` próba-célnál a váz-hook `exit 2`; az `undecided`
(még nincs eldöntve) `HTTPS mindenhol` szintén `exit 2`, kivéve `--allow-undecided`
mellett (az `00` saját kapuja);
`--deploy-success <verzió>` ezt a nyomot írja; `--deploy-failure <mappa>` a bukás-ág
gépi része: előbb a diagnosztika (`diagnostics.log`), utána a visszaállítás.

KÓDÁLLAPOT: a `results.json` rögzíti, MILYEN KÓDON futott a kör — `commit`
(a `git rev-parse HEAD` a kör indításakor) és `dirty` (`true`, ha egy KÖVETETT fájlon
commitolatlan változás volt: `git status --porcelain --untracked-files=no`). Az
untracked fájlok szándékosan kimaradnak: a kör saját riportjai, a build- és a
Sonar-kimenet különben a második menettől mindent `dirty`-vé tennének. Mellettük a
`code_fingerprint`: a ciklus kódjának ujjlenyomata a munkafa szerinti tartalomból (a
követett és a nem gitignore-olt új fájlok útvonala és blob-azonosítója, `sha256`-tal
összegezve; a `specs/`, a `docs-generated/`, a `README*` és a keret fájljai nélkül —
`framework_files.py`), és a `code_tree` (a munkafa ideiglenes git-fája — ebből nevezhetők
meg az eltérő fájlok), és a `fingerprint_version` (a képlet változata; a `.gitignore` nem kód).
Két nem megállító figyelmeztetés: a kör elején a validált kódba került, nem követett fájlok
(a záró commit csak `--add`-dal viszi őket), a futás után a tesztfutás által a munkafába írt,
nem követett, nem gitignore-olt utak (a kör `test-report/` mappáján és a `test-runs/`-on kívül,
a `specs/` alatt is) — a `results.json` alakja ettől nem változik. A PR nélküli ciklusvég és a PR-kör kihagyása (`pr-round.py`) ezzel
veti össze a commitolt kódot: egyezésnél a javító hurok commitolatlan javításain futott
(`dirty: true`) zöld kör is érvényes. No-VCS projektben (vagy ha a `git` nem érhető el)
mind `null`. A cikluson kívüli futás (`"cycle": null`) ugyanígy rögzíti.

Kilépő kód: 0 = minden futtatott kategória zöld
            1 = legalább egy kategória bukott (vagy 0 tesztet futtatott — TR2)
            2 = használati hiba: nincs gépi tábla a planban, vagy a megadott
                kategória nem szerepel benne → **ilyenkor a hívó az `as-test-runner`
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

from lang_keys import commands, fld, sec, st, ui

# A tábla bontása, a cellák `;`-darabolása és a lint a közös parser-modulban él:
# a kapu (`analyze-gate-check.py`) és ez a futtató UGYANAZT a cellát látja.
from doc_parsers import (DEPLOY_OPEN, DEPLOY_SKIP_MARK, EMPTY, USER_SKIP_MARK, MUST, SANDBOX_HOOK, builds_deployer, cell_variables,
                         deploy_state, dev_test_env_local, dev_test_report_path, env_is_local as _shared_env_is_local,
                         last_dev_test_attempt, sandbox_hook_state,
                         format_finding, is_empty, lint_run_table, parse_matrix,
                         row_workdir, split_commands, unresolved_variables)
from secrets_env import load_secrets
import framework_files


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
                                f'{ui("rt_empty_cell") if not raw else raw}')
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
        _UNKNOWN_PHASE_CELLS.add(ui("rt_unknown_vars", v1=row.get("kategoria") or "?", raw=raw, v2=", ".join(unknown)))
        return set()
    return out


def warn_retired_phases():
    """Egyszeri WARN a megszűnt `post-merge` értékről."""
    if not _RETIRED_PHASE_CELLS:
        return
    print(ui("rt_postmerge_gone") + "; ".join(sorted(_RETIRED_PHASE_CELLS))
          + ui("rt_postmerge_gone_tail"),
          file=sys.stderr)


def warn_legacy_phases():
    """Egyszeri WARN a legacy `Fázis` cellákról."""
    if not _LEGACY_PHASE_CELLS:
        return
    print(ui("rt_legacy_phase")
          + "; ".join(sorted(_LEGACY_PHASE_CELLS))
          + ui("rt_legacy_phase_tail"), file=sys.stderr)


# A build-eszköz jelzése, hogy a teszt-task nem futott, hanem a gyorsítótárból jött
# (Gradle: `> Task :test UP-TO-DATE` / `FROM-CACHE`).
CACHE_RE = re.compile(r"^>?\s*Task\s+\S*test\S*\s+(UP-TO-DATE|FROM-CACHE)\s*$", re.MULTILINE | re.IGNORECASE)


def deploy_command(conventions_path):
    """A `conventions.md` deploy-szakaszának parancsa, ha az állapota `ready`; különben None.

    A `dev-test` fázis CSAK e mellett fut: a többi állapot (`not-needed`,
    `needed`, `planned`) mellett nincs mire futtatni a dev-tesztet. Az olvasás a közös
    `deploy_state`-é."""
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
def env_is_local(value):
    """A futtató szabálya: az üres `Környezet` cella lokális (a közös `doc_parsers` függvény)."""
    return _shared_env_is_local(value, empty_is_local=True)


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
        return None, ui("rt_w_none", v1=conventions_path or 'conventions.md')
    module = _load_report_gate_module()
    if module is None:
        return None, ui("rt_c128")
    section = module.extract_section(Path(conventions_path).read_text(encoding="utf-8"))
    if not section:
        return None, ui("rt_c129")
    rows = module.parse_rows(section)
    # az artefaktum mindig a sor utolsó eleme (a `Futtatási kategóriák` oszlop óta az ötödik cella)
    paths = [r[-1] for r in rows if r[-1].lower() not in module.EMPTY_VALUES]
    if not paths:
        return None, ui("rt_c130")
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
                detail = (ui("rt_c146", v1=len(fresh), name=local_hit.name))
                strong = True
            else:
                detail = (ui("rt_c147", v1=len(fresh)))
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


LATEST_NAME = "latest.json"


def update_latest(round_dir, results, repo="."):
    """`test-runs/latest.json` (KT5): kategóriánként az utolsó futás útvonala és összegzése — fájl,
    nem link. Csak a most futtatott kategóriák kulcsa változik; a többi marad. A kör-mappa alakja
    `test-runs/<kategória>/<YYYY-MM-DDTHH-MMZ>/<env>`; más alaknál nem ír (→ None)."""
    parts = [x for x in str(round_dir).replace("\\", "/").strip("/").split("/") if x and x != "."]
    if len(parts) != 4 or parts[0] != CENTRAL_RUN_ROOT:
        return None
    _root, _cat, stamp, env = parts
    path = Path(repo) / CENTRAL_RUN_ROOT / LATEST_NAME
    try:
        data = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    except (OSError, ValueError):
        data = {}
    if not isinstance(data, dict):
        data = {}
    for e in results:
        cat = e.get("kategoria")
        if not cat or e.get("status") == "NOT_RUN":
            continue
        data[cat] = {"path": "/".join(parts), "env": env, "finished_at": stamp,
                     "verdict": "PASS" if e.get("status") == "PASS" else "FAIL",
                     "passed": e.get("passed", 0), "failed": e.get("failed", 0),
                     "skipped": e.get("skipped", 0)}
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    return path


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
        return 124, ui("rt_c136", timeout=timeout), time.time() - started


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


# A szöveges kimenet tesztenkénti sorai — a `dod-check.py` tesztnév-bizonyítéka ezekből is
# igazolható, nem csak JUnit XML-ből: egy riport-eszköz nélküli projekt (`unittest -v`,
# `pytest -v`) DoD-pontja különben soha nem lehetne ✓.
UNITTEST_CASE_RE = re.compile(r"^(\w+) \(([\w.]+)\)(?:\n[^\n]*?)? \.\.\. (ok|FAIL|ERROR|skipped|expected failure|unexpected success)\b",
                              re.MULTILINE)
PYTEST_CASE_RE = re.compile(r"^([\w/.\-]+)::(?:(\w+)::)?([\w\[\]\-.]+) (PASSED|FAILED|ERROR|SKIPPED|XFAIL|XPASS)\b",
                            re.MULTILINE)
_CASE_STATE = {"ok": "PASS", "expected failure": "PASS", "PASSED": "PASS", "XFAIL": "PASS",
               "FAIL": "FAIL", "ERROR": "FAIL", "unexpected success": "FAIL", "FAILED": "FAIL", "XPASS": "FAIL",
               "skipped": "SKIP", "SKIPPED": "SKIP"}


def text_cases(output):
    """[{name, classname, status}] a `unittest -v` és a `pytest -v` tesztenkénti soraiból."""
    cases = []
    for m in UNITTEST_CASE_RE.finditer(output or ""):
        cls = m.group(2)
        if cls.endswith("." + m.group(1)):          # Python 3.11+: `(modul.Osztály.teszt)`
            cls = cls[:-len(m.group(1)) - 1]
        cases.append({"name": m.group(1), "classname": cls, "status": _CASE_STATE[m.group(3)]})
    for m in PYTEST_CASE_RE.finditer(output or ""):
        cls = ".".join(x for x in (m.group(1), m.group(2)) if x)
        cases.append({"name": m.group(3), "classname": cls, "status": _CASE_STATE[m.group(4)]})
    return cases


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


def code_fingerprint(repo):
    """(ujjlenyomat, fa) a kör indításakor — a `framework_files` közös számítása; No-VCS → (None, None).
    Egy git-tárolóban a hiánya nem csendes: a ciklusvég ilyenkor a régi (`dirty`) szabályra esik
    vissza, és a javító hurok utáni zöld kör érvénytelennek látszik."""
    try:
        result = framework_files.worktree_fingerprint(repo, revs=("HEAD",))
    except Exception:                                   # noqa: BLE001 — audit-nyom, nem kapu
        result = (None, None)
    if result[0] is None and code_state(repo)[0] is not None:
        print(ui("rt_no_fingerprint"), file=sys.stderr)
    return result


def untracked_code_warning(tree, repo):
    """A kör elején: a validált kódba került, nem követett fájlok — egy `⚠` sor, nem kapu."""
    try:
        files = framework_files.untracked_code(tree, repo) if tree else []
    except Exception:                                   # noqa: BLE001 — figyelmeztetés, nem kapu
        files = []
    if files:
        print(ui("rt_w_untracked_code", files=", ".join(files[:12]) + (" …" if len(files) > 12 else "")))


def run_wrote_warning(repo, started_at, skip):
    """A futás után: a futás alatt keletkezett vagy módosult, nem követett, nem gitignore-olt utak
    a `skip` mappáin (a kör `test-report/`-ja) és a `test-runs/`-on kívül — egy `⚠` sor, nem kapu."""
    try:
        r = subprocess.run(["git", "-C", str(repo), "status", "--porcelain", "-z", "--untracked-files=all"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
    except (OSError, subprocess.SubprocessError):
        return
    if r.returncode != 0:
        return
    base = Path(repo)
    wrote = []
    for item in r.stdout.split("\0"):
        if not item.startswith("?? "):
            continue
        path = item[3:]
        if path.startswith(("test-runs/", *skip)):
            continue
        try:
            if os.lstat(base / path).st_mtime >= started_at - 0.05:
                wrote.append(path)
        except OSError:
            continue
    if wrote:
        print(ui("rt_w_run_wrote", files=", ".join(sorted(wrote)[:12]) + (" …" if len(wrote) > 12 else "")))


def _repo_rel(path, repo):
    """Az út a projekt gyökeréhez képest, `/`-rel és záró `/`-rel, vagy None."""
    try:
        return Path(path).resolve().relative_to(Path(repo).resolve()).as_posix().rstrip("/") + "/"
    except (OSError, ValueError):
        return None


def _same_code(prev, payload, repo):
    """A `--append` két menete ugyanazon a kódon futott-e: eltérő `fingerprint_version` → nem; ha
    mindkét menet fája megvan, a fákból (`framework_files.tree_fingerprint`, az alap-fák a kör
    commitja és a `HEAD`: a mára ignorált, nem követett termék kimarad), különben a tárolt
    ujjlenyomatok."""
    if prev.get("fingerprint_version") != payload.get("fingerprint_version"):
        return False
    a, b = prev.get("code_tree"), payload.get("code_tree")
    if framework_files.has_tree(a, repo) and framework_files.has_tree(b, repo):
        bases = tuple(x for x in (payload.get("commit"), "HEAD") if x)
        fa = framework_files.tree_fingerprint(a, repo, bases=bases)
        fb = framework_files.tree_fingerprint(b, repo, bases=bases)
        if fa is not None and fb is not None:
            return fa == fb
    return prev.get("code_fingerprint") == payload.get("code_fingerprint")


def _fingerprint_mismatch(out_json, prev, payload, repo):
    """A `--append` ujjlenyomat-eltérésének hibasora: az eltérő fájlok, a nem követettre a
    `.gitignore` javaslata."""
    files = None
    if prev.get("code_tree") and payload.get("code_tree"):
        bases = tuple(x for x in (payload.get("commit"), "HEAD") if x)
        files = framework_files.tree_diff(prev["code_tree"], payload["code_tree"], repo, bases=bases)
    shown = ", ".join(files[:12]) + (" …" if len(files) > 12 else "") if files else ui("rt_files_unknown")
    print(ui("rt_append_fingerprint", out_json=out_json, files=shown), file=sys.stderr)
    loose = framework_files.untracked(files, repo) if files else []
    if loose:
        print(ui("rt_append_untracked_hint", files=", ".join(loose[:12])), file=sys.stderr)


def append_results(out_json, payload, repo="."):
    """A `--append` mód: a meglévő `results.json`-hoz fűzi a mostani menetet.

    A fájl ALAKJA nem változik — a fogyasztók (`dod-check.py`, `report-gate-check.py`,
    `RUN1`) ezért érintetlenek. Három szabály:
      · `started_at` a LEGKORÁBBI marad — különben a TR7 frissességi padló a második
        menet idejére ugrana, és az első menet artefaktumai „a körnél régebbinek"
        látszanának;
      · az ugyanolyan nevű kategória sora CSERÉLŐDIK (egy menet újrafuttatása ne
        duplikáljon), a többi sor sorrendje megmarad;
      · eltérő `cycle`, `table_source`, `commit`, `dirty` vagy `code_fingerprint` → None
        (a hívó exit 2-vel áll meg): két különböző kör — vagy két különböző kódállapot —
        bizonyítéka nem keveredhet."""
    try:
        prev = json.loads(out_json.read_text(encoding="utf-8"))
    except Exception as exc:                            # noqa: BLE001
        print(ui("rt_append_unreadable", out_json=out_json, exc=exc), file=sys.stderr)
        return None
    for key in ("cycle", "table_source", "commit", "dirty"):
        if prev.get(key) != payload.get(key):
            print(ui("rt_append_mismatch", out_json=out_json, key=key, v1=prev.get(key), v2=payload.get(key)), file=sys.stderr)
            return None
    if "code_fingerprint" in prev and not _same_code(prev, payload, repo):
        _fingerprint_mismatch(out_json, prev, payload, repo)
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
            "code_fingerprint": prev.get("code_fingerprint", payload.get("code_fingerprint")),
            "code_tree": prev.get("code_tree", payload.get("code_tree")),
            "fingerprint_version": prev.get("fingerprint_version", payload.get("fingerprint_version")),
            "results": results,
            "suggestions": suggestions}


def deploy_state_main(conventions_path, allow_undecided=False):
    """`--deploy-state`: a deploy-szakasz állapota, egy helyről olvasva — a dev deploy és a
    próba-telepítés két állapota (`not-needed` · `needed` · `planned` ·
    `ready`), a próba-telepítés módja, és a `HTTPS mindenhol` mező. Az `undecided` HTTPS
    `exit 2` (a mező, a javaslat, a parancs), kivéve az `00` saját kapuját
    (`--allow-undecided`); a deploy nem kész állapota nem hiba, csak kimondva."""
    try:
        text = Path(conventions_path).read_text(encoding="utf-8")
    except OSError:
        print(ui("rt_no_conventions", conventions_path=conventions_path), file=sys.stderr)
        return 2
    info = deploy_state(text)
    print(f"{fld('f_deploy_state')}: {info['state']}"
          + (f" — {info['reason']}" if info["reason"] else ""))
    print(f"{fld('f_cycle_dev_test')}: {ui('rt_yes') if info['cycle_dev_test'] else ui('rt_no')}")
    if info["command"]:
        print(f"{fld('f_deploy_command')}: {info['command']}")
    if info["state"] == "ready":
        if info["registry"]:
            print(f"{fld('f_deploy_registry')}: {info['registry']}")
        print(f"{fld('f_deploy_diagnostics')}: {info['diagnostics'] or ui('ds_diagnostics_none')}")
        last = last_deploy_success(conventions_path)
        print(f"{ui('ds_last_success')}: {last or ui('ds_first_run')}")
        if info["package_smoke_none"]:
            print(f"{fld('f_package_smoke')}: {info['package_smoke_none']}")
    errors = list(info["errors"])
    from doc_parsers import UNDECIDED, https_everywhere, undecided_message
    https = https_everywhere(text)
    errors.extend(https["errors"])
    if https["value"] == UNDECIDED:
        if allow_undecided:
            print(ui("dp_undecided_allowed", v1=fld('f_https_everywhere'), cmd="/as-project-setup https"))
        else:
            errors.append(undecided_message("https", name=fld('f_https_everywhere')))
    elif https["value"]:
        print(f"{fld('f_https_everywhere')}: {ui('rt_yes') if https['value'] == 'yes' else ui('rt_no')}"
              + (f" — {https['reason']}" if https["reason"] else ""))
    cond = info["conditions"]
    if cond["declared"]:
        rows = [f"`files: {g}`" for g in cond["files"]] + [f"`config: {c}`" for c in cond["config"]]
        print(f"{sec('cv_deploy_conditions')}: " + (", ".join(rows) or "—"))
        print(f"{fld('f_dev_deploy_validate')}: {cond['dev_deploy']}"
              + (f" — {cond['dev_deploy_reason']}" if cond["dev_deploy_reason"] else ""))
        print(f"{fld('f_dev_deploy_route')}: {cond['route'] or '—'}")
    print(f"{fld('f_trial_deploy_status')}: {info['trial_status']}"
          + (f" — {info['trial_reason']}" if info["trial_reason"] else ""))
    print(f"{fld('f_trial_deploy_mode')}: {info['trial_mode'] or '—'}")
    for name, value in info["open"]:
        print("· " + ui("cs_deploy_open", v1=name, v2=value))
    hook = sandbox_hook_state(_project_root(conventions_path))
    print(f"{ui('ds_hook')} (`{SANDBOX_HOOK.as_posix()}`): {ui('ds_hook_' + hook)}")
    if info["trial_target"] and hook != "filled":
        errors.append(ui("rt_c137", v1=fld('f_trial_deploy_mode'), v2=info['trial_mode'], v3=SANDBOX_HOOK.as_posix(), v4=ui('ds_hook_' + hook)))
    if info["trial_target"]:
        # a próba-telepítés a `sandbox` kategóriájú sor: ha a szótárban nincs, a terv
        # `sandbox` sorát a kapu (KT2) elutasítaná, és ezt a tervezési hurok nem javíthatja
        from doc_parsers import section_body
        body = section_body(text, sec("cv_test_execution")) or ""
        m = re.search(r"^\s*\**\s*" + re.escape(fld("f_test_categories")) + r"\s*:?\s*\**\s*:?\s*(.*)$",
                      body, re.MULTILINE)
        if m:
            cats = {c.strip().strip("`*_").lower() for c in re.split(r"[,;/]+", m.group(1)) if c.strip()}
            if SANDBOX_CATEGORY not in cats:
                errors.append(ui("rt_c150", v1=fld('f_trial_deploy_mode'), v2=info['trial_mode'], v3=fld('f_test_categories'), SANDBOX_CATEGORY=SANDBOX_CATEGORY))
    for err in errors:
        print(ui("rt_error", err=err), file=sys.stderr)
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


# ── A dev-teszt riportja (`<dev-test mappa>/dev-test-report.md`) ──────────────
# A fejléc (a jelenlegi eredmény, a kísérletek száma, az utolsó frissítés) és kísérletenként
# egy `## Kísérlet N — <időpont> — <eredmény>` blokk. A blokkot a `--dev-test-attempt` nyitja (a
# 09 3/b elején, a deploy előtt); a `--deploy-skip`, a `--phase dev-test` és a `--deploy-failure`
# mindig a legutolsó blokkba ír — a korábbi blokk nem változik. Az ágens a deploy-részt (Mit/Hova…,
# Fő ág-ellenőrzés, Health-check) és a riport-kapu sorát írja; a gépi részeket nem javítja.
DTR_BEGIN = "<!-- dev-test:begin -->"
DTR_END = "<!-- dev-test:end -->"


def _now_min():
    import datetime
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M")


def _dtr_header(cycle_name, result, attempts):
    return (f"# {ui('dtr_title', cycle=cycle_name)}\n\n"
            f"- **{ui('dtr_result')}:** `{result}`\n"
            f"- **{ui('dtr_attempts')}:** {attempts}\n"
            f"- **{ui('dtr_updated')}:** {_now_min()}\n")


def _dtr_cycle_name(path):
    """A ciklus mappájának neve a riport útjából (`<ciklus>/test-report/dev-test/…`)."""
    parts = Path(path).resolve().parts
    return parts[-4] if len(parts) >= 4 and parts[-3] == "test-report" else Path(path).resolve().parent.name


def _dtr_rewrite(path, text, result, block_result=None):
    """A fejléc (eredmény, kísérletek száma, frissítés) és a legutolsó blokk fejlécének eredménye."""
    last = last_dev_test_attempt(text)
    attempts = last[0] if last else 0
    first_block = re.search(r"^## ", text, re.MULTILINE)
    head_end = first_block.start() if first_block else len(text)
    text = _dtr_header(_dtr_cycle_name(path), result, attempts) + "\n" + text[head_end:].lstrip("\n")
    if last and block_result is not None:
        last = last_dev_test_attempt(text)
        heading = last[3]
        new_heading = heading.rsplit(" — ", 1)[0] + f" — {block_result}"
        text = text[:last[1]] + new_heading + text[last[1] + len(heading):]
    Path(path).write_text(text.rstrip("\n") + "\n", encoding="utf-8")


def dtr_last_block(folder, switch):
    """(a riport útja, a szövege) — a legutolsó kísérlet-blokk megléte a feltétel. Ha nincs blokk,
    a kapcsoló nevével kiírja a hibát, és None (a hívó `exit 2`)."""
    path = dev_test_report_path(folder)
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    if last_dev_test_attempt(text) is None:
        print(ui("dtr_no_block", switch=switch, path=path.as_posix()), file=sys.stderr)
        return None
    return path, text


def dtr_append(path, text, lines):
    """Sorok a legutolsó blokk végére (a blokk a fájl végén áll)."""
    return text.rstrip("\n") + "\n\n" + "\n".join(lines) + "\n"


def _env_open(folder):
    """A `failed-validation.py env-open` feltétele modulként (a kötőjeles név miatt importlib):
    (a hibaleírás útja, a `Kiváltó ok` sora, None) vagy (None, None, az ok)."""
    import importlib.util
    path = Path(__file__).resolve().parent / "failed-validation.py"
    spec = importlib.util.spec_from_file_location("_failed_validation", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    folder = Path(folder)
    if re.fullmatch(r"round-\d+", folder.name):
        folder = folder.parent
    cycle = folder.parent.parent if folder.parent.name == "test-report" else folder.parent
    return mod.env_open(cycle, folder.name)


def dev_test_attempt_main(folder, user_skip=None, conventions_path="conventions.md"):
    """`--dev-test-attempt <dev-test mappa>`: új `## Kísérlet N` blokk (a 09 3/b elején, a deploy
    vagy a `--deploy-skip` előtt) és a fejléc frissítése. A korábbi blokk nem változik.

    `--user-skip <ok>` mellett (a 09 3/a negyedik választása, csak környezeti hiba után): a blokk a
    kihagyás sora (az ok, a hibaleírás linkje és `Kiváltó ok` sora, a dátum, a jelölő), a blokk és a
    fejléc `kihagyva — <ok>`; a feltételt (`failed-validation.py env-open`) maga is méri — üres ok vagy
    teljesületlen feltétel `exit 2`, és a riport nem változik. A `DEPLOY_LAST_SUCCESS` nem íródik."""
    fv = cause = None
    if user_skip is not None:
        if not user_skip.strip():
            print(ui("rt_user_skip_empty"), file=sys.stderr)
            return 2
        fv, cause, why = _env_open(folder)
        if fv is None:
            print(ui("rt_user_skip_not_env", why=why), file=sys.stderr)
            return 2
    path = dev_test_report_path(folder)
    path.parent.mkdir(parents=True, exist_ok=True)
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    last = last_dev_test_attempt(text)
    num = (last[0] if last else 0) + 1
    result = ui("dtr_in_progress")
    lines = []
    if user_skip is not None:
        result = f"{ui('dtr_skipped')} — {user_skip.strip()}"
        lines = ["", f"- **{ui('dtr_user_skip_label')}:** {_now_min()} · {ui('ds_skip_reason')}: {user_skip.strip()} · "
                     f"{ui('dtr_fv')}: [`{fv.name}`]({fv.name}) · {fld('f_fv_cause')}: {cause} {USER_SKIP_MARK}"]
    heading = f"## {ui('dtr_attempt_word')} {num} — {_now_min()} — {result}"
    text = (text.rstrip("\n") + "\n\n" if text.strip() else "") + "\n".join([heading, *lines]) + "\n"
    _dtr_rewrite(path, text, result)
    print(ui("dtr_opened", path=path.as_posix(), n=num))
    if user_skip is not None:
        print(f"  {ui('dtr_user_skip_label')}: {user_skip.strip()} · {fv.as_posix()}")
        print(f"  {DEPLOY_LAST_KEY}: {ui('ds_skip_no_success')}")
    return 0


def _plan_dev_test_none(table_file, table_source, round_dir):
    """A terv kimondott `Dev-teszt: nincs — <indok>` sora (teljes flow: a `plan.md`; quick-flow: a
    `spec-plan.md` `Dev-teszt kategóriák` mezője) → az indok, `""` (kimondva, indok nélkül), vagy None."""
    if table_source == "plan":
        path, key = Path(table_file), "f_dev_test"
    else:
        cycle = cycle_of_round_dir(round_dir) if round_dir else None
        if not cycle:
            return None
        path, key = Path(cycle) / "spec-plan.md", "f_dev_test_categories"
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return None
    m = re.search(r"^\s*[-*]?\s*\*\*" + re.escape(fld(key)) + r":\*\*[ \t]*(.*)$", text,
                  re.MULTILINE | re.IGNORECASE)
    if not m:
        return None
    value = m.group(1).strip().strip("`").strip()
    none = st("dev_test_none").lower()
    if not value.lower().startswith(none):
        return None
    return re.sub(r"^[\s`—–:,(-]+", "", value[len(none):]).rstrip(")").strip()


def dev_test_section(folder, code, out_json=None, error_line="", nothing=None):
    """A Dev-teszt szakasz a legutolsó blokkba, a futás saját `results.json`-jából (a darabszámok, a
    státusz, a bukott tételek, a kilépő kód és a link); `exit 2/3/4`-nél a kilépő kód és a hiba sora,
    darabszám nélkül; „nincs mit futtatni” (`nothing` nem None) egy sor az okkal, a fejléc
    `kihagyva`. Ha a blokkban már áll gépi szakasz (a 3/d helyben javítása utáni újrafutás), azt
    cseréli. Visszaad: True, ha írt."""
    got = dtr_last_block(folder, "--phase dev-test")
    if got is None:
        return False
    path, text = got
    lines = [f"### {ui('dtr_section')}", "", DTR_BEGIN]
    if nothing is not None:
        lines.append("- " + ui("dtr_nothing", reason=nothing or ui("dtr_nothing_no_reason")))
        result = ui("dtr_skipped")
    elif code in (0, 1) and out_json is not None and Path(out_json).is_file():
        data = json.loads(Path(out_json).read_text(encoding="utf-8"))
        for e in data.get("results", []):
            env = e.get("kornyezet") or "—"
            if e.get("status") == "NOT_RUN":
                lines.append("- " + ui("dtr_not_run", cat=e.get("kategoria"), env=env,
                                        reason=e.get("kimaradas") or e.get("megjegyzes") or "—"))
                continue
            lines.append("- " + ui("dtr_cat_line", cat=e.get("kategoria"), env=env, passed=e.get("passed", 0),
                                    failed=e.get("failed", 0), skipped=e.get("skipped", 0), status=e.get("status")))
            for item in (e.get("failed_items") or [])[:15]:
                lines.append(f"  - ✗ {item}")
        rel = os.path.relpath(Path(out_json).resolve(), path.parent.resolve()).replace(os.sep, "/")
        lines.append("- " + ui("dtr_exit", code=code, link=f"[`{rel}`]({rel})"))
        result = "PASS" if code == 0 else "FAIL"
    else:
        lines.append("- " + ui("dtr_exit_error", code=code, line=error_line or "—"))
        result = "FAIL"
    lines.append(DTR_END)
    last = last_dev_test_attempt(text)
    block = text[last[1]:last[2]]
    old = re.search(r"^### [^\n]*\n+" + re.escape(DTR_BEGIN) + r".*?" + re.escape(DTR_END) + r"\n?", block,
                    re.MULTILINE | re.DOTALL)
    if old:
        block = block[:old.start()] + "\n".join(lines) + "\n" + block[old.end():]
        text = text[:last[1]] + block + text[last[2]:]
    else:
        text = dtr_append(path, text, lines)
    _dtr_rewrite(path, text, result, result)
    print(ui("dtr_section_written", path=path.as_posix(), result=result))
    return True


def deploy_skip_main(conventions_path, out_dir, reason):
    """`--deploy-skip <ok>`: a `09` 3/a harmadik választása — a deploy kimarad, a dev-teszt
    a már futó példányon fut. A `<MAPPA>/dev-test-report.md` legutolsó kísérlet-blokkjába a
    kihagyás sora kerül (az ok, a futó verzió a `Futó verzió lekérdezése` parancsából, a dátum,
    a jelölő); a `DEPLOY_LAST_SUCCESS` NEM íródik — a léptetett verzió nem települt. Exit 0: a sor
    megvan; 2: üres ok, vagy nincs kísérlet-blokk."""
    if not reason.strip():
        print(ui("rt_skip_reason_empty"), file=sys.stderr)
        return 2
    got = dtr_last_block(out_dir, "--deploy-skip")
    if got is None:
        return 2
    path, text = got
    info = deploy_state(Path(conventions_path).read_text(encoding="utf-8"))
    root = _project_root(conventions_path)
    running = ui("ds_running_unknown")
    cmd = info.get("running_version")
    if cmd:
        proc = subprocess.run(cmd, shell=True, cwd=root, capture_output=True, text=True)
        out = (proc.stdout or "").strip().splitlines()
        running = (out[-1].strip() if out and proc.returncode == 0
                   else f"{ui('ds_running_failed')} (exit {proc.returncode})")
    line = (f"- **{ui('ds_skip_label')}:** {_now_min()} · {ui('ds_skip_reason')}: {reason.strip()} · "
            f"{ui('ds_running_version')}: `{running}` {DEPLOY_SKIP_MARK}")
    path.write_text(dtr_append(path, text, [line]), encoding="utf-8")
    print(f"✓ {path}: {ui('ds_skip_label')} — {reason.strip()} · {ui('ds_running_version')}: {running}")
    print(f"  {DEPLOY_LAST_KEY}: {ui('ds_skip_no_success')}")
    return 0


def _dev_deploy_rollback_dir(folder):
    """A validálás dev deployjának visszaállítási célja: egy kör `dev-deploy/` mappája, vagy egy
    kör-mappában (`validate`, `pr-validate`) a legutolsó kör `dev-deploy/` mappája, amelyben
    telepítés futott (`deploy.log`). → (mappa | None, validálási mappa-e)."""
    folder = Path(folder)
    if folder.name == DEV_DEPLOY_DIR:
        return folder, True
    if re.fullmatch(r"round-\d+", folder.name):
        cand = folder / DEV_DEPLOY_DIR
        return (cand if (cand / "deploy.log").is_file() else None), True
    if folder.name == "dev-test" or dev_test_report_path(folder).is_file():
        return None, False
    rounds = sorted((d for d in folder.glob("round-*") if re.fullmatch(r"round-\d+", d.name)),
                    key=lambda d: int(d.name.split("-")[1]))
    for d in reversed(rounds):
        if (d / DEV_DEPLOY_DIR / "deploy.log").is_file():
            return d / DEV_DEPLOY_DIR, True
    return None, folder.name in ("validate", "pr-validate")


def _dev_deploy_rollback(conventions_path, out):
    """A validálás dev deployjának visszaállítása a hurok megállásakor: diagnosztika, utána a
    `Visszaállító parancs`, a sor a `dev-deploy.md`-be."""
    info = deploy_state(Path(conventions_path).read_text(encoding="utf-8"))
    root = _project_root(conventions_path)
    if info["diagnostics"]:
        env = dict(os.environ, AS_DIAG_DIR=str(out.resolve()))
        _shell_log(info["diagnostics"], root, out / "diagnostics.log", env=env)
        print(f"{fld('f_deploy_diagnostics')}: {out / 'diagnostics.log'}")
    else:
        print(f"{fld('f_deploy_diagnostics')}: {ui('ds_diagnostics_none')}")
    if not info["rollback"]:
        print(ui("rt_restore_empty", v1=fld('f_deploy_rollback_command')), file=sys.stderr)
        return 2
    code, _ = _shell_log(info["rollback"], root, out / "rollback.log")
    print(f"{fld('f_deploy_rollback_command')}: exit {code} ({out / 'rollback.log'})")
    md = out / "dev-deploy.md"
    text = md.read_text(encoding="utf-8") if md.is_file() else f"# {ui('dd_title')}\n"
    md.write_text(text.rstrip("\n") + "\n\n" + f"### {ui('dtr_rollback')}\n\n- "
                  + ui("dtr_rollback_line", cmd=info["rollback"], code=code,
                       links="[`rollback.log`](rollback.log)") + "\n", encoding="utf-8")
    return 0 if code == 0 else 1


def deploy_failure_main(conventions_path, out_dir, rollback=True):
    """`--deploy-failure <mappa>`: a validálás dev deployjánál (egy kör `dev-deploy/` mappája, vagy
    a kör-mappa — `validate`, `pr-validate` —, ahol a legutolsó telepítő kört keresi) a hurok
    megállásakor a diagnosztika és a visszaállítás, kísérlet-blokk nélkül; ha a validálás nem
    telepített, nincs mit visszaállítani (`exit 0`). A `dev-test` mappánál a ciklusvég bukás-ága,
    rögzített sorrendben —
    (1) a `Hiba-diagnosztika` parancsai a `diagnostics.log`-ba, MIELŐTT bármi
    visszaállna (a futó példány logja, a cél-környezet eseményei a rollback után
    elvesznek); (2) a `Visszaállító parancs` a `rollback.log`-ba. Kiírja, amit a
    hibaleírásnak tudnia kell: a diagnosztika helye (vagy hogy nincs), első futás-e
    a lánc, a visszaállítás kilépő kódja. Exit 0: a visszaállítás zöld; 1: bukott;
    2: nincs visszaállító parancs. `--no-rollback` (a ciklusvég javító hurka előtt): csak a
    diagnosztika, a blokkba a „visszaállítás a hurok megállásakor” sor, `exit 0`."""
    target, validation = _dev_deploy_rollback_dir(out_dir)
    if target is not None:
        return _dev_deploy_rollback(conventions_path, target)
    if validation:
        print(ui("dd_nothing_to_rollback", folder=Path(out_dir).as_posix()))
        return 0
    got = dtr_last_block(out_dir, "--deploy-failure")
    if got is None:
        return 2
    report, _ = got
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
    if not rollback:
        # a javító hurok előtt: csak diagnosztika — a hurok köre úgyis újra telepít, a visszaállítás
        # a hurok megállásakor fut (ugyanez a kapcsoló, `--no-rollback` nélkül)
        rtext = report.read_text(encoding="utf-8")
        rtext = dtr_append(report, rtext, [f"### {ui('dtr_rollback')}", "", "- " + ui("dtr_no_rollback")])
        _dtr_rewrite(report, rtext, "FAIL", "FAIL")
        print(ui("dtr_no_rollback"))
        return 0
    if not info["rollback"]:
        print(ui("rt_restore_empty", v1=fld('f_deploy_rollback_command')),
              file=sys.stderr)
        return 2
    with open(out / "rollback.log", "w", encoding="utf-8") as log:
        log.write(f"$ {info['rollback']}\n")
        log.flush()
        proc = subprocess.run(info["rollback"], shell=True, cwd=root, stdout=log, stderr=subprocess.STDOUT)
    print(f"{fld('f_deploy_rollback_command')}: exit {proc.returncode} ({out / 'rollback.log'})")
    links = "[`rollback.log`](rollback.log)" + (" · [`diagnostics.log`](diagnostics.log)"
                                               if (out / "diagnostics.log").is_file() else "")
    rtext = report.read_text(encoding="utf-8")
    rtext = dtr_append(report, rtext, [f"### {ui('dtr_rollback')}", "",
                                       "- " + ui("dtr_rollback_line", cmd=info["rollback"], code=proc.returncode,
                                                 links=links)])
    _dtr_rewrite(report, rtext, "FAIL", "FAIL")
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
    from cycle_ids import ident, parse
    cid = parse(Path(cycle).name) if cycle else None
    num = ident(cid) if cid else "cycle"
    try:
        sha = subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], cwd=root, capture_output=True,
                             text=True, timeout=30).stdout.strip() or "nogit"
    except (OSError, subprocess.SubprocessError):
        sha = "nogit"
    return f"{version}-{num}-{sha}"


def cycle_deploy_affected(cycle, conventions_path, repo="."):
    """(érinti-e, ok) — a ciklus a telepítést érinti-e. Teljes flow-ban a terv
    `Telepítést érint` mezője dönt (a kapu a feltétel-tábla jeleivel már összevetette); quick-flow
    ciklusban (nincs `plan.md`) a ciklus diffje és a `spec-plan.md` fájl-hivatkozásai a
    `Telepítést érintő változások` tábla `files` mintáira."""
    from doc_parsers import deploy_affected_field, deploy_gate_active
    try:
        info = deploy_state(Path(conventions_path).read_text(encoding="utf-8"))
    except (OSError, TypeError):
        info = None
    if info is not None and not deploy_gate_active(info):
        # a projekt nem kezel telepítést (dev deploy és próba-telepítés sem): nincs mit kipróbálni —
        # ugyanaz a szabály, mint a tervezés kapujáé (DA)
        return False, ui("rt_deploy_not_managed", v1=fld("f_deploy_state"), v2=fld("f_trial_deploy_status"),
                         s1=info.get("state") or "—", s2=info.get("trial_status") or "—")
    cycle = Path(cycle) if cycle else None
    if cycle and (cycle / "plan.md").is_file():
        field = deploy_affected_field((cycle / "plan.md").read_text(encoding="utf-8"))
        return field["value"] == "yes", f"plan.md: {fld('f_deploy_affected')}: {field['raw'] or '—'}"
    return quick_flow_deploy_affected(cycle, conventions_path, repo)


def is_pr_round(round_dir=None):
    """A PR köre-e (a `pr-validate` kör-mappa, vagy a CI-futás `AS_CI_RUN=1`) — ott a terv
    kipróbálási döntése nem számít: a ciklus telepítési érintettsége dönt."""
    if os.environ.get("AS_CI_RUN") == "1":
        return True
    return bool(round_dir) and "pr-validate" in Path(str(round_dir)).parts


def deploy_trial_declined(cycle, ci=False):
    """A terv kipróbálási döntésének `nem` ága → a kimaradás oka (str), egyébként `None`.
    Teljes flow-ban a `plan.md`, quick-flow-ban a `spec-plan.md` `Telepítés kipróbálása a
    validálásban` mezője; a hiányzó mező nem `nem` (a teljes flow-ban a kapuk kérik, a
    quick-flow-ban a hiány = `igen`). A PR körében (`ci`) mindig `None`."""
    from doc_parsers import deploy_trial_field
    if ci or os.environ.get("AS_CI_RUN") == "1" or not cycle:
        return None
    cycle = Path(cycle)
    for name in ("plan.md", "spec-plan.md"):
        doc = cycle / name
        if doc.is_file():
            field = deploy_trial_field(doc.read_text(encoding="utf-8"))
            if field["value"] != "no":
                return None
            return ui("rt_trial_skip", v1=fld("f_deploy_trial"), reason=field["reason"] or "—")
    return None


def cycle_deploy_trial(cycle, conventions_path, repo=".", ci=False):
    """(fut-e, ok) — a fejlesztő gépén futó validálás kipróbálja-e a telepítést: a ciklus a
    telepítést érinti (`cycle_deploy_affected`), ÉS a terv döntése nem `nem`. A PR körében
    (`ci`, vagy `AS_CI_RUN=1`) a döntés-mezőt nem nézi — ott a tény dönt. A próba-telepítés,
    a dev deploy, a `--deploy-affected` döntés-sora, a tábla-futás `package-smoke` sora, a PS1
    és a validálás várt kategóriái ezt a pontot hívják."""
    affected, why = cycle_deploy_affected(cycle, conventions_path, repo)
    if not affected:
        return False, why
    declined = deploy_trial_declined(cycle, ci)
    if declined:
        return False, declined
    return True, why


def cycle_trial_declined(cycle, conventions_path, repo=".", ci=False):
    """A telepítést érintő ciklus kipróbálását a terv `nem`-mel kikapcsolta → az ok, egyébként
    `None` (a nem érintett ciklusban a `package-smoke` és a PS1 változatlan)."""
    if not cycle or not cycle_deploy_affected(cycle, conventions_path, repo)[0]:
        return None
    return deploy_trial_declined(cycle, ci)


def changed_paths_since_main(repo=".", base=None):
    """A fő ág óta (a `merge-base`-től) változott fájlok útjai, a munkafa változásaival együtt —
    a telepítést érintés `files` feltételének bemenete a validálás belépőjén. `base`: a fő ág
    ref-je; nélküle a beégetett `origin/main` / `main` / `origin/master` / `master` közül az első."""
    refs = (base,) if base else ("origin/main", "main", "origin/master", "master")
    base = None
    for ref in refs:
        try:
            proc = subprocess.run(["git", "merge-base", "HEAD", ref], cwd=repo, capture_output=True,
                                  text=True, timeout=30)
        except (OSError, subprocess.SubprocessError):
            break
        if proc.returncode == 0 and proc.stdout.strip():
            base = proc.stdout.strip()
            break
    if not base:
        return []
    try:
        out = subprocess.run(["git", "diff", "--name-only", base], cwd=repo, capture_output=True,
                             text=True, timeout=60).stdout
    except (OSError, subprocess.SubprocessError):
        return []
    return [l.strip() for l in out.splitlines() if l.strip()]


def _git_out(repo, *args):
    """Egy `git` hívás kimenete, vagy None (nincs git, bukott hívás)."""
    try:
        proc = subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=60)
    except (OSError, subprocess.SubprocessError):
        return None
    return proc.stdout if proc.returncode == 0 else None


def _product_base(conventions_text, repo="."):
    """A termék-változás alapja: a `conventions.md` `Fő branch` mezőjének ága (`origin/<név>`, majd
    `<név>`), utána a beégetett `origin/main` / `main` / `origin/master` / `master`."""
    m = re.search(r"^\s*[-*]?\s*\*\*" + re.escape(fld("f_main_branch")) + r":\*\*[ \t]*(.*)$",
                  conventions_text or "", re.MULTILINE)
    name = re.match(r"[\w./-]+", (m.group(1) if m else "").strip().strip("`").strip()) if m else None
    refs = ([f"origin/{name.group(0)}", name.group(0)] if name else []) + \
        ["origin/main", "main", "origin/master", "master"]
    for ref in refs:
        if _git_out(repo, "rev-parse", "--verify", "-q", f"{ref}^{{commit}}") is not None:
            return ref
    return None


def _purely_bumped(cycle, merge_base, repo="."):
    """A ciklus ciklusvégi léptetésének tisztán léptetett fájljai: a `version-bump.json` `changed`
    listájában állnak, és a ciklus a léptetés előtt nem változtatta őket (a fő ághoz mért diffjük a
    nyom `head` commitjáig üres). A `09b` / CI a validálás előtt léptet — a léptetés nem termék-változás,
    a ciklus saját `pom.xml`-változása viszont az."""
    trace = Path(cycle) / "version-bump.json" if cycle else None
    if not trace or not trace.is_file():
        return set()
    try:
        data = json.loads(trace.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return set()
    head = data.get("head")
    changed = [str(p).replace("\\", "/") for p in data.get("changed") or []]
    if not head or not changed or _git_out(repo, "rev-parse", "--verify", "-q", f"{head}^{{commit}}") is None:
        return set()
    out = set()
    for path in changed:
        diff = _git_out(repo, "diff", "--name-only", merge_base, head, "--", path)
        if diff is not None and not diff.strip():
            out.add(path)
    return out


def cycle_product_change(cycle, conventions_path, repo=".", base=None):
    """Van-e a ciklusban termék-változás — a validálás köre és a ciklusvég léptetése ebből dönt.

    A bemenet: a fő ág óta (`merge-base`) változott fájlok a munkafával és a nem követett, nem
    gitignore-olt fájlokkal. Kimarad, amit a validált kód ujjlenyomata is kihagy (`specs/`,
    `docs-generated/`, `test-runs/`, `README*`, `.gitignore`, a keret fájljai, köztük a
    `conventions.md`), és a tisztán léptetett fájl. A `conventions.md` a `## Tesztelési segédkód`
    szakaszon kívüli változása termék-változás. `yes`: termékfájl is változott (vegyes diff), vagy egy
    változott fájl a `## Telepítést érintő változások` `files` mintájára esik; hiányzó vagy üres
    segédkód-szakasz, üres megmaradó diff, No-VCS → `yes` (a mai viselkedés). `no`: minden megmaradó
    fájl segédkód.

    Visszaad: {"product_change": bool, "reason": str, "support_files": [..], "product_files": [..],
    "base": ref | None, "errors": [a segédkód-tábla hibái]}."""
    from doc_parsers import (conventions_changed_outside, deploy_affected_by_paths, deploy_conditions,
                             support_code)
    res = {"product_change": True, "reason": "", "support_files": [], "product_files": [], "base": None,
           "errors": []}
    try:
        conv_text = Path(conventions_path).read_text(encoding="utf-8")
    except OSError:
        conv_text = None
    sc = support_code(conv_text or "")
    res["errors"] = sc["errors"]
    title = sec("cv_support_code")
    if _git_out(repo, "rev-parse", "--is-inside-work-tree") is None:
        res["reason"] = ui("rt_pc_no_vcs")
        return res
    if not sc["globs"]:
        res["reason"] = ui("rt_pc_no_section", v1=title)
        return res
    ref = base or _product_base(conv_text, repo)
    merge_base = (_git_out(repo, "merge-base", "HEAD", ref) or "").strip() if ref else ""
    if not merge_base:
        res["reason"] = ui("rt_pc_no_base", v1=ref or "main")
        return res
    res["base"] = ref
    paths = changed_paths_since_main(repo, base=ref)
    untracked = _git_out(repo, "ls-files", "--others", "--exclude-standard", "-z") or ""
    paths += [p for p in untracked.split("\0") if p]
    frame = framework_files.FrameworkFiles(repo, revs=(ref, "HEAD"))
    bumped = _purely_bumped(cycle, merge_base, repo)
    remaining = sorted({p.replace("\\", "/") for p in paths
                        if not framework_files.code_excluded(p, frame) and p.replace("\\", "/") not in bumped})
    old_conv = _git_out(repo, "show", f"{merge_base}:{framework_files.CONVENTIONS}")
    if conv_text is not None and old_conv != conv_text:
        outside = conventions_changed_outside(old_conv, conv_text)
        if outside:
            res["reason"] = ui("rt_pc_conventions", v1=title, v2=", ".join(f"`## {t}`" for t in outside[:6]))
            return res
    if not remaining:
        res["reason"] = ui("rt_pc_empty", base=ref)
        return res
    deploy_hits = deploy_affected_by_paths(remaining, deploy_conditions(conv_text or "")["files"])
    if deploy_hits:
        res["reason"] = ui("rt_pc_deploy", v1=sec("cv_deploy_conditions"),
                           v2=", ".join(f"`{h}`" for h in deploy_hits[:6]))
        return res
    product = [p for p in remaining if not deploy_affected_by_paths([p], sc["globs"])]
    if product:
        res["product_files"] = product
        res["reason"] = ui("rt_pc_mixed", v1=", ".join(f"`{p}`" for p in product[:6]),
                           more=f" (+{len(product) - 6})" if len(product) > 6 else "")
        return res
    res.update(product_change=False, support_files=remaining,
               reason=ui("rt_pc_support", n=len(remaining), base=ref))
    return res


def product_change_main(cycle, conventions_path, repo=".", base=None):
    """`--product-change`: a döntés egy sorban (`PRODUCT-CHANGE: yes|no — <ok>`), `no`-nál alatta a
    segédkód-fájlok; `exit 0`; hiányzó vagy hibás `conventions.md` → `exit 2`."""
    if not Path(conventions_path).is_file():
        print(ui("rt_pc_no_conv", path=conventions_path), file=sys.stderr)
        return 2
    res = cycle_product_change(cycle, conventions_path, repo, base)
    if res["errors"]:
        print(ui("rt_pc_bad_conv", path=conventions_path, v1=sec("cv_support_code")), file=sys.stderr)
        for e in res["errors"]:
            print(f"  {e}", file=sys.stderr)
        return 2
    print(ui("rt_pc_line", v1="yes" if res["product_change"] else "no", why=res["reason"]))
    for p in res["support_files"]:
        print(ui("rt_pc_support_file", path=p))
    return 0


def quick_flow_deploy_affected(cycle, conventions_path, repo="."):
    """Quick-flow: a fő branch óta változott fájlok és a `spec-plan.md` backtickes
    útvonalai közül illeszkedik-e bármelyik a `Telepítést érintő változások` tábla `files`
    mintáira."""
    from doc_parsers import deploy_affected_by_paths
    try:
        info = deploy_state(Path(conventions_path).read_text(encoding="utf-8"))
    except OSError:
        return False, ui("rt_w_no_conv")
    globs = info["deploy_files"]
    if not globs:
        return False, ui("rt_c131", v1=sec('cv_deploy_conditions'))
    paths = changed_paths_since_main(repo)
    sp = Path(cycle) / "spec-plan.md" if cycle else None
    if sp and sp.is_file():
        paths += re.findall(r"`([^`\s]+)`", sp.read_text(encoding="utf-8"))
    hits = deploy_affected_by_paths(paths, globs)
    if hits:
        return True, ui("rt_c132", v1=", ".join(f"`{h}`" for h in hits[:6]))
    return False, ui("rt_c127", v1=sec('cv_deploy_conditions'))


def _hook_call(root, sub, env, timeout, log):
    hook = root / SANDBOX_HOOK
    started = time.time()
    try:
        proc = subprocess.run(["bash", str(hook), sub], cwd=root, env=env, capture_output=True,
                              text=True, encoding="utf-8", errors="replace", timeout=timeout)
        code, out = proc.returncode, proc.stdout + proc.stderr
    except subprocess.TimeoutExpired:
        code, out = 1, ui("rt_c138", timeout=timeout)
    except OSError as exc:
        code, out = 4, ui("rt_c139", exc=exc)
    log.append((sub, code, round(time.time() - started, 1), out))
    return code


def sandbox_entry(conventions_path, round_dir, version, cycle, repo, timeout, ci=False):
    """A próba-telepítés lefuttatása → (results.json-bejegyzés, kilépő kód).
    Kilépő kód: 0 lefutott zölden vagy kimondottan kimaradt · 1 bukott · 4 környezeti hiba ·
    2 ellentmondás (a deploy-szakasz hibás, vagy a próba-cél `ready`, de a hook váz) vagy
    ismeretlen hook-kód. A `needed` / `planned` próba-telepítés kimondott
    kimaradás, javaslattal; a `not-needed` csendes „nincs próba-cél”."""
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
    ci = ci or is_pr_round(round_dir)
    affected, why = cycle_deploy_affected(cycle, conventions_path, repo)
    if not affected:
        return not_run(ui("sb_not_affected") + f" ({why})")
    declined = deploy_trial_declined(cycle, ci)
    if declined:
        return not_run(declined)
    if info["errors"]:
        for err in info["errors"]:
            print(ui("rt_error", err=err), file=sys.stderr)
        entry["status"] = "ERROR"
        return entry, 2
    trial = info["trial_status"]
    if not info["trial_target"]:
        reason = ui("sb_no_target", v1=fld('f_trial_deploy_status'), mode=trial)
        if trial in DEPLOY_OPEN:
            reason += " — " + ui("sb_open_hint")
        return not_run(reason)
    hook_state = sandbox_hook_state(root)
    if hook_state != "filled":
        print(ui("rt_hook_missing", v1=fld('f_trial_deploy_mode'), v2=info['trial_mode'], v3=SANDBOX_HOOK.as_posix(), v4=ui('ds_hook_' + hook_state)),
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
        print(ui("rt_hook_bad_code", sub=sub, code=code), file=sys.stderr)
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
        print(ui("rt_sandbox_needs_round"), file=sys.stderr)
        return 2
    load_secrets()
    cycle = Path(args.plan_file).parent if args.plan_file else cycle_of_round_dir(args.round_dir)
    round_dir, _phase_dir = normalize_round_dir(args.round_dir, cycle)
    round_dir.mkdir(parents=True, exist_ok=True)
    version = args.version or cycle_tag(args.repo, cycle)
    started_at = time.time()
    commit, dirty = code_state(args.repo)
    fingerprint, tree = code_fingerprint(args.repo)
    fp_version = framework_files.FINGERPRINT_VERSION if fingerprint else None
    entry, code = sandbox_entry(args.conventions, round_dir, version, cycle, args.repo, args.timeout)
    if entry["status"] == "ERROR":
        return 2
    out_json = Path(args.json) if args.json else round_dir / "results.json"
    payload = {"started_at": started_at, "cycle": cycle.name if cycle else None,
               "table_source": "plan" if args.plan_file else args.table_source,
               "commit": commit, "dirty": dirty, "code_fingerprint": fingerprint, "code_tree": tree,
               "fingerprint_version": fp_version, "results": [entry], "suggestions": []}
    if out_json.exists():
        merged = append_results(out_json, payload, args.repo)
        if merged is None:
            return 2
        payload = merged
    with open(out_json, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=2)
    _RUN["out_json"] = out_json
    mark = {"PASS": "✓", "FAIL": "✗", "ENV": "⚠", "NOT_RUN": "·"}.get(entry["status"], "?")
    print(f"  {mark} sandbox — `{version}` — {entry['status']}"
          + (f": {entry.get('megjegyzes')}" if entry.get("megjegyzes") else ""))
    for item in entry["failed_items"]:
        print(f"      ✗ {item}")
    if entry["status"] in ("PASS", "FAIL"):
        print(f"  sandbox-log.md: {round_dir / 'sandbox-log.md'}")
    print("VERDICT: " + {"PASS": "PASS", "NOT_RUN": "PASS", "FAIL": "FAIL", "ENV": "ENV"}[entry["status"]])
    return code


# ── A dev deploy a validálásban (`--dev-deploy`) ────────────────────────────────
# A teljes kör tesztlépései közül az utolsó, a próba-telepítés után: ha a ciklus a
# `conventions.md` `## Telepítést érintő változások` feltételei szerint a telepítést érinti, és
# a projekt kéri (`Dev deploy a validálásban: yes`, illő útvonal, `ready` deploy), a ciklus kódja
# a közös dev-környezetre települ (a ciklus-címkével, a ciklusvég javító hurkában a léptetett
# verzióval), a health-check a `Rollout-időkorlát`-ig vár, utána a `dev-test` sorok futnak. A
# `DEPLOY_LAST_SUCCESS` nem íródik (az a landolt verzióé), a visszaállítás nem itt fut: a hurok
# megállásakor (`--deploy-failure <kör-mappa>`). A `dev-test` kör-mappában (a ciklusvég javító
# hurka) a lépés `ready` deploy mellett mindig fut, és a bizonyítékát a `dev-test-report.md` új
# kísérlet-blokkjába és a mappa gyökerébe is írja; a PR köre (`pr-validate`) nem telepít.
DEV_DEPLOY_CATEGORY = "dev-deploy"
DEV_DEPLOY_DIR = "dev-deploy"


def _duration_seconds(value, default=300):
    """`5m`, `300s`, `2m30s`, `90` → másodperc; olvashatatlan vagy üres érték → az alapérték."""
    text = (value or "").strip().lower().replace(" ", "")
    if re.fullmatch(r"\d+", text):
        return int(text)
    m = re.fullmatch(r"(?:(\d+)h)?(?:(\d+)m(?:in)?)?(?:(\d+)s(?:ec)?)?", text)
    if not text or not m or not any(m.groups()):
        return default
    h, mi, se = (int(x) if x else 0 for x in m.groups())
    return h * 3600 + mi * 60 + se


def dev_deploy_decision(conventions_path, cycle, folder, repo="."):
    """(fut-e: True | False | None, a kimaradás oka, a deploy-szakasz olvasata). `None` =
    ellentmondás (a hibák a stderr-en, a hívó `exit 2`)."""
    from doc_parsers import dev_deploy_route_fits, pr_submission
    if folder == "pr-validate":
        return False, ui("dd_skip_pr_round"), None
    try:
        info = deploy_state(Path(conventions_path).read_text(encoding="utf-8"))
    except OSError:
        return False, ui("rt_w_no_conv"), None
    if info["errors"]:
        for err in info["errors"]:
            print(ui("rt_error", err=err), file=sys.stderr)
        return None, None, info
    cond = info["conditions"]
    if folder != "dev-test":
        affected, why = cycle_deploy_affected(cycle, conventions_path, repo)
        if not affected:
            return False, ui("dd_skip_not_affected", why=why), info
        declined = deploy_trial_declined(cycle)
        if declined:
            return False, declined, info
        if cond["dev_deploy"] == "undecided":
            return False, ui("dd_skip_undecided", v1=fld("f_dev_deploy_validate")), info
        if cond["dev_deploy"] == "no":
            return False, ui("dd_skip_no", v1=fld("f_dev_deploy_validate"), reason=cond["dev_deploy_reason"]), info
        pr_on = pr_submission(conventions_path)
        if not dev_deploy_route_fits(cond["route"], pr_on):
            return False, ui("dd_skip_route", v1=fld("f_dev_deploy_route"), route=cond["route"] or "—",
                             pr={True: "yes", False: "no"}.get(pr_on, "undecided")), info
    if info["state"] != "ready":
        reason = ui("dd_skip_not_ready", v1=fld("f_deploy_state"), state=info["state"])
        if info["state"] in DEPLOY_OPEN:
            reason += " — " + ui("dd_open_hint")
        return False, reason, info
    if folder == "dev-test" and not info["cycle_dev_test"]:
        # a PR nélküli ciklusvég csak `Ciklusvégi dev-teszt: igen` mellett telepít és dev-tesztel
        return False, ui("dd_skip_cycle_dev_test", v1=fld("f_cycle_dev_test")), info
    return True, None, info


def _shell_log(cmd, root, log_path, env=None, timeout=3600, mode="w"):
    """Egy parancs a projekt gyökeréből, a kimenete a naplóba → (kilépő kód, a kimenet vége)."""
    with open(log_path, mode, encoding="utf-8") as log:
        log.write(f"$ {cmd}\n")
        log.flush()
        try:
            proc = subprocess.run(cmd, shell=True, cwd=root, env=env, capture_output=True, text=True,
                                  encoding="utf-8", errors="replace", timeout=timeout)
            code, out = proc.returncode, (proc.stdout or "") + (proc.stderr or "")
        except subprocess.TimeoutExpired:
            code, out = 124, ui("rt_c138", timeout=timeout)
        log.write(out)
        log.write(f"\n[exit {code}]\n")
    return code, out.strip()[-600:]


def _health_wait(cmd, root, log_path, limit):
    """A health-check ismételve, amíg zöld, legfeljebb `limit` másodpercig → (zöld-e, kísérletek, s)."""
    started, tries = time.time(), 0
    open(log_path, "w", encoding="utf-8").close()
    while True:
        tries += 1
        code, _ = _shell_log(cmd, root, log_path, timeout=max(5, min(60, limit)), mode="a")
        waited = round(time.time() - started, 1)
        if code == 0:
            return True, tries, waited
        if time.time() - started >= limit:
            return False, tries, waited
        time.sleep(min(5, max(0.2, limit / 20)))


def _dev_test_cmd(args, cycle, target):
    """A `dev-test` sorok futtatása a kör dev-deploy mappájába (vagy a `dev-test` mappa gyökerébe):
    teljes flow-ban a terv gépi táblája (a projekt-tábla állandó készletével), quick-flow-ban a
    `conventions.md` projekt-táblája."""
    base = [sys.executable, str(Path(__file__).resolve())]
    plan = Path(args.plan_file) if args.plan_file else (Path(cycle) / "plan.md" if cycle else None)
    if plan and plan.name == "plan.md" and plan.is_file():
        base.append(str(plan))
    else:
        base += ["--table-source", "conventions"]
    return base + ["--round-dir", str(target), "--phase", "dev-test", "--conventions", args.conventions,
                   "--repo", args.repo]


def dev_deploy_main(args):
    """`--dev-deploy`: a dev deploy a validálásban, a kör önálló lépéseként (a próba-telepítés
    után). Kilépő kód: 0 zöld vagy kimondott kimaradás · 1 bukás (a diagnosztikával, a javító
    hurokba) · 2 ellentmondás · 4 környezeti hiba (elérhetetlen cél, bukott előfeltétel, a
    deploy-lánc első futásának bukása). `--dry-run`: csak a döntés (`DEV-DEPLOY: …`)."""
    if not args.round_dir:
        print(ui("rt_dd_needs_round"), file=sys.stderr)
        return 2
    load_secrets()
    cycle = Path(args.plan_file).parent if args.plan_file else cycle_of_round_dir(args.round_dir)
    round_dir, phase_dir = normalize_round_dir(args.round_dir, cycle)
    folder = phase_dir.split("/")[0]
    version = args.version or cycle_tag(args.repo, cycle)
    run, reason, info = dev_deploy_decision(args.conventions, cycle, folder, args.repo)
    if run is None:
        return 2
    if args.dry_run:
        print("DEV-DEPLOY: " + (ui("dd_will_deploy", version=version, env=(info or {}).get("env") or "—")
                                if run else ui("dd_will_skip", reason=reason)))
        return 0
    entry = {"kategoria": DEV_DEPLOY_CATEGORY, "tipus": "nehez", "fazis": ["validate"], "forras": "dev-deploy",
             "parancs": (info or {}).get("command") or "—", "kornyezet": (info or {}).get("env") or "—",
             "passed": 0, "failed": 0, "skipped": 0, "failed_items": [], "eredmeny": None, "status": "NOT_RUN",
             "verzio": version}
    round_dir.mkdir(parents=True, exist_ok=True)
    started_at = time.time()
    code = 0
    if not run:
        entry["kimaradas"] = reason
        entry["megjegyzes"] = ui("dd_skipped", reason=reason)
    else:
        code = _dev_deploy_run(args, cycle, round_dir, folder, version, info, entry)
    commit, dirty = code_state(args.repo)
    fingerprint, tree = code_fingerprint(args.repo)
    out_json = Path(args.json) if args.json else round_dir / "results.json"
    payload = {"started_at": started_at, "cycle": cycle.name if cycle else None,
               "table_source": "plan" if args.plan_file else args.table_source,
               "commit": commit, "dirty": dirty, "code_fingerprint": fingerprint, "code_tree": tree,
               "fingerprint_version": framework_files.FINGERPRINT_VERSION if fingerprint else None,
               "results": [entry], "suggestions": []}
    if out_json.exists():
        merged = append_results(out_json, payload, args.repo)
        if merged is None:
            return 2
        payload = merged
    with open(out_json, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=2)
    mark = {"PASS": "✓", "FAIL": "✗", "ENV": "⚠", "NOT_RUN": "·", "ERROR": "✗"}.get(entry["status"], "?")
    print(f"  {mark} dev-deploy — `{version}` — {entry['status']}"
          + (f": {entry.get('megjegyzes')}" if entry.get("megjegyzes") else ""))
    for item in entry["failed_items"]:
        print(f"      ✗ {item}")
    if entry.get("eredmeny"):
        print(f"  dev-deploy.md: {entry['eredmeny']}")
    print("VERDICT: " + {"PASS": "PASS", "NOT_RUN": "PASS", "FAIL": "FAIL", "ENV": "ENV",
                         "ERROR": "ERROR"}[entry["status"]])
    return code


def _dev_deploy_run(args, cycle, round_dir, folder, version, info, entry):
    """A dev deploy lépései → kilépő kód; az `entry`-t és a `dev-deploy/` mappát tölti."""
    root = _project_root(args.conventions)
    out = round_dir / DEV_DEPLOY_DIR
    out.mkdir(parents=True, exist_ok=True)
    dt_root = None
    if folder == "dev-test":
        dt_root = Path(cycle) / "test-report" / "dev-test" if cycle else out
        dev_test_attempt_main(dt_root, conventions_path=args.conventions)
    first_run = last_deploy_success(args.conventions) is None
    steps, failed, kind = [], None, None          # kind: FAIL | ENV | ERROR
    if info.get("precheck"):
        c, tail = _shell_log(info["precheck"], root, out / "precheck.log")
        steps.append((fld("f_deploy_precheck"), c, "precheck.log"))
        if c != 0:
            failed, kind = ui("dd_fail_precheck", code=c, tail=tail), "ENV"
    if failed is None:
        cmd = info["command"].replace("{version}", version)
        c, tail = _shell_log(cmd, root, out / "deploy.log", timeout=args.timeout)
        steps.append((fld("f_deploy_command"), c, "deploy.log"))
        if dt_root is not None:
            shutil.copyfile(out / "deploy.log", dt_root / "deploy.log")
        if c != 0:
            failed, kind = ui("dd_fail_deploy", code=c, tail=tail), "ENV" if first_run else "FAIL"
    if failed is None and info.get("health"):
        limit = _duration_seconds(info.get("rollout"))
        ok, tries, waited = _health_wait(info["health"], root, out / "health.log", limit)
        steps.append((fld("f_deploy_health_check"), 0 if ok else 1, "health.log"))
        if not ok:
            failed, kind = ui("dd_fail_health", limit=limit, tries=tries), "ENV" if first_run else "FAIL"
    if failed is None and info.get("running_version"):
        c, tail = _shell_log(info["running_version"], root, out / "running-version.log")
        steps.append((fld("f_deploy_running_version"), c, "running-version.log"))
        if c != 0 or version not in tail:
            failed, kind = ui("dd_fail_version", version=version, got=(tail.splitlines() or ["—"])[-1]), "FAIL"
    if kind == "ENV" and first_run and failed is not None and steps and steps[-1][2] in ("deploy.log", "health.log"):
        failed += " — " + ui("dd_first_run")
    dt_code = None
    if failed is None:
        target = dt_root if dt_root is not None else out
        proc = subprocess.run(_dev_test_cmd(args, cycle, target), cwd=args.repo, capture_output=True, text=True,
                              encoding="utf-8", errors="replace")
        (out / "dev-test.log").write_text((proc.stdout or "") + (proc.stderr or ""), encoding="utf-8")
        dt_code = proc.returncode
        steps.append(("dev-test", dt_code, "dev-test.log"))
        try:
            res = json.loads((Path(target) / "results.json").read_text(encoding="utf-8")).get("results", [])
        except (OSError, ValueError):
            res = []
        for e in res:
            entry["passed"] += e.get("passed", 0) or 0
            entry["failed"] += e.get("failed", 0) or 0
            entry["skipped"] += e.get("skipped", 0) or 0
            entry["failed_items"] += [f"{e.get('kategoria')}: {x}" for x in (e.get("failed_items") or [])[:10]]
        if dt_code == 1:
            failed, kind = ui("dd_fail_devtest"), "FAIL"
        elif dt_code == 4:
            failed, kind = ui("dd_fail_devtest_env"), "ENV"
        elif dt_code not in (0, None):
            failed, kind = ui("dd_fail_devtest_error", code=dt_code,
                              tail=" ".join(((proc.stderr or proc.stdout or "").strip().splitlines() or ["—"])[-2:])[:300]), "ERROR"
    if kind in ("FAIL", "ENV") and info.get("diagnostics"):
        env = dict(os.environ, AS_DIAG_DIR=str(out.resolve()))
        c, _ = _shell_log(info["diagnostics"], root, out / "diagnostics.log", env=env)
        steps.append((fld("f_deploy_diagnostics"), c, "diagnostics.log"))
    if dt_root is not None and failed is not None and dt_code is None:
        dev_test_section(dt_root, 1, error_line=failed)
    lines = [f"# {ui('dd_title')}", "",
             f"- **{ui('dd_version')}:** `{version}` · **{fld('f_deploy_env')}:** {info.get('env') or '—'}",
             f"- **{ui('dd_result')}:** {'PASS' if failed is None else kind}" + (f" — {failed}" if failed else ""), "",
             f"| {ui('dd_col_step')} | exit | {ui('dd_col_log')} |", "|---|---|---|"]
    lines += [f"| {name} | {c} | [`{log}`]({log}) |" for name, c, log in steps]
    if dt_root is not None:
        rel = os.path.relpath(dev_test_report_path(dt_root).resolve(), out.resolve()).replace(os.sep, "/")
        last = last_dev_test_attempt(dev_test_report_path(dt_root).read_text(encoding="utf-8"))
        lines += ["", "- " + ui("dd_attempt_pointer", n=last[0] if last else "?", link=f"[`dev-test-report.md`]({rel})")]
    if failed is not None and not info.get("diagnostics"):
        lines += ["", "- " + ui("dd_no_diagnostics", v1=fld("f_deploy_diagnostics"))]
    (out / "dev-deploy.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    entry["eredmeny"] = str(out / "dev-deploy.md")
    entry["dev_deploy_steps"] = [{"lepes": n, "exit": c} for n, c, _ in steps]
    if failed is None:
        entry["status"] = "PASS"
        return 0
    entry["failed_items"] = [failed] + entry["failed_items"]
    entry["status"] = kind
    if kind == "FAIL":
        entry["failed"] = max(1, entry["failed"])
        entry["diagnosztika"] = str(out)
        return 1
    return 4 if kind == "ENV" else 2


def package_smoke_finding(conventions_path, rows):
    """PS1 — `ready` deploy mellett a csomagot a cél-környezet konfigurációjával a `09`
    előtt el kell indítani: `package-smoke` sor a táblában (vagy a projekt-táblában),
    vagy kimondott kivétel a deploy-szakaszban (`package-smoke: none — <ki, mikor, miért>`)."""
    try:
        text = Path(conventions_path).read_text(encoding="utf-8")
    except OSError:
        return None
    info = deploy_state(text)
    if info["state"] != "ready" or info["package_smoke_none"]:
        return None
    cats = {(r.get("kategoria") or "").strip().lower() for r in rows}
    cats |= {(r.get("kategoria") or "").strip().lower()
             for r in parse_matrix(text, sec("cv_test_execution"))}
    if "package-smoke" in cats:
        return None
    return {"sor": "—", "kategoria": "package-smoke", "oszlop": ui("rt_d_col_category"), "szabaly": "PS1",
            "sulyossag": MUST,
            "uzenet": ui("rt_d_ps1_msg", v1="ready"),
            "javaslat": ui("rt_d_ps1_fix", v1=fld('f_package_smoke'))}


def http_findings(conventions_path, plan_text, rows):
    """HT1 — `HTTPS mindenhol: igen` mellett a gépi tábla parancs-celláiban (előkészítés,
    előfeltétel, parancs, takarítás) álló `http://` cím `Must fix`, ha nem szerepel a terv
    két `HTTP-kivételek` listájának egyikén sem (a kód-terv és a teszt-terv saját listája) —
    ugyanaz a szabály, mint az `analyze-gate-check.py` `HT1`-e; a gépi tábla a teszt-félé,
    ezért a javaslat a teszt-listát nevezi meg."""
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
        for key, label in (("elokeszites", ui("dp_col_preparation")), ("elofeltetel", ui("dp_col_precondition")),
                           ("parancs", ui("dp_col_command")), ("takaritas", ui("dp_col_cleanup"))):
            for url, hostport, _ in http_urls(row.get(key) or ""):
                if http_exempt(hostport, exceptions):
                    continue
                out.append({"sor": row.get("_sor", "—"), "kategoria": row.get("kategoria", "—"),
                            "oszlop": label, "szabaly": "HT1", "sulyossag": MUST,
                            "uzenet": ui("rt_d_ht1_msg", url=url, v1=fld('f_https_everywhere')),
                            "javaslat": ui("rt_d_ht1_fix", v1=sec('plan_http_exceptions_test'))})
    return out


def package_smoke_trial_finding(conventions_path, plan_text, rows):
    """PS1 (próba-cél nélkül) — ha a terv `Telepítést érint: igen`, és a projekt
    próba-telepítése nem próba-cél (nem `ready`), a `package-smoke` sor a
    telepítéshez hasonló konfigurációval fut: a terv `Smoke-konfiguráció` mezője kell
    (a tartalmát az `analyze-gate-check.py` `DA3`-ja veti össze a KF1-gyel)."""
    from doc_parsers import deploy_affected_field, deploy_gate_active, smoke_config_field
    try:
        info = deploy_state(Path(conventions_path).read_text(encoding="utf-8"))
    except OSError:
        return None
    if info["trial_target"] or not deploy_gate_active(info):
        return None
    if deploy_affected_field(plan_text)["value"] != "yes":
        return None
    field = smoke_config_field(plan_text)
    if field and field["file"]:
        return None
    return {"sor": "—", "kategoria": "package-smoke", "oszlop": "—", "szabaly": "PS1",
            "sulyossag": MUST,
            "uzenet": ui("rt_d_ps1_trial_msg", v1=fld('f_deploy_affected'), v2=fld('f_smoke_config')),
            "javaslat": ui("rt_d_ps1_trial_fix", v1=fld('f_smoke_config'))}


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
        findings.append({"sor": "—", "kategoria": cell.split(":")[0], "oszlop": ui("rt_d_col_phase"),
                         "szabaly": "PH1", "sulyossag": MUST,
                         "uzenet": ui("rt_d_ph1_unknown", cell=cell),
                         "javaslat": ui("rt_d_ph1_valid")})
    dev_rows = explicit_dev_test_rows(rows)
    try:
        conv_state = deploy_state(Path(args.conventions).read_text(encoding="utf-8"))["state"]
    except OSError:
        conv_state = "not-needed"
    builder = (conv_state in ("needed", "planned") and args.table_source == "plan"
               and builds_deployer(table_text))
    if dev_rows and not deploy_command(args.conventions) and not builder:
        for cat in dev_rows:
            findings.append({"sor": "—", "kategoria": cat, "oszlop": ui("rt_d_col_phase"), "szabaly": "PH1",
                             "sulyossag": MUST,
                             "uzenet": ui("rt_d_devtest_msg"),
                             "javaslat": ui("rt_d_devtest_fix")})
    # A dev-teszt csak a telepített példány elleni teszt: a KIMONDOTT `dev-test` sor
    # környezete nem lehet lokális (a terv kapuja ugyanezt a közös szabályt méri).
    for row in rows:
        raw = (row.get("fazis") or "").strip().lower()
        if raw in PHASE_ANY_WORDS or "dev-test" not in row_phases(row):
            continue
        bad = dev_test_env_local(row.get("kornyezet"))
        if bad:
            findings.append({"sor": row.get("_sor", "—"), "kategoria": row.get("kategoria") or "?",
                             "oszlop": fld("f_environment"), "szabaly": "PH1", "sulyossag": MUST,
                             "uzenet": ui("rt_d_devlocal_msg", env=(row.get("kornyezet") or "").strip() or "—",
                                          v1=", ".join(f"`{w}`" for w in bad)),
                             "javaslat": ui("rt_d_devlocal_fix")})
    # A terv `nem` döntése mellett (a telepítést érintő ciklus kipróbálása a fejlesztő gépén
    # kimarad) a PS1 erre a ciklusra nem jelez; a nem érintett ciklusban változatlan.
    trial_declined = cycle_trial_declined(cycle, args.conventions, args.repo)
    smoke = None if trial_declined else package_smoke_finding(args.conventions, rows)
    if smoke:
        findings.append(smoke)
    findings.extend(http_findings(args.conventions, table_text if args.table_source == "plan" else "", rows))
    # PS1 (frissesség) — a `package-smoke` egy helyben épített csomagot indít: az
    # `Előkészítés` építse meg (vagy egy frissességi próba igazolja, hogy a csomag újabb a
    # forrás utolsó változásánál) — különben egy régi csomag zöldje is átmegy.
    for row in rows:
        if (row.get("kategoria") or "").strip().lower() == "package-smoke" and row.get("_has_prep") \
                and is_empty(row.get("elokeszites") or ""):
            findings.append({"sor": row.get("_sor", "—"), "kategoria": "package-smoke", "oszlop": ui("rt_d_col_prep"),
                             "szabaly": "PS1", "sulyossag": MUST,
                             "uzenet": ui("rt_d_ps1_prep_msg"),
                             "javaslat": ui("rt_d_ps1_prep_fix")})
    if args.table_source == "plan" and not trial_declined:
        smoke2 = package_smoke_trial_finding(args.conventions, table_text, rows)
        if smoke2:
            findings.append(smoke2)
    for kat, env, field, hit in check_environment_mismatch(rows):
        findings.append({"sor": "—", "kategoria": kat, "oszlop": field, "szabaly": "EV5",
                         "sulyossag": MUST,
                         "uzenet": ui("rt_d_ev5_msg", env=env, hit=hit),
                         "javaslat": ui("rt_d_ev5_fix")})
    lint_round = (cycle / "test-report" / "validate" / "round-01") if cycle else Path("validate/round-01")
    for kat, field, text in check_placeholder_collision(rows, lint_round, "validate/round-01"):
        findings.append({"sor": "—", "kategoria": kat, "oszlop": field, "szabaly": "TR5/c",
                         "sulyossag": MUST, "uzenet": ui("rt_d_tr5c_msg", text=text),
                         "javaslat": ui("rt_d_tr5c_fix")})
    env_findings, _ = check_env_binding(rows, args.repo)
    for kat, kornyezet, unbound, _tipus, n_files in env_findings:
        findings.append({"sor": "—", "kategoria": kat, "oszlop": "Parancs", "szabaly": "EV7",
                         "sulyossag": "suggested",
                         "uzenet": ui("rt_d_ev7_msg", v1=", ".join(f"`{v}=…`" for v in unbound), n_files=n_files),
                         "javaslat": ui("rt_d_ev7_fix")})

    must = [f for f in findings if f["sulyossag"] == MUST]
    print(ui("rt_lint_title", table_file=table_file, table_section=table_section, v1=len(rows), v2=len(findings), v3=len(must)))
    for item in findings:
        print("  " + ("✗ " if item["sulyossag"] == MUST else "· ") + format_finding(item))

    referenced = []
    for row in rows:
        for name in cell_variables(row):
            if name not in referenced:
                referenced.append(name)
    missing = unresolved_variables(rows)
    if referenced:
        print(ui("rt_vars_in_cells"))
        for name in referenced:
            if name in missing:
                state = ui("rt_c148", v1=", ".join(f"`{c}`" for c in missing[name]))
            elif name in from_secrets:
                state = ui("rt_c151")
            else:
                state = ui("rt_c152")
            print(f"  {'✗' if name in missing and args.require_env else '·'} ${{{name}}} — {state}")
    env_fail = bool(missing) and args.require_env
    if env_fail:
        print(ui("rt_vars_missing"), file=sys.stderr)
    print("VERDICT: " + ("FAIL" if must or env_fail else "PASS"))
    return 1 if must or env_fail else 0



PHASES = ("implement", "validate", "dev-test", "all")
# A kör-mappák (`test-report/<mappa>/`) és a fázis, amelynek a sorait futtatják.
FOLDER_PHASE = {"pr-validate": "validate", "validate": "validate", "implement": "implement",
                "dev-test": "dev-test"}


def phase_error(value):
    """A `--phase` értéke a fázis (`implement` · `validate` · `dev-test` · `all`), nem a kör
    mappája. Rossz értéknél a helyes értékkel áll meg (True → `exit 2`)."""
    if value in PHASES:
        return False
    right = FOLDER_PHASE.get((value or "").strip().lower())
    if right:
        print(ui("rt_phase_folder", value=value, right=right), file=sys.stderr)
    else:
        print(ui("rt_phase_unknown", value=value, phases=" · ".join(PHASES)), file=sys.stderr)
    return True


def main():
    _force_utf8_output()
    parser = argparse.ArgumentParser(
        description=ui("rt_h136"))
    parser.add_argument("plan_file", nargs="?", default=None,
                        help=ui("rt_h137"))
    parser.add_argument("--table-source", default="plan", choices=["plan", "conventions"],
                        help=ui("rt_h138"))
    parser.add_argument("--round-dir", default=None,
                        help=ui("rt_h139"))
    parser.add_argument("--type", default="all", choices=["gyors", "nehez", "all"],
                        help=ui("rt_h140"))
    # Az értékkészletet a `parse_args` után a `phase_error` méri: egy kör-mappa neve
    # (`pr-validate`) a usage helyett a helyes értékkel áll meg.
    parser.add_argument("--phase", default="all", help=ui("rt_h141"))
    parser.add_argument("--only", action="append", default=[],
                        help=ui("rt_h142"))
    parser.add_argument("--repo", default=".", help=ui("rt_h143"))
    parser.add_argument("--conventions", default="conventions.md",
                        help=ui("rt_h144"))
    parser.add_argument("--timeout", type=int, default=3600)
    parser.add_argument("--json", default=None, help=ui("rt_h145"))
    parser.add_argument("--dry-run", action="store_true",
                        help=ui("rt_h146"))
    parser.add_argument("--lint", action="store_true",
                        help=ui("rt_h147"))
    parser.add_argument("--deploy-state", action="store_true",
                        help=ui("rt_h148"))
    parser.add_argument("--allow-undecided", action="store_true",
                        help=ui("rt_h_allow_undecided"))
    parser.add_argument("--deploy-success", metavar=ui("rt_h149"), default=None,
                        help=ui("rt_h150"))
    parser.add_argument("--deploy-failure", metavar=ui("rt_h_folder"), default=None,
                        help=ui("rt_h151"))
    parser.add_argument("--no-rollback", action="store_true", help=ui("rt_h_no_rollback"))
    parser.add_argument("--deploy-skip", metavar=ui("rt_h_reason"), default=None,
                        help=ui("rt_h152"))
    parser.add_argument("--deploy-dir", metavar=ui("rt_h_folder"), default=None,
                        help=ui("rt_h153"))
    parser.add_argument("--dev-test-attempt", metavar=ui("rt_h_folder"), default=None,
                        help=ui("rt_h_dev_test_attempt"))
    parser.add_argument("--user-skip", metavar=ui("rt_h_reason"), default=None,
                        help=ui("rt_h_user_skip"))
    parser.add_argument("--dev-deploy", action="store_true", help=ui("rt_h_dev_deploy"))
    parser.add_argument("--sandbox", action="store_true",
                        help=ui("rt_h154"))
    parser.add_argument("--deploy-affected", metavar=ui("rt_h_cycle"), default=None,
                        help=ui("rt_h155"))
    parser.add_argument("--product-change", metavar=ui("rt_h_cycle"), default=None,
                        help=ui("rt_h_product_change"))
    parser.add_argument("--base", metavar="REF", default=None, help=ui("rt_h_base"))
    parser.add_argument("--version", default=None,
                        help=ui("rt_h156"))
    parser.add_argument("--require-env", action="store_true",
                        help=ui("rt_h157"))
    parser.add_argument("--append", action="store_true",
                        help=ui("rt_h158"))
    args = parser.parse_args()
    if phase_error(args.phase):
        return 2
    if args.deploy_state:
        return deploy_state_main(args.conventions, args.allow_undecided)
    if args.deploy_success:
        return deploy_success_main(args.conventions, args.deploy_success)
    if args.deploy_skip is not None:
        target = args.deploy_dir
        if not target:
            print(ui("rt_skip_needs_dir"),
                  file=sys.stderr)
            return 2
        return deploy_skip_main(args.conventions, target, args.deploy_skip)
    if args.deploy_failure:
        return deploy_failure_main(args.conventions, args.deploy_failure, rollback=not args.no_rollback)
    if args.dev_deploy:
        return dev_deploy_main(args)
    if args.sandbox:
        return sandbox_main(args)
    if args.product_change:
        return product_change_main(args.product_change, args.conventions, args.repo, args.base)
    if args.deploy_affected:
        # Két sor: a tény (`DEPLOY-AFFECTED`) és a döntés (`DEPLOY-TRIAL`); a kilépő kód a
        # döntésé (0 = a kipróbálás fut). A `quick-flow` a tény sorát olvassa (kérdez-e), a
        # `validate-quick-flow` a kilépő kódot.
        yes, why = cycle_deploy_affected(args.deploy_affected, args.conventions, args.repo)
        print(f"DEPLOY-AFFECTED: {'yes' if yes else 'no'} — {why}")
        trial, twhy = cycle_deploy_trial(args.deploy_affected, args.conventions, args.repo)
        print(f"DEPLOY-TRIAL: {'yes' if trial else 'no'} — {twhy}")
        return 0 if trial else 1
    if args.user_skip is not None and not args.dev_test_attempt:
        print(ui("rt_user_skip_needs_attempt"), file=sys.stderr)
        return 2
    if args.dev_test_attempt:
        return dev_test_attempt_main(args.dev_test_attempt, args.user_skip, args.conventions)
    if not args.round_dir and not args.lint:
        parser.error(ui("rt_round_required"))
    # A dev-teszt futása a `dev-test-report.md` legutolsó kísérlet-blokkjába írja a Dev-teszt
    # szakaszt — a blokk a feltétel (a 09 3/b eleje nyitja); a futás hibasorát a szakasz idézi.
    dev_test = (args.phase == "dev-test" and not args.dry_run and not args.lint
                and not is_central_run(args.round_dir)
                and Path(str(args.round_dir or "")).name != DEV_DEPLOY_DIR)
    if not dev_test:
        return run_table(args)
    if dtr_last_block(args.round_dir, "--phase dev-test") is None:
        return 2
    tee = _StderrTee(sys.stderr)
    sys.stderr = tee
    try:
        code = run_table(args)
    finally:
        sys.stderr = tee.stream
    if _RUN.get("nothing"):
        dev_test_section(args.round_dir, code, nothing=_RUN.get("none_reason") or "")
    else:
        dev_test_section(args.round_dir, code, out_json=_RUN.get("out_json"), error_line=tee.first_line())
    return code


class _StderrTee:
    """A hibakimenet másolata: a Dev-teszt szakasz a script hiba-sorát idézi (`exit 2/3/4`)."""

    def __init__(self, stream):
        self.stream = stream
        self.lines = []

    def write(self, text):
        self.lines.append(text)
        return self.stream.write(text)

    def flush(self):
        self.stream.flush()

    def first_line(self):
        for line in "".join(self.lines).splitlines():
            if line.strip():
                return line.strip()[:300]
        return ""


_RUN = {}


def run_table(args):
    """A tábla futtatása (a kör vagy a dev-teszt): a `main` argumentumaival."""
    # A `.alespec-secrets/` mappa titkai a cellák `${VAR}` hivatkozásaihoz — az env var nyer,
    # csak a név íródik ki.
    from_secrets = set(load_secrets())
    # A kör KEZDETE — a report-gate-check.py frissesség-padlója (TR7) ebből dolgozik:
    # a results.json a futás VÉGÉN íródik, tehát a saját mtime-ja padlóként
    # minden, a körben keletkezett artefaktumot elavultnak minősítene.
    started_at = time.time()
    commit, dirty = code_state(args.repo)
    fingerprint, tree = code_fingerprint(args.repo)
    fp_version = framework_files.FINGERPRINT_VERSION if fingerprint else None

    if args.table_source == "conventions":
        table_file = Path(args.conventions)
        table_section = sec("cv_test_execution")
        # Cikluson kívüli futás (KT5) — nincs ciklus-mappa; KIVÉVE, ha a kör-mappa egy
        # ciklus `test-report/` fája alá mutat: a quick-flow ciklus validálása a
        # projekt-szintű táblából futtat, a saját körébe — az ciklus-bizonyíték.
        cycle = cycle_of_round_dir(args.round_dir)
        if not table_file.exists():
            print(ui("rt_no_conventions_table", table_file=table_file), file=sys.stderr)
            return 2
    else:
        if not args.plan_file:
            print(ui("rt_plan_required"), file=sys.stderr)
            return 2
        table_file = Path(args.plan_file)
        table_section = sec("machine_run_table")
        if not table_file.exists():
            print(ui("rt_no_plan", table_file=table_file), file=sys.stderr)
            return 2
        cycle = table_file.parent
    plan = table_file
    table_text = table_file.read_text(encoding="utf-8")
    matrix = parse_matrix(table_text, table_section)
    if args.lint and matrix:
        return lint_main(args, table_file, table_text, table_section, cycle, from_secrets)
    if not matrix:
        if args.table_source == "conventions":
            print(ui("rt_no_project_table", table_file=table_file, table_section=table_section), file=sys.stderr)
        else:
            print(ui("rt_no_plan_table", table_section=table_section), file=sys.stderr)
        return 2

    matrix_all = matrix
    # A legacy `Fázis` cellák felderítése a WARN-hoz MINDEN soron megtörténik —
    # a fázis-szűrő ugyanis kiejtené azokat a sorokat, amelyekről épp szólni kell.
    for _row in matrix:
        row_phases(_row)
    warn_legacy_phases()
    warn_retired_phases()
    if _UNKNOWN_PHASE_CELLS:
        print(ui("rt_bad_phase")
              + "; ".join(sorted(_UNKNOWN_PHASE_CELLS))
              + ui("rt_bad_phase_tail"), file=sys.stderr)
        return 3
    # A `dev-test` csak deploy-szekció mellett érvényes — a tábla soraiban és a
    # `--phase` kapcsolóban is. Deploy nélkül egy ilyen sor soha nem futna le.
    dev_rows = explicit_dev_test_rows(matrix)
    if (dev_rows or args.phase == "dev-test") and not deploy_command(args.conventions):
        where = (ui("rt_c133", v1=', '.join(f'`{c}`' for c in dev_rows)) if dev_rows
                 else ui("rt_c134"))
        print(ui("rt_devtest_no_deploy", conventions=args.conventions, v1=sec('cv_deploy'), v2=fld('f_deploy_command'), where=where), file=sys.stderr)
        return 3
    # a csak `post-merge`-ként jelölt (megszűnt) sor semmilyen fázisban nem fut
    matrix = [r for r in matrix if row_phases(r)]
    # A dev-teszt két forrásból, egy körben: a ciklus saját `dev-test` sorai és a
    # `conventions.md` projekt-táblájának állandó `dev-test` készlete.
    if args.phase == "dev-test" and args.table_source == "plan":
        extra = project_dev_test_rows(args.conventions, matrix)
        if extra:
            print(ui("rt_devtest_permanent")
                  + ", ".join(f"`{r['kategoria']}`" for r in extra))
        matrix = matrix + extra
    # Quick-flow ciklus, `Dev-teszt kategóriák: nincs — <indok>` (`--only` nélkül hívva): nincs mit
    # futtatni — a Dev-teszt szakasz a mező okával íródik, a projekt-tábla állandó készlete nem fut.
    if args.phase == "dev-test" and args.table_source == "conventions" and not args.only:
        none = _plan_dev_test_none(table_file, args.table_source, args.round_dir)
        if none is not None:
            print(ui("rt_note_no_phase", phase=args.phase, v1=len(matrix_all)))
            _RUN["nothing"], _RUN["none_reason"] = True, none
            return 0
    if args.phase != "all":
        matrix = [r for r in matrix if args.phase in row_phases(r)]
        if not matrix:
            print(ui("rt_note_no_phase", phase=args.phase, v1=len(matrix_all)))
            _RUN["nothing"] = True
            _RUN["none_reason"] = _plan_dev_test_none(table_file, args.table_source, args.round_dir)
            return 0

    # A `sandbox` sor deklaráció: a próba-telepítés a kör külön, utolsó tesztlépése
    # (`--sandbox`), nem a tábla-futás része — itt nem futtatjuk a parancsát.
    if any(r["kategoria"].lower() == SANDBOX_CATEGORY for r in matrix):
        print(ui("rt_sandbox_row"))
        matrix = [r for r in matrix if r["kategoria"].lower() != SANDBOX_CATEGORY]
        if not matrix:
            return 0
    selected = matrix
    if args.only:
        wanted = {o.lower() for o in args.only}
        selected = [r for r in matrix if r["kategoria"].lower() in wanted]
        missing = wanted - {r["kategoria"].lower() for r in matrix}
        if missing:
            print(ui("rt_unknown_category", v1=', '.join(sorted(missing))),
                  file=sys.stderr)
            return 2
    elif args.type != "all":
        want = "gyors" if args.type == "gyors" else "nehéz"
        selected = [r for r in matrix
                    if r["tipus"].startswith(want[:4]) or r["tipus"].startswith("nehe" if want == "nehéz" else "gyor")]
    if not selected:
        print(ui("rt_no_type", type=args.type, phase=args.phase), file=sys.stderr)
        return 2
    # A dev-teszt csak a telepített példány elleni teszt: a lokális kategória nem cellahiba,
    # hanem a terv döntése (a kategória a telepített példány ellen, vagy ki a dev-tesztből) —
    # ezért saját, felismerhető sorral áll meg, a futás előtt.
    if args.phase == "dev-test":
        local = [(r["kategoria"], (r.get("kornyezet") or "").strip() or "—", dev_test_env_local(r.get("kornyezet")))
                 for r in selected]
        local = [x for x in local if x[2]]
        if local:
            for kat, env, bad in local:
                print(ui("rt_devtest_local", kat=kat, env=env, v1=", ".join(f"`{w}`" for w in bad)),
                      file=sys.stderr)
            print(ui("rt_devtest_local_tail"), file=sys.stderr)
            return 3

    round_dir, phase_dir = normalize_round_dir(args.round_dir, cycle)
    central = is_central_run(args.round_dir)
    if str(round_dir).replace("\\", "/") != str(args.round_dir).replace("\\", "/").strip("/"):
        print(ui("rt_note_round_dir", round_dir=args.round_dir, round_dir2=round_dir))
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
                "code_fingerprint": fingerprint, "code_tree": tree, "fingerprint_version": fp_version,
                "results": [], "suggestions": []}, args.repo) is None:
            return 2
    # Egy validálási kör (`round-NN`) bukott eredménye nem írható felül egy újrafuttatással:
    # a javítás után ÚJ kör jön (`round-log.py open`) — különben a bukás bizonyítéka és a
    # javító hurok nyoma (a számláló, a kör-napló) eltűnik, és a kör hamisan egyetlen PASS.
    if not args.append and not args.dry_run and re.fullmatch(r"round-\d+", round_dir.name):
        pre_json = Path(args.json) if args.json else round_dir / "results.json"
        try:
            prev = json.loads(pre_json.read_text(encoding="utf-8")) if pre_json.is_file() else {}
        except ValueError:
            prev = {}
        if any(e.get("status") == "FAIL" for e in prev.get("results", [])):
            print(ui("rt_failed_round_overwrite", round_dir=round_dir.as_posix()), file=sys.stderr)
            return 2
    print(ui("rt_report_phase_dir", phase_dir=phase_dir))
    if not central and not args.dry_run:
        untracked_code_warning(tree, args.repo)

    sys.stdout.flush()
    # A statikus tábla-ellenőrzések a tábla MINDEN során futnak (a fázis- és a
    # típus-szűrés nem rejthet el egy hibás sort a következő fázis elől); megállítani
    # csak a most futó sorok hibája állít meg, a többi figyelmeztetés.
    selected_names = {r["kategoria"] for r in selected}
    # A cella-ellenőrzés (a `--lint` biztos szabályai) is minden soron: egy most nem
    # futó sor hibás cellája így már ebben a fázisban látszik.
    for item in lint_run_table(table_text, table_section)[1]:
        if item["sulyossag"] == MUST:
            later = "" if item["kategoria"] in selected_names else ui("rt_w_not_running")
            print(f"WARN (lint){later}: " + format_finding(item), file=sys.stderr)
    mismatch_all = check_environment_mismatch(matrix_all)
    mismatch = [m for m in mismatch_all if m[0] in selected_names]
    for kat, env, field, hit in mismatch_all:
        if kat not in selected_names:
            print(ui("rt_ev5_warn", kat=kat, env=env, field=field, hit=hit),
                  file=sys.stderr)
    if mismatch:
        print(ui("rt_ev5"), file=sys.stderr)
        for kat, env, field, hit in mismatch:
            print(f"  ✗ {kat} [{env}] / {field}: `{hit}`", file=sys.stderr)
        print(ui("rt_ev5_tail"),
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
            ui("rt_c141", v1="🔴 " if loud else "", kat=kat, kornyezet=kornyezet, v2=", ".join(f"`{v}=…`" for v in unbound), v3=ui("rt_c2_var_one") if len(unbound) == 1 else ui("rt_c2_var_many"), v4='nek' if len(unbound) > 1 else '', n_files=n_files))
    for kat, variables in env_skipped:
        ev7_notes.append(
            ui("rt_c142", kat=kat, v1=", ".join(f"`{v}`" for v in variables)))
    for note in ev7_notes:
        print(f"  {'✗' if note.startswith('🔴') else '·'} {note}")
    sys.stdout.flush()

    collisions_all = check_placeholder_collision(matrix_all, round_dir, phase_dir)
    collisions = [c for c in collisions_all if c[0] in selected_names]
    for kat, field, text in collisions_all:
        if kat not in selected_names:
            print(ui("rt_double_prefix_warn", kat=kat, field=field, text=text), file=sys.stderr)
    if collisions:
        print(ui("rt_double_prefix"),
              file=sys.stderr)
        for kat, field, text in collisions:
            print(f"  ✗ {kat} / {field}: {text}", file=sys.stderr)
        print(ui("rt_double_prefix_tail", round_dir=round_dir, phase_dir=phase_dir), file=sys.stderr)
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

    # A terv `nem` döntése (a telepítést érintő ciklus kipróbálása a fejlesztő gépén kimarad):
    # a `package-smoke` sor nem indul — `NOT_RUN`, a `kimaradas` mezőben az okkal. A PR körében
    # (`pr-validate`, `AS_CI_RUN=1`) a döntés nem számít.
    trial_skip = None
    if any((r["kategoria"] or "").strip().lower() == "package-smoke" for r in selected) and not central:
        trial_skip = cycle_trial_declined(cycle, args.conventions, args.repo, ci=is_pr_round(args.round_dir))
    skipped_rows = [r for r in selected if trial_skip and (r["kategoria"] or "").strip().lower() == "package-smoke"]
    for row in skipped_rows:
        print(ui("rt_trial_skip_row", cat=row["kategoria"], reason=trial_skip))

    # A cellák `${VAR}` hivatkozásai: ami se a környezetben, se a `.alespec-secrets/` mappában
    # nincs, az a kör ELŐTT állít meg, név szerint — nem a kategória bukásaként.
    missing_vars = unresolved_variables([r for r in selected if r not in skipped_rows])
    if missing_vars:
        print(ui("rt_undefined_vars"),
              file=sys.stderr)
        for name, cats in missing_vars.items():
            print(f"  ✗ ${{{name}}} — {', '.join(f'`{c}`' for c in cats)}", file=sys.stderr)
        print(ui("rt_undefined_vars_tail"), file=sys.stderr)
        return 4

    # A tervezett (`planned`) sor még nincs megépítve: futtatni nem lehet, a kör megáll a javító
    # paranccsal — az első ciklus építi meg, és a sort a valódi parancsra írja át.
    planned_rows = [r for r in selected if r.get("planned") is not None]
    if planned_rows:
        print(ui("rt_planned_stop", rows=", ".join(f"`{r['kategoria']}`" for r in planned_rows),
                 field=fld("f_builds_build"), cmd=commands("/as-project-setup test-execution")), file=sys.stderr)
        return 2

    results = []
    any_fail = False
    any_env = False
    tb3_notes = []          # TB3 — futásidő-heurisztika, SOHA nem FAIL (BD12)
    for row in selected:
        cat = row["kategoria"]
        if row in skipped_rows:
            results.append({"kategoria": cat, "tipus": row["tipus"], "fazis": sorted(row_phases(row)),
                            "forras": row.get("forras", args.table_source),
                            "parancs": subst(row["parancs"], round_dir, phase_dir),
                            "kornyezet": (row.get("kornyezet") or "").strip() or "—",
                            "passed": 0, "failed": 0, "skipped": 0, "failed_items": [],
                            "eredmeny": None, "status": "NOT_RUN", "kimaradas": trial_skip,
                            "megjegyzes": ui("rt_trial_skip_row", cat=cat, reason=trial_skip)})
            continue
        # a sor munkakönyvtára: ott futnak a parancsai; a `{round}` ilyenkor abszolút út
        cwd = str(row_workdir(row, args.repo))
        rd = round_dir if cwd == str(args.repo) else (Path(args.repo) / round_dir).resolve()
        cmd = subst(row["parancs"], rd, phase_dir)
        entry = {"kategoria": cat, "tipus": row["tipus"], "fazis": sorted(row_phases(row)),
                 "forras": row.get("forras", args.table_source),
                 "parancs": cmd,
                 "kornyezet": (row.get("kornyezet") or "").strip() or "—",
                 "formatum": (row.get("formatum") or "").strip(),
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
                pre = subst(pre, rd, phase_dir)
                if not pre:
                    continue
                code, out, _ = run_shell(pre, cwd, args.timeout)
                if code != 0:
                    env_fail = (label, pre, f"[exit {code}]\n" + out)
                    break
        if env_fail:
            label, pre, out = env_fail
            entry["status"] = "ENV"
            entry["failed_items"] = [ui("rt_c143", cat=cat, label=label, pre=pre, v1=out.splitlines()[0].strip('[]'))]
            entry["log_tail"] = out[-800:]
            any_env = True
            if not is_empty(row.get("elokeszites") or "") and not is_empty(row["takaritas"]):
                for post in split_commands(row["takaritas"]):
                    post = subst(post, rd, phase_dir)
                    if post:
                        run_shell(post, cwd, args.timeout)
            results.append(entry)
            continue

        row_started = time.time()
        code, output, elapsed = run_shell(cmd, cwd, args.timeout)
        entry["exit_code"] = code
        entry["elapsed_s"] = round(elapsed, 1)
        cached = CACHE_RE.search(output or "")

        parsed = None
        stale_note = None
        result_file = subst(row["eredmeny"], rd, phase_dir)
        many = []
        if not is_empty(result_file):
            src = Path(cwd) / result_file
            if not src.exists():
                src = Path(args.repo) / result_file
            if not src.exists():
                src = Path(result_file)
            if not src.exists():
                # a futtató a kör-mappán kívül írhat (a build saját mappájába): glob is lehet —
                # ilyenkor MINDEN friss találat a kör-mappába kerül, a saját nevén, és mind számít
                matches = sorted(Path(cwd).glob(result_file)) if any(ch in result_file for ch in "*?[") else []
                fresh = [m for m in matches if m.is_file() and m.stat().st_mtime >= row_started - 2]
                if matches and not fresh:
                    stale_note = (ui("rt_c153", result_file=result_file))
                many = fresh[:-1]
                src = fresh[-1] if fresh else Path("/nonexistent")
            elif src.stat().st_mtime < row_started - 2:
                stale_note = (ui("rt_c154", result_file=result_file))
                src = Path("/nonexistent")
            if src.exists():
                dests = []
                globbed = any(ch in Path(result_file).name for ch in "*?[")
                # a glob találatai kategóriánként saját almappába: két kategória azonos mintája
                # (`TEST-*.xml`) így nem olvassa a másik eredményét is
                dest_dir = round_dir / re.sub(r"[^\w.-]", "_", cat) if globbed else round_dir
                for one in many + [src]:
                    dest = dest_dir / (one.name if globbed else Path(result_file).name)
                    if one.resolve() != dest.resolve():
                        try:
                            dest.parent.mkdir(parents=True, exist_ok=True)
                            shutil.copy(one, dest)
                        except Exception:
                            dest = one
                    dests.append(dest)
                # egy fájl: az útja; több (glob): a minta a kategória almappájában — a fogyasztó kibontja
                entry["eredmeny"] = (str(dests[0]) if len(dests) == 1
                                     else str(dest_dir / Path(result_file).name))
                if row["formatum"].startswith("junit"):
                    parts = [parse_junit(d) for d in dests]
                    parts = [x for x in parts if x is not None]
                    parsed = (tuple(sum(x[i] for x in parts) for i in range(3))
                              + ([n for x in parts for n in x[3]],)) if parts else None
                    zeros = [junit_zero_time(d) for d in dests]
                    n_cases = sum(n for _, n in zeros)
                    all_zero = bool(n_cases) and all(z for z, n in zeros if n)
                    if all_zero and n_cases:
                        tb3_notes.append(
                            ui("rt_c157", cat=cat, n_cases=n_cases))
        if parsed is None and not (stale_note or cached):
            parsed = parse_text(output)
            cases = text_cases(output)
            if cases:
                entry["cases"] = cases

        if stale_note or cached:
            note = stale_note or (ui("rt_c144", v1=cached.group(0).strip()))
            entry["megjegyzes"] = note
        if (stale_note or cached) and parsed is None:
            # nincs friss darabszám: ez nem bizonyíték — a kör nem fogadja el zöldnek
            entry["status"] = "FAIL"
            entry["failed_items"] = [f"{cat}: {entry['megjegyzes']}"]
        elif parsed is None:
            entry["status"] = "PASS" if code == 0 else "FAIL"
            entry["megjegyzes"] = (ui("rt_c149"))
            if code != 0:
                entry["failed_items"] = [ui("rt_c155", cat=cat, code=code)]
        else:
            passed, failed, skipped, names = parsed
            entry.update(passed=passed, failed=failed, skipped=skipped, failed_items=names)
            if passed + failed + skipped == 0:
                entry["status"] = "FAIL"
                entry["failed_items"] = [f"{cat}: 0 teszt futott"]
                entry["megjegyzes"] = ui("rt_w_tr2")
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
                post = subst(post, rd, phase_dir)
                if post:
                    run_shell(post, cwd, args.timeout)

        results.append(entry)

    # ── EV6 — forgalmi bizonyíték a futtatás UTÁN ──
    audit_paths, audit_skip = audit_artifacts(args.conventions)
    traffic = check_traffic_evidence(selected, round_dir, audit_paths, started_at)
    suggestions = list(ev7_notes) + list(tb3_notes)
    for kategoria, host, detail, strong in traffic:
        msg = (ui("rt_c135", kategoria=kategoria, host=host, detail=detail))
        if audit_paths is None or not strong:
            reason = audit_skip if audit_paths is None else ui("rt_c145")
            suggestions.append(ui("rt_w_suggestion", msg=msg, reason=reason))
        else:
            suggestions.append("[EV6-FAIL] " + msg)
            for entry in results:
                if entry["kategoria"] == kategoria:
                    entry["status"] = "FAIL"
                    entry.setdefault("failed_items", []).append(ui("rt_c156", host=host))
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
               "code_fingerprint": fingerprint,
               "code_tree": tree,
               "fingerprint_version": fp_version,
               "results": results,
               "suggestions": suggestions}
    if args.append and out_json.exists():
        merged = append_results(out_json, payload, args.repo)
        if merged is None:
            return 2
        payload = merged
    with open(out_json, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=2)
    _RUN["out_json"] = out_json
    if central and not args.json:
        update_latest(args.round_dir, results, args.repo)

    print(ui("rt_title", round_dir=round_dir))
    for e in results:
        mark = {"PASS": "✓", "ENV": "⚠", "NOT_RUN": "·"}.get(e["status"], "✗")
        print(ui("rt_category_line", mark=mark, v1=e['kategoria'], v2=e['tipus'], v3=e.get('kornyezet', '—'), v4=', '.join(e.get('fazis') or []) or '—', v5=e['parancs'], v6=e['passed'], v7=e['failed'], v8=e['skipped'])
              + (f"  ({e['elapsed_s']}s)" if e.get("elapsed_s") else ""))
        if e.get("megjegyzes"):
            print(ui("rt_note", v1=e['megjegyzes']))
        for name in e["failed_items"][:15]:
            print(f"      ✗ {name}")
    for msg in suggestions:
        if msg in ev7_notes:
            continue            # már kiírtuk a futtatás ELŐTT (EV7)
        print(f"  {'✗' if msg.startswith('[EV6-FAIL]') else '·'} {msg}")
    print(f"  results.json: {out_json}"
          + (ui("rt_append_total", v1=len(payload['results'])) if args.append else ""))
    if central:
        print(ui("rt_central_run"))
    else:
        skip = [x for x in (_repo_rel(round_dir, args.repo),
                            _repo_rel(cycle / "test-report", args.repo) if cycle else None) if x]
        run_wrote_warning(args.repo, started_at, skip)
    if any_env:
        print("  ⚠ ENV: " + ui("env_stop"))
        print("VERDICT: ENV")
        return 4
    print("VERDICT: " + ("FAIL" if any_fail else "PASS"))
    return 1 if any_fail else 0


if __name__ == "__main__":
    sys.exit(main())
