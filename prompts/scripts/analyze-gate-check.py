#!/usr/bin/env python3
"""Analyze mechanikus kapu — a ciklus tervezési dokumentumainak GÉPIESEN
eldönthető konzisztencia-ellenőrzései (05-analyze).

Miért kell: az `as-analyzer` subagent hat kategóriája közül több ellenőrzés
tisztán szöveg-mintázat kérdése (hivatkozás-egyeztetés, marker-jelenlét,
azonosító-duplikáció, kötelező táblák megléte). Ezeket LLM-mel futtatni
drága ÉS megbízhatatlan: egy olcsóbb modell hol kihagy, hol hamisan riaszt.
Ez a szkript ezt a réteget determinisztikussá teszi, így az as-analyzer a
SZEMANTIKAI kategóriákra koncentrálhat (ambiguitás, alulspecifikáció,
lefedettségi értelmezés, végrehajthatóság).

Mit ellenőriz:

  P1  plan-ID formátum és egyediség  — `[P-...]` a plan címsoraiban
  P2  task → plan hivatkozás megléte — minden `- [ ] Tnnn ...` sor végén `plan [P-...]`
  P3  task → nem létező plan-ID      — hivatkozás, amihez nincs plan-szekció
  P4  plan-ID → nincs hivatkozó task — és a `Plan-lefedettség` tábla sem említi
  P5  sorszámos hivatkozás           — `plan.md § 3.1` stílus `[P-...]` helyett
  T1  marker minden taskon           — `[RED]`/`[GREEN]`/`[CHECK]`/`[OPS]`
  T2  `[OPS]` fájl-útvonallal        — repo-fájlt szerkesztő task rossz markerrel
  T3  státusz-frissítő task          — spec/plan/tasks státuszát állító task
  T4  `⟂` szimmetria                 — `T012 ⟂ T013`, de `T013` nem hivatkozik vissza
  T5  placeholder a parancsban       — `{round}` alakú kitöltetlen hely egy
                                       `[CHECK]`/`[OPS]` task parancsában: az
                                       ágensnek találgatnia kellene, mit írjon
                                       oda (a `<valami>` alak csak javaslat)
  D1  `DoD-NN` azonosítók            — hiányzó vagy duplikált azonosító a specben
  D2  `DoD-NNb` alakú azonosító      — utólagos beszúrás betűs utótaggal (DI1 megsértése)
  S1  kötelező plan-táblák           — `Spec-lefedettség`, `Fordított lefedettség`,
                                       `Környezeti koordináták` (KO1),
                                       `Gépi futtatási tábla` (TP4)
  S2  kötelező tasks-tábla           — `Plan-lefedettség`
  A1  futtatott artefaktum (6.a)     — a `[CHECK]`/`[OPS]` taskok és a plan
                                       `Ellenőrzési stratégia` parancsai által
                                       futtatott fájl létezik, vagy van rá
                                       létrehozó task?
  A2  plan-horgony (6.g fájl-szint)  — a `path:sor` hivatkozás feloldható?
  A2b horgony-sorszám (javaslat)     — a sorszám a fájl hosszán belül van?
  A3  a dokumentum hangja (6.h, javaslat)— kemény padló: `🔴` / „Tilos" forma
  S3  Fordított lefedettség sor-ID     — a sor viseli-e a `[P-…]` azonosítót.
                                       Ha nem, de a plan CÍMSORÁBÓL feloldható,
                                       csak javaslat (a régebbi, ID nélküli
                                       táblasorok így nem dobnak vissza egy
                                       futó ciklust); ha nem oldható fel,
                                       Must Fix — a lánc nem zárható.
  C1  DoD → plan lefedettség          — van plan-képesség, ami a DoD-pontra
                                       vezet vissza?
  C2  DoD → task lefedettség          — a DoD-t lefedő plan-szekcióhoz van task?
  C3  TP1                             — minden `DoD-NN` szerepel a plan
                                       `Spec-lefedettség` táblájában?
  C4  KF1                             — a `Konfiguráció-életút` táblában nincs
                                       üres cella? A teszt-oszlop `→ 03b`
                                       jelölése csak `--plan-code-only`
                                       módban elfogadott.
  C7  KF1 deploy-forrás               — a `Dev deploy` cella telepítéskor beadott
                                       forrást nevez (környezeti változó, titok,
                                       konfigurációs objektum, sablon-paraméter —
                                       a kulcsszavak a `status-keys.json`-ban):
                                       a cellában `[P-…]` hivatkozás vagy a
                                       telepítési sablon / leíró fájlja (`fájl`
                                       vagy `fájl:sor`) áll-e, és a fájl létezik-e
                                       (vagy egy `[P-…]` hozza létre)? A `—` /
                                       „nem releváns” / „mint lokálisan” kivétel.
  C6  KO1                             — a `Környezeti koordináták` szekcióban
                                       nincs placeholder és nincs üres cella?
  C5  task-határon átnyúló shell-változó — `VAR=` az egyik taskban, `$VAR` egy
                                       másikban: külön shell, üres változó,
                                       érvénytelen deploy/rollback (6.f)
  V1  csonkítás-mentesség (KX3)        — a spec szerződés-artefaktumai (OpenAPI,
                                       JSON/YAML/SQL blokk, payload, curl) szó
                                       szerint átkerültek-e a plan-be
  V2  teszt-szekció terjedelme (KX3)   — a plan teszt-szekciója nem kisebb-e a
                                       spec `Teszt specifikáció` szekciójánál
  TS1 van `Teszt-forgatókönyvek`      — a plan `Tesztelési stratégia` szekciója
                                       tartalmaz-e `TS-NN` forgatókönyveket
  TS2 a `TS-NN` blokk teljes           — Mit tesztelünk / Előfeltétel /
                                       lépés-tábla / Takarítás megvan-e
  TS3 lépésenkénti konkrétum           — a `Hívás` és az `Elvárt eredmény`
                                       cella kitöltött és KONKRÉT (backtickes
                                       érték vagy szám), nem „sikeresen lefut"
  TS4 placeholder-tilalom              — a `TS-NN` blokkokban nincs `<…>`/TODO
  TS5 kétirányú DoD-lefedettség        — minden `DoD-NN`-hez van `TS-NN`, és
                                       minden `TS-NN` létező DoD-ra hivatkozik
  TS6 `TS-NN` azonosítók               — egyediek és hézagmentesek
  TS8 `.http` alak a REST-hez     — ahol `curl` van a forgatókönyvben, ott
                                       ```http blokk is (és fordítva)
  GA1 kapu-bélyeg (javaslat)           — lezárt plan fejlécében ott a
                                       `Kapu:` sor a kapu-futás eredményével
  TI1 `TC-NN` azonosítók               — szigorú alak, hézagmentes számsor a
                                       plan teszt-tábláiban
  TI2 task → teszt hivatkozás          — a `— test [TC-01]` jelölés létező
                                       plan-teszt-azonosítóra mutat
  TX1 egy `[CHECK]` egy teszt          — a futtató checkbox pontosan egy
                                       teszt-azonosítót futtat
  TT1 teszt-lefedettség                — minden `TS-NN` és minden futtatási
                                       kategória kap gazdát a tasks.md
                                       `Teszt-lefedettség` táblájában
  T6  `[CHECK]` kimenet-ütközés        — két task `>`-tal ugyanabba a log-/
                                       riportfájlba ír: a második felülírja az
                                       elsőt, a bizonyíték eltűnik
  PH1 futtatási fázis                  — a gépi tábla `Fázis` oszlopának értékei
                                       érvényesek, és marad kategória a 07-re
  DA1 telepítést érint               — a `conventions.md` `Telepítést érintő
                                       változások` táblájának jelei (a `[P-…]`
                                       fájljai egy `files` mintára esnek; a KF1
                                       egy sora egy `config` feltételt — `any`
                                       · `env` · `deploy-source` — kivált) ↔ a terv
                                       `Telepítést érint` mezője: jel mellett
                                       a hiánya vagy a `nem` Must fix; minden
                                       módban, ha a projekt a telepítést
                                       kezeli (`ready` deploy, vagy a próba-
                                       telepítés `ready` / `planned` /
                                       `needed`); és az opcionális
                                       `A ciklus maga telepít: igen` mellett a
                                       `Telepítést érint: nem` ellentmondás
                                       (minden módban); `Telepítést érint:
                                       igen` mellett a `Telepítés kipróbálása
                                       a validálásban: igen | nem — <indok>`
                                       döntés (hiánya, ismeretlen szava, indok
                                       nélküli `nem` Must fix)
  DA2 a telepítés kipróbálása        — `Telepítést érint: igen` és a döntés
                                       nem `nem` (DA3, DA4 ugyanígy) mellett a gépi
                                       táblában `sandbox` sor (próba-cél:
                                       `ready`), különben `package-smoke`
                                       sor (a projekt-tábla öröklött sora is);
                                       a teszt-félben (`--plan-only`, teljes)
  DA3 a smoke konfigurációja         — próba-cél nélkül és `Telepítést érint:
                                       igen` mellett a `Smoke-konfiguráció`
                                       mező (fájl + a lefedett paraméterek),
                                       benne a KF1 minden telepítéskori sora;
                                       a kereshető kulcs a fájlban is
  DA4 dev deploy a validálásban      — `Telepítést érint: igen`, a projekt
                                       `Dev deploy a validálásban: yes`, illő
                                       útvonal és `ready` deploy mellett a terv
                                       `Dev deploy a validálásban: igen` mezője,
                                       a `Dev-konfiguráció` (a feltételt kiváltó
                                       KF1-sorokkal; fájlnál a kulcsok a fájlban
                                       is) — minden módban; a teszt-félben
                                       legalább egy `dev-test` fázisú sor
  KF2 a kulcs hatása                 — a KF1 `Hatás` és `Igazoló teszt` oszlopa
                                       (üres cella, nem létező teszt, kapcsolónál
                                       mindkét érték); régi tábla: jóváhagyott
                                       tervnél figyelmeztetés; referencia mellett
                                       a `Kulcs-paritás` tábla
  HT1 HTTPS mindenhol                 — `HTTPS mindenhol: igen` mellett a terv
                                       `http://` címe Must fix, ha nem kivétel;
                                       a spec séma nélküli `localhost:<port>`-ja
                                       javaslat
  HT2 TLS-kapcsolatok                 — a tábla megléte, minden `https://` cél egy
                                       sor, nincs üres cella, a telepítéskori
                                       forrás ↔ KF1
  HT3 TLS-tesztek                     — minden sorhoz pozitív és negatív `TS-NN`
                                       (a teszt-félben)
  PH3 van mit futtatni a ciklusvégen   — PR nélküli projektben, `ready` deploy
                                       mellett a terv vagy a `conventions.md`
                                       állandó készlete ad `dev-test` sort,
                                       vagy a `Telepítés` alszakasz indokkal
                                       kimondja: `Dev-teszt: nincs — <indok>`;
                                       a `dev-test` sor környezete nem lokális
                                       (a telepített példány ellen fut)
  PH2 futtatható cella                 — a gépi tábla `Előfeltétel`, `Parancs`,
                                       `Takarítás` cellájában csak parancs áll,
                                       MINDEN soron (a `run-tests.py --lint`
                                       közös szabályai: `G1`, `G2`, `G6`, `G7`,
                                       `S1` kötelező javítás; `G3`–`G5` javaslat)
  TS7 spec-teszteset → `TS-NN`         — a `Spec-lefedettség` tábla minden sora
                                       megnevez egy forgatókönyvet (vagy az
                                       indoklást, ha nem tesztelhető): a spec
                                       teszt-szekciójának SZERKEZETE nem
                                       másolható át szabad szövegként; egy
                                       meglévő teszt `TI-…`-je is lefedi
  TR1–TR4 meglévő teszt újrahaszn.     — a terv `TI-…` hivatkozása létező, nem
                                       `retired` leltár-tétel (TR1); a leltárban
                                       már szereplő tesztfájl blokkja (TR2) és
                                       `Regressziós hatás` sora (TR3) megnevezi a
                                       `TI-…`-t; a hivatkozott tétel kategóriáját
                                       a gépi tábla `validate` fázisa futtatja (TR4)
  TA1 teszt-artefaktum adatlap         — minden tesztfájl-fejléc alatt ott a
                                       futtató parancs, a fixture/tesztadat és a
                                       teszt-függvény → `TC-ID`/`TS-NN` leképezés
  WY1 a tervezett módosítás CÉLJA      — minden `[P-…]` bejegyzés megmondja, mit
                                       akarunk elérni és miért (spec-forrással)
  AT1 az architektúra a tervben        — a `### Architektúra a ciklusban`
                                       alszakasz megvan és nem üres; ha a
                                       `conventions.md` nem ír elő architektúrát,
                                       benne a kimondott „nincs előírt” mondat
  AT2 a `Réteg:` mező                  — rétegtábla mellett minden `[P-…]`
                                       bejegyzésben, értéke a tábla rétegneve
                                       (vesszővel több) vagy `—`. AT1/AT2 csak a
                                       `Piszkozat` / `Nyitott kérdések vannak`
                                       tervnél blokkol, egyébként figyelmeztet
  DT1 döntés-tábla a tervben          — a `Kockázatok és döntési pontok`
                                       alatt a `### Döntések és egyszerűbb
                                       alternatívák` tábla megvan, a fejléce a
                                       négy oszlop, legalább egy sora van (egy
                                       kimondott „nincs” sor is elég)
  DT2 új függőség → valódi sor          — ha az `Új függőségek` szakasz nem
                                       „nincs”, a táblában nem csak a „nincs”
                                       sor áll. DT1/DT2 az AT1-hez hasonlóan
                                       csak a `Piszkozat` / `Nyitott kérdések
                                       vannak` tervnél blokkol
  EV1 cél-környezet deklarálva         — a `Környezeti koordináták` szekcióban
                                       ott a `**Cél-környezet:**` mező
  EV2 kategóriánkénti `Környezet`      — a gépi futtatási tábla minden sora
                                       megmondja, hol fut
  EV3 a cél a PARANCSBAN van           — nem-lokális kategóriánál a parancs
                                       literálisan tartalmazza a cél-hostot,
                                       nem konfigfájlba rejtve
  EV4 cél-elérhetőségi probe           — nem-lokális kategóriánál az
                                       `Előfeltétel` ugyanarra a hostra hív
  EV5 nincs lokális cél távoli körben  — nem-lokális kategória parancsa és a
                                       `TS-NN` hívások nem mutathatnak
                                       localhostra
  EV8 hatókör-címke a `TS-NN`-en      — minden forgatókönyv fejléce hordoz
                                       `[local]` vagy `[remote]` címkét
                                       (nyelvfüggetlen literál)
  EV9 remote ciklusban remote teszt    — nem-lokális cél-környezetnél van
                                       legalább egy `[remote]` forgatókönyv
                                       (`REMOTE-N/A: <indok>` sorral felmenthető)
  EV10 címke ↔ gépi tábla              — `[remote]` forgatókönyv mellé kell
                                       nem-lokális kategória is a táblába
  EV11 telepítés-sorrend (WARN)       — nem-lokális kategória `validate`
                                       fázissal: a plan kimondja-e, hogy a
                                       céltelepítés a validálás ELŐTT megtörtént
                                       (PR nélküli projektben)
  EV12 a ciklusvég telepítése a planben — PR nélküli projektben, valós
                                       `Build és deploy parancs` mellett a
                                       `Környezeti koordináták` alatt ott a
                                       `Telepítés` alszakasz (WARN)
  R1  útvonal-formátum (RP1)           — `file://`, placeholder, a repó gyökerének
                                       abszolút alakja, abszolút repó-útvonal és a
                                       repóból kifelé mutató `../` a tervezési
                                       dokumentumokban (a projekten kívüli fájl
                                       útvonala abszolút)
  A2c horgony-formátum (RP1, javaslat) — a `path:sor` horgony a plan MAPPÁJÁHOZ
                                       képest relatív, nem a repó gyökeréhez

  SC2 a scope-kapu: spec-forrás         — a `Fordított lefedettség` minden sora
                                       a második oszlopban `DoD-NN`-t, egy
                                       `spec.md`-helyet vagy `támogató — <indok>`
                                       jelölést visel (a `--plan-code-only`
                                       módban is fut)
  SC3 a scope-kapu: teljesség          — a `Tervezett módosítások` minden
                                       `[P-…]` szekciója szerepel a táblában

A kapu tételei `G-NN` azonosítót kapnak (a blokkolók `Must fix`-ek, a nem
blokkolók `Nice to have`-ek). Az `--iteration N` kapcsolóval (a `05-analyze`
N. iterációjának diagnózis-futása) a szkript ugyanezt a listát, és a terv akkor
létező `TS-NN` / `TC-NN` azonosítóit az `analyze/iter-NN/gate-findings.md`
kapu-naplóba is kiírja.

A `--report-only` mód (a fentiektől FÜGGETLEN) az `analyze-report.md` kapuja,
iterációnként (`### Iteráció N`): RC1 a task-lista = a tábla `kötelező` + `[x]`
sorai · RC2 a részletes blokkok kötelező mezői · RC3 a lezárt iteráció
task-listáján minden tétel kész · RC4 a tábla teljessége (minden említett
azonosító, minden kapu-tétel a kapu-naplóból, a `Checks run` darabszámai) ·
RC5 a `Checks run` hét és az `Executability checks` nyolc sora · RC6 `Must fix`
csak `MK1`–`MK6` kóddal és bizonyítékkal, különben vissza `Suggested`-be · RC7
szöveg-padló (`fájl:sor`, szabálykód nélkül, a diagnózis után született
azonosító nélkül) · RC8 a fejléc öt sora · RC9 a `PASS` feltétele · RC10 a
döntés szabályai. Részletesen a `check_report` előtti blokkban.

A szkript ezen felül két nem-megállapítás blokkot is kiír:

  `## A jóváhagyott terv lefedettsége (generált)` — a `DoD-NN → Fordított
  lefedettség → [P-…] → task` lánc tranzitívan zárt, tehát gépies (AG4), alatta
  a „Támogató plan-szekciók" altábla (a `támogató` jelölésű és a DoD-hoz nem
  kötött `[P-…]` szekciók a taskjaikkal). Az orchestrátor szó szerint fűzi az
  `analyze-report.md`-be; az elemzésnek a TARTALMI ítélet marad (lefedi-e a
  task a DoD szándékát).

  `## Leltár` — a horgonyzott sorok szövege, a futtatott artefaktumok állapota,
  a hang-gyanús sorok, valamint a 6.b (a terv szövegében ígért teszt) és 6.f
  (destruktív művelet) JELÖLTJEI. Ez az elemzések BEMENETE: nem kell sem a
  repóban, sem a dokumentumokban célpontot keresniük — kapnak egy listát, és
  ítélnek.

  `analyze/slices/` (SH1, csak `--emit-slices` mellett) — a HÁROM szemantikai
  elemzés (1+3., 2+5., 4. kategória) bemenete, a tervezési dokumentumok szó
  szerinti kimetszéseként. Enélkül a három párhuzamos elemzés mindegyike a
  teljes négyest olvasná: az eltelt idő csökkenne, a token-költség viszont
  megháromszorozódna. A mappa `.gitignore`-ral rejti magát, tehát a fázis-záró
  commit nem stage-eli.

Amit NEM csinál: nem értelmez ott, ahol ítélet kell (kinek szól egy mondat,
meglévő-e egy szimbólum), és nem javít.

Használat:
  analyze-gate-check.py specs/cycle-NN-<name> [--repo-root .] [--emit-slices] [--iteration N]
  analyze-gate-check.py specs/cycle-NN-<name> --report-only   # a riport kapuja

Kilépő kód: 0 = nincs BLOKKOLÓ megállapítás (javaslat és leltár lehet a stdout-on)
            1 = van blokkoló tétel (a `## Must fix` blokk a stdout-on, gépiesen olvasható)
            2 = használati hiba (hiányzó mappa vagy dokumentum)
"""
import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

from lang_keys import commands, fld, lang, sec, st, ui


PLAN_ID_IN_HEADING_RE = re.compile(r"^#{2,4}\s+.*?\[(P-[A-Za-z0-9][A-Za-z0-9-]*)\]", re.MULTILINE)
PLAN_ID_TOKEN_RE = re.compile(r"\[(P-[A-Za-z0-9][A-Za-z0-9-]*)\]")
BAD_PLAN_ID_RE = re.compile(r"\[(P-[^\]]*)\]")
TASK_LINE_RE = re.compile(r"^\s*-\s*\[[ xX]\]\s+(T[A-Z]*\d+)\b(.*)$")
GROUP_HEADING_RE = re.compile(r"^##\s+(.+)$")
MARKER_RE = re.compile(r"\[(RED|GREEN|CHECK|OPS)\]")
SECTION_REF_RE = re.compile(r"§\s*\d|plan\.md\s*§|plan\s*§")
PARALLEL_RE = re.compile(r"⟂\s*(T[A-Z]*\d+)")
FILE_PATH_RE = re.compile(r"`[^`]*\.[A-Za-z0-9]{1,5}`|\]\(file://[^)]+\)")
DOD_RE = re.compile(r"DoD-(\d+[a-z]?)")
DOD_BULLET_RE = re.compile(r"^\s*-\s*\[[ xX]\]\s*(.+)$")
DOD_LIST_ITEM_RE = re.compile(r"^\s*[-*+]\s+|^\s*\d+[.)]\s+")
STATUS_TASK_RE = re.compile(
    r"(állítsd|állítsa|frissítsd|frissítse|váltsd|váltsa).{0,60}"
    r"(státusz|statusz|állapot).{0,40}"
    r"|(spec|plan|tasks)\.md.{0,30}(státusz|statusz).{0,30}(kész|készre)",
    re.IGNORECASE | re.DOTALL,
)

REQUIRED_PLAN_TABLES = [
    (sec("spec_coverage"), "03", ui("ag_req_spec_coverage")),
    (sec("reverse_coverage"), "03", ui("ag_req_reverse_coverage")),
    (sec("environment_coords"), "03", ui("ag_req_environment_coords")),
    (sec("machine_run_table"), "03", ui("ag_req_machine_run_table")),
]
# A 03a-code-plan lezárásakor kötelező plan-táblák. A `spec_coverage` és a
# `machine_run_table` szándékosan NEM szerepel: azok a 03b-test-plan
# leszállítandói, és a teljes `--plan-only` mód méri őket. Tételesen kiírva
# (nem a REQUIRED_PLAN_TABLES indexeivel), hogy a lista átrendezése ne rontsa
# el némán a kód-oldali kaput.
REQUIRED_PLAN_CODE_TABLES = [
    (sec("reverse_coverage"), "03", ui("ag_req_reverse_coverage")),
    (sec("environment_coords"), "03", ui("ag_req_environment_coords")),
]
REQUIRED_TASKS_TABLES = [
    (sec("plan_coverage"), "04", ui("ag_req_plan_coverage")),
]


# A táblasor cellákra bontása a közös parser-modulból: a futtató (`run-tests.py`)
# és ez a kapu ugyanazt a cellát látja (egy escape-elt `\|` egyiknek sem határ).
from doc_parsers import split_cells, version_step_field, version_step_valid  # noqa: E402


class Findings:
    """Megállapítás-gyűjtő. A `must` tételek blokkolnak (exit 1), a `sugg`
    tételek nem; az `inventory` sorok nem megállapítások, hanem az `as-analyzer`
    subagent BEMENETE — azért készíti a szkript, hogy az analyzernek ne kelljen
    a repóban `Grep`/`Glob`/`Read` köröket futtatnia (AG3)."""

    def __init__(self):
        self.items = []
        self.suggestions = []
        self.inventory = []
        self.demoted = []

    def add(self, code, phase, message):
        self.items.append((code, phase, message))

    def suggest(self, code, phase, message):
        self.suggestions.append((code, phase, message))

    def note(self, kind, message):
        self.inventory.append((kind, message))

    def __len__(self):
        return len(self.items)


def read_optional(path):
    """A fájl szövege, vagy None, ha nincs (a roadmap a ciklus nélkül is hiányozhat)."""
    return read(path) if Path(path).is_file() else None


def read(path):
    try:
        return path.read_text(encoding="utf-8")
    except OSError as exc:
        print(ui("ag_unreadable", path=path, exc=exc), file=sys.stderr)
        sys.exit(2)


def plan_ids(plan_text):
    """A plan címsoraiban kiadott `[P-...]` azonosítók, megjelenési sorrendben."""
    return PLAN_ID_IN_HEADING_RE.findall(plan_text)


def task_lines(tasks_text):
    """(sorszám, task-id, sor) hármasok a tasks.md task-sorairól."""
    out = []
    for lineno, line in enumerate(tasks_text.splitlines(), start=1):
        m = TASK_LINE_RE.match(line)
        if m:
            out.append((lineno, m.group(1), line))
    return out


def check_plan_ids(plan_text, f):
    ids = plan_ids(plan_text)
    seen = {}
    for pid in ids:
        seen[pid] = seen.get(pid, 0) + 1
    for pid, count in seen.items():
        if count > 1:
            f.add("P1", "03", ui("ag_pid_dup", pid=pid, count=count))
    for raw in BAD_PLAN_ID_RE.findall(plan_text):
        if not re.fullmatch(r"P-[A-Za-z0-9][A-Za-z0-9-]*", raw):
            f.add("P1", "03", ui("ag_pid_bad", raw=raw))
    if not ids:
        f.add("P1", "03", ui("ag_pid1_none"))
    return set(ids)


def check_task_references(tasks_text, known_ids, f):
    referenced = set()
    for lineno, tid, line in task_lines(tasks_text):
        refs = PLAN_ID_TOKEN_RE.findall(line)
        if not refs:
            if SECTION_REF_RE.search(line):
                f.add("P5", "04", ui("ag_task_numbered_ref", lineno=lineno, tid=tid))
            else:
                f.add("P2", "04", ui("ag_task_no_plan_ref", lineno=lineno, tid=tid))
            continue
        for ref in refs:
            referenced.add(ref)
            if ref not in known_ids:
                f.add("P3", "04", ui("ag_task_bad_ref", lineno=lineno, tid=tid, ref=ref))
    return referenced


def check_plan_coverage(tasks_text, known_ids, referenced, f):
    """P4 — plan-ID, amire egy task sem hivatkozik. A `Plan-lefedettség` tábla
    említése (indoklással) elfogadható mentesítés — de a tábla sora nem mutathat nem létező
    taskra: egy törölt task sora így nem marad a tábla mögé rejtve."""
    coverage_mentions = set()
    inside = False
    for line in tasks_text.splitlines():
        if line.startswith("## "):
            inside = sec("plan_coverage") in line
            continue
        if inside:
            coverage_mentions.update(PLAN_ID_TOKEN_RE.findall(line))
    known_tasks = {tid for _, tid, _ in task_lines(tasks_text)}
    task_ref_re = re.compile(r"\b(T(?:REG)?\d+)\b")
    for row in table_rows(tasks_text, sec("plan_coverage")):
        pids = PLAN_ID_TOKEN_RE.findall(row[0]) if row else []
        if len(row) < 2 or not pids:
            continue
        for ref in sorted(set(task_ref_re.findall(row[1])) - known_tasks):
            if known_tasks:
                f.add("P4", "04", ui("ag_pcov_bad_task", v1=sec("plan_coverage"), pid=pids[0], ref=ref))
    for pid in sorted(known_ids - referenced):
        if pid in coverage_mentions:
            continue
        f.add("P4", "04", ui("ag_pid_unreferenced", pid=pid))


def check_markers(tasks_text, f):
    for lineno, tid, line in task_lines(tasks_text):
        m = MARKER_RE.search(line)
        if not m:
            f.add("T1", "04", ui("ag_task_no_marker", lineno=lineno, tid=tid))
            continue
        if m.group(1) == "OPS" and FILE_PATH_RE.search(line):
            f.add("T2", "04", ui("ag_task_ops_edits", lineno=lineno, tid=tid))
        if STATUS_TASK_RE.search(line) and re.search(r"(spec|plan|tasks)\.md", line, re.IGNORECASE):
            f.add("T3", "04", ui("ag_task_status_update", lineno=lineno, tid=tid))


def check_parallel_symmetry(tasks_text, f):
    parallel = {}
    for lineno, tid, line in task_lines(tasks_text):
        peers = PARALLEL_RE.findall(line)
        if peers:
            parallel[tid] = (lineno, set(peers))
    for tid, (lineno, peers) in parallel.items():
        for peer in peers:
            back = parallel.get(peer)
            if back is None or tid not in back[1]:
                f.add("T4", "04", ui("ag_task_parallel_oneway", lineno=lineno, tid=tid, peer=peer))


TASK_PATH_RE = re.compile(r"`([^`\s]+\.[A-Za-z0-9]{1,6})`")
PARALLEL_RUN_MIN = 3


def _no_parallel_line(line):
    """The group's exception line: `<field:f_no_parallel>: <reason>` (with or without bold)."""
    clean = line.strip().lstrip("-").strip().replace("**", "").replace("*", "").replace("`", "").strip()
    return re.match(r"^" + re.escape(fld("f_no_parallel")) + r"\s*:", clean, re.IGNORECASE) is not None


def check_parallel_missing(tasks_text, f):
    """T7 — a missing parallel mark (a suggestion, not a block).

    In a group (`## …`), a run of at least three consecutive `[RED]` tasks, each naming its file(s),
    the file sets pairwise disjoint, none of them marked `⟂`, and no `<field:f_no_parallel>` line in the
    group → `Suggested`. Only `[RED]`: separate test files rarely depend on each other, while a run of
    `[GREEN]` tasks often does (a class uses another, the code needs a build dependency) and the file
    column does not show it — measured on 57 real task lists, most `[GREEN]` signals would be noise.
    The rule of the tasks phase covers both markers; the gate only suggests. A dependency is not a
    `Must fix` either way: the exception line names it."""
    group_exempt = False
    run = []   # (lineno, tid, marker, files, marked)

    def flush():
        if len(run) >= PARALLEL_RUN_MIN and not group_exempt and not any(r[4] for r in run):
            files = [r[3] for r in run]
            if all(files) and all(not (a & b) for i, a in enumerate(files) for b in files[i + 1:]):
                f.suggest("T7", "04", ui("ag_task_parallel_missing", lineno=run[0][0],
                                         tids=", ".join(r[1] for r in run), n=len(run)))
        run.clear()

    for lineno, line in enumerate(tasks_text.splitlines(), start=1):
        if GROUP_HEADING_RE.match(line):
            flush()
            group_exempt = False
            continue
        if _no_parallel_line(line):
            group_exempt = True
            continue
        m = TASK_LINE_RE.match(line)
        if not m:
            continue
        mk = MARKER_RE.search(line)
        marker = mk.group(1) if mk else None
        if marker != "RED":
            flush()
        else:
            files = set(TASK_PATH_RE.findall(line.split(" — plan ", 1)[0]))
            run.append((lineno, m.group(1), marker, files, bool(PARALLEL_RE.search(line))))
    flush()


PLACEHOLDER_CURLY_RE = re.compile(r"(?<!\$)\{([A-Za-z][\w-]*)\}")
PLACEHOLDER_ANGLE_RE = re.compile(r"<([A-Za-z][\w.-]*)>")
BACKTICKED_RE = re.compile(r"`([^`]+)`")


def check_task_command_placeholders(tasks_text, f):
    """T5 — kitöltetlen placeholder egy futtatandó task-parancsban.

    A `[CHECK]`/`[OPS]` task parancsát a 06 SZÓ SZERINT adja ki. Ha maradt benne
    `{round}` / `{n}` alakú hely, az ágens kénytelen találgatni: vagy elhasal a
    parancs, vagy egy kitalált útvonalra ír — a bizonyíték pedig nem ott lesz,
    ahol a 07 keresi. A `${VAR}` és a `{a,b}` shell-alak nem placeholder.
    A `<valami>` alak csak javaslat: a szövegben legitim általános hivatkozás is
    lehet."""
    for lineno, tid, line in task_lines(tasks_text):
        m = MARKER_RE.search(line)
        if not m or m.group(1) not in ("CHECK", "OPS"):
            continue
        seen_curly, seen_angle = set(), set()
        for chunk in BACKTICKED_RE.findall(line):
            if " " not in chunk and "/" not in chunk:
                continue  # rövid azonosító, nem parancs
            for ph in PLACEHOLDER_CURLY_RE.findall(chunk):
                if ph in seen_curly:
                    continue
                seen_curly.add(ph)
                f.add("T5", "04",
                      ui("ag_task_placeholder", lineno=lineno, tid=tid, ph=ph))
            for ph in PLACEHOLDER_ANGLE_RE.findall(chunk):
                if ph in seen_angle:
                    continue
                seen_angle.add(ph)
                f.suggest("T5", "04",
                          ui("ag_task_angle", lineno=lineno, tid=tid, ph=ph))


# ── TMP1–TMP5 — ideiglenes szerkezetek és a kivezetésük ────
# Egy kompatibilitási verzió vagy egy feature flag ideiglenes: a kivezetése
# különben „egyszer majd” marad, és az ideiglenes réteg véglegessé kövesedik
#. Ezért a spec KÖTELEZŐ szekcióban deklarálja (üresen: kimondott
# `nincs` — a hallgatás nem alapértelmezés), és minden `TMP-NN` sornak
# a roadmap `## Kivezetési tételek` táblájában is ott a párja, KÉT IRÁNYBAN.
# Amit gép nem dönt el — a spec bevezet ideiglenes szerkezetet, de `nincs`-et
# deklarál —, az a `quality-check-spec` pontja és az `as-analyzer` szemantikai köre.

TMP_ID_RE = re.compile(r"^TMP-(\d{2,})$")
ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
CYCLE_NUM_RE = re.compile(r"cycle[-\s]*0*(\d+)", re.IGNORECASE)


def _clean_cell(cell):
    return (cell or "").strip().strip("`*_").strip()


def check_temp_structures(spec_text, cycle, f, spec_name="spec.md"):
    """TMP1–TMP5: a spec `Ideiglenes szerkezetek` szekciója és a roadmap-join."""
    title = sec("spec_temp_structures")
    none_word = st("tmp_none").lower()
    if not any(m.group(2).strip().startswith(title) for m in
               (HEADING_RE.match(line) for line in spec_text.splitlines()) if m):
        f.add("TMP1", "02", ui("ag_tmp_section_missing", spec_name=spec_name, title=title, v1=st('tmp_none')))
        return
    rows = table_rows(spec_text, title)
    body = section_body(spec_text, title)
    if not rows:
        if none_word not in re.sub(r"[`*_]", "", body).lower():
            f.add("TMP1", "02", ui("ag_tmp_empty", spec_name=spec_name, title=title, v1=st('tmp_none')))
    types = {st("tmp_compat_version").lower(), st("tmp_feature_flag").lower()}
    spec_ids, nums = set(), []
    for row in rows:
        tid = _clean_cell(row[0] if row else "")
        m = TMP_ID_RE.match(tid)
        if not m:
            f.add("TMP2", "02", ui("ag_tmp_bad_row", title=title, v1=tid[:20]))
            continue
        spec_ids.add(tid)
        nums.append(int(m.group(1)))
        typ = _clean_cell(row[1] if len(row) > 1 else "").lower()
        if typ not in types:
            f.add("TMP3", "02", ui("ag_tmp_bad_type", tid=tid, v1=typ[:30], v2=st('tmp_compat_version'), v3=st('tmp_feature_flag')))
        for idx, what in ((2, ui("ag_tmp_col_keeps")), (3, ui("ag_tmp_col_criterion"))):
            if not _clean_cell(row[idx] if len(row) > idx else ""):
                f.add("TMP3", "02", ui("ag_task_row_missing", tid=tid, what=what))
        deadline = _clean_cell(row[4] if len(row) > 4 else "")
        if typ == st("tmp_feature_flag").lower() and not ISO_DATE_RE.match(deadline):
            f.add("TMP3", "02", ui("ag_tmp_flag_deadline", tid=tid, v1=deadline or ui("ag_c037")))
    if nums and sorted(nums) != list(range(1, len(nums) + 1)):
        f.add("TMP2", "02", ui("ag_tmp_gap", v1=', '.join(f'TMP-{n:02d}' for n in sorted(nums))))

    cm = CYCLE_NUM_RE.search(cycle.name)
    if not cm:
        return
    num = int(cm.group(1))
    roadmap = cycle.parent / "roadmap.md"
    rm_title = sec("roadmap_removal_items")
    rm_ids = set()
    if roadmap.is_file():
        rm_text = read(roadmap)
        for row in table_rows(rm_text, rm_title):
            owner = CYCLE_NUM_RE.search(_clean_cell(row[1] if len(row) > 1 else ""))
            if owner and int(owner.group(1)) == num:
                rm_ids.add(_clean_cell(row[0]))
    missing = sorted(spec_ids - rm_ids)
    if missing:
        where = (ui("ag_c004", roadmap=roadmap, rm_title=rm_title, num=num) if roadmap.is_file() else ui("ag_c005", roadmap=roadmap))
        f.add("TMP4", "02", ui("ag_tmp_roadmap", v1=', '.join(missing), where=where))
    extra = sorted(rm_ids - spec_ids)
    if extra:
        f.add("TMP5", "02", ui("ag_tmp_roadmap_extra", rm_title=rm_title, v1=', '.join(extra), num=num, spec_name=spec_name, title=title))


def check_dod(spec_text, f):
    inside = False
    numbers = []
    unlabeled = 0
    no_checkbox = []
    for line in spec_text.splitlines():
        if line.startswith("## "):
            inside = sec("definition_of_done") in line
            continue
        if not inside:
            continue
        m = DOD_BULLET_RE.match(line)
        if not m:
            # A `DoD-NN`-t hordozó, de jelölőnégyzet nélküli sor (`- **DoD-01:** …`)
            # nem ugorható át csendben: a `dod-check.py` és a lefedettségi lánc csak a
            # jelölőnégyzetes sort látja, így a pont a validálásig ellenőrizetlen maradna.
            found = DOD_RE.search(line)
            if found and DOD_LIST_ITEM_RE.match(line) and not line[:1].isspace():
                no_checkbox.append(f"DoD-{found.group(1)}")
            continue
        found = DOD_RE.search(m.group(1))
        if found:
            numbers.append(found.group(1))
        else:
            unlabeled += 1
    if unlabeled:
        f.add("D1", "02", ui("ag_dod_unlabeled", unlabeled=unlabeled))
    if no_checkbox:
        shown = ", ".join(no_checkbox[:8]) + (" …" if len(no_checkbox) > 8 else "")
        f.add("D1", "02", ui("ag_dod_no_checkbox", v1=len(no_checkbox), shown=shown))
    seen = {}
    for n in numbers:
        seen[n] = seen.get(n, 0) + 1
    for n, count in sorted(seen.items()):
        if count > 1:
            f.add("D1", "02", ui("ag_dod_dup", n=n, count=count))
    for n in sorted(x for x in seen if not x.isdigit()):
        f.add("D2", "02", ui("ag_dod_letter", n=n))


OPEN_ASSUMPTION_RE = re.compile(r"^\s*[-*]\s*\[ \]\s*\**\s*(FT-\d+)")


def check_open_assumptions(spec_text, f):
    """FT1 — a `Feltevések (jóváhagyandó)` szakasz jóvá nem hagyott (`- [ ] FT-NN`) sora: a
    spec így nem zárható le, a feltevést a felhasználó hagyja jóvá (a pipa csak utána)."""
    inside, open_ids = False, []
    for line in spec_text.splitlines():
        if line.startswith("## "):
            inside = sec("spec_assumptions") in line
            continue
        if inside:
            m = OPEN_ASSUMPTION_RE.match(line)
            if m:
                open_ids.append(m.group(1))
    if open_ids:
        shown = ", ".join(open_ids[:8]) + (" …" if len(open_ids) > 8 else "")
        f.add("FT1", "02", ui("ag_ft_open", n=len(open_ids), shown=shown))


def check_required_tables(text, required, f, doc):
    for title, phase, why in required:
        if title not in text:
            f.add("S1" if doc == "plan.md" else "S2", phase, ui("ag_section_missing", doc=doc, title=title, why=why))



# ── A1/A2/A3 — a 6. kategória (végrehajthatóság) GÉPIES rétege (AG3) ──────────
# Ezek a checkek korábban az `as-analyzer` subagentben futottak, `Glob`/`Grep`
# hívások sorozatával: futtatott artefaktumok létezése (6.a), plan-horgonyok
# feloldása (6.g fájl-szintje), a dokumentum hangja minták (6.h). Egy teljes
# analyze-futásban ez 20–50 SOROS tool-körfordulót jelentett, futásonként újra
# — miközben mindhárom tisztán fájllétezés- és regex-kérdés. Itt determinisztikus
# és gyakorlatilag ingyenes; az analyzernek csak ÍTÉLNIE kell a leltár alapján.

EXECUTABLE_EXT_RE = re.compile(
    r"(?<![\w./-])((?:[\w.-]+/)*[\w.-]+\.(?:sh|py|mjs|cjs|ps1|bat|sql))(?![\w/])"
)
COMPOSE_RE = re.compile(r"(?<![\w./-])((?:[\w.-]+/)*docker-compose[\w.-]*\.ya?ml)(?![\w/])")
CODE_SPAN_RE = re.compile(r"`([^`\n]+)`")
ANCHOR_RE = re.compile(r"`((?:[\w.-]+/)*[\w.-]+\.[A-Za-z0-9]{1,5}):(\d{1,6})`")
# Kemény padló (AV1): a forma önmagában elég a javaslathoz, tartalom-ítélet nélkül.
VOICE_HARD_RE = re.compile(r"🔴|(?<![\w])TILOS|(?<![\w])Tilos(?![\w])")
# Ítéletet igénylő minták: ezeket csak LELTÁRBA tesszük, a címzett szerint az
# as-analyzer dönt (a szkript nem tudja, kinek szól a mondat).
VOICE_SOFT_RES = [
    re.compile(r"kötelező ellenőriz", re.IGNORECASE),
    re.compile(r"menj végig", re.IGNORECASE),
    re.compile(r"ne felejtsd el", re.IGNORECASE),
    re.compile(r"SZIGORÚ SZABÁLY"),
    re.compile(r"a minőségellenőrzés bukik", re.IGNORECASE),
]
VOICE_MAX_PER_DOC = 15


def section_text(text, title_substr):
    """Egy `## <cím>` szekció törzse (a következő `## ` címsorig)."""
    out, inside = [], False
    for line in text.splitlines():
        if line.startswith("## "):
            inside = title_substr in line
            continue
        if inside:
            out.append(line)
    return "\n".join(out)


def _candidate_paths(text):
    """Futtatott fájl-jelöltek: csak inline code span-ekből és kódblokkokból
    szedünk útvonalat — a leírás szövegében szereplő fájlnév nem parancs."""
    found = []
    for span in CODE_SPAN_RE.findall(text):
        for m in EXECUTABLE_EXT_RE.finditer(span):
            found.append(m.group(1))
        for m in COMPOSE_RE.finditer(span):
            found.append(m.group(1))
    in_fence = False
    for line in text.splitlines():
        if line.strip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            for m in EXECUTABLE_EXT_RE.finditer(line):
                found.append(m.group(1))
            for m in COMPOSE_RE.finditer(line):
                found.append(m.group(1))
    # sorrend-tartó egyedivé tétel
    seen, out = set(), []
    for x in found:
        if x not in seen:
            seen.add(x)
            out.append(x)
    return out


def _resolve(repo_root, rel):
    """Létezik-e a hivatkozott fájl? Előbb pontos útvonal, aztán — ha az
    útvonal csak fájlnév — bárhol a repóban (a plan gyakran nem a gyökérhez
    képest ad meg egy scriptet)."""
    direct = repo_root / rel
    if direct.is_file():
        return direct
    if "/" not in rel:
        for hit in repo_root.glob(f"**/{rel}"):
            parts = set(hit.parts)
            if parts & {".git", "node_modules", "dist", "build", ".venv"}:
                continue
            if hit.is_file():
                return hit
    return None


def check_executed_artifacts(plan_text, tasks_text, repo_root, f, plan_only=False):
    """A1 (6.a) — a `[CHECK]` taskok és a plan `Ellenőrzési stratégia` parancsai
    által FUTTATOTT fájlok léteznek, vagy van rájuk létrehozó lépés?"""
    check_task_text = "\n".join(
        line for _, _, line in task_lines(tasks_text) if "[CHECK]" in line or "[OPS]" in line
    )
    candidates = _candidate_paths(check_task_text)
    for path in _candidate_paths(section_text(plan_text, sec("verification_strategy"))):
        if path not in candidates:
            candidates.append(path)
    if not candidates:
        return
    planned_section = section_text(plan_text, sec("planned_changes"))
    creating_tasks = "\n".join(
        line for _, _, line in task_lines(tasks_text) if "[RED]" in line or "[GREEN]" in line
    )
    for rel in candidates:
        base = rel.rsplit("/", 1)[-1]
        hit = _resolve(repo_root, rel)
        if hit is not None:
            f.note("ARTIFACT", ui("ag_path_exists", rel=rel, v1=hit.as_posix()))
            continue
        if base in creating_tasks:
            f.note("ARTIFACT", ui("ag_path_has_task", rel=rel))
            continue
        if plan_only and base in planned_section:
            # A 03 lezárásakor még nincs `tasks.md` — a létrehozó taskot a 04 adja,
            # tehát a „nincs rá task" itt nem hiba, csak nyitott szál.
            f.note("ARTIFACT", ui("ag_path_planned", rel=rel))
            continue
        # A plan „tervezi" önmagában NEM elég: task nélkül a fájl nem jön létre.
        # A `Tervezett módosítások`-ban való szereplés csak a CÉLFÁZIST dönti el
        # (04 = a terv megvan, a task hiányzik; 03 = a plan sem tervezi).
        phase = "04" if base in planned_section else "03"
        why = (
            ui("ag_c006")
            if phase == "04"
            else ui("ag_c007")
        )
        f.add("A1", phase, ui("ag_artifact_unreachable", rel=rel, why=why))


def check_plan_anchors(plan_text, repo_root, f, cycle_dir=None):
    """A2 (6.g fájl-szintje) — a plan `path:sor` horgonyai feloldhatók-e, és a
    horgonyzott sor SZÖVEGÉT is kiírjuk: így az as-analyzer a szimbólum-ítéletet
    (meglévő vs. új) egyetlen tool-hívás nélkül meg tudja hozni."""
    seen = set()
    cycle_dir = cycle_dir or repo_root
    for lineno, line in enumerate(plan_text.splitlines(), start=1):
        for m in ANCHOR_RE.finditer(line):
            rel, num = m.group(1), int(m.group(2))
            if re.fullmatch(r"\d+(?:\.\d+){1,3}", rel):
                continue      # `127.0.0.1:8000` — host:port, nem `fájl:sor`
            key = (rel, num)
            if key in seen:
                continue
            seen.add(key)
            target = repo_root / rel
            if not target.is_file():
                alt = _resolve(repo_root, rel)
                if alt is None and rel.startswith("../"):
                    # Régi konvenció: a horgony a plan.md MAPPÁJÁHOZ képest relatív
                    # (`../../src/app.ts`). Ha így feloldható, a lánc rendben van —
                    # csak a formátum a régi, ezért javaslat, nem Must Fix (RP1).
                    candidate = (cycle_dir / rel).resolve()
                    if candidate.is_file():
                        rel_root = candidate.relative_to(Path.cwd()) if candidate.is_relative_to(Path.cwd()) else candidate
                        f.suggest("A2c", "03", ui("ag_anchor_relative", lineno=lineno, rel=rel, num=num, rel_root=rel_root))
                        alt = candidate
                if alt is None:
                    f.add("A2", "03", ui("ag_anchor_unresolved", lineno=lineno, rel=rel, num=num))
                    continue
                target = alt
            try:
                lines = target.read_text(encoding="utf-8", errors="replace").splitlines()
            except OSError:
                continue
            if num > len(lines):
                f.suggest("A2b", "03", ui("ag_anchor_past_end", lineno=lineno, rel=rel, num=num, v1=len(lines)))
                continue
            snippet = lines[num - 1].strip()[:100]
            f.note("ANCHOR", f"plan.md:{lineno} → `{rel}:{num}` = `{snippet}`")


def check_artifact_voice(docs, f):
    """A3 (6.h) — a dokumentum hangja. A KEMÉNY PADLÓ (`🔴`, „Tilos") gépies:
    javaslat, tartalom-ítélet nélkül. A többi minta ítéletet igényel (kinek szól
    a mondat?), ezért csak leltárba kerül, és az as-analyzer dönt róla."""
    for doc, text, phase in docs:
        hard = soft = 0
        for lineno, line in enumerate(text.splitlines(), start=1):
            if VOICE_HARD_RE.search(line):
                hard += 1
                if hard <= VOICE_MAX_PER_DOC:
                    f.suggest("A3", phase, ui("ag_skill_tone", doc=doc, lineno=lineno))
                continue
            if any(r.search(line) for r in VOICE_SOFT_RES):
                soft += 1
                if soft <= VOICE_MAX_PER_DOC:
                    f.note("TONE", ui("ag_addressee", doc=doc, lineno=lineno, v1=line.strip()[:90]))
        if hard > VOICE_MAX_PER_DOC:
            f.suggest("A3", phase, ui("ag_more_floor_hits", doc=doc, v1=hard - VOICE_MAX_PER_DOC))
        if soft > VOICE_MAX_PER_DOC:
            f.note("TONE", ui("ag_more_verdict_hits", doc=doc, v1=soft - VOICE_MAX_PER_DOC))


# ── C1–C5 + S3 — a lefedettségi lánc és a maradék gépies ellenőrzés (AG4) ─────
# A lefedettségi mátrix ("melyik DoD-pontot melyik task fedi le") eddig az
# `as-analyzer` legnagyobb MUNKA- és KIMENETI blokkja volt — miközben tranzitívan
# zárt, tehát gépies:
#
#   DoD-NN (spec)
#     → `Fordított lefedettség` tábla (plan-képesség ↔ spec-forrás)  → [P-…]
#       → task `— plan [P-…]` hivatkozások (tasks.md)                → Tnnn
#
# A lánc gépi zárásához egyetlen formátum-megkötés kell: a `Fordított
# lefedettség` tábla első oszlopa VISELJE a `[P-…]` azonosítót (S3). Ezért a
# szkript ezt is ellenőrzi. Ami marad az analyzernek: a TARTALMI ítélet — a
# megtalált task valóban lefedi-e a DoD-pont szándékát.

# A markdown-szerkezet alap-mintái, a `section_body`, a `TS-NN` blokkok és a
# lépés-táblák parsere a közös modulban élnek: a kapu, a `contract-guard.py` és a
# `drift-check.py` ugyanazzal olvassa a tervet.
from doc_parsers import (HEADING_RE, MD_ROW_RE as TABLE_ROW_RE,  # noqa: E402
                         MD_SEPARATOR_RE as SEPARATOR_ROW_RE, PLACEHOLDER_CELL_RE,
                         TS_HEADING_RE, parse_ts_blocks, section_body,
                         ts_step_rows as _ts_step_rows)
SHELL_ASSIGN_RE = re.compile(r"(?:^|[\s;`(&|])(?:export\s+)?([A-Z][A-Z0-9_]{2,})=")
SHELL_USE_RE = re.compile(r"\$\{?([A-Z][A-Z0-9_]{2,})")
# Környezeti/CI-változók: ezek nem task-ban keletkeznek, ezért a C5 kihagyja őket.
SHELL_ENV_WHITELIST = {"HOME", "PATH", "PWD", "USER", "SHELL", "TMPDIR", "CI"}
TEST_PROMISE_RE = re.compile(
    r"(egységteszttel|unit teszttel|teszttel (?:igazol|ellenőriz|fed)|"
    r"teszt igazolja|tesztel(?:jük|ni fogjuk)|lefedjük teszttel)", re.IGNORECASE
)
DESTRUCTIVE_RE = re.compile(
    r"(?<![\w-])(oc\s+(?:apply|delete|rollout|set)|kubectl\s+(?:apply|delete|rollout|set)|"
    r"docker\s+push|podman\s+push|helm\s+(?:upgrade|uninstall)|"
    r"DELETE\s+FROM|TRUNCATE|DROP\s+(?:TABLE|DATABASE)|flushall|FLUSHALL)",
    re.IGNORECASE,
)
INVENTORY_MAX = 12


def table_rows(text, title_substr):
    """Az adott szekció ELSŐ markdown táblájának adatsorai, cellákra bontva.
    A fejlécsort, a szeparátort és a sablon-/példasorokat (dőlt vagy `...`
    cellák) kihagyja — azok a skill sablonjából maradnak vissza, nem adatok."""
    rows, seen_separator = [], False
    for line in section_body(text, title_substr).splitlines():
        m = TABLE_ROW_RE.match(line)
        if not m:
            if rows:
                break  # a tábla véget ért
            continue
        if SEPARATOR_ROW_RE.match(line):
            seen_separator = True
            continue
        if not seen_separator:
            continue  # fejlécsor
        cells = split_cells(m.group(1))
        if cells and all(PLACEHOLDER_CELL_RE.match(c) or not c for c in cells):
            continue  # sablonsor
        rows.append(cells)
    return rows


def table_header(text, title_substr):
    """Az adott szekció ELSŐ markdown táblájának FEJLÉC-cellái.

    A `table_rows` szándékosan kihagyja a fejlécet (adatsorokat ad); a TP4/b
    viszont pont a fejlécet ítéli meg. A fejléc az a táblasor, amelyet
    KÖZVETLENÜL elválasztó sor (`|---|---|…`) követ — ez nyelvfüggetlen.
    Üres lista = nincs felismerhető fejléc."""
    prev = None
    for line in section_body(text, title_substr).splitlines():
        m = TABLE_ROW_RE.match(line)
        if not m:
            prev = None
            continue
        if SEPARATOR_ROW_RE.match(line):
            return split_cells(prev.group(1)) if prev is not None else []
        prev = m
    return []


def heading_id_map(plan_text):
    """A plan `[P-…]` azonosítót viselő címsorainak SZÖVEGE → ID. A `Fordított
    lefedettség` tábla régebbi (a `[P-…]`-szigorítás előtt írt) sorai a szekciót
    címmel vagy sorszámmal nevezik meg (`§3.2 Redis sentinel`); ha a sor szövege
    egy ilyen címsorra illeszkedik, a lánc feloldható, és az `S3` csak formai
    javaslat marad — nem kell egy futó ciklust emiatt visszadobni."""
    out = {}
    for m in re.finditer(r"^#{2,4}\s+(.*?)\[(P-[A-Za-z0-9][A-Za-z0-9-]*)\](.*)$", plan_text, re.MULTILINE):
        title = _normalize_label(m.group(1) + " " + m.group(3))
        if title:
            out[title] = m.group(2)
    return out


def _normalize_label(text):
    """Cím-egyeztetéshez: markup, sorszámozás és többes szóköz nélküli kisbetűs alak."""
    text = re.sub(r"[`*_]", "", text)
    text = re.sub(r"§\s*[\d.]+", " ", text)
    text = re.sub(r"[^0-9a-záéíóöőúüűA-ZÁÉÍÓÖŐÚÜŰ]+", " ", text)
    return " ".join(text.lower().split())


def _resolve_legacy_pid(label, headings):
    """Egy `[P-…]` nélküli tábla-sor feloldása a plan címsoraiból."""
    norm = _normalize_label(label)
    if not norm:
        return None
    for title, pid in headings.items():
        if norm and (norm in title or title in norm):
            return pid
    return None


def table_rows_by_header(text, required_headers):
    """Adatsorok abból a táblából, amelynek FEJLÉCE tartalmazza a megadott
    oszlopneveket. Azért kell a címsor-alapú kereséshez képest külön út, mert
    a `Konfiguráció-életút` (KF1) tábla nem saját címsor alatt él, hanem a
    `Konfiguráció és build változások` szekcióban, dőlt magyarázó szöveg után."""
    rows, in_table, matched = [], False, False
    for line in text.splitlines():
        m = TABLE_ROW_RE.match(line)
        if not m:
            if matched and rows:
                break
            in_table, matched = False, False
            continue
        cells = split_cells(m.group(1))
        if not in_table:
            in_table = True
            header = " ".join(cells).lower()
            matched = all(h.lower() in header for h in required_headers)
            continue
        if SEPARATOR_ROW_RE.match(line) or not matched:
            continue
        if cells and all(PLACEHOLDER_CELL_RE.match(c) or not c for c in cells):
            continue
        rows.append(cells)
    return rows


def dod_ids(spec_text):
    """A spec `Definition of done` szekciójának `DoD-NN` azonosítói, sorrendben."""
    out = []
    for line in section_body(spec_text, sec("definition_of_done")).splitlines():
        m = DOD_BULLET_RE.match(line)
        if not m:
            continue
        found = DOD_RE.search(m.group(1))
        if found and found.group(1) not in out:
            out.append(found.group(1))
    return out


def task_map(tasks_text, known_ids):
    """plan-ID → a rá hivatkozó task-ID-k (megjelenési sorrendben)."""
    mapping = {pid: [] for pid in known_ids}
    for _, tid, line in task_lines(tasks_text):
        for ref in PLAN_ID_TOKEN_RE.findall(line):
            if ref in mapping and tid not in mapping[ref]:
                mapping[ref].append(tid)
    return mapping


def support_source(cell):
    """A `Fordított lefedettség` második cellájának „támogató" alakja:
    `támogató — <a támogatott DoD-NN, vagy egy mondatos indok>`. Visszaad: az
    indok szövege (a jelölés utáni rész), vagy `None`, ha a cella nem ilyen.
    Üres indok (`támogató —`) is `None` + a hívó SC2-t ad rá: a jelölés indok
    nélkül épp az, amit a scope-kapu ki akar zárni."""
    clean = re.sub(r"[`*_]", "", cell or "").strip()
    m = re.match(r"^" + re.escape(st("support_marker")) + r"\s*[—–-]+\s*(.*)$", clean, re.IGNORECASE)
    if not m:
        return None
    reason = m.group(1).strip()
    if not reason or PLACEHOLDER_CELL_RE.match(reason):
        return None
    return reason


def is_support_marker_without_reason(cell):
    clean = re.sub(r"[`*_]", "", cell or "").strip()
    return bool(re.match(r"^" + re.escape(st("support_marker")) + r"\b", clean, re.IGNORECASE)) \
        and support_source(cell) is None


def dod_summaries(spec_text, width=70):
    """`DoD-NN` → a pont szövegének rövid eleje (a riport lefedettségi táblájának
    `Követelmény` cellájához: a felhasználó ne csak egy számot lásson)."""
    out = {}
    for line in section_body(spec_text, sec("definition_of_done")).splitlines():
        m = DOD_BULLET_RE.match(line)
        if not m:
            continue
        found = DOD_RE.search(m.group(1))
        if not found or found.group(1) in out:
            continue
        text = m.group(1)[found.end():]
        # a `DoD-NN` azonosítót záró backtick nem a szöveg része, a szöveget nyitó viszont igen
        if m.group(1)[:found.start()].count("`") % 2 == 1 and text.startswith("`"):
            text = text[1:]
        text = re.sub(r"^[\s*:—–\-]+", "", text).replace("|", "/").strip()
        if len(text) > width:
            text = text[:width].rsplit(" ", 1)[0] + " …"
        out[found.group(1)] = text
    return out


# ── SC2/SC3 — a scope-kapu (a `Fordított lefedettség` mindkét iránya) ──────────
# Miért kell: a tábla eddig csak azt mérte, hogy a sorok viselik-e a `[P-…]`
# azonosítót (S3), és hogy minden DoD-pontra vezet-e vissza plan-képesség (C1).
# Két rés maradt nyitva: (a) egy sor a második oszlopban spec-forrás nélkül
# (üres, „—", szabad szöveg) — a képességet senki nem kérte, mégis átment; (b)
# egy tervezett módosítás be sem került a táblába — így a visszafelé irány
# (van-e a tervben olyan, amit senki nem kért?) nem is volt mérhető.

def requirement_reference(cell):
    """Elfogadott spec-forrás a második cellában: `DoD-NN`, vagy egy `spec.md`
    hely (pl. `spec.md:42`, `spec.md — Komponensek`), vagy a „támogató" alak."""
    if DOD_RE.search(cell or ""):
        return True
    if "spec.md" in (cell or "").lower():
        return True
    return support_source(cell) is not None


def check_version_step(plan_text, f, doc_name="plan.md"):
    """VS1 — a `Verzió-lépés` gépi mező: csak `major` lehet, vagy a sor elmarad (az üres
    jel is elfogadott). Magyarázó szöveg a ciklusvégen a `version-bump.py`-t állítja meg —
    itt derüljön ki, ahol keletkezett, ne a 09-ben."""
    label = fld("f_version_step")
    value = version_step_field(plan_text.splitlines(), label)
    if not version_step_valid(value):
        f.add("VS1", "03", ui("ag_vs1_bad_value", doc=doc_name, field=label, value=value[:120]))


def check_scope_gate(plan_text, f):
    """SC2 — a `Fordított lefedettség` minden sora spec-forrást nevez meg;
    SC3 — a `Tervezett módosítások` minden `[P-…]` szekciója szerepel a táblában."""
    rows = table_rows(plan_text, sec("reverse_coverage"))
    if not rows:
        return  # a hiányt az S1 / C1 már jelzi
    headings = heading_id_map(plan_text)
    listed = set()
    for cells in rows:
        pids = PLAN_ID_TOKEN_RE.findall(cells[0]) if cells else []
        if not pids:
            legacy = _resolve_legacy_pid((cells[0] if cells else "").strip(), headings)
            pids = [legacy] if legacy else []
        listed.update(pids)
        source = cells[1] if len(cells) > 1 else ""
        if requirement_reference(source):
            continue
        name = ", ".join(f"[{p}]" for p in pids) or (cells[0][:60] if cells else ui("ag_c008"))
        if is_support_marker_without_reason(source):
            f.add("SC2", "03", ui("ag_sc1_no_reason", name=name, v1=st('support_marker')))
        else:
            shown = source.strip() or ui("ag_c021")
            f.add("SC2", "03", ui("ag_sc1_no_source", name=name, v1=shown[:60], v2=st('support_marker')))
    for sect in _pid_sections(plan_text, "planned_changes"):
        if sect["id"] not in listed:
            f.add("SC3", "03", ui("ag_sc1_not_in_table", v1=sect['id'], v2=st('support_marker')))


def check_coverage_chain(spec_text, plan_text, tasks_text, known_ids, f, plan_only=False):
    """C1/C2/C3 + S3 — a DoD → plan-szekció → task lánc gépi zárása, és a
    generált lefedettségi mátrix (K). A `Must Fix` tételek mellett a mátrixot
    LELTÁRKÉNT adjuk vissza: az orchestrátor ezt fűzi az `analyze-report.md`-be,
    az analyzernek nem kell újra levezetnie."""
    dods = dod_ids(spec_text)
    if not dods:
        # nincs jelölőnégyzetes, azonosított DoD-pont: a hiányt (az azonosító nélküli
        # és a jelölőnégyzet nélküli sort) a `check_dod` D1-e jelzi — a lánc üres
        # halmazon nem mérhető, ezért itt nem adunk második leletet
        return

    # S3 — a Fordított lefedettség sorai azonosítsák a plan-szekciót ID-val
    reverse_rows = table_rows(plan_text, sec("reverse_coverage"))
    if not reverse_rows:
        # EGY aggregált megállapítás, nem DoD-onként egy: a gyökérok ugyanaz, és
        # egy 15 DoD-os ciklusban a per-DoD változat 15 azonos tételt szórna a
        # `Must Fix` listába (a fixer ugyanattól a hiánytól kapná meg 15-szer).
        if sec("reverse_coverage") in plan_text:
            f.add("C1", "03", ui("ag_sc1_empty", v1=len(dods)))
        # ha a tábla teljesen hiányzik, azt már az S1 jelezte — ne duplikáljuk
        return

    headings = heading_id_map(plan_text)
    dod_to_pids = {}
    support_rows = []  # [(pids, reason)] — a „támogató" sorok, nem egy DoD lefedései
    for cells in reverse_rows:
        pids = PLAN_ID_TOKEN_RE.findall(cells[0]) if cells else []
        source = cells[1] if len(cells) > 1 else ""
        support_reason = support_source(source)
        sources = [] if support_reason is not None else DOD_RE.findall(source)
        if not pids:
            label = (cells[0] if cells else "").strip()
            legacy = _resolve_legacy_pid(label, headings)
            short = (label[:60] or ui("ag_c022"))
            if legacy:
                # A lánc feloldható: a formai hiányt javaslatként jelezzük.
                f.suggest("S3", "03", ui("ag_pid1_legacy", short=short, legacy=legacy))
                pids = [legacy]
            else:
                f.add("S3", "03", ui("ag_pid1_unresolved", short=short))
                continue
        if support_reason is not None:
            # A támogató szekció (mock, teszt-környezet, segéd-script) nem fed le
            # DoD-pontot, akkor sem, ha a jelölés egy `DoD-NN`-t nevez meg: az a
            # támogatott pont, nem a lefedett. A C1-et ezért nem teljesítheti.
            support_rows.append((pids, support_reason))
            continue
        for src in sources:
            dod_to_pids.setdefault(src, []).extend(pids)

    # C3 (TP1) — minden DoD-pont szerepel a Spec-lefedettség tábla 1. oszlopában
    spec_cov_sources = set()
    for cells in table_rows(plan_text, sec("spec_coverage")):
        if cells:
            spec_cov_sources.update(DOD_RE.findall(cells[0]))
    from doc_parsers import dod_outside_cycle
    outside = {k.split("-", 1)[1] for k in dod_outside_cycle(spec_text)}
    dods = [d for d in dods if d not in outside]       # a „cikluson kívül” pontot a ciklus nem igazolja
    for dod in dods:
        if dod not in spec_cov_sources:
            f.add("C3", "03", ui("ag_tp1_missing", dod=dod))

    if plan_only:
        # A 03 lezárásakor a lánc plan-oldali fele ellenőrizhető: minden DoD-pontra
        # vezet-e vissza plan-képesség. A task-oldal (C2, a lefedettségi blokk) a
        # 04-re marad — ott már van mihez hasonlítani.
        for dod in dods:
            if not dod_to_pids.get(dod):
                f.add("C1", "03", ui("ag_dod_no_capability", dod=dod))
        return

    # C1/C2 + a lefedettségi blokk fő táblája (DoD-kulcsú)
    tmap = task_map(tasks_text, known_ids)
    orphan_ids = {pid for pid in known_ids if not tmap.get(pid)}
    dod_texts = dod_summaries(spec_text)
    matrix = []
    for dod in dods:
        label = f"`DoD-{dod}`" + (f" — {dod_texts[dod]}" if dod_texts.get(dod) else "")
        pids = sorted(set(dod_to_pids.get(dod, [])))
        if not pids:
            f.add("C1", "03", ui("ag_dod_no_capability", dod=dod))
            matrix.append((label, "—", "—", "✗"))
            continue
        tasks, unknown = [], []
        for pid in pids:
            if pid not in known_ids:
                unknown.append(pid)
                continue
            tasks.extend(tmap.get(pid, []))
        if unknown:
            f.add("C1", "03", ui("ag_dod_bad_pid", dod=dod, v1=', '.join(unknown)))
        if not tasks:
            # A P4 már jelezte, ha az ID-nak egyáltalán nincs taskja — ott ne duplikáljunk.
            if not all(pid in orphan_ids for pid in pids):
                f.add("C2", "04", ui("ag_dod_no_task", dod=dod, v1=', '.join(pids)))
            matrix.append((label, ", ".join(f"`[{p}]`" for p in pids), "—", "✗"))
            continue
        matrix.append((label, ", ".join(f"`[{p}]`" for p in pids), ", ".join(sorted(set(tasks))), "✓"))

    f.note("MATRIX_HEAD", f"| {fld('f_requirement')} | {fld('f_plan_sections')} | {fld('f_task_ids')} | "
           f"{fld('f_covered')} | {fld('f_note')} |")
    for label, pids, tasks, ok in matrix:
        f.note("MATRIX", f"| {label} | {pids} | {tasks} | {ok} | |")

    # A „Támogató plan-szekciók" altábla ugyanebből az adatból adódik (a régi,
    # külön `[P-…]` ↔ task tábla helyett): minden olyan `[P-…]`, amely nem egy
    # DoD-pont lefedése — a kimondott „támogató" sorok és a táblából kimaradt
    # szekciók (ez utóbbiakat a tervezett módosítások között az SC3 bukatja).
    coverage_mentions = set()
    inside = False
    for line in tasks_text.splitlines():
        if line.startswith("## "):
            inside = sec("plan_coverage") in line
            continue
        if inside:
            coverage_mentions.update(PLAN_ID_TOKEN_RE.findall(line))
    dod_pids = {pid for pids in dod_to_pids.values() for pid in pids}
    support_note = {}
    for pids, reason in support_rows:
        for pid in pids:
            support_note.setdefault(pid, reason)
    f.note("SUPPORT_HEAD", f"| {fld('f_plan_section')} | {fld('f_task_ids')} | {fld('f_note')} |")
    for pid in known_ids:
        if pid in dod_pids and pid not in support_note:
            continue
        tasks = tmap.get(pid, [])
        if tasks:
            cell = ", ".join(tasks)
        elif pid in coverage_mentions:
            cell = st("an_cov_justified")
        else:
            cell = st("an_cov_no_task")
        note = support_note.get(pid, st("an_cov_not_in_reverse"))
        f.note("SUPPORT", f"| `[{pid}]` | {cell} | {note} |")


# A `Konfiguráció-életút` tábla teszt-oszlopának jelölése: a kód-terv (`03a`)
# ezt írja a cellába, a teszt-terv (`03b`) cseréli a tényleges értékre.
CL_TEST_MARK_RE = re.compile(r"^`?\s*(?:→|->)\s*03b\s*`?$")
# A tábla fejlécének kulcsszavai mindkét prompt-nyelven (a fejléc a skill
# sablonjából jön, tehát a prompt-nyelvet követi, nem a projekt-nyelvet).
CL_HEADER_WORDS = (("paraméter", "parameter"), ("hiányzik", "missing"))
CL_TEST_HEADER_RE = re.compile(r"teszt|test", re.IGNORECASE)


def config_lifecycle_table(plan_text, require_words=True):
    """A `Konfiguráció-életút` tábla (fejléc-cellák, adatsorok). Saját címsor
    alatt is élhet, de a sablonban a `Konfiguráció és build változások`
    szekcióban áll, dőlt magyarázó szöveg után — ezért a fejléc dönt."""
    header, rows, in_table, matched = [], [], False, False
    for line in plan_text.splitlines():
        m = TABLE_ROW_RE.match(line)
        if not m:
            if matched and rows:
                break
            in_table, matched = False, False
            continue
        cells = split_cells(m.group(1))
        if not in_table:
            in_table = True
            head = " ".join(cells).lower()
            matched = (not require_words) or all(any(w in head for w in alts) for alts in CL_HEADER_WORDS)
            if matched:
                header = cells
            continue
        if SEPARATOR_ROW_RE.match(line) or not matched:
            continue
        if cells and all(PLACEHOLDER_CELL_RE.match(c) or not c for c in cells):
            continue
        rows.append(cells)
    return header, rows


def check_reverse_coverage_ids(plan_text, f):
    """S3 a kód-fél lezárásakor: a `Fordított lefedettség` minden sora egy `[P-…]` szekciót
    nevez meg (vagy a címsorokból feloldható — akkor javaslat). A lánc (C1) itt nem fut."""
    headings = heading_id_map(plan_text)
    for cells in table_rows(plan_text, sec("reverse_coverage")):
        if not cells or PLAN_ID_TOKEN_RE.findall(cells[0]):
            continue
        label = cells[0].strip()
        legacy = _resolve_legacy_pid(label, headings)
        short = (label[:60] or ui("ag_c022"))
        if legacy:
            f.suggest("S3", "03", ui("ag_pid1_legacy", short=short, legacy=legacy))
        else:
            f.add("S3", "03", ui("ag_pid1_unresolved", short=short))


def check_config_lifecycle(plan_text, f, code_only=False):
    """C4 (KF1) — a `Konfiguráció-életút` tábla egyetlen cellája sem lehet üres:
    az utolsó oszlop (`Ha hiányzik`) kötelezően fail-fast vagy konkrét default.

    A teszt-oszlopot (`Unit/integrációs teszt`) a kód-terv `→ 03b` jelöléssel
    hagyja: `--plan-code-only` módban ez a jelölés ebben az oszlopban elfogadott,
    minden más módban (a teljes plan) a bent maradt jelölés hiányzó terv. Más
    oszlopban a jelölés egyik módban sem elfogadott."""
    own = section_body(plan_text, sec("config_lifecycle"))
    header, rows = config_lifecycle_table(own, require_words=False) if own else ([], [])
    if not rows:
        header, rows = config_lifecycle_table(plan_text)
    test_cols = {i for i, h in enumerate(header) if CL_TEST_HEADER_RE.search(h)}
    for cells in rows:
        param = cells[0] if cells else ui("ag_c009")
        empty = [i for i, c in enumerate(cells) if not c]
        if empty:
            f.add("C4", "03", ui("ag_kf1_empty_cells", param=param, v1=len(empty)))
        marked = [i for i, c in enumerate(cells) if CL_TEST_MARK_RE.match(c)]
        wrong_col = [i for i in marked if i not in test_cols]
        if wrong_col:
            f.add("C4", "03", ui("ag_kf1_03b_misplaced", param=param))
        if not code_only and any(i in test_cols for i in marked):
            f.add("C4", "03", ui("ag_kf1_03b_left", param=param))


KF_FILE_RE = re.compile(
    r"(?<![\w./-])((?:[\w.-]+/)*(?:[\w-][\w.-]*\.(?:ya?ml|json|properties|env|toml|conf|cfg|ini|tpl|j2|"
    r"xml|tf|hcl|sh|ps1|txt)|Dockerfile|Containerfile))(?::(\d+))?(?![\w/])", re.IGNORECASE)
KF_PID_RE = re.compile(r"\[P-[^\]\s]+\]")


def _kf_words(key):
    return [w.strip().lower() for w in ui(key).split(",") if w.strip()]


def _plan_created_files(plan_text):
    """A `[P-…]` címsorú szakaszok szövege — egy ott megnevezett fájlt a terv hoz létre."""
    out, cur = [], None
    for line in plan_text.splitlines():
        if HEADING_RE.match(line):
            cur = line if KF_PID_RE.search(line) else None
            if cur:
                out.append(line)
            continue
        if cur and not line.lstrip().startswith("|"):
            out.append(line)
    return "\n".join(out)


def check_deploy_config_source(plan_text, repo_root, f):
    """C7 (KF1, a deploy-idejű konfiguráció) — ha egy sor `Dev deploy` cellája
    telepítéskor beadott forrást nevez (ConfigMap, Secret, env, sablon-paraméter …),
    a terv vagy egy `[P-…]` módosítást hivatkozik a telepítési sablonra / leíróra,
    vagy a cellában kimutatja, melyik fájl adja már át (`fájl` vagy `fájl:sor`).
    Hivatkozás nélkül a paraméter a csomagig nem jut el, és ez csak a `09`-ben,
    a cél-környezetben derülne ki. A tartalmi párja az `as-analyzer` 6. kategóriája."""
    header, rows = config_lifecycle_table(plan_text)
    col = next((i for i, h in enumerate(header) if "dev deploy" in h.lower()), None)
    if col is None:
        return
    words = _kf_words("kf_deploy_source_words")
    exceptions = _kf_words("kf_deploy_source_exceptions")
    word_res = [re.compile(r"(?<![\w])" + re.escape(w), re.IGNORECASE) for w in words]
    created = None
    for cells in rows:
        if col >= len(cells):
            continue
        param = cells[0].replace("`", "") or ui("ag_c010")
        cell = cells[col]
        plain = cell.replace("`", "").strip().lower().rstrip(".")
        if not plain or plain in exceptions or any(plain.startswith(e + " ") for e in exceptions if len(e) > 2):
            continue
        if not any(r.search(cell) for r in word_res):
            continue
        if KF_PID_RE.search(cell):
            continue
        files = [m.group(1) for m in KF_FILE_RE.finditer(cell)]
        if not files:
            f.add("C7", "03", ui("ag_kf1_deploy_source", param=param, v1=cell.replace('`', '')))
            continue
        if created is None:
            created = _plan_created_files(plan_text)
        missing = [x for x in files if not _resolve(repo_root, x) and Path(x).name not in created]
        if len(missing) == len(files):
            f.add("C7", "03", ui("ag_kf1_deploy_file_missing", param=param, v1=', '.join(f'`{x}`' for x in missing)))


def kf_deploy_source_rows(plan_text):
    """A KF1 tábla sorai, amelyek `Dev deploy` cellája telepítéskor beadott forrást nevez
    (a `C7` kulcsszavai, a kivételek nélkül): [(paraméter, cella)]."""
    header, rows = config_lifecycle_table(plan_text)
    col = next((i for i, h in enumerate(header) if "dev deploy" in h.lower()), None)
    if col is None:
        return []
    words = _kf_words("kf_deploy_source_words")
    exceptions = _kf_words("kf_deploy_source_exceptions")
    word_res = [re.compile(r"(?<![\w])" + re.escape(w), re.IGNORECASE) for w in words]
    out = []
    for cells in rows:
        if col >= len(cells):
            continue
        cell = cells[col]
        plain = cell.replace("`", "").strip().lower().rstrip(".")
        if not plain or plain in exceptions or any(plain.startswith(e + " ") for e in exceptions if len(e) > 2):
            continue
        if any(r.search(cell) for r in word_res):
            out.append((cells[0].replace("`", "") or ui("ag_c031"), cell))
    return out


ENV_NAME_RE = re.compile(r"\b[A-Z][A-Z0-9]*_[A-Z0-9_]+\b")
_KF_SOURCE_HEADER_WORDS = ("honnan", "where it comes from", "where from")


def kf_env_rows(plan_text):
    """A KF1 tábla sorai, amelyek `Honnan jön` cellája környezeti változót nevez (az `env` szó
    vagy egy csupa nagybetűs, `_`-os név): [(paraméter, cella)]."""
    header, rows = config_lifecycle_table(plan_text)
    col = next((i for i, h in enumerate(header) if any(w in h.lower() for w in _KF_SOURCE_HEADER_WORDS)), None)
    if col is None:
        return []
    out = []
    for cells in rows:
        if col >= len(cells):
            continue
        cell = cells[col]
        if re.search(r"(?<![\w])env(?![\w])", cell, re.IGNORECASE) or ENV_NAME_RE.search(cell.replace("`", "")):
            out.append((cells[0].replace("`", "") or ui("ag_c031"), cell))
    return out


def config_condition_rows(plan_text, kinds):
    """A `conventions.md` `config` feltételei (`any` · `env` · `deploy-source`) szerint a
    telepítést érintő KF1-sorok: [(paraméter, cella, feltétel)] — paraméterenként az első
    kiváltó feltétellel."""
    out, seen = [], set()
    sources = []
    if "deploy-source" in kinds:
        sources.append(("deploy-source", kf_deploy_source_rows(plan_text)))
    if "env" in kinds:
        sources.append(("env", kf_env_rows(plan_text)))
    if "any" in kinds:
        _header, rows = config_lifecycle_table(plan_text)
        sources.append(("any", [(c[0].replace("`", "") or ui("ag_c031"), c[1] if len(c) > 1 else "") for c in rows]))
    for kind, rows in sources:
        for param, cell in rows:
            if param.lower() not in seen:
                seen.add(param.lower())
                out.append((param, cell, kind))
    return out


def _deploy_conventions(conventions_path):
    try:
        from doc_parsers import deploy_state
        return deploy_state(Path(conventions_path).read_text(encoding="utf-8"))
    except (OSError, TypeError):
        return None


def deploy_signals(plan_text, conventions_path):
    """A telepítést érintés gépi jelei a `conventions.md` `## Telepítést érintő változások`
    táblájából: (1) a `[P-…]` szakaszok fájljai közül a `files` mintákra illeszkedők; (2) a KF1
    sorai, amelyek egy `config` feltételt (`any` · `env` · `deploy-source`) kiváltanak.
    → (fájl-találatok, [(paraméter, cella, feltétel)], a deploy-szakasz olvasata vagy None)."""
    from doc_parsers import deploy_affected_by_paths, planned_change_paths
    info = _deploy_conventions(conventions_path)
    globs = info["deploy_files"] if info else []
    kinds = info["conditions"]["config"] if info else []
    files = deploy_affected_by_paths(planned_change_paths(plan_text), globs)
    return files, config_condition_rows(plan_text, kinds), info


def _deploy_gate_active(info):
    """A `DA` szabályok csak akkor élnek, ha a projekt a telepítést kezeli (a közös
    `doc_parsers.deploy_gate_active` — a validálás ugyanezt hívja)."""
    from doc_parsers import deploy_gate_active
    return deploy_gate_active(info)


def check_deploy_affected(plan_text, conventions_path, f):
    """DA1 — a telepítést érintő ciklus felismerése: ha a feltétel-tábla bármely jele áll,
    a terv `Telepítést érint` mezője `igen` (hiánya vagy a `nem` Must fix, a jellel és a
    sorral). Mező `igen`, jel nélkül: elfogadott (az ember többet láthat, mint a minta)."""
    from doc_parsers import deploy_affected_field
    files, kf_rows, info = deploy_signals(plan_text, conventions_path)
    if not _deploy_gate_active(info):
        return
    field = deploy_affected_field(plan_text)
    name = fld("f_deploy_affected")
    where = ui("ag_w_subsection", v1=sec('environment_coords'), v2=sec('plan_deployment'))
    if field["raw"] is not None and field["value"] is None:
        f.add("DA1", "03", ui("ag_deploy_field_unknown", v1=field['line'], name=name, v2=field['raw']))
        return
    if field["value"] == "yes":
        if not field["reason"]:
            f.add("DA1", "03", ui("ag_deploy_yes_no_reason", v1=field['line'], name=name))
        check_deploy_trial_decision(plan_text, f, where)
        return
    if field["value"] == "no" and not field["reason"]:
        f.add("DA1", "03", ui("ag_deploy_no_reason", v1=field['line'], name=name))
    if not files and not kf_rows:
        return
    signals = []
    if files:
        signals.append(ui("ag_c023", v1=", ".join(f"`{x}`" for x in files[:6]), v2=sec('cv_deploy_conditions')))
    if kf_rows:
        signals.append(ui("ag_c024", v1=", ".join(f"`{p}` („{c.replace('`', '')}”, `config: {k}`)"
                                                for p, c, k in kf_rows[:6])))
    state = ui("ag_c000") if field["value"] is None else ui("ag_w_no", v1=field['line'])
    f.add("DA1", "03", ui("ag_deploy_field_missing", v1='; '.join(signals), name=name, state=state, v2=where[0].upper() + where[1:]))


def check_deploy_trial_decision(plan_text, f, where):
    """DA1 (a döntés) — `Telepítést érint: igen` mellett a terv `Telepítés kipróbálása a
    validálásban: igen | nem — <indok>` mezője kötelező: a hiánya, az ismeretlen szava és az
    indok nélküli `nem` Must fix (a ciklus kipróbálásáról a Felhasználó dönt, csendes
    alapérték nincs)."""
    from doc_parsers import deploy_trial_field
    trial = deploy_trial_field(plan_text)
    name = fld("f_deploy_trial")
    if trial["raw"] is None:
        f.add("DA1", "03", ui("ag_trial_missing", name=name, v1=fld("f_deploy_affected"),
                              v2=where[0].upper() + where[1:]))
    elif trial["value"] is None:
        f.add("DA1", "03", ui("ag_trial_unknown", v1=trial['line'], name=name, v2=trial['raw']))
    elif trial["value"] == "no" and not trial["reason"]:
        f.add("DA1", "03", ui("ag_trial_no_reason", v1=trial['line'], name=name))


def deploy_trial_on(plan_text):
    """A telepítést érintő ciklus kipróbálása a validálásban fut-e a terv szerint:
    `Telepítést érint: igen`, és a döntés-mező nem `nem` (a hiányát a DA1 jelzi). A DA2,
    a DA3 és a DA4 csak ekkor él."""
    from doc_parsers import deploy_affected_field, deploy_trial_field
    return (deploy_affected_field(plan_text)["value"] == "yes"
            and deploy_trial_field(plan_text)["value"] != "no")


SOURCE_POINT_SECTIONS = (("cycle_open_sources", "roadmap.md", "01"), ("spec_sources", "spec.md", "02"),
                         ("plan_code_sources", "plan.md", "03a"), ("plan_test_sources", "plan.md", "03b"))
# a roadmap-blokk nyoma nem `## ` alszakasz, hanem a ciklus-blokk egy mezője (`**<cím>:**`), alatta a sorok
FIELD_TRACE_DOCS = ("roadmap.md",)


def source_point_runs(cycle, point):
    """A forrás-pont futott példányai → {példány: státusz}. A ponton futott példányok halmaza az
    összes `attempt-NN/` példány-mappájából áll; példányonként a legutolsó kísérlet
    `result.json`-ja számít (az `--only`-s újrapróbálás csak a bukott példányt futtatja)."""
    import json
    base = Path(cycle) / "plugins" / point
    out = {}
    if not base.is_dir():
        return out
    attempts = sorted((int(m.group(1)), d) for d in base.iterdir()
                      if d.is_dir() and (m := re.fullmatch(r"attempt-(\d+)", d.name)))
    for _n, d in attempts:
        for inst in sorted(x for x in d.iterdir() if x.is_dir()):
            res = inst / "result.json"
            if not res.is_file():
                continue
            try:
                out[inst.name] = (json.loads(res.read_text(encoding="utf-8")).get("status") or "?")
            except (OSError, ValueError):
                out[inst.name] = "?"
    return out


def roadmap_cycle_block(cycle, text):
    """A roadmap ciklus-blokkja (a `## Cycle NN — …` címsortól a következő `## ` címsorig) — vagy
    None, ha a roadmapben nincs a ciklusnak címsora."""
    from cycle_ids import heading_matches, parse
    cid = parse(Path(cycle).name)
    if text is None or cid is None:
        return None
    out = None
    for line in text.splitlines():
        if line.startswith("## "):
            if out is not None:
                break
            if heading_matches(line, cid):
                out = []
            continue
        if out is not None:
            out.append(line)
    return "\n".join(out) if out is not None else None


def _field_trace(block, title):
    """(van-e, törzs) — a blokk `**<cím>:**` mezője és az alatta álló sorok a következő mezőig."""
    lines = block.splitlines()
    for n, line in enumerate(lines):
        if line.lstrip().startswith("**" + title):
            body = [line.split(":**", 1)[1] if ":**" in line else ""]
            for nxt in lines[n + 1:]:
                if re.match(r"^\*\*[^*]+:\*\*", nxt.strip()):
                    break
                body.append(nxt)
            return True, "\n".join(body)
    return False, ""


def source_trace_problems(cycle, point, doc, text, field=False):
    """SRC1 egy forrás-pont nyomára → [(kulcs, paraméterek)]: ha a ponton példány futott, a
    dokumentum nyoma (`## <cím>` alszakasz, vagy `field` mellett a `**<cím>:**` mező) példányonként egy
    sort hordoz (`- <példány>: <cím> — <URL>` vagy `- <példány>: nincs forrás — <ok>`); ha nem futott,
    a nyom nem állhat. A `07` kapuja (`validate-gate-check.py`) is ezt hívja."""
    title = sec(point)
    if field:
        has, body = _field_trace(text, title)
        keys = ("ag_src1_rm_no_run", "ag_src1_rm_missing", "ag_src1_rm_instance")
    else:
        has = any(line.startswith("## ") and title in line for line in text.splitlines())
        body = section_text(text, title) if has else ""
        keys = ("ag_src1_no_run", "ag_src1_missing", "ag_src1_instance")
    runs = source_point_runs(cycle, point)
    if not runs:
        return [(keys[0], dict(doc=doc, section=title, point=point))] if has else []
    if not has:
        return [(keys[1], dict(doc=doc, point=point, section=title, names=", ".join(f"`{n}`" for n in runs)))]
    return [(keys[2], dict(doc=doc, section=title, name=name, point=point)) for name in runs
            if not re.search(r"^\s*[-*]\s*`?" + re.escape(name) + r"`?\s*:", body, re.MULTILINE)]


def check_source_sections(cycle, texts, f, points=None):
    """SRC1 — a forrás-pont kimenete a dokumentumban: ha a ponton példány futott, a dokumentum
    `## <Források …>` alszakasza példányonként egy sort hordoz (`- <példány>: <cím> — <URL>` vagy
    `- <példány>: nincs forrás — <ok>`); a hiányzó alszakasz vagy egy futott példány hiányzó sora
    Must fix. Ha a ponton nem futott példány, az alszakasz nem kell — ha mégis áll, Must fix (a
    forrás nem igazolható). `texts`: {"spec.md": …, "plan.md": …, "roadmap.md": …}; a roadmapnél a
    ciklus blokkja számít, és a nyom a blokk `**<cím>:**` mezője; `points`: a mért pontok."""
    for point, doc, phase in SOURCE_POINT_SECTIONS:
        if points is not None and point not in points:
            continue
        text = texts.get(doc)
        field = doc in FIELD_TRACE_DOCS
        if field:
            text = roadmap_cycle_block(cycle, text)
        if text is None:
            continue
        for key, params in source_trace_problems(cycle, point, doc, text, field=field):
            f.add("SRC1", phase, ui(key, **params))


def check_self_deploys(plan_text, f):
    """DA1 (a mellé) — a terv `A ciklus maga telepít` mezője: `igen` mellett a ciklus
    telepítést érint, tehát a `Telepítést érint: nem` ellentmondás (Must fix); az `igen`
    indok nélkül (mikor, hogyan, melyik verziót) szintén. Minden módban."""
    from doc_parsers import deploy_affected_field, self_deploys_field
    sd = self_deploys_field(plan_text)
    if sd["raw"] is None:
        return
    name = fld("f_self_deploys")
    if sd["value"] is None:
        f.add("DA1", "03", ui("ag_self_deploy_unknown", v1=sd['line'], name=name, v2=sd['raw']))
        return
    if sd["value"] != "yes":
        return
    if not sd["reason"]:
        f.add("DA1", "03", ui("ag_self_deploy_no_reason", v1=sd['line'], name=name))
    da = deploy_affected_field(plan_text)
    if da["value"] == "no":
        f.add("DA1", "03", ui("ag_self_deploy_affects", v1=sd['line'], name=name, v2=fld('f_deploy_affected'), v3=da['line']))


def check_deploy_trial_row(plan_text, conventions_path, f):
    """DA2 — `Telepítést érint: igen` mellett a gépi táblában a telepítés-kipróbáló sor:
    próba-cél mellett (`Próba-telepítés állapota: ready`, a mód `sandbox` / `local-cluster`)
    a `sandbox` kategóriájú sor (a próba-telepítés, a projekt hookja), minden más állapotnál
    a `package-smoke` sor (a telepítéshez hasonló helyi próba; a projekt-szintű tábla
    öröklött sora is elég)."""
    from doc_parsers import deploy_affected_field, parse_matrix
    info = _deploy_conventions(conventions_path)
    if not _deploy_gate_active(info) or not deploy_trial_on(plan_text):
        return
    cats = {(r.get("kategoria") or "").strip().strip("`").lower()
            for r in parse_matrix(plan_text, sec("machine_run_table"))}
    if info["trial_target"]:
        if "sandbox" not in cats:
            f.add("DA2", "03b", ui("ag_no_sandbox_row", v1=fld('f_deploy_affected'), v2=fld('f_trial_deploy_mode'), v3=info["trial_mode"], v4=sec('machine_run_table'), v5=st('phase_validate')))
        return
    try:
        conv_cats = {(r.get("kategoria") or "").strip().lower()
                     for r in parse_matrix(Path(conventions_path).read_text(encoding="utf-8"),
                                           sec("cv_test_execution"))}
    except (OSError, TypeError):
        conv_cats = set()
    if "package-smoke" not in cats | conv_cats:
        f.add("DA2", "03b", ui("ag_no_package_smoke", v1=fld('f_deploy_affected'), v2=fld('f_trial_deploy_status'), mode=info["trial_status"], v3=sec('machine_run_table')))


def check_smoke_config(plan_text, conventions_path, repo_root, f):
    """DA3 — próba-cél nélkül (a próba-telepítés állapota nem `ready`) és
    `Telepítést érint: igen` mellett a `package-smoke` a telepítéshez hasonló
    konfigurációval fut: a terv `Smoke-konfiguráció` mezője megnevezi a fájlt és a lefedett
    paramétereket, és a KF1 minden telepítéskor beadott sora a listán van; ahol a kulcs a
    fájlban szó szerint kereshető, a fájlban is."""
    from doc_parsers import deploy_affected_field, smoke_config_field
    info = _deploy_conventions(conventions_path)
    if not _deploy_gate_active(info) or not deploy_trial_on(plan_text):
        return
    if info["trial_target"]:
        return
    name = fld("f_smoke_config")
    rows = kf_deploy_source_rows(plan_text)
    field = smoke_config_field(plan_text)
    if field is None or not field["file"]:
        f.add("DA3", "03b", ui("ag_no_smoke_config", v1=fld('f_deploy_affected'), name=name)
              + (ui("ag_kf1_deploy_rows") + ", ".join(f"`{p}`" for p, _ in rows) + ")" if rows else ""))
        return
    listed = {p.strip().lower() for p in field["params"]}
    missing = [p for p, _ in rows if p.strip().lower() not in listed]
    if missing:
        f.add("DA3", "03b", ui("ag_smoke_param_missing", v1=field['line'], name=name) + ", ".join(f"`{p}`" for p in missing)
              + ui("ag_smoke_param_missing_tail"))
    path = Path(repo_root) / field["file"]
    if path.is_file():
        try:
            body = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            body = None
        if body is not None:
            absent = [p for p, _ in rows if p not in missing and _key_searchable(p) and not _key_in_text(p, body)]
            if absent:
                f.add("DA3", "03b", ui("ag_smoke_param_not_in_file", v1=field['file'], name=name)
                      + ", ".join(f"`{p}`" for p in absent))


def check_dev_deploy_validation(plan_text, conventions_path, repo_root, f, code_only=False):
    """DA4 — a dev deploy a validálásban: ha a ciklus a telepítést érinti (`Telepítést érint:
    igen`), a projekt `Dev deploy a validálásban: yes`, az útvonala illik a `PR submission`
    értékére, és a `Deploy állapota` `ready`, a terv (1) kimondja: `Dev deploy a validálásban:
    igen — <mely feltétel>`; (2) megnevezi a dev-környezet értékeinek helyét (`Dev-konfiguráció`),
    a KF1 minden, egy `config` feltételt kiváltó sorával (ahol a hely a repó fájlja, a kereshető
    kulcs a fájlban is); (3) a teszt-félben a gépi táblában (vagy a projekt-táblában) legalább
    egy `dev-test` fázisú sor áll. Nem `ready` deploy mellett a szabály nem él (a validálás
    kimondja a kihagyást)."""
    from doc_parsers import (deploy_affected_field, dev_config_field, dev_deploy_route_fits,
                             parse_matrix, plan_dev_deploy_field, pr_submission)
    info = _deploy_conventions(conventions_path)
    if not info or info["state"] != "ready":
        return
    cond = info["conditions"]
    if cond["dev_deploy"] != "yes" or not dev_deploy_route_fits(cond["route"], pr_submission(conventions_path)):
        return
    if not deploy_trial_on(plan_text):
        return
    name = fld("f_dev_deploy_validate")
    where = ui("ag_w_subsection", v1=sec('environment_coords'), v2=sec('plan_deployment'))
    field = plan_dev_deploy_field(plan_text)
    if field["value"] != "yes":
        state = ui("ag_c000") if field["value"] is None else ui("ag_w_no", v1=field['line'])
        f.add("DA4", "03", ui("ag_da4_field", v1=name, route=cond["route"], name=name, state=state,
                              v2=where[0].upper() + where[1:]))
    elif not field["reason"]:
        f.add("DA4", "03", ui("ag_da4_no_reason", v1=field['line'], name=name))
    rows = config_condition_rows(plan_text, cond["config"])
    dc_name = fld("f_dev_config")
    dc = dev_config_field(plan_text)
    if dc is None or not dc["file"]:
        f.add("DA4", "03", ui("ag_da4_no_dev_config", v1=name, name=dc_name)
              + (ui("ag_da4_rows") + ", ".join(f"`{p}`" for p, _c, _k in rows) + ")" if rows else ""))
    else:
        listed = {p.strip().lower() for p in dc["params"]}
        missing = [p for p, _c, _k in rows if p.strip().lower() not in listed]
        if missing:
            f.add("DA4", "03", ui("ag_da4_param_missing", v1=dc['line'], name=dc_name,
                                  params=", ".join(f"`{p}`" for p in missing)))
        path = Path(repo_root) / dc["file"]
        if path.is_file():
            try:
                body = path.read_text(encoding="utf-8", errors="replace")
            except OSError:
                body = None
            if body is not None:
                absent = [p for p, _c, _k in rows
                          if p not in missing and _key_searchable(p) and not _key_in_text(p, body)]
                if absent:
                    f.add("DA4", "03", ui("ag_da4_param_not_in_file", v1=dc['file'], name=dc_name,
                                          params=", ".join(f"`{p}`" for p in absent)))
    if code_only:
        return
    for row in parse_matrix(plan_text, sec("machine_run_table")):
        phases, ok, _legacy = _phase_set(row.get("fazis") or "")
        if ok and "dev-test" in phases:
            return
    try:
        conv_text = Path(conventions_path).read_text(encoding="utf-8")
    except (OSError, TypeError):
        conv_text = ""
    for row in parse_matrix(conv_text, sec("cv_test_execution")):
        phases, ok, _legacy = _phase_set(row.get("fazis") or "")
        if ok and "dev-test" in phases:
            return
    f.add("DA4", "03b", ui("ag_da4_no_dev_test_row", v1=name, v2=sec('machine_run_table'), v3=st('phase_dev_test')))


def _key_searchable(key):
    return bool(re.fullmatch(r"[A-Za-z0-9_.\-]+", key or ""))


def _key_in_text(key, text):
    """A kulcs szó szerint, vagy a pontozott alak utolsó tagja (YAML-fa), vagy env-alakban."""
    if key in text:
        return True
    env = re.sub(r"[.\-]", "_", key).upper()
    if env in text:
        return True
    last = key.split(".")[-1]
    return "." in key and re.search(r"(?m)^\s*" + re.escape(last) + r"\s*:", text) is not None


# ── HT1–HT3 — HTTPS mindenhol, a TLS-kapcsolatok és a tesztjeik ────────────────
HTTPS_URL_RE = re.compile(r"https://([^/\s`'\"|)>\]]+)", re.IGNORECASE)
TLS_ID_RE = re.compile(r"\bTLS-\d{2}\b")
TLS_POS_WORDS = ("pozitív", "pozitiv", "positive")
TLS_NEG_WORDS = ("negatív", "negativ", "negative")


def _https_policy(conventions_path):
    from doc_parsers import https_everywhere
    try:
        return https_everywhere(Path(conventions_path).read_text(encoding="utf-8"))
    except (OSError, TypeError):
        return {"value": None, "reason": "", "errors": []}


def _without_section(text, body):
    """A szöveg a megadott szakasz-törzs nélkül (a sorok száma marad) — a kivétel-lista
    saját `http://` címei nem találatok."""
    if not body:
        return text
    return text.replace(body, "\n" * body.count("\n"), 1)


# A reference line of a source point: `- <instance>: <title> — <URL>` (the `Sources — …` lists, and the same form
# anywhere) — a link to documentation, not an address of the system.
_REFERENCE_LINE_RE = re.compile(r"^\s*[-*] [^:\n]+:\s.*\s—\s<?https?://\S+>?\s*$")


def _without_references(text):
    """The plan without the bodies of the `Sources — …` subsections (both halves) and without the reference lines
    (`- <instance>: <title> — <URL>`), the number of lines kept — their links are not targets of the TLS / HTTP
    gates. Other free text (risks, reverse coverage) stays measured: a real service address counts there too."""
    from doc_parsers import section_line_ranges
    lines = (text or "").split("\n")
    prefix = sec("plan_code_sources").split(" — ")[0] + " — "
    for a, b in section_line_ranges(text, prefix):
        for i in range(a, min(b, len(lines))):  # the heading line (a) stays, the body goes
            lines[i] = ""
    return "\n".join("" if _REFERENCE_LINE_RE.match(line) else line for line in lines)


def check_http_everywhere(spec_text, plan_text, conventions_path, f):
    """HT1 — `HTTPS mindenhol: igen` mellett a terv minden `http://` címe (koordináták,
    KF1, `[P-…]`, a gépi tábla, a `TS-NN` hívásai és ```http blokkjai) `Must fix`, ha nem
    szerepel a terv két kivétel-listájának egyikén sem (a kód-terv `HTTP-kivételek`, a
    teszt-terv `HTTP-kivételek (teszt)` listája). A találat célfázisa a sor szakaszából jön:
    a `Tesztelési stratégia` és a `Teszt specifikáció` alatti sor a `03b`-é (a teszt-lista
    a javítás helye), minden más a `03`-é. A spec szintjén a séma nélküli `localhost:<port>`
    alak csak javaslat (a spec viselkedést ír, a séma a tervé)."""
    from doc_parsers import http_exception_bodies, http_exceptions, http_exempt, http_urls, \
        section_line_ranges
    policy = _https_policy(conventions_path)
    for err in policy["errors"]:
        f.add("HT1", "00", f"conventions.md: {err}")
    if policy["value"] != "yes":
        return
    exceptions = http_exceptions(plan_text)
    scan = _without_references(plan_text)
    for body in http_exception_bodies(plan_text):
        scan = _without_section(scan, body)
    test_ranges = (section_line_ranges(plan_text, sec("testing_strategy"))
                   + section_line_ranges(plan_text, sec("test_specification")))
    seen = set()
    for url, hostport, line in http_urls(scan):
        if http_exempt(hostport, exceptions) or (url, line) in seen:
            continue
        seen.add((url, line))
        test_side = any(a <= line <= b for a, b in test_ranges)
        f.add("HT1", "03b" if test_side else "03",
              ui("ag_http_url", line=line, url=url, v1=fld('f_https_everywhere'), v2=sec('plan_tls_connections'),
                 v3=sec('plan_http_exceptions_test' if test_side else 'plan_http_exceptions'), hostport=hostport))
    for no, line in enumerate((spec_text or "").splitlines(), 1):
        for m in re.finditer(r"(?<![/\w.:-])localhost:\d{2,5}\b", line):
            f.suggest("HT1", "02", ui("ag_spec_no_scheme", no=no, v1=m.group(0)))


def check_tls_connections(plan_text, conventions_path, f, plan_only=False):
    """HT2 — a `TLS-kapcsolatok` tábla: `HTTPS mindenhol: igen` mellett mindig kötelező
    (`nem` mellett, ha a tervben `https://` cím áll); minden `https://` cél (a koordináták és
    a gépi tábla) egy sor `Cél` cellájában; nincs üres cella; a `Telepítéskori forrás`
    cellában megnevezett KF1-paraméter `Dev deploy` cellája telepítéskor beadott forrást
    nevez. HT3 (a teszt-félben) — a tábla minden sorához pozitív és negatív `TS-NN`
    (`**TLS:** TLS-NN pozitív|negatív`)."""
    from doc_parsers import parse_ts_blocks, tls_connections
    policy = _https_policy(conventions_path)
    targets = {}
    for no, line in enumerate(_without_references(plan_text).splitlines(), 1):
        for m in HTTPS_URL_RE.finditer(line):
            targets.setdefault(m.group(1).lower(), no)
    if policy["value"] != "yes" and not targets:
        return
    header, rows, nums = tls_connections(plan_text)
    table = sec("plan_tls_connections")
    if not header:
        why = (ui("ag_w_project_yes", v1=fld('f_https_everywhere')) if policy["value"] == "yes"
               else ui("ag_c011", v1=', '.join(sorted(targets)[:4])))
        f.add("HT2", "03", ui("ag_tls_table_missing", table=table, v1=sec('environment_coords'), why=why))
        return
    col_target = next((h for h in header if h.lower().startswith(fld("f_tls_target").lower().split(" (")[0])), None)
    col_src = next((h for h in header if h.lower() == fld("f_tls_deploy_source").lower()), None)
    # a nem releváns cella lehet üres vagy `—` (a tábla marad, a cellák nem kötelezőek)
    listed = " ".join((r.get(col_target) or "") for r in rows).lower() if col_target else ""
    for target, no in sorted(targets.items(), key=lambda kv: kv[1]):
        host = target.split(":")[0]
        if target not in listed and host not in listed:
            f.add("HT2", "03", ui("ag_tls_target_missing", no=no, target=target, table=table))
    if col_src:
        kf = {p.lower(): c for p, c in kf_deploy_source_rows(plan_text)}
        header_kf, rows_kf = config_lifecycle_table(plan_text)
        params = {cells[0].replace("`", "").strip().lower() for cells in rows_kf if cells}
        for row, no in zip(rows, nums):
            for tok in re.findall(r"[A-Za-z0-9_][\w.\-]*", row.get(col_src) or ""):
                key = tok.strip().lower()
                if key in params and key not in kf:
                    f.add("HT2", "03", ui("ag_deploy_cell_conflict", no=no, table=table, tok=tok, v1=sec('config_lifecycle')))
    from doc_parsers import tls_not_exercisable
    col_local = next((h for h in header if h.lower() == fld("f_tls_local").lower()), None)
    skip = set()
    for row, no in zip(rows, nums):
        marked, why = tls_not_exercisable(" ".join(row.values()))
        if marked:
            skip.add(no)
            if not why:
                f.add("HT2", "03", ui("ag_tls_not_exercisable_no_reason", no=no, table=table))
        elif not plan_only and col_local and (row.get(col_local) or "").strip() in ("", "—", "-"):
            # a `Helyben` a helyi tanúsítvány receptje: hiánya azt jelzi, hogy a sort később nem lehet tesztelni
            f.suggest("HT3", "03", ui("ag_tls_local_missing", no=no, table=table, v1=fld("f_tls_local")))
    if not plan_only:
        return
    ids = []
    for row, no in zip(rows, nums):
        if no in skip:
            continue
        m = TLS_ID_RE.search(" ".join(row.values()))
        if m:
            ids.append(m.group(0))
        else:
            # azonosító nélküli sor kikerülné a pozitív/negatív pár ellenőrzését
            f.suggest("HT3", "03", ui("ag_tls_no_id", no=no, table=table, v1=fld('f_tls_ref')))
    refs = {}
    ref_re = re.compile(r"^\s*[-*]?\s*\*\*" + re.escape(fld("f_tls_ref")) + r":\*\*[ \t]*`?(TLS-\d{2})`?\s*(\S+)",
                        re.IGNORECASE)
    for b in parse_ts_blocks(plan_text):
        for line in b["lines"]:
            m = ref_re.match(line)
            if m:
                kind = m.group(2).strip("`.,").lower()
                kind = "pos" if kind in TLS_POS_WORDS else "neg" if kind in TLS_NEG_WORDS else None
                if kind:
                    refs.setdefault(m.group(1), set()).add(kind)
    for tid in ids:
        have = refs.get(tid, set())
        missing = [w for w, k in ((ui("ag_tls_positive"), "pos"), (ui("ag_tls_negative"), "neg")) if k not in have]
        if missing:
            f.suggest("HT3", "03b", ui("ag_tls_no_ts", table=table, tid=tid) + ui("ag_and").join(missing)
                  + ui("ag_tls_no_ts_tail", v1=fld('f_tls_ref'), tid=tid))


# ── KF2 — a konfigurációs kulcs hatása és az igazoló tesztje ─────────────────────
BOOL_RE = re.compile(r"(?<![\w])(true|false)(?![\w])", re.IGNORECASE)
TEST_REF_RE = re.compile(r"\b(?:TC|TS)-\d{2,}\b")


def check_config_effect(spec_text, plan_text, f, code_only=False):
    """KF2 — a `Konfiguráció-életút` tábla `Hatás` és `Igazoló teszt` oszlopa: üres cella,
    nem létező `TC-NN` / `TS-NN`, kapcsolónál (logikai alapérték vagy `true`/`false` a
    `Honnan jön` cellában) csak az egyik értékre írt hatás → Must fix. A régi, oszlopok
    nélküli tábla: a még jóvá nem hagyott tervnél Must fix, a jóváhagyottnál figyelmeztetés
    (a fejléc dönt — a migrációs őr mintája). A `--plan-code-only` módban az `Igazoló teszt`
    `→ 03b` jelölése elfogadott. Referenciát nevező spec mellett a `Kulcs-paritás` tábla."""
    header, rows = config_lifecycle_table(plan_text)
    blocking = _at_blocking(plan_text)
    report = f.add if blocking else f.suggest
    if header:
        low = [h.lower() for h in header]
        eff = next((i for i, h in enumerate(low) if h.startswith(fld("f_kf_effect").lower())), None)
        proof = next((i for i, h in enumerate(low) if h.startswith(fld("f_kf_proof_test").lower())), None)
        src = next((i for i, h in enumerate(low) if "honnan" in h or "source" in h or "comes from" in h), 1)
        if eff is None or proof is None:
            missing = [n for n, c in ((fld("f_kf_effect"), eff), (fld("f_kf_proof_test"), proof)) if c is None]
            report("KF2", "03", ui("ag_kf2_col_missing", v1=sec('config_lifecycle'))
                   + ", ".join(f"`{m}`" for m in missing) + ui("ag_kf2_col_missing_tail")
                   + ("" if blocking else ui("ag_plan_status_warning", v1=_plan_status(plan_text) or '?')))
        else:
            ids = set(TEST_REF_RE.findall(plan_text))
            for cells in rows:
                param = (cells[0] if cells else "").replace("`", "") or ui("ag_c032")
                effect = cells[eff] if eff < len(cells) else ""
                ptest = cells[proof] if proof < len(cells) else ""
                if not effect.strip() or effect.strip() in ("—", "-"):
                    f.add("KF2", "03", ui("ag_kf2_effect_empty", param=param, v1=fld('f_kf_effect')))
                source = cells[src] if src < len(cells) else ""
                if BOOL_RE.search(source) or BOOL_RE.search(effect):
                    vals = {m.lower() for m in BOOL_RE.findall(effect)}
                    if vals != {"true", "false"}:
                        f.add("KF2", "03", ui("ag_kf2_one_value", param=param, v1=fld('f_kf_effect')))
                pt = ptest.strip()
                if code_only and ("03b" in pt):
                    continue
                if not pt or pt in ("—", "-"):
                    f.add("KF2", "03b", ui("ag_kf2_test_empty", param=param, v1=fld('f_kf_proof_test')))
                    continue
                refs = TEST_REF_RE.findall(pt)
                bad = [r for r in refs if sum(1 for _ in re.finditer(re.escape(r), plan_text)) < 2]
                if not refs:
                    f.add("KF2", "03b", ui("ag_kf2_not_ref", param=param, v1=fld('f_kf_proof_test'), pt=pt))
                elif bad:
                    f.add("KF2", "03b", ui("ag_kf2_bad_test", param=param, v1=fld('f_kf_proof_test')) + ", ".join(f"`{b}`" for b in bad))
    m = re.search(r"^\s*[-*]?\s*\*\*" + re.escape(fld("f_reference_impl")) + r":\*\*[ \t]*(.*)$",
                  spec_text or "", re.MULTILINE | re.IGNORECASE)
    ref = m.group(1).strip().strip("`") if m else ""
    if ref and ref.lower() not in ("—", "-", "nincs", "none", "n/a") and not ref.startswith("<"):
        body = section_body(plan_text, sec("plan_key_parity"))
        table_rows = [l for l in (body or "").splitlines() if TABLE_ROW_RE.match(l.strip())
                      and not SEPARATOR_ROW_RE.match(l.strip())]
        if len(table_rows) < 2:
            f.add("KF2", "03", ui("ag_kf2_no_table", ref=ref, v1=sec('plan_key_parity')))
        else:
            for line in table_rows[1:]:
                cells = split_cells(TABLE_ROW_RE.match(line.strip()).group(1))
                if any(not c.strip() for c in cells):
                    f.add("KF2", "03", ui("ag_empty_cell", v1=sec('plan_key_parity'), v2=line.strip()[:80]))


KO1_PLACEHOLDER_RE = re.compile(
    r"<[^>\n]*(?:ide\s+j|TODO|todo|kitölt|megadni|érték|url|URL|jelszó|password)[^>\n]*>"
    r"|(?<![\w-])(?:TODO|TBD|FIXME|XXX)(?![\w-])"
    r"|(?<![\w-])(?:pl\.\s*)?<\.\.\.>"
)


def check_no_running_env(plan_text, f):
    """C6 (KO1) a `--plan-only` módban: a `nincs futó környezet ebben a ciklusban` sor csak akkor áll meg, ha a gépi
    tábla egyetlen sora sem fut címmel (nem lokális `Környezet`, vagy `http(s)://` cím a parancsban)."""
    from doc_parsers import no_running_env
    if not no_running_env(plan_text):
        return
    for row in table_rows(plan_text, sec("machine_run_table")):
        cat = row[0] if row else "?"
        env = row[7] if len(row) > 7 else ""
        cmd = row[3] if len(row) > 3 else ""
        if (env.strip() and not _env_is_local(env)) or re.search(r"https?://", cmd):
            f.add("C6", "03", ui("ag_ko1_no_env_but_running", cat=cat, v1=sec("environment_coords"),
                                 v2=st("no_running_env")))
            return


def check_env_coordinates(plan_text, f):
    """C6 (KO1) — a `Környezeti koordináták` szekció a plan önhordóságának
    alapja: itt él minden konkrét érték (URL, port, indító parancs, példa REST
    hívás, teszt-user + jelszó, paraméter). Két gépies hibája van: placeholder
    az érték helyén, és üres táblacella. Mindkettő azt jelenti, hogy a 04 és az
    `as-test-runner` egy hiányzó adattal fut neki — ezért blokkol."""
    body = section_body(plan_text, sec("environment_coords"))
    if not body.strip():
        return  # a szekció teljes hiányát az S1 jelezte
    for m in KO1_PLACEHOLDER_RE.finditer(body):
        f.add("C6", "03", ui("ag_ko1_placeholder", v1=m.group(0)))
    seen_separator = False
    for line in body.splitlines():
        if not TABLE_ROW_RE.match(line):
            seen_separator = False
            continue
        if SEPARATOR_ROW_RE.match(line):
            seen_separator = True
            continue
        if not seen_separator:
            continue  # fejlécsor
        cells = split_cells(TABLE_ROW_RE.match(line).group(1))
        if all(PLACEHOLDER_CELL_RE.match(c) or not c for c in cells):
            continue  # sablon-/példasor
        empty = [i for i, c in enumerate(cells) if not c]
        if empty:
            f.add("C6", "03", ui("ag_ko1_empty_cells", v1=cells[0] or ui("ag_c038"), v2=len(empty)))


def check_rollback_state(tasks_text, f):
    """C5 — task-határon átnyúló shell-változó. Ha az egyik task állítja be
    (`VAR=…`), egy másik pedig felhasználja (`$VAR`), akkor a második task
    MÁS shellben fut: a változó üres lesz, és a deploy/rollback parancs
    érvénytelenné válik. Ez a 6.f leggyakrabban átcsúszó esete — és tisztán
    gépies, mert a bizonyíték a két task-ID."""
    assigned, used = {}, {}
    for _, tid, line in task_lines(tasks_text):
        for var in SHELL_ASSIGN_RE.findall(line):
            assigned.setdefault(var, []).append(tid)
        for var in SHELL_USE_RE.findall(line):
            used.setdefault(var, []).append(tid)
    for var, use_tids in used.items():
        if var in SHELL_ENV_WHITELIST or var not in assigned:
            continue
        producers = set(assigned[var])
        for tid in dict.fromkeys(use_tids):
            if tid in producers:
                continue  # ugyanabban a taskban áll be és használódik — rendben
            f.add("C5", "04", ui("ag_task_var_other_shell", tid=tid, var=var, v1=', '.join(sorted(producers))))


def check_judgment_candidates(plan_text, tasks_text, f):
    """LELTÁR — a 6.b (szövegben ígért teszt) és 6.f (destruktív művelet)
    JELÖLTJEIT a szkript szedi össze, hogy az as-analyzer ne szekciókat olvasson
    át célpont keresése végett, hanem egy listát ítéljen meg."""
    promises = 0
    for lineno, line in enumerate(plan_text.splitlines(), start=1):
        if TEST_PROMISE_RE.search(line):
            promises += 1
            if promises <= INVENTORY_MAX:
                f.note("TEST_PROMISE", ui("ag_test_promise", lineno=lineno, v1=line.strip()[:110]))
    if promises > INVENTORY_MAX:
        f.note("TEST_PROMISE", ui("ag_more_hits_plan", v1=promises - INVENTORY_MAX))

    destructive = 0
    for doc, text in (("plan.md", plan_text), ("tasks.md", tasks_text)):
        for lineno, line in enumerate(text.splitlines(), start=1):
            if DESTRUCTIVE_RE.search(line):
                destructive += 1
                if destructive <= INVENTORY_MAX:
                    f.note("DESTRUCTIVE", ui("ag_destructive", doc=doc, lineno=lineno, v1=line.strip()[:110]))
    if destructive > INVENTORY_MAX:
        f.note("DESTRUCTIVE", ui("ag_more_hits", v1=destructive - INVENTORY_MAX))


# ── V1/V2 — csonkítás-mentesség: a spec kidolgozott artefaktumai (KX3) ────────
# A 03 leggyakoribb tartalmi hibája nem a hiányzó terv, hanem hogy a spec-ben
# MÁR kidolgozott artefaktumot (OpenAPI-leíró, teljes payload, hibamátrix,
# többlépéses teszt-forgatókönyv) az ágens „tervvé absztrahálja": összevonja a
# lépéseket, a payloadot mezőnév-listára cseréli, a leírót „a spec részletesen
# definiálja" mondattal helyettesíti. Ez adatvesztés — és mivel az `as-test-runner`
# a spec-et NEM olvassa, ami itt kimarad, az nem fut le.
#
# Gépiesíthető rész: a spec kód-blokkjainak tartalma megjelenik-e a plan-ben
# (V1), és a plan teszt-szekciója nem zsugorodott-e a specé alá (V2).

FENCE_RE = re.compile(r"^\s*```([A-Za-z0-9_+-]*)\s*$")
CONTRACT_LANGS = {
    "yaml", "yml", "json", "jsonc", "json5", "http", "sql", "ddl", "xml",
    "proto", "graphql", "avsc", "avro", "openapi", "toml", "ini", "env", "dotenv",
}
ALNUM_RUN_RE = re.compile(r"[A-Za-z0-9_]{4,}")
V1_MIN_COVERAGE = 0.6
V1_MAX_ANCHORS = 12
V2_MIN_RATIO = 0.9


def fenced_blocks(text):
    """(nyelv, a tartalmazó címsor, kezdő sorszám, sorok) négyesek a markdown
    kód-blokkjairól."""
    out, lines = [], text.splitlines()
    heading, i = "", 0
    while i < len(lines):
        m = HEADING_RE.match(lines[i])
        if m:
            heading = m.group(2).strip()
            i += 1
            continue
        f = FENCE_RE.match(lines[i])
        if not f:
            i += 1
            continue
        lang, start, body = f.group(1).lower(), i + 1, []
        i += 1
        while i < len(lines) and not FENCE_RE.match(lines[i]):
            body.append(lines[i])
            i += 1
        i += 1
        out.append((lang, heading, start, body))
    return out


def _is_contract_block(lang, body):
    """Szerződés-artefaktum-e a blokk? Csak ezeket kérjük szó szerint: a
    forráskód-részletek (ts/js/java) nem tartoznak ide, azok a 06 dolga."""
    if lang in CONTRACT_LANGS:
        return True
    joined = "\n".join(body)
    if lang in ("bash", "sh", "shell", "console") and "curl" in joined:
        return True
    if not lang:  # jelöletlen blokk: JSON/YAML-szerű?
        if re.search(r'^\s*[{\[]', joined) or re.search(r'^\s*[\w"-]+\s*:\s+\S', joined, re.MULTILINE):
            return True
    return False


def _anchors(body):
    """A blokk jellegzetes sorai, amelyek a plan-ben KERESHETŐK. Rövid,
    szerkezeti sorokat (`{`, `}`, `---`) kihagyunk: azok mindenhol előfordulnak."""
    seen, out = set(), []
    for line in body:
        s = " ".join(line.split())
        if len(s) < 12 or not ALNUM_RUN_RE.search(s):
            continue
        if s in seen:
            continue
        seen.add(s)
        out.append(s)
    return out


def check_spec_artifact_transfer(spec_text, plan_text, f):
    """V1 (KX3) — a spec szerződés-artefaktumai szó szerint átkerültek-e."""
    plan_norm = " ".join(plan_text.split())
    for lang, heading, lineno, body in fenced_blocks(spec_text):
        if "out of scope" in heading.lower():
            continue  # a specben szándékosan kívül hagyott példa
        if not _is_contract_block(lang, body):
            continue
        anchors = _anchors(body)
        if len(anchors) < 3:
            continue  # túl rövid blokk: nincs mit mérni
        sample = anchors[:V1_MAX_ANCHORS]
        missing = [a for a in sample if " ".join(a.split()) not in plan_norm]
        found = len(sample) - len(missing)
        if found / len(sample) >= V1_MIN_COVERAGE:
            if missing:
                f.note("ARTIFACT_TRANSFER", ui("ag_artifact_transfer", lineno=lineno, heading=heading, v1=lang or ui("ag_c042"), found=found, v2=len(sample), v3=missing[0][:70]))
            continue
        preview = "; ".join(m[:60] for m in missing[:3])
        f.add("V1", "03", ui("ag_kx3_block", lineno=lineno, heading=heading, v1=lang or ui("ag_c033"), v2=len(sample), found=found, preview=preview))


def _content_line_count(text):
    """Érdemi sorok száma: üres sor, vízszintes vonal és tábla-szeparátor nélkül."""
    n = 0
    for line in text.splitlines():
        s = line.strip()
        if not s or set(s) <= set("-|: ") or s.startswith("<!--"):
            continue
        n += 1
    return n


def check_test_section_volume(spec_text, plan_text, f):
    """V2 (KX3) — a plan teszt-szekciója nem lehet kisebb a specénél. A plan
    ugyanazt a tartalmat kapja meg, PLUSZ a végrehajtási részleteket (parancs,
    fixture, környezet-felkészítés), tehát a zsugorodás gyakorlatilag mindig
    összevonást vagy elhagyást jelent."""
    spec_tests = section_body(spec_text, sec("test_specification"))
    if not spec_tests.strip():
        return
    plan_tests = (section_body(plan_text, sec("testing_strategy")) + "\n"
                  + section_body(plan_text, sec("test_specification")))
    s, pl = _content_line_count(spec_tests), _content_line_count(plan_tests)
    if s < 5:
        return  # túl kicsi minta
    if pl < s * V2_MIN_RATIO:
        f.add("V2", "03", ui("ag_kx3_shrunk", pl=pl, s=s))
    else:
        f.note("TEST_EXTENT", ui("ag_test_scope_ok", s=s, pl=pl))


# ── T1–T6 — teszt-forgatókönyvek a planben (TS1–TS6) ─────────────────────────
# Miért kell: a `plan.md` ÖNHORDÓ (TC1/a) — az `as-test-runner` és az `as-manual-test-plan`
# is kizárólag ebből dolgozik. A `Tesztelési stratégia` szövege viszont hagyta, hogy
# a fázis „nagy vonalakban" vegye át a spec teszteseteit: típus + érintett fájl, de
# lépés, hívás és elvárt eredmény nélkül. A V2 ezt nem fogta meg, mert AGGREGÁLT
# sorszámot mér — a gépi tábla és a bootstrapping hosszától az egyes esetek még
# lehettek egymondatosak. A `TS-NN` blokk ugyanaz a forma, amit a kézi tesztterv
# `TG-NN` csoportjai használnak: onnantól az `as-manual-test-plan` tényleg ÖSSZESZEREL.

# A hatókör-címke (`[local]`/`[remote]`, EV8) OPCIONÁLIS a regexben, mert a régi,
# lezárt ciklusok planjei nem hordozzák — a meglétét az `EV8` méri, nem a parse.
# A címke NYELVFÜGGETLEN literál: a kör REST-napló-mappájára joinol
# (`rest-logs/<local|remote>/<teszt>/`), és a mappanevek a keretben mindig angolul
# állnak. A kis/nagybetű-tűrés CSAK a címkére szól (`(?i:…)`), a `TS-` prefixre NEM:
# egy `ts-01` fejléc azonosítója a megállapítás-szövegekbe és a TS6 számozásba is
# beszivárogna.
# A fejléc DoD-hivatkozásai zárójelben: `#### TS-03 — Acme login  (DoD-02, DoD-05)`
TS_CONCRETE_RE = re.compile(r"`[^`]+`|\d")
# A `Mit tesztelünk` sor tartalmi padlója (TD7): ennél rövidebb nem állítás.
TS_PURPOSE_MIN_CHARS = 45


def check_test_scenarios(spec_text, plan_text, f):
    """T1–T6 (TS1–TS6) — a plan teszt-forgatókönyvei végrehajtható részletességűek-e."""
    spec_tests = section_body(spec_text, sec("test_specification"))
    relevant = _content_line_count(spec_tests) >= 5
    blocks = parse_ts_blocks(plan_text)

    if not blocks:
        if relevant:
            f.add("TS1", "03", ui("ag_ts1_none", v1=sec('testing_strategy'), v2=sec('plan_test_scenarios')))
        return

    # T6 — azonosítók
    nums = [b["num"] for b in blocks]
    dup = sorted({n for n in nums if nums.count(n) > 1})
    if dup:
        f.add("TS6", "03", ui("ag_ts_dup", v1=', '.join(f'TS-{n:02d}' for n in dup)))
    missing = [n for n in range(1, max(nums) + 1) if n not in nums]
    if missing:
        f.add("TS6", "03", ui("ag_ts_gap", v1=', '.join(f'TS-{n:02d}' for n in missing)))

    from doc_parsers import dod_outside_cycle
    outside = {k.split("-", 1)[1] for k in dod_outside_cycle(spec_text)}
    known_dods = set(dod_ids(spec_text))
    covered = set(outside)            # a „cikluson kívül” pont nem kér forgatókönyvet

    for b in blocks:
        body = "\n".join(b["lines"])
        # T5 — a fejléc DoD-hivatkozásai
        refs = set(DOD_RE.findall(b["cim"]))
        if not refs:
            f.add("TS5", "03", ui("ag_ts5_no_dod", v1=b['id']))
        for r in refs:
            if known_dods and r not in known_dods:
                f.add("TS5", "03", ui("ag_ts5_bad_dod", v1=b['id'], r=r))
        covered |= refs

        # T2 — kötelező mezők
        for field_key in ("f_what_we_test", "f_prerequisite", "f_cleanup"):
            if f"**{fld(field_key)}:**" not in body:
                f.add("TS2", "03", ui("ag_ts2_line_missing", v1=b['id'], v2=fld(field_key)))

        # T2/TD7 — a `Mit tesztelünk` sor NEM lehet a cím megismétlése: a
        # forgatókönyv célja állításként áll ott, különben egy bukott tesztről
        # nem eldönthető, hogy a kód romlott el vagy a teszt rossz.
        purpose = ""
        for line in b["lines"]:
            m = re.match(r"^\s*\*\*" + re.escape(fld("f_what_we_test")) + r":?\*\*:?\s*(.*)$", line)
            if m:
                purpose = m.group(1).strip()
                break
        if purpose:
            if len(purpose) < TS_PURPOSE_MIN_CHARS or _normalize_label(purpose) == _normalize_label(b["cim"]):
                f.add("TS2", "03", ui("ag_td7_fragment", v1=b['id'], v2=fld('f_what_we_test'), v3=purpose[:50]))

        # T4 — placeholder
        for m in KO1_PLACEHOLDER_RE.finditer(body):
            f.add("TS4", "03", ui("ag_ts4_placeholder", v1=b['id'], v2=m.group(0)))

        # T2/T3 — lépés-tábla
        rows = _ts_step_rows(b["lines"])
        if not rows:
            f.add("TS2", "03", ui("ag_ts2_no_steps", v1=b['id']))
            continue
        for row in rows:
            if len(row) < 4:
                f.add("TS2", "03", ui("ag_ts2_cols", v1=b['id'], v2=row[0] if row else '?', v3=len(row)))
                continue
            step, call, expect = row[1], row[2], row[3]
            if not call:
                f.add("TS3", "03", ui("ag_ts3_no_call", v1=b['id'], v2=row[0], v3=step[:40]))
            if not expect:
                f.add("TS3", "03", ui("ag_ts3_no_expected", v1=b['id'], v2=row[0], v3=step[:40]))
            elif not TS_CONCRETE_RE.search(expect):
                f.add("TS3", "03", ui("ag_ts3_not_concrete", v1=b['id'], v2=row[0], v3=expect[:60]))

    # T5 — a másik irány
    for d in sorted(known_dods - covered):
        f.add("TS5", "03", ui("ag_ts5_uncovered", d=d))

    steps = sum(len(_ts_step_rows(b["lines"])) for b in blocks)
    valid = covered & known_dods if known_dods else covered
    f.note("TEST_SCENARIO", ui("ag_ts_summary", v1=len(blocks), steps=steps, v2=len(valid), v3=len(known_dods) or '?'))


# ── WY1 — a tervezett módosítás CÉLJA ────────────────────────────────────────
# Miért kell: a `Tervezett módosítások` eddig azt írta le, MI változik. Hogy MIT
# akarunk elérni és MIÉRT, az csak a spec-ben állt — az implementáló, a reviewer
# és a 07 hurok fixere viszont a plan-ből dolgozik. Cél nélkül egy eltérő, de
# helyes megoldásról nem eldönthető, hogy jó-e, és nem eldönthető, mikor van kész
# a változtatás. A cél a spec-ből KÖVETKEZIK (a SC1 tükre): ugyanaz a `DoD-NN`,
# ami ehhez a `[P-…]`-hoz a `Fordított lefedettség` táblában áll.

WY1_MIN_CHARS = 60
# Egy `**Címke:**` alakú mezősor (listajel is állhat előtte).
BOLD_LABEL_RE = re.compile(r"^\s*[-*+]?\s*\*\*\s*([^*]+?)\s*:?\s*\*\*:?\s*(.*)$", re.MULTILINE)


def _pid_sections(plan_text, section_key):
    """Az adott szekció `[P-…]` azonosítót viselő alszekciói → [(id, cím, törzs)]."""
    body = section_body(plan_text, sec(section_key))
    out, cur = [], None
    for line in body.splitlines():
        m = HEADING_RE.match(line)
        if m:
            pid = PLAN_ID_TOKEN_RE.search(m.group(2))
            cur = {"id": pid.group(1), "cim": m.group(2), "lines": []} if pid else None
            if cur:
                out.append(cur)
            continue
        if cur is not None:
            cur["lines"].append(line)
    return out


def check_planned_change_purpose(plan_text, f):
    """WY1 — minden `[P-…]` bejegyzés megmondja, mit akarunk elérni és miért."""
    body = section_body(plan_text, sec("planned_changes"))
    if not body.strip():
        f.add("WY1", "03", ui("ag_wy1_section_missing", v1=sec('planned_changes')))
        return
    entries = _pid_sections(plan_text, "planned_changes")
    if not entries:
        f.add("WY1", "03", ui("ag_wy1_no_pid", v1=sec('planned_changes')))
        return
    # A mezőnevet SZAVANKÉNT illesztjük, nem szó szerint: a valós planekben a
    # címke gyakran díszített („Cél és üzleti indoklás (miért csináljuk)"), és
    # emiatt egy szó szerinti egyezés hamis hiányt jelentene.
    want = [w for w in re.findall(r"\w+", fld("f_purpose").lower(), re.UNICODE) if len(w) >= 3]
    for e in entries:
        found = None
        for i, line in enumerate(e["lines"]):
            m = BOLD_LABEL_RE.match(line)
            if m and all(w in m.group(1).lower() for w in want):
                rest = m.group(2).strip()
                # A mező tartalma a következő sorokban is folytatódhat (behúzott bekezdés).
                for nxt in e["lines"][i + 1:]:
                    if not nxt.strip() or HEADING_RE.match(nxt) or re.match(r"^\s*[-*+]?\s*\*\*", nxt):
                        break
                    rest += " " + nxt.strip()
                found = rest
                break
        if found is None:
            f.add("WY1", "03", ui("ag_wy1_line_missing", v1=e['id'], v2=fld('f_purpose')))
        elif len(found) < WY1_MIN_CHARS:
            f.add("WY1", "03", ui("ag_wy1_fragment", v1=e['id'], v2=fld('f_purpose'), v3=found[:50]))


# ── AT1 / AT2 — a projekt architektúrája a tervben ───────────────────────────
# Miért kell: egy éles ciklusban a `conventions.md` háromrétegű architektúrát és
# nem-blokkoló feldolgozási modellt írt elő, a terv pedig egy szót sem írt róla —
# a rétegek csak a csomagnevekből látszottak. A hallgatás nem ütközés, ezért az
# elemzés sem fogta meg. AT1: a `### Architektúra a ciklusban` alszakasz MINDIG
# kötelező (előírás nélkül a kimondott „nincs előírt architektúra” mondattal);
# AT2: rétegtábla mellett minden `[P-…]` bejegyzés `Réteg:` mezője a tábla egy
# rétegneve (vesszővel több is) vagy `—`. A hívási irány és az alszakasz tartalma
# NEM gépi — az az `as-analyzer` dolga.
#
# Átmenet: a már jóváhagyott terv nem bukhat el a keret frissítése miatt — a
# terv státusza dönt. `Piszkozat` / `Nyitott kérdések vannak` (a 03a lezáró
# kapuja a státusz-váltás előtt fut) → FAIL; minden más státusz → figyelmeztetés.

AT_BLOCKING_STATUSES = ("draft", "open_questions")
AT_NONE_VALUES = {"—", "-", "–"}


def _plan_status(plan_text):
    head = "\n".join(plan_text.splitlines()[:20])
    m = re.search(r"\*\*" + re.escape(fld("f_status")) + r":\*\*[ \t]*(.+)", head)
    return m.group(1).strip().strip("`").strip() if m else ""


def _at_blocking(plan_text):
    status = _plan_status(plan_text).lower()
    return any(st(k).lower() in status for k in AT_BLOCKING_STATUSES)


def _heading_body(text, title, level=None):
    """A PONTOSAN `title` című címsor törzse, vagy None, ha nincs ilyen címsor.
    (A `section_body` részszöveggel illeszt — itt a `## Architektúra` nem
    akadhat egy `Architektúra / …` kezdetű címre.)"""
    lines = text.splitlines()
    start = lvl = None
    in_fence = False
    for i, line in enumerate(lines):
        if re.match(r"^\s*(```|~~~)", line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = HEADING_RE.match(line)
        if not m:
            continue
        if start is None:
            name = re.sub(r"\s*\(.*\)\s*$", "", m.group(2)).strip()
            if name == title and (level is None or len(m.group(1)) == level):
                start, lvl = i + 1, len(m.group(1))
            continue
        if len(m.group(1)) <= lvl:
            return "\n".join(lines[start:i])
    return None if start is None else "\n".join(lines[start:])


def _is_placeholder(value):
    v = value.strip().strip("`").strip()
    return not v or v.startswith("_") or v in AT_NONE_VALUES


def conventions_architecture(conventions_path):
    """A `conventions.md` `## Architektúra` szakasza →
    {"present", "layers" (halmaz), "model" (van-e előírt feldolgozási modell)}.
    Hiányzó fájl / szakasz, vagy `nincs előírás` → present=False."""
    out = {"present": False, "layers": set(), "model": False}
    if not conventions_path or not Path(conventions_path).is_file():
        return out
    body = _heading_body(Path(conventions_path).read_text(encoding="utf-8"),
                         sec("cv_architecture"), level=2)
    if body is None:
        return out
    none_value = st("arch_none").lower()
    rows = [r for r in body.splitlines() if TABLE_ROW_RE.match(r)]
    header = None
    for row in rows:
        if SEPARATOR_ROW_RE.match(row):
            continue
        cells = [c.strip() for c in split_cells(row.strip().strip("|"))]
        if header is None:
            header = cells
            continue
        if header and fld("f_layer").lower() in header[0].lower() and cells:
            name = cells[0].strip("`").strip()
            if not _is_placeholder(name) and name.lower() != none_value:
                out["layers"].add(name)
    m = re.search(r"\*\*" + re.escape(fld("f_arch_processing_model")) + r":?\*\*:?\s*(.*)", body)
    if m:
        value = m.group(1).strip()
        out["model"] = not _is_placeholder(value) and none_value not in value.lower()
    out["present"] = bool(out["layers"]) or out["model"]
    return out


def _layer_values(lines):
    """A `[P-…]` bejegyzés `Réteg:` mezőjének értékei, vagy None, ha nincs mező."""
    label = fld("f_layer").lower()
    for line in lines:
        m = BOLD_LABEL_RE.match(line)
        if m and m.group(1).strip().lower() == label:
            raw = m.group(2)
        else:
            m = re.match(r"^\s*[-*+]?\s*" + re.escape(fld("f_layer")) + r"\s*:\s*(.*)$", line, re.I)
            if not m:
                continue
            raw = m.group(1)
        return [v.strip().strip("`").strip() for v in raw.split(",") if v.strip()]
    return None


def check_architecture(plan_text, conventions_path, f):
    """AT1 — a `### Architektúra a ciklusban` alszakasz; AT2 — a `Réteg:` mező."""
    blocking = _at_blocking(plan_text)
    report = f.add if blocking else f.suggest
    tail = ("" if blocking else
            ui("ag_c001", v1=_plan_status(plan_text) or '?'))
    arch = conventions_architecture(conventions_path)
    sub = _heading_body(plan_text, sec("architecture_in_cycle"))
    title = f"### {sec('architecture_in_cycle')}"
    if sub is None or not sub.strip():
        what = ui("ag_c012") if sub is None else ui("ag_c013")
        report("AT1", "03", ui("ag_arch_missing", what=what, title=title, v1=sec('goal_and_approach')) + (
                   ui("ag_arch_layers") if arch["present"] else
                   ui("ag_arch_sentence", v1=st('arch_not_prescribed'))) + tail)
    elif not arch["present"] and st("arch_not_prescribed").lower() not in sub.lower():
        report("AT1", "03", ui("ag_arch_sentence_missing", title=title, v1=st('arch_not_prescribed'), v2=sec('cv_architecture')) + tail)
    if not arch["layers"]:
        return
    allowed = ", ".join(f"`{x}`" for x in sorted(arch["layers"]))
    for e in _pid_sections(plan_text, "planned_changes"):
        values = _layer_values(e["lines"])
        if values is None:
            report("AT2", "03", ui("ag_layer_missing", v1=e['id'], v2=fld('f_layer'), v3=sec('cv_architecture'), allowed=allowed) + tail)
            continue
        unknown = [v for v in values if v not in arch["layers"] and v not in AT_NONE_VALUES]
        if not values or unknown:
            bad = ", ".join(f"`{v}`" for v in unknown) or ui("ag_c025")
            report("AT2", "03", ui("ag_layer_unknown", v1=e['id'], v2=fld('f_layer'), bad=bad, v3=sec('cv_architecture'), allowed=allowed) + tail)


# ── DT1 / DT2 — döntés-tábla a `Kockázatok és döntési pontok` alatt ──────────
# Miért kell: a terv indokolatlan bonyolítását (új réteg, absztrakció, függőség,
# az architektúrától eltérő hívás) semmi nem kérdezte — a minőségkapu csak az
# eldöntetlen alternatívát tiltotta. A tábla minden ilyen `[P-…]`-hoz kimondja az
# elvetett, egyszerűbb alternatívát és azt, miért nem elég; ha nincs ilyen, egy
# kimondott „nincs” sor áll benne. A gép csak a MEGLÉTET méri (DT1: a tábla
# megvan, a fejléce a négy oszlop, legalább egy sora van; DT2: új függőség mellett
# nem csak a „nincs” sor áll benne); a tartalmát az `as-analyzer` ítéli meg.
# Átmenet: ugyanaz, mint az AT1-nél — a már jóváhagyott terv csak figyelmeztet.

DT_FIELDS = ("f_dt_decision", "f_dt_choice", "f_dt_simpler", "f_dt_why_not")


def _dt_norm(cell):
    return cell.strip().strip("`*_").strip().rstrip(".").strip().lower()


def _new_dependencies_none(plan_text):
    """Igaz, ha a `Új függőségek` szakasz nem sorol új függőséget (hiányzik, csak
    sablon-szöveg áll benne, vagy kimondja: nincs)."""
    body = _heading_body(plan_text, sec("new_dependencies"), level=2)
    if body is None:
        return True
    lines = [l.strip() for l in body.splitlines()
             if l.strip() and not l.strip().startswith("_")]
    if not lines:
        return True
    text = _dt_norm(" ".join(lines))
    nones = {_dt_norm(st("no_new_dependency")), _dt_norm(st("none_marker")),
             _dt_norm(st("dt_none"))} | {_dt_norm(v) for v in AT_NONE_VALUES}
    return text in nones or _dt_norm(st("no_new_dependency")) in text


def check_decision_table(plan_text, f):
    """DT1 — a döntés-tábla megléte és alakja; DT2 — új függőség mellett nem csak „nincs”."""
    blocking = _at_blocking(plan_text)
    report = f.add if blocking else f.suggest
    tail = ("" if blocking else
            ui("ag_c001", v1=_plan_status(plan_text) or '?'))
    title = f"### {sec('decision_table')}"
    cols = " | ".join(fld(k) for k in DT_FIELDS)
    none = st("dt_none")
    body = _heading_body(plan_text, sec("decision_table"), level=3)
    rows = [r.strip() for r in (body or "").splitlines() if TABLE_ROW_RE.match(r)]
    if body is None or not rows:
        what = ui("ag_c012") if body is None else ui("ag_c013")
        report("DT1", "03", ui("ag_dt_missing", what=what, title=title, v1=sec('risks_and_decisions'),
                               cols=cols, none=none) + tail)
        return
    header, data = None, []
    for row in rows:
        if SEPARATOR_ROW_RE.match(row):
            continue
        cells = [c.strip() for c in split_cells(row.strip("|"))]
        if header is None:
            header = cells
            continue
        if any(_dt_norm(c) for c in cells):
            data.append(cells)
    expected = [_dt_norm(fld(k)) for k in DT_FIELDS]
    if [_dt_norm(c) for c in (header or [])][:4] != expected:
        report("DT1", "03", ui("ag_dt_header", title=title, cols=cols) + tail)
        return
    if not data:
        report("DT1", "03", ui("ag_dt_empty", title=title, none=none) + tail)
        return
    real = [c for c in data if _dt_norm(c[0]) != _dt_norm(none)]
    if not real and not _new_dependencies_none(plan_text):
        report("DT2", "03", ui("ag_dt_only_none", title=title, none=none, v1=sec('new_dependencies')) + tail)

# ── TS7 — spec-teszteset → `TS-NN` (a szerkezet-másolás ellen) ───────────────
# Miért kell: egy éles ciklusban a plan a spec teszt-szekciójának SAJÁT
# címsor-szerkezetét hozta át (`Teszteset 0..7`, „REST szekvencia", „Verifikáció"
# felsorolással), a `Teszt-forgatókönyvek` szekció pedig létre sem jött. A TS1
# ezt megfogja — de csak akkor, ha egyetlen `TS-NN` sincs. Ha a fázis ír néhány
# `TS-NN` blokkot ÉS mellette megtartja a spec szövegét, a lefedettségi rés
# láthatatlan marad: a `Spec-lefedettség` tábla `TC-…` azonosítókra mutat, amik
# csak tábla-sorok, nem végrehajtható forgatókönyvek.

TS_REF_RE = re.compile(r"\bTS-(\d+)\b")
from doc_parsers import TI_ID_RE  # noqa: E402
# Indoklás, ami miatt egy spec-esethez nem tartozik forgatókönyv (hu + en).
TS7_EXEMPT_WORDS = (
    "nem tesztelhető", "nem automatizálható", "nem automatizalhato", "manuális", "manualis",
    "kézi", "kezi", "not testable", "cannot be tested", "cannot be automated",
    "not automatable", "manual", "n/a",
)


def check_spec_coverage_scenarios(plan_text, f):
    """TS7 — a `Spec-lefedettség` tábla minden sora megnevez egy `TS-NN`-t."""
    blocks = parse_ts_blocks(plan_text)
    if not blocks:
        return  # a TS1 már megállapította, hogy egyetlen forgatókönyv sincs
    known = {b["num"] for b in blocks}
    rows = table_rows(plan_text, sec("spec_coverage"))
    for row in rows:
        if len(row) < 2:
            continue
        source, cell = row[0], row[1]
        refs = [int(n) for n in TS_REF_RE.findall(cell)]
        if refs:
            for n in refs:
                if n not in known:
                    f.add("TS7", "03", ui("ag_ts7_bad_ref", v1=sec('spec_coverage'), v2=source[:50], n=n))
            continue
        if TI_ID_RE.search(cell):
            continue  # egy meglévő leltár-tétel bizonyítja (a létezését a TR1 méri)
        low = cell.lower()
        if any(w in low for w in TS7_EXEMPT_WORDS):
            f.note("TEST_COVERAGE", ui("ag_no_ts_reason", v1=source[:50], v2=cell[:60]))
            continue
        f.add("TS7", "03", ui("ag_ts7_no_ts", v1=sec('spec_coverage'), v2=source[:50], v3=sec('plan_test_scenarios')))


# ── TA1 — teszt-artefaktum adatlap ──────────────────────────────────────────
# Miért kell: a tesztfájl megtervezése nem ér véget a tesztesetek felsorolásával.
# Ha nincs kimondva, milyen kerettel készül, milyen PARANCCSAL futtatható
# önmagában, milyen fixture/mock/tesztadat kell hozzá (és hogy az új fájlként
# szerepel-e a Tervezett módosításokban), és melyik teszt-függvény melyik esetet
# fedi, akkor az implementáló találgat: a `[CHECK]` task más állományt futtat,
# mint a terv, vagy a teszt egyedül nem futtatható.

TA1_HEADING_RE = re.compile(r"^#{3,5}\s+.*?`([^`]+\.[A-Za-z0-9]{1,6})`")
TA1_TEST_SECTIONS = ("unit_tests", "integration_tests", "e2e_tests")
TA1_FIELDS = ("f_what_it_checks", "f_test_run", "f_test_fixtures", "f_test_cases")


def _check_tc_table_header(block, f):
    """TD7 — a teszteset-tábla fejlécében ott a `Mit ellenőriz` oszlop."""
    label = fld("f_what_it_checks").lower()
    for line in block["lines"]:
        m = TABLE_ROW_RE.match(line)
        if not m or SEPARATOR_ROW_RE.match(line):
            continue
        cells = [c.lower() for c in split_cells(m.group(1))]
        if not any("tc-id" in c for c in cells):
            continue  # nem teszteset-tábla fejléce
        if not any(label in c for c in cells):
            f.add("TA1", "03", ui("ag_td7_col_missing", v1=block['path'], v2=fld('f_what_it_checks')))
        return


def check_test_artifact_datasheet(plan_text, f):
    """TA1 — minden tesztfájl-fejléc alatt ott az adatlap három sora."""
    for key in TA1_TEST_SECTIONS:
        body = section_body(plan_text, sec(key))
        if not body.strip():
            continue
        cur, blocks = None, []
        for line in body.splitlines():
            m = TA1_HEADING_RE.match(line)
            if m:
                cur = {"path": m.group(1), "lines": []}
                blocks.append(cur)
                continue
            if HEADING_RE.match(line):
                cur = None
                continue
            if cur is not None:
                cur["lines"].append(line)
        for b in blocks:
            text = "\n".join(b["lines"])
            labels = [m.group(1).lower() for m in BOLD_LABEL_RE.finditer(text)]
            missing = []
            for k in TA1_FIELDS:
                want_k = [w for w in re.findall(r"\w+", fld(k).lower(), re.UNICODE) if len(w) >= 3]
                if not any(all(w in lab for w in want_k) for lab in labels):
                    missing.append(fld(k))
            _check_tc_table_header(b, f)
            if missing:
                f.add("TA1", "03", ui("ag_ta1_missing", v1=b['path'])
                      + ", ".join(f"`**{name}:**`" for name in missing)
                      + ui("ag_ta1_missing_tail", v1=sec('planned_changes')))


# ── TR1–TR4 — a meglévő teszt újrahasznosítása (a teszt-leltár `TI-…` tételei) ──
# Miért kell: a terv eddig csak „kérte", hogy ne írjon elő újra egy már létező tesztet — mező és mérés
# nélkül. Egy meglévő teszt így új `TS`/`TC`-ként jelent meg, a regressziós kör fájl-listája nem kötődött
# a leltárhoz, és egy újrahasznált teszt eredménye nem a projektszintű `TI-…` történetéhez került.
# A `docs-generated/test-inventory/` megléte esetén a terv a meglévő tesztet `TI-…`-nel nevezi meg.

def check_test_reuse(plan_text, repo_root, f, conventions_path=None):
    """TR1 — a terv `TI-…` hivatkozásai léteznek a leltárban, és nem `retired`.
    TR2 — egy teszt-szakasz fájl-blokkja, amelynek fájlja már a leltárban van, megnevezi a `TI-…`-t.
    TR3 — a `Regressziós hatás` sora, amelynek fájlja a leltárban van, megnevezi a `TI-…`-t.
    TR4 — a hivatkozott `TI-…` kategóriáját a gépi tábla `validate` fázisa futtatja (a kézi, minta nélküli
    kategória kivétel: azt kézzel hajtják végre, nem a validálás)."""
    from doc_parsers import (TI_NUM_RE, INVENTORY_PATH, inventory_index, manual_categories, parse_matrix,
                             plan_ti_refs, read_inventory)
    refs = plan_ti_refs(plan_text)
    items = read_inventory(repo_root)
    if items is None:
        if refs:
            f.add("TR1", "03b", ui("ag_tr1_no_inventory", ids=", ".join(sorted(refs)), path=INVENTORY_PATH))
        return
    by_id = {it["id"]: it for it in items}
    for ti in sorted(refs):
        it = by_id.get(ti)
        if it is None:
            f.add("TR1", "03b", ui("ag_tr1_unknown", ti=ti, path=INVENTORY_PATH))
        elif it.get("retired"):
            f.add("TR1", "03b", ui("ag_tr1_retired", ti=ti, path=INVENTORY_PATH, v1=st("retired")))
    index = inventory_index(items, repo_root)
    if not index:
        return

    def owners(text):
        hits = {}
        for path, tis in index.items():
            if re.search(r"(?<![\w./-])" + re.escape(path) + r"(?![\w/-])", text):
                hits[path] = tis
        return hits

    for key in TA1_TEST_SECTIONS:
        body = section_body(plan_text, sec(key))
        cur, blocks = None, []
        for line in body.splitlines():
            m = TA1_HEADING_RE.match(line)
            if m:
                cur = {"path": m.group(1).lstrip("./"), "lines": [line]}
                blocks.append(cur)
                continue
            if HEADING_RE.match(line):
                cur = None
                continue
            if cur is not None:
                cur["lines"].append(line)
        for b in blocks:
            tis = index.get(b["path"])
            if not tis:
                continue
            named = set(TI_NUM_RE.findall("\n".join(b["lines"])))
            if not named & set(tis):
                f.add("TR2", "03b", ui("ag_tr2_unnamed", path=b["path"], ids=", ".join(tis), v1=sec(key)))
    for row in table_rows(plan_text, sec("regression_impact")):
        text = " | ".join(row)
        named = set(TI_NUM_RE.findall(text))
        for path, tis in owners(text).items():
            if not named & set(tis):
                f.add("TR3", "03b", ui("ag_tr3_unnamed", path=path, ids=", ".join(tis),
                                       v1=sec("regression_impact")))
    validate = st("phase_validate").lower()
    run_cats = {r["kategoria"].strip().strip("`*_").lower() for r in parse_matrix(plan_text)
                if validate in r["fazis"]}
    conv = Path(conventions_path) if conventions_path else None
    manual = {c.lower() for c in manual_categories(conv.read_text(encoding="utf-8"))} \
        if conv and conv.is_file() else set()
    for ti in sorted(refs):
        it = by_id.get(ti)
        cat = ((it or {}).get("category") or "").strip()
        if it and not it.get("retired") and cat and cat.lower() not in run_cats and cat.lower() not in manual:
            f.add("TR4", "03b", ui("ag_tr4_not_run", ti=ti, cat=cat, v1=sec("machine_run_table"),
                                   v2=st("phase_validate")))


# ── TI1/TI2/TX1 — teszt-azonosítók: a plan és a tasks közös névtere ──────────
# Miért kell: a `tasks.md` eddig CSAK a `[P-…]` terv-szekciókra hivatkozott, a
# tesztesetekre semmi — így egy „futtasd a unit teszteket" sorból nem derült ki,
# MELYIK plan-teszteset futott le, és egy bukásnál nem volt per-teszt bizonyíték.
# A plan két azonosító-családot ad (`TS-NN` forgatókönyv, `TC-NN` teszteset), a
# task pedig a `— test [TC-01]` jelöléssel hivatkozik rájuk. A `TX1` azt köti ki,
# hogy egy futtató `[CHECK]` pontosan EGY azonosítót futtasson: a pipa így
# azonosítóhoz kötött állítás lesz, nem gyűjtőnyugta.

TC_ID_RE = re.compile(r"\bTC-(\d+)\b")
TC_LOOSE_RE = re.compile(r"\bTC-([A-Za-z][A-Za-z0-9]*)-(\d+)\b")
TASK_TEST_REF_RE = re.compile(r"[—-]\s*test\s*\[([^\]]+)\]", re.IGNORECASE)
TEST_ID_RE = re.compile(r"\b(T[SC]-\d+)\b")
TEST_SECTION_KEYS = ("unit_tests", "integration_tests", "e2e_tests")


def plan_test_ids(plan_text):
    """A plan teszt-azonosítói: `TS-NN` (forgatókönyvek) + `TC-NN` (teszt-táblák)."""
    ts = [b["id"] for b in parse_ts_blocks(plan_text)]
    tc_nums = []
    for key in TEST_SECTION_KEYS:
        body = section_body(plan_text, sec(key))
        tc_nums += [int(n) for n in TC_ID_RE.findall(body)]
    return ts, sorted(set(tc_nums))


def _test_table_id_cells(plan_text):
    """A három teszt-szakasz tábláinak első (azonosító-) cellái — a szövegbeli hivatkozás
    (egy más ciklus tesztje, egy lépés leírása) nem azonosító."""
    from doc_parsers import MD_ROW_RE, MD_SEPARATOR_RE
    cells = []
    for key in TEST_SECTION_KEYS:
        for line in section_body(plan_text, sec(key)).splitlines():
            m = MD_ROW_RE.match(line)
            if m and not MD_SEPARATOR_RE.match(line):
                cells.append(m.group(1).split("|")[0])
    return cells


def check_test_ids(plan_text, f):
    """TI1 — a `TC-NN` azonosítók szigorú alakúak, egyediek és hézagmentesek; csak a
    teszt-táblák azonosító-oszlopát (az első cellát) számolja."""
    cells = _test_table_id_cells(plan_text)
    loose = {m.group(0) for c in cells for m in TC_LOOSE_RE.finditer(c)}
    for bad in sorted(loose):
        f.add("TI1", "03", ui("ag_ti1_bad_id", bad=bad))
    tc = sorted({int(n) for c in cells for n in TC_ID_RE.findall(c)})
    if tc:
        missing = [n for n in range(1, max(tc) + 1) if n not in tc]
        if missing:
            f.add("TI1", "03", ui("ag_tc_gap")
                  + ", ".join(f"TC-{n:02d}" for n in missing) + " (TI1)")
    # Egy `TC-NN` teszteset-tábla a `Teszt specifikáció` alatt, de a három teszt-szakaszon kívül (pl. egy
    # testvér `### [P-…]` cím alatt, amely a teszt-szakaszt lezárja): a `04` `TI2`-je nem látná — itt, a
    # `03`-ban kell megállnia, a javítás módjával (adam-demo: tíz TI2-hiba a feladatok írásakor).
    inside = {m.group(0) for c in cells for m in TC_ID_RE.finditer(c)}
    from doc_parsers import MD_ROW_RE, MD_SEPARATOR_RE
    spec_rows = {r[0] for r in table_rows(plan_text, sec("spec_coverage")) if r}
    outside = []
    for line in section_body(plan_text, sec("test_specification")).splitlines():
        m = MD_ROW_RE.match(line)
        if not m or MD_SEPARATOR_RE.match(line):
            continue
        first = m.group(1).split("|")[0]
        if first.strip() in spec_rows:
            continue
        outside += [x.group(0) for x in TC_ID_RE.finditer(first) if x.group(0) not in inside]
    if outside:
        f.add("TI1", "03", ui("ag_ti1_outside", ids=", ".join(sorted(set(outside))),
                              v1=" / ".join(sec(k) for k in TEST_SECTION_KEYS)))
    # A `Spec-lefedettség` tábla a terv saját leképezése: az ott megnevezett `TC-NN` a teszt-
    # szakaszok tábláiban áll. Máshová (pl. egy tesztfájl-adatlap alá) írt tábla a terv
    # kapuján átmenne, és csak a `04` `TI2`-je bukna rajta, rossz célfázissal.
    refs = sorted({int(n) for row in table_rows(plan_text, sec("spec_coverage"))
                   for cell in row[1:] for n in TC_ID_RE.findall(cell)})
    undefined = [n for n in refs if n not in tc]
    if undefined:
        f.add("TI1", "03", ui("ag_ti1_undefined_ref", v1=sec("spec_coverage"),
                              ids=", ".join(f"TC-{n:02d}" for n in undefined),
                              v2=" / ".join(sec(k) for k in TEST_SECTION_KEYS)))


def check_task_test_refs(plan_text, tasks_text, f):
    """TI2/TX1 — a task teszt-hivatkozásai léteznek, és egy `[CHECK]` egy tesztet futtat."""
    ts_ids, tc_nums = plan_test_ids(plan_text)
    if not ts_ids and not tc_nums:
        return
    known = set(ts_ids) | {f"TC-{n:02d}" for n in tc_nums} | {f"TC-{n}" for n in tc_nums}
    for lineno, tid, line in task_lines(tasks_text):
        m = TASK_TEST_REF_RE.search(line)
        if not m:
            continue
        refs = TEST_ID_RE.findall(m.group(1))
        if not refs:
            f.add("TI2", "04", ui("ag_test_ref_bad", tid=tid, v1=m.group(1)[:40]))
            continue
        for r in refs:
            norm = r.upper()
            alt = f"{norm[:3]}{int(norm[3:]):02d}" if norm[3:].isdigit() else norm
            if norm not in known and alt not in known:
                f.add("TI2", "04", ui("ag_ti2_bad_ref", tid=tid, r=r))
        if "[CHECK]" in line and len(set(refs)) > 1:
            f.add("TX1", "04", ui("ag_tx1", tid=tid, v1=len(set(refs)), v2=', '.join(sorted(set(refs)))))


# ── GA1 — kapu-bélyeg a lezárt planben (javaslat) ────────────────────────────
# Miért kell: a `Task írásra kész` státuszt a 03 SAJÁT MAGÁNAK írja be. Egy éles
# ciklusban a plan ezzel a státusszal állt, miközben hét blokkoló megállapítás
# volt benne — a kaput nem futtatta le senki. A bélyeg nem véd a hamisítás
# ellen (a valódi védelem a 04 belépő kapuja, EG1), de láthatóvá teszi a
# kihagyást az embernek is.


def check_gate_stamp(plan_text, f, field="f_gate", status_key="ready_for_tasks",
                     mode="--plan-only"):
    """GA1 — lezárt plan → van-e nyoma a mechanikus kapu futásának.

    A 03 hasítása óta KÉT bélyeg van: a `03a-code-plan` a
    `f_gate_code` mezőt írja a `ready_for_test_plan` státusz mellé, a
    `03b-test-plan` a `f_gate` mezőt a `ready_for_tasks` mellé. A check korán
    visszatér, ha a plan státusza nem a várt — ezért a `status_key`-t is
    paraméterezni KELL, különben `--plan-code-only` módban soha nem mérne
    semmit (a plan ott `ready_for_test_plan` státuszon áll).
    """
    head = "\n".join(plan_text.splitlines()[:20])
    status_m = re.search(r"\*\*" + re.escape(fld("f_status")) + r":\*\*[ \t]*(.+)", head)
    if not status_m or st(status_key).lower() not in status_m.group(1).lower():
        return
    if re.search(r"\*\*" + re.escape(fld(field)) + r"[^*:]*:?\*\*", head):
        return
    f.suggest("GA1", "03", ui("ag_ga1_no_stamp", v1=st(status_key), v2=fld(field), mode=mode))


# ── TT1 — teszt-lefedettség: `TS-NN` / kategória → task ──────────────────────
# Miért kell: a lefedettségi lánc eddig `DoD-NN → [P-…] → task` volt — a tesztek
# NEM voltak benne. Egy éles ciklusban a plan nyolc tesztesetet írt le, a tasks
# lista pedig egyetlen `[RED]` taskba mosta össze őket („tesztfájl megírása 8
# tesztesettel"), a `[CHECK]`-ek meg a teljes suite-ot futtatták. Formailag
# minden lefedett volt, gyakorlatilag egyetlen forgatókönyvet sem lehetett
# visszakeresni. A `Teszt-lefedettség` tábla a hiányzó láncszem.

TT1_EXEMPT_WORDS = (
    "kézi", "kezi", "manuál", "manual", "nem automatizál", "nem automatizal",
    "07", "validate", "run table", "gépi tábla", "gepi tabla", "not automat",
)


def _tt1_expected(plan_text):
    """Amit a tasks.md `Teszt-lefedettség` táblájában el kell számolni."""
    ts_ids, tc_nums = plan_test_ids(plan_text)
    ts = ts_ids + [f"TC-{n:02d}" for n in tc_nums]
    cats = []
    for row in table_rows(plan_text, sec("machine_run_table")):
        cat = (row[0] if row else "").strip().strip("`*")
        if cat and cat.lower() not in ("kategória", "kategoria", "category"):
            cats.append(cat)
    return ts, cats


def check_test_task_coverage(plan_text, tasks_text, f):
    """TT1 — minden `TS-NN` és minden futtatási kategória kap gazdát a tasks.md-ben."""
    ts_ids, cats = _tt1_expected(plan_text)
    if not ts_ids and not cats:
        return  # a plan oldalán a TS1/TP4 már megállapította a hiányt
    body = section_body(tasks_text, sec("test_coverage"))
    if not body.strip():
        f.add("TT1", "04", ui("ag_tt1_section_missing", v1=sec('test_coverage'), v2=len(ts_ids), v3=len(cats)))
        return
    rows = table_rows(tasks_text, sec("test_coverage"))
    first_cells = [(row[0] if row else "") for row in rows]
    joined = "\n".join(first_cells).lower()
    for tid in ts_ids:
        if tid.lower() not in joined:
            f.add("TT1", "04", ui("ag_tt1_ts_missing", v1=sec('test_coverage'), tid=tid))
    for cat in cats:
        if cat.lower() not in joined:
            f.add("TT1", "04", ui("ag_tt1_cat_missing", v1=sec('test_coverage'), cat=cat))
    known_tasks = {tid for _, tid, _ in task_lines(tasks_text)}
    task_ref_re = re.compile(r"\b(T(?:REG)?\d+)\b")
    for row in rows:
        if len(row) < 3:
            continue
        name = row[0].strip()
        creator, runner = row[1].strip(), row[2].strip()
        for ref in set(task_ref_re.findall(creator + " " + runner)):
            if known_tasks and ref not in known_tasks:
                f.add("TT1", "04", ui("ag_tt1_bad_task", v1=sec('test_coverage'), v2=name[:40], ref=ref))
        note = row[3].strip() if len(row) > 3 else ""
        if is_empty_cell(creator) and is_empty_cell(runner):
            if not note or not any(w in note.lower() for w in TT1_EXEMPT_WORDS):
                f.add("TT1", "04", ui("ag_tt1_no_task", v1=sec('test_coverage'), v2=name[:40]))


# ── T6 — két `[CHECK]` ugyanabba a fájlba ír ─────────────────────────────────
# Miért kell: négy csoport `[CHECK]`-je `npm test > …/implement/unit/tmp.log`
# alakban futott — mindegyik FELÜLÍRTA az előzőt, tehát öt futásból egyetlen log
# maradt bizonyítéknak. A `>` néma adatvesztés: a parancs zöld, a bizonyíték
# eltűnik.

REDIRECT_RE = re.compile(r"(?<!>)>(?!>)\s*([^\s`|;&]+)")


def check_check_output_collisions(tasks_text, f):
    """T6 — két teszt-futtató task nem irányíthat `>`-tal ugyanabba a fájlba."""
    targets = {}
    for lineno, tid, line in task_lines(tasks_text):
        if "[CHECK]" not in line and "[OPS]" not in line:
            continue
        for m in REDIRECT_RE.finditer(line):
            path = m.group(1).strip("`\"'")
            if not path or path.startswith("/dev/"):
                continue
            targets.setdefault(path, []).append(tid)
    for path, ids in targets.items():
        if len(ids) > 1:
            f.add("T6", "04", ui("ag_log_overwrite", v1=', '.join(ids), path=path))


# ── TS8 — `.http` alak a REST-forgatókönyvekhez ──────────────────────────────
# Miért kell: a lépés-tábla `Hívás` cellája a GÉPNEK szól (egysoros, futtatható
# `curl`), egy embernek viszont a fejlécekkel és a body-val együtt kell látnia a
# kérést, kattintható alakban. Az `as-manual-test-plan` ezt már megköveteli
# (MG9/MT11) — de ha a plan nem hordozza, a kézi tesztterv nem összeszerel,
# hanem kitalál. Ugyanaz a hívás, két közönségnek.

CURL_RE = re.compile(r"(?<![\w-])curl(?![\w-])")
HTTP_FENCE_RE = re.compile(r"^\s*```+\s*http\s*$", re.IGNORECASE)


def check_ts_http_blocks(plan_text, f):
    """TS8 — ahol `curl` van a forgatókönyvben, ott ```http blokk is (és fordítva)."""
    for b in parse_ts_blocks(plan_text):
        body = "\n".join(b["lines"])
        has_curl = CURL_RE.search(body) is not None
        has_http = any(HTTP_FENCE_RE.match(line) for line in b["lines"])
        if has_curl and not has_http:
            f.add("TS8", "03", ui("ag_ts8_no_http", v1=b['id']))
        if has_http and not has_curl:
            f.add("TS8", "03", ui("ag_ts8_no_curl", v1=b['id']))


# ── PH1 — melyik FÁZIS futtatja a kategóriát ─────────────────────────────────
# Miért kell: a gépi tábla eddig csak a kör TÍPUSÁT mondta meg (gyors/nehéz),
# azt nem, hogy melyik FÁZIS futtatja. A `Fázis` oszlop ezt adja meg. A
# veszélyes eset az `implement`-only jelölés: a `dod-check.py` a VALIDÁLÁSI kör
# bizonyítékaiból joinol, tehát ami csak a 06-ban futott, arról a DoD-nak nincs
# bizonyítéka.
#
# SEMMI NEM IMPLICIT. A cella kötelezően kitöltött, az érték explicit,
# vesszős felsorolás a fázisokból (`implement` · `validate` · `dev-test`); a
# `mindkettő`/`both` érték és az „üres cella = mindkettő" szabály kivezetve. Az
# ismeretlen érték (elgépelés) FAIL. A `dev-test` (a PR nélküli ciklusvég
# dev-tesztje, a deploy után) CSAK a `conventions.md` kitöltött deploy-szekciója
# mellett érvényes — deploy nélkül a sor soha nem futna le, és a `run-tests.py`
# `exit 3`-mal áll meg rá —, ezért enélkül FAIL.
#
# A MEGSZŰNT `post-merge` érték: a PR köre ugyanazokat a `validate` sorokat
# futtatja, mint a helyi validálás, a PR nélküli ágon pedig nincs merge előtti
# tesztkör. Új plan nem írhatja (a `03b` lezáró kapuja, `--plan-only`: FAIL);
# egy futó ciklus régi planjében olvasáskor csak figyelmeztetés — a `run-tests.py`
# az értéket figyelmen kívül hagyja.
#
# A legacy értékek (üres cella, `mindkettő`) OLVASÁSKOR a régi
# jelentéssel elfogadottak, WARN-nal; ÍRÁSKOR (`--plan-only`, a `03b` lezáró
# kapuja és a `04` EG1 belépője) FAIL. A WARN így lejáró: az írási oldal
# szigorúsága miatt a legacy értékek a ciklusok haladtával maguktól elfogynak.

PH1_IMPLEMENT_WORDS = {"implement", "implementáció", "implementacio", "06"}
PH1_VALIDATE_WORDS = {"validate", "validálás", "validalas", "07"}
PH1_POST_MERGE_WORDS = {"post-merge", "post_merge", "postmerge"}
PH1_DEV_TEST_WORDS = {"dev-test", "dev_test", "devtest"}
# Csak a LEGACY olvasásához tartjuk életben — új plan nem írhatja.
PH1_BOTH_WORDS = {"", "—", "-", "–", "n/a", "na", "mindkettő", "mindketto", "both",
                  "mind", "all"}


def _phase_set(value):
    """(fázis-halmaz, ismert-e, legacy-e) — a `Fázis` cella feloldása. A megszűnt
    `post-merge` érték a halmazba `post-merge`-ként kerül (a hívó jelzi).

    Az ismeretlen érték (`ismert-e` = False) a hívónál FAIL — a `run-tests.py`
    ugyanerre `exit 3`-mal áll meg, futtatás nélkül."""
    raw = (value or "").strip().lower().strip("`*")
    if raw in PH1_BOTH_WORDS:
        return {"implement", "validate"}, True, True
    out = set()
    legacy = False
    for part in re.split(r"[,;/+ ]+", raw):
        if not part:
            continue
        if part in PH1_IMPLEMENT_WORDS:
            out.add("implement")
        elif part in PH1_VALIDATE_WORDS:
            out.add("validate")
        elif part in PH1_POST_MERGE_WORDS:
            out.add("post-merge")
        elif part in PH1_DEV_TEST_WORDS:
            out.add("dev-test")
        elif part in PH1_BOTH_WORDS:
            out |= {"implement", "validate"}
            legacy = True
        else:
            return set(), False, False
    if not out:
        return {"implement", "validate"}, True, True
    return out, True, legacy


# ── TP4/b — a gépi futtatási tábla SÉMÁJA ────────────────────────────────────
# Miért kell: az `S1` kapu csak azt nézi, hogy a szekció LÉTEZIK-e. Egy éles
# ciklus táblája `Recept | Kategória | Előfeltétel | Parancs | Időkorlát | …`
# fejléccel készült — átment az S1-en, de a `run-tests.py` FIX OSZLOP-POZÍCIÓKKAL
# olvas, tehát nem hibaüzenetet adott, hanem ROSSZ CELLÁKAT használt: a fejléc
# adatsorként futott volna, az `Eredményfájl` helyén `60s` időkorlát állt. Ezért
# a fázis kézi parancsokra esett vissza — ahol egyetlen `EV` kapu sem fut le, és
# ahonnan egy egész teszt-kategória nyom nélkül eltűnt.
#
# A tábla parserét SZÁNDÉKOSAN nem tesszük „okossá" (fejléc-alapú oszlop-
# felismerés): az elrejtené a hibát — egy idegen sémájú tábla akkor is rossz
# bizonyítékot termelne. A séma KÖTELEZŐ, és ott bukjon, ahol a tábla keletkezik.
#
# Az első hét oszlop neve a `03b` sablonjában LITERÁL (nem token), ezért itt is
# az; az utolsó kettő tokenből jön. A `Kategória`/`Category` szót ugyanúgy
# bilingvis literál-halmazként ismerjük fel, ahogy a `run-tests.py` teszi
# (`HEADER_FIRST_CELL_WORDS`) — egy szótár-kulcs bevezetése a két prompt-fa
# sablonjának átírását is jelentené, az pedig külön munka.
RUN_TABLE_FIRST_COLUMN_WORDS = {"kategória", "kategoria", "category"}
RUN_TABLE_COLUMNS = {
    "hu": ("Kategória", "Típus", "Előfeltétel", "Parancs", "Eredményfájl",
           "Formátum", "Takarítás"),
    "en": ("Category", "Type", "Prerequisite", "Command", "Result file",
           "Format", "Cleanup"),
}
# A `Típus` értékei NYELVFÜGGETLEN literálok: a `run-tests.py` a `--type`
# kapcsolót `gyors`/`nehez` értékekkel veszi, és PREFIX-illesztéssel szűr
# (`r["tipus"].startswith("gyor"/"nehe")`) — az angol prompt-fa is ezt írja elő.
# Ha itt új `status`-kulcsot vezetnénk be (`fast`/`heavy`), a kapu és a futtató
# szétcsúszna: a kapu `fast`-ot követelne, a futtató `gyor` prefixet keresne, és
# EGYETLEN kategóriát sem választana ki. Ezért: prefix-illesztés, pontosan úgy,
# ahogy a futtató.
RUN_TABLE_TYPE_PREFIXES = ("gyor", "neh")
DURATION_CELL_RE = re.compile(r"^\d+(?:[.,]\d+)?\s*(?:s|m|h|mp|perc|sec|min|ms)$", re.IGNORECASE)


def _run_table_schema_text():
    cols = RUN_TABLE_COLUMNS.get(lang() or "hu", RUN_TABLE_COLUMNS["hu"])
    return " · ".join(cols + (fld("f_environment"), fld("f_phase"), fld("f_preparation"), fld("f_workdir")))


def check_run_table_schema(plan_text, f):
    """TP4/b — a gépi futtatási tábla oszlopai a keret SÉMÁJÁT követik-e.

    Három, egymástól független megállapítás:
      1. a fejléc első cellája a `Kategória` (eltolt tábla → minden cella
         rossz mezőbe kerül a `run-tests.py`-ban);
      2. a `Típus` oszlop értéke `gyors`/`nehéz` (ez dönti el, mi fut a
         könnyű körben — VD10);
      3. az `Eredményfájl` oszlopban útvonal áll, nem időtartam.
    """
    header = table_header(plan_text, sec("machine_run_table"))
    rows = table_rows(plan_text, sec("machine_run_table"))
    if not header and not rows:
        return                      # nincs tábla — azt az S1 méri

    schema = _run_table_schema_text()

    # (1) fejléc-cella
    first = (header[0] if header else "").strip().strip("`*_").lower()
    if header and first not in RUN_TABLE_FIRST_COLUMN_WORDS:
        f.add("TP4/b", "03",
              ui("ag_tp4_first_col", v1=sec('machine_run_table'), v2=header[0][:30], schema=schema))

    # (2) Típus-oszlop és (3) Eredményfájl-oszlop
    bad_types, bad_results, empty_types = [], [], []
    for row in rows:
        cat = (row[0] if row else "") or ui("ag_c014")
        tipus = (row[1] if len(row) > 1 else "").strip().strip("`*_").lower()
        if is_empty_cell(tipus):
            empty_types.append(cat)
        elif not tipus.startswith(RUN_TABLE_TYPE_PREFIXES):
            bad_types.append(f"`{cat}` → `{tipus[:20]}`")
        eredmeny = (row[4] if len(row) > 4 else "").strip().strip("`*_")
        if is_empty_cell(eredmeny):
            continue
        if DURATION_CELL_RE.match(eredmeny):
            bad_results.append(f"`{cat}` → `{eredmeny}`")
        elif "/" not in eredmeny and "." not in eredmeny:
            bad_results.append(f"`{cat}` → `{eredmeny[:20]}`")

    if bad_types:
        f.add("TP4/b", "03",
              ui("ag_tp4_bad_type", v1=sec('machine_run_table'))
              + ", ".join(bad_types[:6])
              + ui("ag_tp4_bad_type_tail", schema=schema))
    if empty_types:
        f.suggest("TP4/b", "03",
                  ui("ag_tp4_empty_type", v1=sec('machine_run_table'))
                  + ", ".join(f"`{c}`" for c in empty_types[:6])
                  + ui("ag_tp4_empty_type_tail"))
    if bad_results:
        f.add("TP4/b", "03",
              ui("ag_tp4_not_path", v1=sec('machine_run_table'))
              + ", ".join(bad_results[:6])
              + ui("ag_tp4_not_path_tail", schema=schema))


# KT2 — a `conventions.md` `Teszt-kategóriák` mezője a kategória-SZÓTÁR; a plan
# gépi táblájának `Kategória` cellái ennek részhalmazai. Ma mindkettő szabad
# szöveg, tehát a `rest-e2e` ↔ `e2e` elcsúszás CSENDES: a plan tábla lefut, a
# `/as-run-tests` viszont a projekt-szintű táblából már nem találja meg ugyanazt
# a kategóriát, és a `test-runs/<kategória>/` fa két néven gyűjt ugyanarról.
CATEGORY_SPLIT_RE = re.compile(r"[,;/]+")


def declared_test_categories(conventions_text):
    """A `conventions.md` `## Teszt-futtatás` szekciójának kategória-szótára.

    `None` = a szekció vagy a mező nincs meg (régi projekt) → a check kimarad.
    Üres halmaz = a mező ott van, de nincs benne érték."""
    body = section_body(conventions_text, sec("cv_test_execution"))
    if not body:
        return None
    m = re.search(r"^\s*\**\s*" + re.escape(fld("f_test_categories")) + r"\s*:?\s*\**\s*:?\s*(.*)$",
                  body, re.MULTILINE)
    if not m:
        return None
    return {c.strip().strip("`*_").lower() for c in CATEGORY_SPLIT_RE.split(m.group(1))
            if c.strip().strip("`*_") and not is_empty_cell(c)}


def check_run_table_categories(plan_text, conventions_path, f):
    """KT2 — a plan gépi táblájának kategóriái a projekt-szótár részhalmaza."""
    if not conventions_path or not conventions_path.is_file():
        return
    declared = declared_test_categories(conventions_path.read_text(encoding="utf-8"))
    if declared is None:
        f.note("KT2", ui("ag_kt1_no_section", conventions_path=conventions_path, v1=sec('cv_test_execution'), v2=fld('f_test_categories')))
        return
    rows = table_rows(plan_text, sec("machine_run_table"))
    if not rows:
        return
    used = []
    for row in rows:
        cat = (row[0] if row else "").strip().strip("`*_")
        if cat and not is_empty_cell(cat):
            used.append(cat)
    if not declared:
        f.add("KT2", "00", ui("ag_kt1_empty", conventions_path=conventions_path, v1=fld('f_test_categories'), v2=len(used), v3=', '.join(f'`{c}`' for c in used[:6]), v4=sec('cv_test_execution')))
        return
    unknown = [c for c in used if c.lower() not in declared]
    if unknown:
        f.add("KT2", "03", ui("ag_kt1_not_subset", v1=sec('machine_run_table'), v2=fld('f_test_category'), v3=fld('f_test_categories'))
              + ", ".join(f"`{c}`" for c in dict.fromkeys(unknown))
              + ui("ag_kt1_not_subset_tail", v1=', '.join(f'`{c}`' for c in sorted(declared))))


def deploy_command(conventions_path):
    """A `conventions.md` deploy-szakaszának parancsa, ha az állapota `ready`; különben
    None. Ugyanaz az olvasó (`doc_parsers.deploy_state`), mint a `run-tests.py`-é."""
    from doc_parsers import deploy_state
    if not conventions_path or not Path(conventions_path).is_file():
        return None
    return deploy_state(Path(conventions_path).read_text(encoding="utf-8"))["command"]


def deploy_being_built(conventions_path):
    """Igaz, ha a dev deploy `needed` vagy `planned` — lesz, de még nincs kész: a
    telepítőt építő ciklus tervében már állhat `dev-test` sor."""
    from doc_parsers import deploy_state
    if not conventions_path or not Path(conventions_path).is_file():
        return False
    return deploy_state(Path(conventions_path).read_text(encoding="utf-8"))["state"] in \
        ("needed", "planned")


def check_run_table_cells(plan_text, f, tasks_text=""):
    """PH2 — a gépi tábla parancs-cellái futtathatók, MINDEN soron.

    A `run-tests.py --lint` közös szabályai (`doc_parsers.lint_run_table`),
    importként, nem alfolyamatként: a kapu és a futtató ugyanazzal a parserrel
    olvassa a táblát. A biztos szabályok (`G1` backtick-maradvány, `G2` önálló
    zárójel, `G6` elcsúszott oszlopok, `S1` shell-szintaxis) kötelező javítást
    adnak; a heurisztikák (`G3`–`G5`) javaslatot. A fázis-szűrés itt nem
    érvényes: egy csak a `07`-ben futó sor hibás cellája is most akad fenn.

    A `PR1` „nem létezik” ága a tervezés alatt nem hiba, ha a szkriptet a terv
    `Tervezett módosítások`-a vagy egy task hozza létre: a tervezés a ciklus
    mappáján kívül nem ír, a szkript a `06`-ban születik. A `run-tests.py --lint`
    (futtatás előtt) ilyenkor is kötelező javítást ad."""
    from doc_parsers import lint_run_table
    _rows, findings = lint_run_table(plan_text, sec("machine_run_table"))
    creators = section_text(plan_text, sec("planned_changes")) + "\n" + (tasks_text or "")
    for item in findings:
        if item.get("hianyzik") and item["szkript"].rsplit("/", 1)[-1] in creators:
            f.note("ARTIFACT", ui("ag_path_created", v1=item['szkript'], v2=item['oszlop']))
            continue
        msg = (ui("ag_c015", v1=sec('machine_run_table'), v2=item['sor'], v3=item['kategoria'], v4=item['oszlop'], v5=item['szabaly'], v6=item['uzenet'], v7=item['javaslat']))
        if item["sulyossag"] == "must":
            f.add("PH2", "03", msg)
        else:
            f.suggest("PH2", "03", msg)


def check_run_table_phase(plan_text, f, plan_only=False, conventions_path=None):
    """PH1 — a `Fázis` oszlop KÖTELEZŐ, explicit, és marad mit futtatni a 07-ben.

    `plan_only=True` az ÍRÁSI oldal (a `03b` lezáró kapuja és a `04` EG1
    belépője): ott a legacy cella FAIL. Olvasáskor (`05` hurok) WARN.
    A `dev-test` érték deploy-szekció nélkül mindkét oldalon FAIL."""
    rows = table_rows(plan_text, sec("machine_run_table"))
    if not rows:
        return
    allowed = (ui("ag_c002", v1=st('phase_implement'), v2=st('phase_validate'), v3=st('phase_dev_test')))
    has_deploy = None
    validate_rows = []
    for row in rows:
        cat = row[0] if row else ui("ag_c016")
        cell = row[8] if len(row) > 8 else ""
        phases, ok, legacy = _phase_set(cell)
        if not ok:
            f.add("PH1", "03", ui("ag_phase_value_unknown", cat=cat, v1=fld('f_phase'), v2=cell[:30], allowed=allowed))
            continue
        if "post-merge" in phases:
            msg = (ui("ag_c026", cat=cat, v1=fld('f_phase'), v2=st('phase_post_merge'), v3=st('phase_validate'), allowed=allowed))
            if plan_only:
                f.add("PH1", "03", msg)
            else:
                f.suggest("PH1", "03", msg + ui("ag_value_ignored"))
            phases = phases - {"post-merge"}
            if not phases:
                continue        # a sor semmilyen fázisban nem fut — a fenti jelzés elég
        if "dev-test" in phases:
            if has_deploy is None:
                from doc_parsers import builds_deployer
                has_deploy = bool(deploy_command(conventions_path)) or (
                    deploy_being_built(conventions_path) and builds_deployer(plan_text))
            if not has_deploy:
                f.add("PH1", "03", ui("ag_devtest_no_deploy", cat=cat, v1=st('phase_dev_test'), v2=sec('cv_deploy'), v3=fld('f_deploy_state'), v4="ready", v5="needed` / `planned", v6=fld('f_builds_deploy')))
        if legacy:
            msg = (ui("ag_c027", cat=cat, v1=fld('f_phase'), v2=ui("ag_c2_empty") if not cell.strip() else ui("ag_c2_legacy", v1=cell.strip()[:20]), allowed=allowed, v3=st('phase_implement'), v4=st('phase_validate')))
            if plan_only:
                f.add("PH1", "03", msg)
            else:
                f.suggest("PH1", "03", msg + ui("ag_legacy_phase", v1=st('phase_implement'), v2=st('phase_validate')))
        if "validate" in phases:
            validate_rows.append(cat)
        elif "dev-test" not in phases and (row[1] if len(row) > 1 else "").lower().startswith("neh"):
            f.suggest("PH1", "03", ui("ag_heavy_implement", cat=cat, v1=st('phase_implement')))
    if not validate_rows:
        f.add("PH1", "03", ui("ag_ph1_none", v1=st('phase_validate')))


# ── EV1–EV5 — teszt-cél környezet (EV) ────────────────────────────────────────
# Miért kell: egy éles ciklus a dev környezetre telepített, a tesztjei viszont
# LOKÁLIS célpontra futottak — egy `test:playwright:dev-e2e` nevű npm-script
# configjában `baseURL: "http://127.0.0.1:5178"` állt. Minden teszt zöld lett,
# és így nem derült ki, hogy a dev-re telepített komponens el sem indult.
# A zöld teszt önmagában NEM bizonyítja, HOL volt zöld: a JUnit XML és az Allure
# riport nem rögzíti a megcélzott hostot. Három dolgot kell kimondatni és mérni:
# a ciklus cél-környezetét, kategóriánként a futás környezetét, és azt, hogy a
# nem-lokális cél a PARANCSBAN legyen látható (ne konfigfájlban rejtve), egy
# elérhetőségi probe-bal az `Előfeltétel` oszlopban.

LOCAL_HOST_RE = re.compile(r"\b(?:localhost|127\.0\.0\.1|0\.0\.0\.0|\[::1\])\b")
REMOTE_URL_RE = re.compile(r"https?://([A-Za-z0-9.\-]+)(?::\d+)?")
EMPTY_CELL_VALUES = {"", "-", "–", "—", "n/a", "na", "nincs", "none"}


def is_empty_cell(value):
    return (value or "").strip().strip("`").lower() in EMPTY_CELL_VALUES


def _env_is_local(value):
    """A terv kapujának szabálya: az üres `Környezet` cella NEM lokális (a közös `doc_parsers`
    függvény)."""
    from doc_parsers import env_is_local
    return env_is_local(value, empty_is_local=False)


def _remote_hosts(text):
    """A szövegben szereplő NEM lokális hostok."""
    return {h for h in REMOTE_URL_RE.findall(text or "")
            if not LOCAL_HOST_RE.search(h)}


def _target_env(plan_text):
    """(a ciklus cél-környezetének SZÖVEGE, kizárólag lokális-e).

    Az `EV1` és az `EV9` UGYANEZT a mezőt olvassa; két külön kiolvasás csendben
    szétcsúszna (az egyik `**Cél-környezet:**`-et keresne, a másik valami mást),
    és a két kapu ellentmondó ítéletet adna ugyanarra a planre."""
    coords = section_body(plan_text, sec("environment_coords"))
    m = re.search(r"\*\*" + re.escape(fld("f_target_env")) + r":\*\*[ \t]*(.+)", coords or "")
    target = (m.group(1).strip() if m else "")
    return target, (_env_is_local(target) if target else False)


def check_target_environment(plan_text, f, code_only=False):
    """EV1–EV5 — a teszt tényleg ott fut-e, ahova a ciklus szól.

    `code_only=True` (03a-code-plan lezárása) esetén CSAK az `EV1` ág fut: a
    `**<field:f_target_env>:**` mező megléte és kitöltöttsége. Az `EV2`–`EV5`
    a gépi futtatási táblát méri, az pedig a `03b-test-plan` leszállítandója —
    ott a teljes `--plan-only` mód méri.
    """
    coords = section_body(plan_text, sec("environment_coords"))
    target, target_is_local_only = _target_env(plan_text)
    from doc_parsers import no_running_env
    if not target and not no_running_env(plan_text):
        f.add("EV1", "03", ui("ag_ev1_missing", v1=sec('environment_coords'), v2=fld('f_target_env')))
    if code_only:
        return
    known_remote = _remote_hosts(coords)

    rows = table_rows(plan_text, sec("machine_run_table"))
    for row in rows:
        cat = row[0] if row else ui("ag_c017")
        env = row[7] if len(row) > 7 else ""
        pre = row[2] if len(row) > 2 else ""
        cmd = row[3] if len(row) > 3 else ""
        if not env.strip():
            f.add("EV2", "03", ui("ag_ev2_missing", cat=cat, v1=fld('f_environment')))
            continue
        if _env_is_local(env):
            continue

        # EV3 — a cél legyen a parancsban, ne konfigfájlba rejtve
        cmd_hosts = _remote_hosts(cmd)
        if not cmd_hosts:
            f.add("EV3", "03", ui("ag_ev3", cat=cat, env=env))
        elif known_remote and not (cmd_hosts & known_remote):
            f.suggest("EV3", "03", ui("ag_host_not_declared", cat=cat, v1=', '.join(sorted(cmd_hosts)), v2=sec('environment_coords')))

        # EV5 — lokális host egy nem-lokális kategóriában
        if LOCAL_HOST_RE.search(cmd):
            f.add("EV5", "03", ui("ag_ev5", cat=cat, env=env, v1=LOCAL_HOST_RE.search(cmd).group(0))
                  + ui("ag_ev5_way_out", cat=cat))

        # EV4 — elérhetőségi probe
        if is_empty_cell(pre):
            f.add("EV4", "03", ui("ag_ev4_missing", cat=cat, env=env, v1=fld('f_prerequisite')))
        elif cmd_hosts and not (_remote_hosts(pre) & cmd_hosts):
            f.add("EV4", "03", ui("ag_ev4_other_host", cat=cat, v1=', '.join(sorted(cmd_hosts))))

    # EV5 — a TS-NN forgatókönyvek hívásai
    if target and not target_is_local_only:
        for b in parse_ts_blocks(plan_text):
            for row in _ts_step_rows(b["lines"]):
                call = row[2] if len(row) > 2 else ""
                m = LOCAL_HOST_RE.search(call)
                # lokális a forgatókönyv, ha a fejléce `[local]` címkét visel, vagy (a régi
                # tervekért) a címében áll a szó
                if m and b.get("scope") != "local" \
                        and not re.search(r"\b(?:lokális|lokalis|local)\b", b["cim"], re.IGNORECASE):
                    f.add("EV5", "03", ui("ag_ev5_step", v1=b['id'], v2=row[0], v3=m.group(0), target=target))

    if rows:
        envs = sorted({(r[7] if len(r) > 7 else "—").strip() or "—" for r in rows})
        f.note("TEST_ENV", ui("ag_target_env", v1=target or '—', v2=', '.join(f'`{e}`' for e in envs)))


# ── EV8–EV10 — a forgatókönyv megmondja, HOL fut ──────────────────────────────
# Miért kell: az `EV1`–`EV6` bizonyítéka KATEGÓRIA-szemcsés — a `results.json` a
# DEKLARÁLT környezetet írja, a JUnit XML hostot nem rögzít. Azt, hogy egy KONKRÉT
# forgatókönyv hol futott, semmi nem mondta meg. Egy éles ciklusban ezért fordulhatott
# elő, hogy a remote (OpenShift) cél-környezetre szóló ciklust nyolc lokális teszt
# igazolta, és minden kapu zöld maradt: a hiány ott HIÁNY-állítás („nincs remote
# teszt"), amit egy LLM-review szerkezetileg rosszul lát.
#
# A feloldás kettéválasztja a SZÁNDÉKOT és a BIZONYÍTÉKOT: a `TS-NN` fejléce
# `[local]`/`[remote]` címkét kap (szándék — ez a három check méri), a REST-napló
# pedig teszt-szerinti almappába megy (bizonyíték — azt a `07` `RL1`/`RL2`-je méri).
# Az érték a kettő JOINJÁBAN van: egy `[remote]`-nak jelölt teszt, amelynek naplói
# `local/` alá kerültek, önellentmondás.
#
# A címke NYELVFÜGGETLEN literál (`[local]`/`[remote]`), nem projekt-nyelvi status-kulcs: a
# kör REST-napló-mappájára joinol (`rest-logs/<local|remote>/<teszt>/`), és a
# mappanevek a keretben mindig angolul állnak. Projekt-nyelvi címke mellé fordítási
# réteg kellene a kapuban ÉS a naplózó fixture-ben — a kettő csendben szétcsúszna.
#
# A HALLGATÁS itt `local`-t jelent, és ez SZÁNDÉKOS eltérés a `PH1`-től (ott az üres
# cella „mindkettő", mert ott a hallgatás KIHAGYÁST okozna). Ha a hallgatás `remote`
# lenne, minden unit-teszt remote bizonyítékot követelne, és a kapu használhatatlan
# volna. A biztonságot nem a default adja, hanem az `EV8` (a fejléc KÖTELEZŐEN jelölt)
# és az `EV9` (remote ciklusban KELL remote forgatókönyv).

# `REMOTE-N/A: <indok>` — az `EV9` felmentése. KULCS NÉLKÜLI, EGÉSZ CIKLUSRA szóló sor,
# ezért nem a `<PREFIX>: <kulcs> — <indok>` alakú felmentés-parser (`_exemptions`) mintája.
REMOTE_NA_RE = re.compile(r"^\s*REMOTE-N/A:\s*(\S.*)$", re.MULTILINE)


def check_scenario_scope(plan_text, f):
    """EV8–EV10 — a `TS-NN` fejléce megmondja-e, hol fut, és van-e remote teszt.

    `EV8`  — minden `TS-NN` fejléce hordoz `[local]` vagy `[remote]` címkét;
    `EV9`  — nem-lokális cél-környezetű ciklusban van legalább egy `[remote]`;
    `EV10` — ha van `[remote]` forgatókönyv, a gépi táblában van nem-lokális kategória.

    Ha a planban egyetlen `TS-NN` blokk sincs, a check KIMARAD: a hiányukat a `TS1`
    méri, és egy régi, lezárt ciklust bukató kapu használhatatlan.
    """
    blocks = parse_ts_blocks(plan_text)
    if not blocks:
        return

    # ── EV8 — a címke megléte ────────────────────────────────────────────────
    unlabelled = [b for b in blocks if not b["scope"]]
    for b in unlabelled:
        f.add("EV8", "03", ui("ag_ev8_no_label", v1=b['id']))

    remote_blocks = [b for b in blocks if b["scope"] == "remote"]

    # ── EV9 — remote ciklusban van remote teszt ──────────────────────────────
    target, target_is_local_only = _target_env(plan_text)
    if target and not target_is_local_only and not remote_blocks:
        # A felmentés a `Tesztelési stratégia` szekcióban áll (a `Teszt-forgatókönyvek`
        # annak alszekciója, tehát a szekció-törzs mindkettőt lefedi).
        na = REMOTE_NA_RE.search(section_body(plan_text, sec("testing_strategy")) or "")
        message = (ui("ag_c018", target=target, v1=sec('plan_test_scenarios'), v2=len(blocks), v3=sec('testing_strategy')))
        if na:
            f.suggest("EV9", "03", message + f". Felmentve: `REMOTE-N/A: {na.group(1).strip()}`")
        else:
            f.add("EV9", "03", message)

    # ── EV10 — a címke és a gépi tábla nem mondhat ellent ────────────────────
    # A join SZÁNDÉKOSAN durva: a forgatókönyv → kategória hozzárendelés a planben
    # nem explicit (a `TS-NN` nem nevezi meg a kategóriáját), és egy parancs-egyeztetésre
    # épülő, finomabb join törékeny lenne — a `TP4/b` tanulsága szerint egy törékeny
    # kapu rosszabb, mint egy durva.
    rows = table_rows(plan_text, sec("machine_run_table"))
    envs = [(row[7] if len(row) > 7 else "") for row in rows]
    if remote_blocks and envs and all(_env_is_local(e) for e in envs):
        f.add("EV10", "03", ui("ag_ev10", v1=len(remote_blocks), v2=', '.join(b['id'] for b in remote_blocks), v3=sec('machine_run_table'), v4=fld('f_environment')))

    if not unlabelled:
        f.note("TEST_SCOPE", ui("ag_ts_labels", v1=len(blocks), v2=len(remote_blocks), v3=len(blocks) - len(remote_blocks)))


# ── EV11 — a nem-lokális `validate` kategória mögött ott van-e a telepítés ─────
# Miért kell: a `Fázis` oszlop egy `remote` kategóriát `validate`-re tehet, miközben a
# ciklus saját telepítése csak a ciklusvégen (a `09`-ben) történik. Ilyenkor a validálás
# a MÁR FUTÓ — régi — verziót ellenőrzi, és a zöld kör félrevezet. WARN, nem FAIL: a
# telepítés időrendje nem minden tervből gépileg eldönthető. PR-es projektben nem szól:
# ott nincs `dev-test`, a telepítés a beolvasztás utáni CI/CD dolga, a kereten kívül.
DEPLOY_WORDS_RE = re.compile(r"verzi[óo]|version", re.IGNORECASE)
# A kimondott sorrend: a telepítés a validálás ELŐTT történik (a puszta „telepítő szkript"
# említés még nem sorrend — a ciklus létrehozhatja a szkriptet anélkül, hogy lefuttatná).
DEPLOY_BEFORE_VALIDATION_RE = re.compile(
    r"valid[aá]l[aá]s\w*\s+el[oő]tt|before\s+(?:the\s+)?validation", re.IGNORECASE)


def _pr_submission_on(conventions_path):
    """A `PR submission` mező — a közös olvasóval (`doc_parsers.pr_submission`)."""
    from doc_parsers import pr_submission
    return pr_submission(conventions_path) is True


def check_remote_validate_order(plan_text, conventions_path, f):
    """EV11 — nem-lokális kategória `validate` fázissal, kimondott telepítés-sorrend nélkül."""
    if _pr_submission_on(conventions_path):
        return
    rows = table_rows(plan_text, sec("machine_run_table"))
    flagged = []
    for row in rows:
        env = row[7] if len(row) > 7 else ""
        if not env.strip() or _env_is_local(env):
            continue
        phases, ok, _legacy = _phase_set(row[8] if len(row) > 8 else "")
        if not ok or "validate" not in phases:
            continue
        pre = row[2] if len(row) > 2 else ""
        if DEPLOY_WORDS_RE.search(pre):
            continue                # az Előfeltétel a futó verziót ellenőrzi (`Futó verzió lekérdezése`)
        flagged.append(row[0] if row else ui("ag_c028"))
    if not flagged:
        return
    stated = (section_body(plan_text, sec("planned_changes")) or "") + \
             (section_body(plan_text, sec("environment_coords")) or "")
    if DEPLOY_BEFORE_VALIDATION_RE.search(stated):
        return
    f.suggest("EV11", "03",
              ui("ag_ev11", v1=', '.join('`' + c + '`' for c in flagged), v2=st('phase_validate'), v3=sec('planned_changes'), v4=fld('f_prerequisite'), v5=st('phase_dev_test')))


# ── PH3 — van-e mit futtatni a ciklusvégi dev-tesztben ───────────────────────────
# Miért kell: ha a deploy kész, de sem a terv, sem a projekt-tábla állandó készlete nem
# ad `dev-test` sort, a hiány csak a ciklusvégen derült ki — a validálás után, a
# beolvasztás előtt, ahol a terv már csak drifttel változhat. Itt, a tervezés végén olcsó.
# Nem minden ciklusban van mit a telepített rendszeren tesztelni: a `Telepítés`
# alszakasz indokkal kimondhatja (`Dev-teszt: nincs — <indok>`), és akkor a health-check
# a bizonyíték. Csak a hallgatás hiba. Nem kész deploy mellett nincs mit
# telepíteni — a kapu semmit nem követel meg; PR-es úton a telepítés a projekt CI/CD-jéé.
DEV_TEST_NONE_SEP_RE = re.compile(r"^\s*[—–:,-]+\s*")


def _deployment_subsection(plan_text):
    coords = section_body(plan_text, sec("environment_coords")) or ""
    m = re.search(r"^(#{3,4})\s*" + re.escape(sec("plan_deployment")) + r"\b.*$", coords, re.MULTILINE)
    if not m:
        return None
    rest = coords[m.end():]
    end = re.search(r"^#{1," + str(len(m.group(1))) + r"}\s", rest, re.MULTILINE)
    return rest[:end.start()] if end else rest


def dev_test_declared_none(plan_text):
    """(kimondva-e, van-e indok) — a `Telepítés` alszakasz `Dev-teszt: nincs — <indok>` sora."""
    body = _deployment_subsection(plan_text)
    if body is None:
        return False, False
    m = re.search(r"^\s*[-*]?\s*\*\*" + re.escape(fld("f_dev_test")) + r":\*\*[ \t]*(.*)$", body,
                  re.MULTILINE | re.IGNORECASE)
    if not m:
        return False, False
    value = m.group(1).strip().strip("`").strip()
    none = st("dev_test_none").lower()
    if not value.lower().startswith(none):
        return False, False
    reason = DEV_TEST_NONE_SEP_RE.sub("", value[len(none):].lstrip("`").strip())
    return True, bool(reason) and not RC_PLACEHOLDER_RE.match(reason) and reason not in ("…", "...")


def _cycle_dev_test_on(conventions_path):
    """A `Ciklusvégi dev-teszt: igen` (és `ready` deploy) — csak ekkor telepít és dev-tesztel a PR nélküli ciklusvég."""
    from doc_parsers import deploy_state
    try:
        return bool(deploy_state(Path(conventions_path).read_text(encoding="utf-8")).get("cycle_dev_test_run"))
    except (OSError, TypeError):
        return False


def check_dev_test_presence(plan_text, conventions_path, f):
    """PH3 — PR nélküli projektben, `ready` deploy és `Ciklusvégi dev-teszt: igen` mellett van mit futtatni a
    ciklusvégen."""
    if _pr_submission_on(conventions_path) or not deploy_command(conventions_path) \
            or not _cycle_dev_test_on(conventions_path):
        return
    for row in table_rows(plan_text, sec("machine_run_table")):
        phases, ok, _legacy = _phase_set(row[8] if len(row) > 8 else "")
        if ok and "dev-test" in phases:
            return
    from doc_parsers import parse_matrix
    try:
        conv_text = Path(conventions_path).read_text(encoding="utf-8")
    except (OSError, TypeError):
        conv_text = ""
    for row in parse_matrix(conv_text, sec("cv_test_execution")):
        phases, ok, _legacy = _phase_set(row.get("fazis") or "")
        if ok and "dev-test" in phases:
            return
    declared, reasoned = dev_test_declared_none(plan_text)
    if declared and reasoned:
        return
    where = ui("ag_w_subsection", v1=sec('environment_coords'), v2=sec('plan_deployment'))
    if declared:
        f.add("PH3", "03b", ui("ag_ph3_no_reason", where=where, v1=fld('f_dev_test'), v2=st('dev_test_none')))
        return
    f.add("PH3", "03b",
          ui("ag_ph3_nothing", v1="ready", v2=st('phase_dev_test'), where=where, v3=fld('f_dev_test'), v4=st('dev_test_none')))


def check_dev_test_env(plan_text, f):
    """A dev-teszt csak a telepített példány elleni teszt: a gépi tábla `dev-test` fázisú
    sorának `Környezet` cellája nem lehet üres, és egyetlen szava sem lehet lokális (a közös
    `doc_parsers.dev_test_env_local` szabálya — a futtató `--lint`-je ugyanezt méri)."""
    from doc_parsers import dev_test_env_local, parse_matrix
    for row in parse_matrix(plan_text, sec("machine_run_table")):
        phases, ok, _legacy = _phase_set(row.get("fazis") or "")
        raw = (row.get("fazis") or "").strip().lower()
        if not ok or "dev-test" not in phases or raw in ("—", "-", "–"):
            continue
        bad = dev_test_env_local(row.get("kornyezet"))
        if bad:
            f.add("PH3", "03b", ui("ag_dev_test_local", kat=row.get("kategoria") or "?",
                                   env=(row.get("kornyezet") or "").strip() or "—",
                                   v1=", ".join(f"`{w}`" for w in bad), v2=st("phase_dev_test")))


# ── EV12 — a plan kimondja a ciklusvég telepítését ──────────────────────────────
# Miért kell: a telepítés ciklusonként visszatérő információ (mikor, melyik parancs, mely
# dev-test sorok futnak utána), mégsem állt egyik ciklus tervében sem. WARN, nem FAIL: a
# hiány nem mindig hiba. PR-es úton nem kötelező (ott a telepítés a projekt CI/CD-jéé).
def check_deployment_subsection(plan_text, conventions_path, f):
    """EV12 — a `Telepítés` alszakasz megléte PR nélküli, deploy-szekciós projektben, `Ciklusvégi dev-teszt: igen`
    mellett."""
    if _pr_submission_on(conventions_path) or not deploy_command(conventions_path) \
            or not _cycle_dev_test_on(conventions_path):
        return
    coords = section_body(plan_text, sec("environment_coords"))
    if re.search(r"^#{3,4}\s*" + re.escape(sec("plan_deployment")), coords or "", re.MULTILINE):
        return
    f.suggest("EV12", "03",
              ui("ag_ev12", v1=sec('environment_coords'), v2=sec('plan_deployment'), v3=fld('f_deploy_command'), v4=sec('cv_deploy'), v5=st('phase_dev_test')))


# ── R1 — útvonal-formátum (RP1) ───────────────────────────────────────────────
# A tervezési dokumentumokban a kód-/fájl-hivatkozás a REPÓ GYÖKERÉHEZ képest
# relatív (a parancsok ott futnak, és a kapu is oda oldja fel a horgonyokat), a
# dokumentum-link pedig a fájl saját könyvtárához képest. A repón belüli fájlra
# abszolút és `file://` útvonal nem érvényes: más gépen és CI-ben értelmetlen. A
# projekten kívüli fájl (egy másik repó) útvonala viszont épp abszolút: a repóból
# kifelé mutató `../` egy másik klón-elrendezésben csendben máshová mutat.
# Ez a check csak a BIZTOSAN hibás alakokat jelzi — az endpoint-útvonalakat
# (`/api/v1/...`) és a konténer-belső útvonalakat nem bántja.

FILE_URI_RE = re.compile(r"file:///?[^\s`\)\]]+")
PLACEHOLDER_PATH_RE = re.compile(r"(?<![\w.])(?:/path/to/|<projekt>/|<project>/|/абс)[^\s`\)\]\|]*")
MD_ABS_LINK_RE = re.compile(r"\]\((/[^)\s]*|file://[^)\s]*|[A-Za-z]:[\\/][^)\s]*)\)")
ABS_REPO_PATH_RE = re.compile(r"(?<![\w.:/])/((?:[\w.-]+/)+[\w.-]+\.[A-Za-z0-9]{1,5})(?![\w/])")
# A repóból kifelé mutató relatív alak: egy `../` kezdetű útvonal. A backtickben és a
# parancs-kódblokkban a repó gyökeréből oldódik fel (ott fut a parancs), a markdown-link
# célja a dokumentum mappájából. Csak a parancs-blokk számít: egy `ts`/`py` kódrészlet
# `import '../lib'`-je a forrásfájlhoz képest relatív, nem a gyökérhez.
REL_UP_RE = re.compile(r"(?<![\w./-])((?:\.\./)+[^\s`'\")\]|,;]*)")
INLINE_CODE_RE = re.compile(r"`([^`\n]+)`")
MD_REL_UP_LINK_RE = re.compile(r"\]\((\.\./[^)\s#]*)")
COMMAND_FENCES = {"", "bash", "sh", "shell", "console", "zsh", "powershell", "ps1", "pwsh", "cmd", "bat"}
R1_MAX_PER_DOC = 10


def outside_target(repo_abs, base_abs, rel):
    """A `base_abs`-ból feloldott `rel` abszolút alakja, ha a repón kívül esik; különben None."""
    target = os.path.normpath(os.path.join(base_abs, rel.split(":", 1)[0]))
    try:
        inside = os.path.commonpath([repo_abs, target]) == repo_abs
    except ValueError:
        inside = False
    return None if inside else target


def outward_paths(line, in_fence, fence_lang, repo_abs, doc_dir):
    """A sor repóból kifelé mutató relatív útvonalai: [(érték, a feloldott abszolút alak)].
    A dokumentum mappájából egy létező, repón belüli fájlra oldódó alak (a régi fájl-relatív
    horgony) nem ez az eset — azt az `A2c` javaslata kezeli."""
    hits = []
    if in_fence:
        spans = [line] if fence_lang in COMMAND_FENCES else []
    else:
        spans = INLINE_CODE_RE.findall(line)
    for span in spans:
        for m in REL_UP_RE.finditer(span):
            rel = m.group(1)
            target = outside_target(repo_abs, repo_abs, rel)
            if target is None:
                continue
            local = os.path.normpath(os.path.join(doc_dir, rel.split(":", 1)[0]))
            if outside_target(repo_abs, doc_dir, rel) is None and os.path.exists(local):
                continue
            hits.append((rel, target))
    if not in_fence:
        for m in MD_REL_UP_LINK_RE.finditer(line):
            target = outside_target(repo_abs, doc_dir, m.group(1))
            if target is not None:
                hits.append((m.group(1), target))
    return hits


def repo_root_variants(repo_root):
    """A repó gyökerének abszolút alakjai (posix + Windows backslash). Ha egy
    tervezési dokumentum ezt tartalmazza, az BIZTOSAN hibás: gép-specifikus, és
    a hivatkozás relatív alakja triviálisan előáll belőle. Ez a check nem egy
    prefix-listára épül, tehát bármilyen mappaszerkezetnél (pl. `/opt/projects/…`,
    `/data/repos/…`) fog — és a repón kívüli abszolút útvonalat nem bántja."""
    try:
        absolute = repo_root.resolve()
    except OSError:
        return []
    text = str(absolute)
    if text in (".", "/", ""):
        return []
    variants = {text, text.replace("\\", "/")}
    if "/" in text:
        variants.add(text.replace("/", "\\"))
    return [v for v in variants if len(v) > 1]


def check_path_format(docs, repo_root, f):
    """R1 (RP1) — a tervezési dokumentumok útvonalai. A `docs` elemei: (név, szöveg, fázis,
    a dokumentum útja). A repó gyökerének abszolút alakja, a `file://` és a placeholder alak
    mindenhol hiba (kódblokkban is); a repó gyökerén kívüli abszolút útvonal nem (a projekten
    kívüli fájlé épp az); a repóból kifelé mutató `../` hiba; a „gyökér-abszolút
    repó-útvonal" alakot csak kódblokkon KÍVÜL jelezzük, mert egy parancsban a
    konténer-belső `/opt/app/...` útvonal jogos lehet."""
    roots = repo_root_variants(repo_root)
    repo_abs = str(repo_root.resolve())
    try:
        top_level = {e.name for e in repo_root.iterdir() if e.is_dir() and not e.name.startswith(".")}
    except OSError:
        top_level = set()

    for doc, text, phase, *doc_path in docs:
        doc_dir = str(Path(doc_path[0]).resolve().parent) if doc_path else repo_abs
        hits, in_fence, fence_lang = 0, False, ""
        for lineno, line in enumerate(text.splitlines(), start=1):
            fm = FENCE_RE.match(line)
            if fm:
                in_fence = not in_fence
                fence_lang = fm.group(1).lower() if in_fence else ""
                continue
            found = []
            # A repó gyökerének abszolút alakja MINDIG hiba — kódblokkban is.
            for root in roots:
                if root in line:
                    found.append((root[:70], ui("ag_c043")))
                    break
            for m in FILE_URI_RE.finditer(line):
                found.append((m.group(0)[:70], ui("ag_c039")))
            for m in PLACEHOLDER_PATH_RE.finditer(line):
                found.append((m.group(0)[:70], ui("ag_c041")))
            for rel, target in outward_paths(line, in_fence, fence_lang, repo_abs, doc_dir):
                found.append((rel[:70], ui("ag_c046", abs=target)))
            if not in_fence:
                for m in MD_ABS_LINK_RE.finditer(line):
                    found.append((m.group(1)[:70], ui("ag_c044")))
                for m in ABS_REPO_PATH_RE.finditer(line):
                    # Hiba, ha a vezető `/` nélkül LÉTEZŐ repó-fájlra mutat, VAGY ha az
                    # első szegmense a repó egy létező gyökér-mappája — ez utóbbi a
                    # tervekben gyakori „még nem létező, de tervezett fájl" eset
                    # (`/src/auth/token-store.ts`), amit a puszta létezés-check nem fog.
                    # A konténer-belső `/opt/app/config.yaml` így sem sül el:
                    # `opt/` nem gyökér-mappája a repónak.
                    rel = m.group(1)
                    if (repo_root / rel).is_file() or rel.split("/", 1)[0] in top_level:
                        found.append((m.group(0)[:70], ui("ag_c045", rel=rel)))
            if found:
                # Egy sorra több minta is illeszkedhet (pl. `file://` + abszolút
                # markdown-link ugyanarra az útvonalra). A fixernek EGY tétel kell
                # soronként — a legspecifikusabb, a `found` sorrendje szerint.
                value, why = found[0]
                extra = ui("ag_c034", v1=len(found) - 1) if len(found) > 1 else ""
                hits += 1
                if hits <= R1_MAX_PER_DOC:
                    f.add("R1", phase, ui("ag_path_format", doc=doc, lineno=lineno, why=why, value=value, extra=extra))
        if hits > R1_MAX_PER_DOC:
            f.add("R1", phase, ui("ag_more_path_errors", doc=doc, v1=hits - R1_MAX_PER_DOC))


# ── G1 — a kapu-konfiguráció együtt mozog a struktúrával (GC1) ────────────────
# Valós hibamód: a ciklus átalakítja a `test-report/` szerkezetét (vagy a
# riport-parancsokat), és a `specs/test-conventions.md`-t frissíti — a
# `conventions.md` `## Teszt-riportolás` tábláját viszont nem. A 07 TR3 kapuja
# ezt a táblát olvassa, tehát a régi helyen keresi a riportot, és a validálás
# bukik: a hiba két fázissal a keletkezése UTÁN derül ki.
#
# Gépies jelzés: a `conventions.md`-ben deklarált riport-artefaktumok közül
# egyet sem nevezi meg a plan/tasks, MIKÖZBEN a ciklus a riport-struktúrához
# hozzáér — és a `conventions.md` nem szerepel a tervezett módosítások közt.

REPORT_SECTION_RE = re.compile(r"^##\s+" + re.escape(sec("cv_test_reporting")) + r"\s*$",
                               re.IGNORECASE | re.MULTILINE)
TEST_REPORT_PATH_RE = re.compile(r"test-report/[\w./-]*")
EMPTY_ARTIFACT_VALUES = {"", "-", "–", "—", "n/a", "na", "nincs", "none"}
CONVENTIONS_REF_RE = re.compile(r"(?<!test-)conventions\.md")


def declared_report_artifacts(conventions_text):
    """A `conventions.md` `## Teszt-riportolás` táblájának utolsó oszlopa."""
    body = section_body(conventions_text, sec("cv_test_reporting"))
    out = []
    for cells in (table_rows_by_header(body, [fld("f_test_category").lower()])
                  or table_rows(body, sec("cv_test_reporting"))):
        value = cells[-1].strip().strip("`").strip() if cells else ""
        if value and value.lower() not in EMPTY_ARTIFACT_VALUES:
            out.append(value)
    return out


def check_gate_config_moves(plan_text, tasks_text, conventions_path, f):
    """G1 (GC1) — ha a ciklus a riport-struktúrához hozzáér, a `conventions.md`
    érintett szekciója is a tervezett módosítások közt van-e."""
    if not conventions_path or not conventions_path.is_file():
        return
    conv = conventions_path.read_text(encoding="utf-8", errors="replace")
    if not REPORT_SECTION_RE.search(conv):
        return  # a 00 kötelező szekciója hiányzik — azt a 07 TR3 kapuja jelzi
    artifacts = declared_report_artifacts(conv)
    if not artifacts:
        return

    docs = plan_text + "\n" + tasks_text
    # Hozzáér-e a ciklus a riport-struktúrához? (a keretrendszer által amúgy is
    # használt útvonalak nem számítanak: azokat minden ciklus említi)
    framework_owned = ("test-report/implement/check-log.md", "test-report/validation-report.md",
                       "test-report/code-review.md", "test-report/validate/failure-counter.json",
                       "test-report/validate/validation-report.md")
    touches = [
        m.group(0) for m in TEST_REPORT_PATH_RE.finditer(docs)
        if not any(m.group(0).startswith(x) for x in framework_owned)
    ]
    if not touches:
        return

    plan_norm = " ".join(docs.split())
    missing = [a for a in artifacts if a.strip("/") not in plan_norm]
    if not missing:
        return
    # FIGYELEM: `"conventions.md" in "test-conventions.md"` IGAZ — a két regiszter
    # összekeverése épp az a hiba, amit ez a check keres, ezért a mintának
    # kizárnia kell a `test-` prefixet.
    plans_conventions = bool(
        CONVENTIONS_REF_RE.search(section_body(plan_text, sec("planned_changes"))))
    if plans_conventions:
        f.note("GATE_CONFIG", ui("ag_gc1_ok", v1=', '.join(missing[:3])))
        return
    f.add("G1", "03", ui("ag_gc1", v1=touches[0], v2=', '.join(f'`{a}`' for a in missing[:3])))


# A leltár-sorok belső jelölője → a kiírt címke a projekt nyelvén. Az öt, a subagent
# promptja által is idézett jelölő a státusz-szótárból jön (ugyanazt idézi a prompt).
_KIND_STATUS = {"ARTIFACT": "mk_artifact", "ANCHOR": "mk_anchor", "TONE": "mk_tone_suspect",
                "TEST_PROMISE": "mk_test_promise", "DESTRUCTIVE": "mk_destructive"}


def kind_label(kind):
    if kind in _KIND_STATUS:
        return st(_KIND_STATUS[kind])
    return ui("ag_kind_" + kind.lower(), _default=f"[{kind}]")


def kind_is_table(kind):
    """A leltár tábla-sorai (MÁTRIX*, TÁMOGATÓ*) külön blokkban jelennek meg,
    ezért a `## Leltár` felsorolásból ki kell szűrni őket."""
    return kind.startswith("MATRIX") or kind.startswith("SUPPORT")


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

# ── Szeletelés (SH1) ─────────────────────────────────────────────────────────
# Miért kell: a szemantikai diagnózist HÁROM párhuzamos analyzer-kör viszi
# (1+3., 2+5. és 4. kategória). Ha mindhárom a teljes spec+plan+tasks+conventions
# négyest olvassa, a párhuzamosság eltelt időt nyer, de a token-költséget
# megháromszorozza. Ez a blokk determinisztikusan kimetszi minden körnek a SAJÁT
# bemenetét — ugyanaz az elv, mint a leltárnál (AG3): a subagent ne keressen,
# hanem ítéljen.
#
# A szelet-fájl FEJLÉCE szándékosan nyelvfüggetlen ASCII (`SOURCE-DOCS:`,
# `MISSING-SECTIONS:`, `SLICE-CUT`): ugyanez a script írja magyar és angol
# prompt-nyelv mellett is, a TÖRZSE pedig a projekt szövegének szó szerinti
# másolata — ott a projekt nyelve érvényesül, fordítás nélkül.
#
# A `*` érték = a TELJES dokumentum (nincs értelme szekcióra vágni).
SLICES = {
    "s1-dup-underspec": {
        "scope": "categories 1+3 (duplication, under-specification) — finding prefix: AF",
        "spec.md": ["components_behavior", "definition_of_done", "test_specification",
                    "schema_artifacts", "out_of_scope", "spec_temp_structures"],
        "plan.md": ["planned_changes", "affected_components", "schema_artifacts",
                    "new_dependencies", "test_specification", "testing_strategy",
                    "verification_strategy", "risks_and_decisions",
                    "spec_coverage", "reverse_coverage"],
        "tasks.md": ["*"],
        "conventions.md": [],
    },
    "s2-coverage": {
        "scope": "categories 2+5 (ambiguity/measurability, coverage interpretation) — finding prefix: AC",
        "spec.md": ["definition_of_done", "components_behavior", "test_specification",
                    "out_of_scope"],
        "plan.md": ["spec_coverage", "reverse_coverage", "test_specification",
                    "config_lifecycle", "environment_coords", "machine_run_table"],
        "tasks.md": ["*"],
        "conventions.md": [],
    },
    "s3-conventions": {
        "scope": "category 4 (convention conflict) — finding prefix: AN",
        "spec.md": [],
        "plan.md": ["goal_and_approach", "planned_changes", "new_dependencies",
                    "config_build_changes", "testing_strategy", "verification_strategy",
                    "machine_run_table", "environment_coords", "risks_and_decisions"],
        "tasks.md": [],
        "conventions.md": ["*"],
    },
}
# Az analízis MINDEN fájlja a ciklus `analyze/` almappájában él (analyze-report.md,
# analyze-task.md, slices/). A szeletek külön alkönyvtárba mennek, ami elrejti magát a git elől.
ANALYZE_DIR_NAME = "analyze"
SLICE_DIR_NAME = "slices"
SLICE_DOCS = ("spec.md", "plan.md", "tasks.md", "conventions.md")


def _slice_part(doc, text, key):
    """Egy szekció kimetszése a CÍMSORÁVAL együtt. Visszaad: (blokk, hiányzik?)."""
    if key == "*":
        return f"<!-- SLICE-CUT: {doc} (whole document) -->\n{text.strip()}\n", None
    title = sec(key)
    body = section_body(text, title)
    if not body.strip():
        return None, f"{doc} § {title}"
    return f"<!-- SLICE-CUT: {doc} § {title} -->\n## {title}\n{body.strip()}\n", None


def _section_range(text, title_substr):
    """(első törzs-sor, vége) 0-alapú sorindexek a `section_body` szabályai szerint, vagy None."""
    lines = text.splitlines()
    start = level = None
    in_fence = False
    for i, line in enumerate(lines):
        if re.match(r"^\s*(```|~~~)", line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = HEADING_RE.match(line)
        if not m:
            continue
        if start is None:
            if title_substr in m.group(2):
                start, level = i, len(m.group(1))
            continue
        if len(m.group(1)) <= level:
            return start, i
    return (start, len(lines)) if start is not None else None


_CLOSE_TAG = "05-analyze"
# A változás „nagy”, ha egy dokumentum sorainak legalább ekkora része érintett:
# ilyenkor a szűkítés többet rejtene el, mint amennyit megtakarít.
LARGE_CHANGE_RATIO = 0.5


def _cycle_tag(cycle):
    """A ciklus commit-jelölője (`cycle-12`, `cycle-12.1`) a mappanévből (`cycle_ids`)."""
    from cycle_ids import ident, parse
    cid = parse(cycle.resolve().name)
    return ident(cid) if cid else None


def _git(cycle, *argv):
    import subprocess
    try:
        proc = subprocess.run(["git", "-C", str(cycle), *argv], capture_output=True,
                              text=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return None
    return proc.stdout if proc.returncode == 0 else None


def closing_commit(cycle):
    """A ciklus utolsó `cycle-NN: 05-analyze` commitja, vagy None. Átszámozás után a régi számú is
    (`cycle_ids.find_commits`: a ciklus mappáját érintő commitok közül)."""
    from cycle_ids import find_commits
    if not _cycle_tag(cycle):
        return None
    top = (_git(cycle, "rev-parse", "--show-toplevel") or "").strip()
    if not top:
        return None
    hits = find_commits(top, cycle.resolve().name, re.escape(_CLOSE_TAG))
    return hits[0][0] if hits else None


def changed_lines_since(cycle, since):
    """({dok: {0-alapú sorindexek a mostani szövegben}}, megjegyzés) — a megadott commit
    óta. None az első elemben = nincs szűkítés (nagy változás vagy nincs commit)."""
    commit = closing_commit(cycle) if since == "auto" else since
    if not commit:
        return None, ui("ag_c019")
    changed, large = {}, []
    for doc in ("spec.md", "plan.md", "tasks.md"):
        out = _git(cycle, "diff", "-U0", commit, "--", doc)
        if out is None:
            return None, ui("ag_w_diff_failed", v1=commit[:10])
        idx = set()
        for m in re.finditer(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@", out, re.MULTILINE):
            start, count = int(m.group(1)), int(m.group(2) or "1")
            if count == 0:
                idx.add(max(start - 1, 0))       # törlés: a helye utáni sor
            else:
                idx.update(range(start - 1, start - 1 + count))
        total = len(read(cycle / doc).splitlines()) if (cycle / doc).is_file() else 0
        if total and len(idx) >= LARGE_CHANGE_RATIO * total:
            large.append(doc)
        changed[doc] = idx
    if large:
        return None, (ui("ag_c020", v1=commit[:10], v2=', '.join(large)))
    n = sum(len(v) for v in changed.values())
    return changed, ui("ag_c003", v1=commit[:10], n=n, v2=', '.join(f'{d}: {len(v)}' for d, v in changed.items()))


def rerun_check(cycle):
    """`--rerun-check`: változott-e a három tervezési dokumentum a lezáró commit óta."""
    commit = closing_commit(cycle)
    if not commit:
        print(ui("ag_no_close_commit", v1=_cycle_tag(cycle), p_CLOSE_TAG=_CLOSE_TAG))
        return 2
    out = _git(cycle, "diff", "--stat", commit, "--", "spec.md", "plan.md", "tasks.md")
    if out is None:
        print(ui("ag_diff_failed"), file=sys.stderr)
        return 2
    if not out.strip():
        print(ui("ag_unchanged", v1=commit[:10]))
        return 0
    print(ui("ag_changed_since", v1=commit[:10], v2=out.rstrip()))
    return 1


def archive_run(cycle):
    """`--archive-run`: az `analyze/` meglévő tartalma az `analyze/archive/run-NN/` mappába."""
    import shutil
    base = cycle / ANALYZE_DIR_NAME
    if not base.is_dir():
        print(ui("ag_nothing_to_archive_missing", base=base))
        return 0
    items = [p for p in sorted(base.iterdir()) if p.name not in ("archive", SLICE_DIR_NAME)]
    if not items:
        print(ui("ag_nothing_to_archive_empty", base=base))
        return 0
    arch = base / "archive"
    nums = [int(m.group(1)) for p in (arch.iterdir() if arch.is_dir() else [])
            for m in [re.match(r"run-(\d+)$", p.name)] if m]
    dest = arch / f"run-{(max(nums) + 1 if nums else 1):02d}"
    dest.mkdir(parents=True)
    for item in items:
        target = dest / item.name
        if _git(cycle, "mv", str(item.resolve()), str(target.resolve())) is None:
            shutil.move(str(item), str(target))
    print(ui("ag_archived", v1=dest.as_posix(), v2=len(items)))
    return 0


def _changed_top_sections(doc, text, hit):
    """A `*` (teljes dokumentum) rész változás-szeletben: csak a változott sorokat
    tartalmazó `##` szakaszok (a fejléc-rész a címsor előtt, ha ott változott)."""
    lines = text.splitlines()
    starts = [i for i, l in enumerate(lines) if l.startswith("## ")] + [len(lines)]
    bounds = [(0, starts[0])] + list(zip(starts[:-1], starts[1:]))
    out = []
    for a, b in bounds:
        if b > a and any(a <= i < b for i in hit):
            title = lines[a][3:].strip() if lines[a].startswith("## ") else "(header)"
            out.append(f"<!-- SLICE-CUT: {doc} § {title} (changed) -->\n"
                       + "\n".join(lines[a:b]).strip() + "\n")
    return out


def emit_slices(cycle, texts, changed=None, since=None):
    """A három szemantikai analyzer-kör bemenetének kiírása.

    `changed` ({dok: sorindexek}) mellett csak azok a szakaszok kerülnek a szeletbe,
    amelyekben a sorok változtak (`--since`); a változás nélküli szelet nem készül
    el, és a visszaadott útvonala None — az `05` azt a kört nem indítja.

    A mappa ÖNMAGÁT rejti el a git elől (`.gitignore` = `*`), ezért a fázis-záró
    `git add specs/cycle-NN-<name>/` nem stage-eli, és a munkafa tisztaság-
    ellenőrzését sem zavarja meg. Visszaad: [(név, útvonal, scope, hiányzók)]."""
    out_dir = cycle / ANALYZE_DIR_NAME / SLICE_DIR_NAME
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / ".gitignore").write_text("*\n", encoding="utf-8")

    written = []
    for name, spec_def in SLICES.items():
        parts, missing, used_docs = [], [], []
        for doc in SLICE_DOCS:
            keys = spec_def.get(doc) or []
            if not keys or not texts.get(doc, "").strip():
                continue
            if changed is not None:
                hit = changed.get(doc, set())
                if not hit:
                    continue
                keep = []
                for key in keys:
                    rng = (0, len(texts[doc].splitlines())) if key == "*" else \
                        _section_range(texts[doc], sec(key))
                    if rng and any(rng[0] <= i < rng[1] for i in hit):
                        keep.append(key)
                keys = keep
                if not keys:
                    continue
            used_docs.append(doc)
            for key in keys:
                if changed is not None and key == "*":
                    parts.extend(_changed_top_sections(doc, texts[doc], changed.get(doc, set())))
                    continue
                block, gap = _slice_part(doc, texts[doc], key)
                if gap:
                    missing.append(gap)
                else:
                    parts.append(block)
        if changed is not None and not parts:
            stale = out_dir / f"{name}.md"
            if stale.exists():
                stale.unlink()
            written.append((name, None, spec_def["scope"], []))
            continue
        header = [
            f"# SLICE: {name}",
            f"# SCOPE: {spec_def['scope']}",
            f"# SOURCE-DOCS: {', '.join(used_docs) or '-'}",
            f"# ABSENT-SECTIONS: {'; '.join(missing) if missing else 'none'}",
            "# RULE: verbatim extract of the cycle's design documents. Judge from this file.",
            "#       An ABSENT section is either optional in this cycle, or already reported by",
            "#       the mechanical gate (S1/S2) — do NOT go hunting for it. Read from the source",
            "#       document only if you genuinely need it, and say so in your report.",
        ]
        if changed is not None:
            header += [f"# CHANGED-SINCE: {since}",
                       "# SCOPE-RULE: only the sections changed since the closing commit of the",
                       "#       previous run are cut here. Judge the change and its direct effect;",
                       "#       the unchanged rest was analysed in the archived run."]
        header += [""]
        path = out_dir / f"{name}.md"
        path.write_text("\n".join(header) + "\n".join(parts), encoding="utf-8")
        written.append((name, path, spec_def["scope"], missing))
    return written



# ── A kapu tételeinek azonosítója és az iteráció kapu-naplója ─────────────────
GATE_RECORD_NAME = "gate-findings.md"
TEST_ID_TOKEN_RE = re.compile(r"\b(?:TS|TC)-\d+\b")


def number_gate_items(f):
    """A kapu tételei `G-NN` azonosítóval: előbb a blokkolók, aztán a nem
    blokkolók, egy futáson belül folyamatos számozással."""
    out, n = [], 0
    for sev, items in (("must", f.items), ("nice", f.suggestions)):
        for code, phase, message in items:
            n += 1
            out.append((f"G-{n:02d}", sev, code, phase, message))
    return out


def iteration_dir(cycle, n):
    return cycle / ANALYZE_DIR_NAME / f"iter-{n:02d}"


def write_gate_record(cycle, n, gate_items, design_text):
    """Az iteráció kapu-naplója (gépi rekord, nem kézzel írandó): a kapu tételei
    és a tervezési dokumentumokban a DIAGNÓZIS pillanatában létező `TS-NN` /
    `TC-NN` azonosítók. A riport-kapu (RC4, RC7) ebből dolgozik: egy kapu-tétel
    nem tűnhet el az iteráció táblájából, és a „hogyan lenne helyes" mező nem
    hivatkozhat a javításkor született azonosítóra."""
    d = iteration_dir(cycle, n)
    d.mkdir(parents=True, exist_ok=True)
    ids = sorted(set(TEST_ID_TOKEN_RE.findall(design_text)))
    lines = [f"# analyze-gate-check.py — iteration {n:02d}", "",
             "<!-- GATE-RECORD: generated by analyze-gate-check.py --iteration; do not edit -->", "",
             "TEST-IDS: " + (" ".join(ids) if ids else "-"), ""]
    for gid, sev, code, phase, message in gate_items:
        lines.append(f"{gid} {sev.upper()} [{code}] ({phase}) {message}")
    path = d / GATE_RECORD_NAME
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path.as_posix()


def read_gate_record(path):
    """→ (teszt-azonosítók halmaza, {G-NN: "must"|"nice"}) vagy None."""
    if not path.is_file():
        return None
    ids, items = set(), {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("TEST-IDS:"):
            ids = set(TEST_ID_TOKEN_RE.findall(line))
            continue
        m = re.match(r"^(G-\d+)\s+(MUST|NICE)\b", line)
        if m:
            items[m.group(1)] = m.group(2).lower()
    return ids, items

# ── RC1–RC10 — az analyze-riport kapuja (--report-only) ────────────────────────
# Miért kell: a riportot ember olvassa, és a hurok minden iterációja ebből
# dönt. Egy éles ciklusban a riport egyetlen összefésült listává zsugorodott:
# nem derült ki, melyik iteráció találta a tételt, két tétel nyom nélkül
# eltűnt, a szöveg távirati töredék volt, a „Must Fix" pedig a felhasználó
# döntésére várt, holott egy része gépi hiba volt. A kapu iterációnként méri:
#
#   RC1  a task-lista = a tábla `kötelező` + `[x]` sorai (sem több, sem kevesebb)
#   RC2  minden elemzés-tétel részletes blokkja megvan, a kötelező mezőkkel
#   RC3  a lezárt iteráció task-listáján minden tétel kész
#   RC4  a tábla teljes: minden említett azonosító benne van, minden kapu-tétel
#        (a kapu-naplóból) benne van, és a `Checks run` darabszámai egyeznek
#   RC5  a `Checks run` hét sora és az `Executability checks` nyolc sora megvan
#   RC6  `Must fix` csak kritérium-kóddal és bizonyítékkal — különben `Suggested`
#   RC7  szöveg-padló: `fájl:sor`, szabálykód nélkül, utólagos azonosító nélkül
#   RC8  a fejléc öt sora kitöltve
#   RC9  `PASS` csak akkor, ha a lezáró iteráció nem hozott javítandót
#   RC10 a döntés szabályai: a nem kért tételt nem kérjük utólag; a két javítás
#        után is visszajövő tétel a felhasználó döntésére vár
#   RC11 (figyelmeztetés, nem blokkol) feltételezésnek tűnő `Must fix`: a szövege
#        keretrendszer- vagy függőség-alapértelmezésre hivatkozik, és a bizonyítéka
#        csak a ciklus dokumentumaira mutat, a repóra (teszt, konfiguráció, kód,
#        projekt-dokumentáció) nem. Heurisztika — egy jogos `Must fix`-re is
#        szólhat, ezért nem sorol vissza: a tétel marad, a felhasználó látja.

ITEM_LINE_RE = re.compile(r"^\s*-\s*\[([ xX])\]\s+\*\*([A-Z]{1,4}-\d+)\*\*")
STATUS_HEADER_RE = re.compile(r"\*\*" + re.escape(fld("f_status")) + r":?\*\*\s*([A-Z_]+)")
FIELD_LINE_RE_TMPL = r"\*\*{label}:?\*\*:?\s*(.*)"
REPORT_ITEM_ID_RE = re.compile(r"\b(?:AF|AC|AN|AX|G)-\d{2,}\b")
DETAIL_START_RE = re.compile(r"^\s*-\s*\*\*((?:AF|AC|AN|AX|G)-\d{2,})\*\*(.*)$")
DETAIL_FIELD_RE = re.compile(r"^\s*\*\*([^*]+?):\*\*[ \t]*(.*)$")
FILE_LINE_RE = re.compile(r"[\w./-]+\.[A-Za-z0-9]{1,6}:\d+")
# RC11 — keretrendszer-alapértelmezésre utaló szöveg, és a ciklus saját dokumentumai
# (ezek nem a repó alátámasztásai: egy feltevést a terv magáról nem igazolhat)
FRAMEWORK_DEFAULT_RE = re.compile(r"alapértelmez|\bdefaults?\b|\bby default\b", re.IGNORECASE)
CYCLE_DOC_NAMES = {"spec.md", "plan.md", "tasks.md", "spec-plan.md", "roadmap.md",
                   "analyze-report.md", "analyze-task.md"}


def _is_repo_ref(ref):
    path = ref.rsplit(":", 1)[0]
    return not path.startswith("specs/") and path.rsplit("/", 1)[-1] not in CYCLE_DOC_NAMES
MK_RE = re.compile(r"\bMK([1-6])\b")
# A termék saját szabálykódjai, amelyek a felhasználónak szóló szövegben nem
# állhatnak. A két karakteres kódok (`A1`, `T3`, `C1` …) csak zárójelben vagy
# backtickben számítanak: szabad szövegben túl sok a valódi egyezés (egy `T3`
# task-szám, egy `S3` tároló), a hosszabbak viszont egyértelműek.
RULE_CODE_RE = re.compile(
    r"\b(?:AR1|TR1|BR1|AD1|LF1|AG[1-4]|SH1|PID1|KX[23]|TP[1-4]|KF1|KO1|GC1|RP1|IP1|CD1|AV1|DS4|GS1|"
    r"TS[1-8]|TA1|WY1|TI[12]|TX1|TT1|PH[12]|GA1|EV(?:10|[1-9])|TMP[1-5]|SC[1-3]|RC(?:10|[1-9])|MK[1-6]|A2[bc])\b"
    r"|[(`](?:P[1-5]|T[1-6]|D[12]|S[1-3]|A[1-3]|C[1-6]|V[12]|R1|G1)[)`]"
)


def parse_checklist_items(text):
    """Pipálható tételek (`- [ ] **AF-01** ...`) a szöveg TELJES egészéből —
    a jelölt (`[x]`), az azonosító és a bullet utáni, a következő tételig vagy
    címsorig tartó törzs."""
    items, cur = [], None
    for line in text.splitlines():
        m = ITEM_LINE_RE.match(line)
        if m:
            if cur is not None:
                items.append(cur)
            cur = {"id": m.group(2), "checked": m.group(1).lower() == "x", "body": [line]}
            continue
        if line.startswith("#"):
            if cur is not None:
                items.append(cur)
                cur = None
            continue
        if cur is not None:
            cur["body"].append(line)
    if cur is not None:
        items.append(cur)
    for it in items:
        it["body"] = "\n".join(it["body"])
    return items


def _field_value(body, field_key):
    label = fld(field_key)
    m = re.search(FIELD_LINE_RE_TMPL.format(label=re.escape(label)), body)
    return m.group(1).strip() if m else None


def _norm(cell):
    return re.sub(r"[`*_]", "", cell or "").strip().lower()


def _blocks(text, level, title_re):
    """Az adott szintű címsorok blokkjai: [(match, törzs)] — a törzs a
    következő azonos vagy magasabb szintű címsorig tart."""
    lines = text.splitlines()
    heads = [(i, re.match(r"^(#{1,6})\s+(.*)$", l)) for i, l in enumerate(lines)]
    heads = [(i, m) for i, m in heads if m]
    out = []
    for idx, (i, m) in enumerate(heads):
        if len(m.group(1)) != level:
            continue
        tm = title_re.match(m.group(2))
        if not tm:
            continue
        end = len(lines)
        for j, m2 in heads[idx + 1:]:
            if len(m2.group(1)) <= level:
                end = j
                break
        out.append((tm, "\n".join(lines[i + 1:end])))
    return out


def _sub(block, level, title):
    found = _blocks(block, level, re.compile(r"^\s*" + re.escape(title), re.IGNORECASE))
    return found[0][1] if found else None


def _first_table(text):
    """→ (fejléc-cellák, adatsorok) az első markdown táblából, vagy ([], [])."""
    header, rows, seen_sep = [], [], False
    for line in (text or "").splitlines():
        m = TABLE_ROW_RE.match(line)
        if not m:
            if header:
                break
            continue
        if SEPARATOR_ROW_RE.match(line):
            seen_sep = True
            continue
        cells = split_cells(m.group(1))
        if not seen_sep:
            header = cells
        else:
            rows.append(cells)
    return header, rows


def _col(header, key):
    want = fld(key).strip().lower()
    for i, h in enumerate(header):
        if _norm(h) == want:
            return i
    return None


def _cell(row, idx):
    return row[idx].strip() if idx is not None and idx < len(row) else ""


def _severity(cell):
    low = _norm(cell)
    for key, sev in (("must_fix", "must"), ("suggested", "suggested"), ("nice_to_have", "nice")):
        if low.startswith(st(key).lower()):
            return sev
    return None


def _decision(cell):
    low = _norm(cell).replace(" ", "")
    if low == "[x]":
        return "yes"
    if low in ("[]", "[ ]"):
        return "no"
    low = _norm(cell)
    if low.startswith(st("an_mandatory").lower()):
        return "mandatory"
    if low.startswith(st("an_your_decision").lower()):
        return "decide"
    return None


ANALYSIS_CATEGORIES = ("cat_duplication", "cat_ambiguity", "cat_underspec", "cat_convention",
                       "cat_coverage", "cat_executability")
CHECK_ROWS = ANALYSIS_CATEGORIES + ("cat_gate",)


def _category(cell):
    low = _norm(cell)
    for key in CHECK_ROWS:
        if low.startswith(st(key).lower()):
            return key
    return None


def _details(text):
    """A `Részletek` blokkjai: {azonosító: {"head": fejsor, "fields": {címke: érték}}}."""
    out, cur, field = {}, None, None
    for line in (text or "").splitlines():
        m = DETAIL_START_RE.match(line)
        if m:
            cur = {"head": m.group(2), "fields": {}}
            out[m.group(1)] = cur
            field = None
            continue
        if cur is None:
            continue
        fm = DETAIL_FIELD_RE.match(line)
        if fm:
            field = fm.group(1).strip()
            cur["fields"][field] = fm.group(2).strip()
            continue
        if field and line.strip():
            cur["fields"][field] = (cur["fields"][field] + " " + line.strip()).strip()
    return out


def _filled(value):
    return bool(value) and not RC_PLACEHOLDER_RE.match(value.strip()) and value.strip() not in ("…", "...")


RC_PLACEHOLDER_RE = re.compile(r"^<.*>$")


def _iterations(report_text):
    title = re.compile(r"^\s*" + re.escape(sec("an_iteration")) + r"\s+(\d+)\b", re.IGNORECASE)
    return [(int(m.group(1)), body) for m, body in _blocks(report_text, 3, title)]


def _findings_table(block):
    body = _sub(block, 4, sec("an_findings"))
    header, rows = _first_table(body)
    cols = {k: _col(header, k) for k in ("f_an_id", "f_category", "f_severity", "f_an_short",
                                          "f_target_phase", "f_user_requested")}
    out = []
    for row in rows:
        ids = REPORT_ITEM_ID_RE.findall(_cell(row, cols["f_an_id"]))
        if not ids:
            continue  # sablonsor / üres sor
        out.append({"id": ids[0], "aliases": ids[1:], "category": _category(_cell(row, cols["f_category"])),
                    "severity_cell": _cell(row, cols["f_severity"]),
                    "severity": _severity(_cell(row, cols["f_severity"])),
                    "short": _cell(row, cols["f_an_short"]),
                    "decision_cell": _cell(row, cols["f_user_requested"]),
                    "decision": _decision(_cell(row, cols["f_user_requested"]))})
    missing_cols = [fld(k) for k, v in cols.items() if v is None] if header else []
    return body, out, missing_cols


def _count_findings(cell):
    low = _norm(cell)
    per = {}
    for num, label in re.findall(r"(\d+)\s*(" + "|".join(re.escape(st(k).lower()) for k in
                                 ("must_fix", "suggested", "nice_to_have")) + r")", low):
        sev = _severity(label)
        per[sev] = per.get(sev, 0) + int(num)
    if per:
        return sum(per.values()), per
    m = re.match(r"^\s*(\d+)", low)
    return (int(m.group(1)), None) if m else (None, None)


SHA_RE = re.compile(r"\b[0-9a-f]{7,40}\b")


def check_analyzed_state(cycle, value, f):
    """RC8 — az `Elemzett állapot` első SHA-ja a fő branch-é: a fő branch (`origin/main`, távoli
    nélkül `main`) történetének része kell legyen. A `06` ezt veti össze a mai fő branch-csel; egy
    ide írt ciklus-ági csúcs a `06`-ot alaptalanul megállítaná. A később előrement fő branch nem
    találat (a régi csúcs az új őse); No-VCS (`—`) és git nélkül a sor kimarad."""
    m = SHA_RE.search(value)
    if not m:
        return
    main = next((ref for ref in ("origin/main", "main") if _git(cycle, "rev-parse", "--verify", "-q", ref)), None)
    if not main:
        return
    full = _git(cycle, "rev-parse", "--verify", "-q", m.group(0) + "^{commit}")
    if not full or _git(cycle, "merge-base", "--is-ancestor", full.strip(), main) is None:
        f.add("RC8", "05", ui("ag_report_state_sha", v1=fld("f_analyzed_state"), sha=m.group(0), ref=main))


def check_report(cycle, report_text, f):
    """RC1–RC10 — lásd a blokk fejléc-kommentjét."""
    status_m = STATUS_HEADER_RE.search(report_text)
    status = status_m.group(1) if status_m else None
    iterations = _iterations(report_text)

    # RC8 — a fejléc öt sora
    head = report_text.split("\n## ", 1)[0]
    # A gyakorló elfogadás (`<status:pass_training>`): csak gyakorló telepítésben ismert státusz.
    import training_banner
    training = training_banner.training_mode()
    raw_status = _field_value(head, "f_status") or ""
    if training_banner.is_training_pass(raw_status):
        if training:
            status = "PASS_TRAINING"
        else:
            status = None
            f.add("RC8", "05", ui("ag_report_training_status", v1=fld('f_status'), v2=raw_status.strip()))
    elif status not in ("IN_PROGRESS", "PASS", "FAIL"):
        f.add("RC8", "05", ui("ag_report_status_bad", v1=fld('f_status')))
    for key in ("f_run_at", "f_current_step", "f_iterations", "f_analyzed_state"):
        val = _field_value(head, key)
        if not val or "<" in val:
            f.add("RC8", "05", ui("ag_report_header_line", v1=fld(key)))
    check_analyzed_state(cycle, _field_value(head, "f_analyzed_state") or "", f)
    it_val = _field_value(head, "f_iterations") or ""
    m = re.match(r"^\s*(\d+)\s*/\s*(\d+)", it_val)
    if not iterations:
        f.add("RC8", "05", ui("ag_report_no_iteration", v1=sec('an_iteration')))
        return
    if m and int(m.group(1)) != len(iterations):
        f.add("RC8", "05", ui("ag_report_iteration_count", v1=fld('f_iterations'), v2=m.group(1), v3=len(iterations)))

    last_n = iterations[-1][0]
    history = []  # [(n, {id: row}, task-ids)]
    prev_known = set()   # a korábbi iterációk táblájának azonosítói: az előző tételek igazolása nem új tétel
    for n, block in iterations:
        is_last = n == last_n
        where = f"{sec('an_iteration')} {n}"
        record = read_gate_record(iteration_dir(cycle, n) / GATE_RECORD_NAME)

        # RC5 — Checks run (hét sor) + Executability checks (nyolc sor)
        checks = _sub(block, 4, sec("an_checks_run"))
        ck_header, ck_rows = _first_table(checks.split("\n#####", 1)[0] if checks else "")
        counts = {}
        if checks is None or not ck_rows:
            f.add("RC5", "05", ui("ag_table_missing", where=where, v1=sec('an_checks_run')))
        else:
            ci, ri, fi = (_col(ck_header, "f_chk_check"), _col(ck_header, "f_chk_ran"),
                          _col(ck_header, "f_chk_findings"))
            seen = {}
            for row in ck_rows:
                key = _category(_cell(row, ci))
                if key:
                    seen[key] = row
                for c in row:
                    if RULE_CODE_RE.search(c):
                        f.add("RC5", "05", ui("ag_rule_code_cell", where=where, v1=sec('an_checks_run'), v2=c[:50]))
                        break
            for key in CHECK_ROWS:
                row = seen.get(key)
                if row is None:
                    f.add("RC5", "05", ui("ag_row_missing", where=where, v1=sec('an_checks_run'), v2=st(key)))
                    continue
                ran = _cell(row, ri)
                if ran not in ("✓", "✗"):
                    f.add("RC5", "05", ui("ag_cell_check", where=where, v1=sec('an_checks_run'), v2=st(key), v3=fld('f_chk_ran')))
                elif ran == "✗" and status in ("PASS", "PASS_TRAINING") and is_last:
                    f.add("RC9", "05", ui("ag_check_not_run", where=where, v1=st(key)))
                total, per = _count_findings(_cell(row, fi))
                if total is None:
                    f.add("RC5", "05", ui("ag_no_count", where=where, v1=st(key), v2=fld('f_chk_findings')))
                counts[key] = (total, per)
            exec_body = _sub(checks, 5, sec("an_exec_checks"))
            ex_header, ex_rows = _first_table(exec_body)
            if exec_body is None or not ex_rows:
                f.add("RC5", "05", ui("ag_h5_table_missing", where=where, v1=sec('an_exec_checks')))
            else:
                xi = _col(ex_header, "f_chk_result")
                filled = [r for r in ex_rows if _filled(_cell(r, xi))]
                if len(filled) != 8:
                    f.add("RC5", "05", ui("ag_eight_checks", where=where, v1=sec('an_exec_checks'), v2=len(filled)))
                for r in ex_rows:
                    if any(RULE_CODE_RE.search(c) for c in r):
                        f.add("RC5", "05", ui("ag_rule_code_row", where=where, v1=sec('an_exec_checks'), v2=' | '.join(r)[:60]))

        # A megállapítás-tábla
        f_body, rows, missing_cols = _findings_table(block)
        if missing_cols:
            f.add("RC4", "05", ui("ag_table_col_missing", where=where, v1=sec('an_findings'), v2=', '.join(missing_cols)))
        by_id = {r["id"]: r for r in rows}
        known = set(by_id) | {a for r in rows for a in r["aliases"]}
        details = _details(_sub(block, 4, sec("an_details")))

        # RC4 — teljesség: minden említett azonosító a táblában; a kapu-napló tételei
        for ref in sorted(set(REPORT_ITEM_ID_RE.findall(block)) - known - prev_known):
            f.add("RC4", "05", ui("ag_ref_vanished", where=where, ref=ref, v1=sec('an_findings')))
        prev_known |= known
        if record is None:
            f.add("RC4", "05", ui("ag_gate_record_missing", where=where, n=n, GATE_RECORD_NAME=GATE_RECORD_NAME))
        else:
            for gid, sev in record[1].items():
                row = by_id.get(gid)
                if row is None:
                    f.add("RC4", "05", ui("ag_gate_item_missing", where=where, gid=gid, v1=sec('an_findings')))
                    continue
                want = "must" if sev == "must" else "nice"
                if row["severity"] != want:
                    f.add("RC4", "05", ui("ag_gate_item_state", where=where, gid=gid, v1=st('must_fix') if want == 'must' else st('nice_to_have'), v2=row['severity_cell'] or '—'))
            extra = [r["id"] for r in rows if r["id"].startswith("G-") and r["id"] not in record[1]]
            for gid in extra:
                f.add("RC4", "05", ui("ag_gate_item_not_logged", where=where, gid=gid))
        for key, (total, per) in counts.items():
            if total is None:
                continue
            mine = [r for r in rows if r["category"] == key]
            if total != len(mine):
                f.add("RC4", "05", ui("ag_count_mismatch", where=where, v1=sec('an_checks_run'), v2=st(key), total=total, v3=len(mine)))
            elif per:
                for sev, num in per.items():
                    have = len([r for r in mine if r["severity"] == sev])
                    if have != num:
                        f.add("RC4", "05", ui("ag_severity_split", where=where, v1=st(key)))
                        break
        for r in rows:
            if r["id"].startswith("G-"):
                if r["category"] != "cat_gate":
                    f.add("RC10", "05", ui("ag_gate_item_category", where=where, v1=r['id'], v2=st('cat_gate')))
                continue
            if r["category"] not in ANALYSIS_CATEGORIES:
                f.add("RC10", "05", ui("ag_bad_category", where=where, v1=r['id']))
            if r["id"] not in details:
                f.add("RC4", "05", ui("ag_no_detail_block", where=where, v1=r['id'], v2=sec('an_details')))
        for did in details:
            if did not in known:
                f.add("RC4", "05", ui("ag_detail_no_row", where=where, did=did, v1=sec('an_findings')))

        # RC10 — a súlyosság és a döntés-cella összeillik. Az utolsó iteráció a
        # felhasználó döntéséig (még nincs task-lista, a riport `IN_PROGRESS`) üres
        # döntés-cellát is hordozhat a nem kötelező soroknál.
        task_path = iteration_dir(cycle, n) / "analyze-task.md"
        pending = is_last and status == "IN_PROGRESS" and not task_path.is_file()
        for r in rows:
            if r["decision"] is None and not r["decision_cell"] and pending and r["severity"] != "must":
                continue
            if r["severity"] is None:
                f.add("RC10", "05", ui("ag_bad_severity", where=where, v1=r['id'], v2=st('must_fix'), v3=st('suggested'), v4=st('nice_to_have')))
                continue
            allowed = ("mandatory", "decide") if r["severity"] == "must" else ("yes", "no", "decide")
            if r["decision"] not in allowed:
                shown = " / ".join({"mandatory": st("an_mandatory"), "decide": st("an_your_decision"),
                                    "yes": "[x]", "no": "[ ]"}[a] for a in allowed)
                f.add("RC10", "05", ui("ag_cell_value", where=where, v1=r['id'], v2=fld('f_user_requested'), v3=r['decision_cell'] or '—', v4=r['severity_cell'], shown=shown))

        # RC6 — Must fix csak MK-kóddal és bizonyítékkal
        for r in rows:
            if r["severity"] != "must" or r["id"].startswith("G-"):
                continue
            mk = MK_RE.search(r["severity_cell"])
            ev = (details.get(r["id"], {}).get("fields", {}).get(fld("f_evidence")) or "")
            refs = set(FILE_LINE_RE.findall(ev))
            need = 2 if mk and mk.group(1) in ("2", "5") else 1
            if not mk or len(refs) < need:
                why = ui("ag_c035") if not mk else (
                    ui("ag_c036", v1=fld('f_evidence'), v2=len(refs), need=need))
                f.add("RC6", "05", ui("ag_move_back", where=where, v1=r['id'], v2=st('must_fix'), why=why, v3=st('suggested')))

        # RC11 — feltételezésnek tűnő Must fix (csak jelzés)
        for r in rows:
            if r["severity"] != "must" or r["id"].startswith("G-"):
                continue
            fields = details.get(r["id"], {}).get("fields", {})
            text = " ".join([r["short"], details.get(r["id"], {}).get("head", "")] + list(fields.values()))
            if not FRAMEWORK_DEFAULT_RE.search(text):
                continue
            refs = FILE_LINE_RE.findall(fields.get(fld("f_evidence")) or "")
            if not any(_is_repo_ref(ref) for ref in refs):
                f.suggest("RC11", "05", ui("ag_assumption", where=where, v1=st('must_fix'), v2=r['id'], v3=r['short'] or '…'))

        # RC2 + RC7 — a részletes blokk mezői és a szöveg-padló
        test_ids = record[0] if record else None
        for r in rows:
            if r["id"].startswith("G-") or r["id"] not in details:
                continue
            fields = details[r["id"]]["fields"]
            problem = fields.get(fld("f_evidence")) or fields.get(fld("f_contradiction"))
            why = fields.get(fld("f_why_blocks")) or fields.get(fld("f_why_may_block"))
            how = fields.get(fld("f_how_correct"))
            phase = fields.get(fld("f_target_phase"))
            for label, val in ((f"{fld('f_evidence')} / {fld('f_contradiction')}", problem),
                               (f"{fld('f_why_blocks')} / {fld('f_why_may_block')}", why),
                               (fld("f_how_correct"), how), (fld("f_target_phase"), phase)):
                if not _filled(val):
                    f.add("RC2", "05", ui("ag_field_missing", where=where, v1=r['id'], label=label))
            if _filled(problem) and not FILE_LINE_RE.search(problem):
                f.add("RC7", "05", ui("ag_no_file_line", where=where, v1=r['id']))
            for label, val in ((fld("f_an_short"), r["short"]), ("problem", problem), ("why", why), ("how", how)):
                code = RULE_CODE_RE.search(val or "")
                if code:
                    f.add("RC7", "05", ui("ag_rule_code_text", where=where, v1=r['id'], v2=code.group(0).strip('()`')))
                    break
            if test_ids is not None and how:
                later = sorted(set(TEST_ID_TOKEN_RE.findall(how)) - test_ids - set(TEST_ID_TOKEN_RE.findall(problem or "")))
                if later:
                    f.add("RC7", "05", ui("ag_future_id", where=where, v1=r['id'], v2=fld('f_how_correct'), v3=', '.join(later)))

        # A task-lista (RC1, RC3)
        expected = {r["id"] for r in rows if r["decision"] in ("mandatory", "yes")}
        optional = {r["id"] for r in rows if r["decision"] == "decide"}
        task_items = parse_checklist_items(task_path.read_text(encoding="utf-8")) if task_path.is_file() else None
        decided = task_items is not None or not is_last or status in ("PASS", "FAIL", "PASS_TRAINING")
        if task_items is None:
            # a gyakorló `05` egy kör: nincs javító lépés, tehát task-lista sem
            if decided and expected and not training:
                f.add("RC1", "05", ui("ag_no_task_list", where=where, v1=len(expected), n=n))
            task_ids = set()
        else:
            task_ids = {it["id"] for it in task_items}
            for tid in sorted(expected - task_ids):
                f.add("RC1", "05", ui("ag_fix_not_listed", where=where, tid=tid))
            for tid in sorted(task_ids - expected - optional):
                f.add("RC1", "05", ui("ag_listed_not_fix", where=where, tid=tid, v1=st('an_mandatory')))
            if not is_last or status == "PASS":
                for it in task_items:
                    if not it["checked"]:
                        f.add("RC3", "05", ui("ag_task_not_done", where=where, v1=it['id']))

        # RC10 — a nem kért tétel nem kérhető utólag; a két javítás után is visszajövő tétel.
        # A kapu tételei (`G-NN`) kimaradnak: a számozásuk futásonként újraindul, tehát
        # két iteráció `G-01`-e nem ugyanaz a tétel — a gépi hibát a hurok úgyis kijavítja.
        for r in rows:
            if r["id"].startswith("G-"):
                continue
            if r["decision"] == "yes" and any(h_rows.get(r["id"], {}).get("decision") == "no" for _, h_rows, _ in history):
                f.add("RC10", "05", ui("ag_not_asked_again", where=where, v1=r['id']))
        if len(history) >= 2:
            twice = history[-1][2] & history[-2][2]
            for r in rows:
                if r["id"] in twice and not r["id"].startswith("G-") and r["decision"] != "decide":
                    f.add("RC10", "05", ui("ag_came_back", where=where, v1=r['id'], v2=st('an_your_decision')))
        history.append((n, by_id, task_ids if task_items is not None else expected))

        # RC9 — PASS: a lezáró iteráció nem hozott javítandót
        if is_last and status == "PASS":
            pending = [r["id"] for r in rows if r["severity"] == "must" or r["decision"] in ("yes", "decide", "mandatory")]
            if pending:
                f.add("RC9", "05", ui("ag_pass_with_fix", where=where, v1=', '.join(pending)))
        # RC9 — a gyakorló elfogadás: maradt nyitott `Must fix`, és mind a `06`-nak átadva
        if is_last and status == "PASS_TRAINING":
            open_must = [r["id"] for r in rows if r["severity"] == "must"]
            if not open_must:
                f.add("RC9", "05", ui("ag_training_pass_clean", v1=fld('f_status'), v2=st('pass_training')))
            handoff = cycle / training_banner.IMPLEMENT_INPUT
            text = handoff.read_text(encoding="utf-8") if handoff.is_file() else ""
            listed = set(re.findall(r"^\s*-\s*\[ \].*?\b((?:AF|AC|AN|AX|G)-\d{2,})\b", text, re.M))
            missing = [i for i in open_must if i not in listed]
            if missing:
                f.add("RC9", "05", ui("ag_training_handoff_missing", v1=', '.join(missing)))


def check_send_back(cycle, f, code_only=False):
    """NX4 — a nyitott visszaküldött tétel (`spec-input-from-next.md`, `plan-input-from-next.md`)
    blokkol: amíg nyitott, a célfázis utáni kapu megáll. A `--plan-code-only` (a `03a` zárása, a
    `03b` belépője) csak a `02`-nek és a `03a`-nak szóló tételt nézi — különben a `03b`-nek szóló
    tétel a fogadót is megállítaná; a `--plan-only` és a teljes mód mindegyiket. A tétel fázisa a
    kapu szókészletében `02` vagy `03`; a pontos célfázis és a parancs az üzenetben."""
    from doc_parsers import open_send_back_items, send_back_command
    for item in open_send_back_items(cycle):
        if code_only and item["target"] not in ("02", "03a"):
            continue
        f.add("NX4", "02" if item["target"] == "02" else "03",
              ui("ag_nx4_open", file=item["file"], id=item["id"], source=item["source"],
                 target=item["target"], cmd=send_back_command(item["target"], cycle)))
    # NX6 — the sending back went through `input-from-next.py` (the machine line, the limit): a hand-written
    # open item or a pair over the limit is a `Must fix` with the fix (delete it, send it again by the script)
    nx = _load_input_from_next()
    for obj, kind in nx.problems(cycle):
        tgt = obj.get("target") or obj["pair"].split("→")[-1]
        if code_only and tgt not in ("02", "03a"):
            continue
        f.add("NX6", "02" if tgt == "02" else "03", ui("ag_nx6_invalid", text=nx.problem_text(cycle, (obj, kind))))


# ── BC1 — the build consumer inventory of a cycle that builds the build system ──
BC1_POINTS = ("implement_check", "validate_scan")  # the anchors that run until the end of the cycle


def _plugin_run_commands(repo_root):
    """[(instance, point, command)]: the run commands of the enabled instances bound to an anchor that runs until the
    end of the cycle (`.alespec-plugins/instance/*/config.json`; the keys `cmd`, `command`, `*_cmd`, `*_command` of
    `plugin_settings`, the teardown command left out)."""
    import plugin_loader as pl
    out = []
    for cfg in sorted(pl.instances_dir(repo_root).glob("*/config.json")):
        try:
            data = json.loads(cfg.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if not isinstance(data, dict) or data.get("enabled") is False:
            continue
        points = [r.get("point") for r in data.get("run") or [] if isinstance(r, dict)]
        point = next((pt for pt in BC1_POINTS if pt in points), None)
        if point is None:
            continue
        for key, value in (data.get("plugin_settings") or {}).items():
            if not isinstance(value, str) or not value.strip() or key.startswith("teardown"):
                continue
            if key in ("cmd", "command") or key.endswith(("_cmd", "_command")):
                out.append((cfg.parent.name, point, value.strip()))
    return out


def _planned_commands(conventions_path):
    """[(row, command)]: the commands of the `planned — <command>` rows of `conventions.md`."""
    import importlib.util
    try:
        text = Path(conventions_path).read_text(encoding="utf-8")
    except (OSError, TypeError):
        return []
    spec_ = importlib.util.spec_from_file_location("conventions_check",
                                                   Path(__file__).resolve().parent / "conventions-check.py")
    mod = importlib.util.module_from_spec(spec_)
    spec_.loader.exec_module(mod)
    return [(f"{s_} · {r}", c) for s_, r, c in mod.planned_rows(text) if c]


def build_tokens(cmd):
    """The build-tool names a command needs (text level, deliberately weak): a Maven plugin prefix (`spotless:check` →
    `spotless`; `g:a:v:goal` → `a`), a Gradle task (`./gradlew spotlessCheck` → `spotlessCheck`), an `npx` tool,
    an `npm run` / `yarn` script. A command of another tool (a standalone scanner) gives none: a tool prerequisite."""
    words = [w.strip("`'\"") for w in cmd.split()]
    out = []
    for i, w in enumerate(words):
        base = w.rsplit("/", 1)[-1]
        rest = [x for x in words[i + 1:] if x and not x.startswith("-")]
        if base in ("mvn", "mvnw", "mvn.cmd", "mvnw.cmd"):
            for x in rest:
                parts = x.split(":")
                if len(parts) >= 2 and all(parts) and "=" not in x and "/" not in x:
                    out.append(parts[0] if len(parts) == 2 else parts[1])
        elif base in ("gradle", "gradlew", "gradlew.bat"):
            out += [x for x in rest if re.fullmatch(r"[A-Za-z][\w:-]*", x)]
        elif base == "npx" and rest:
            out.append(re.sub(r"(?<=.)@.*$", "", rest[0]))
        elif base in ("npm", "pnpm") and len(rest) >= 2 and rest[0] in ("run", "run-script"):
            out.append(rest[1])
        elif base == "yarn" and rest:
            out.append(rest[1] if rest[0] == "run" and len(rest) > 1 else rest[0])
        else:
            continue
        break
    return list(dict.fromkeys(out))


# ── BO1 — a build-eszköz kimenete a `.gitignore`-ban ─────────────────────────
# Miért kell: a keret a `.gitignore`-ba csak a saját sorait írja; a build-eszközt a ciklus vezeti be
# (adam-demo: a `pom.xml` a 03a tervében született, a `target/` senkinek nem volt dolga — egy
# kereten kívüli commit bevitte a gitbe, és a doc-sync belépője megállt rajta). Ahol a terv egy
# build-eszköz fájlját nevezi meg, ott a kimenetét vagy már kizárja a projekt `.gitignore`-ja,
# vagy a terv egy `.gitignore`-t említő sora nevezi meg.
BUILD_OUTPUTS = (
    (re.compile(r"(?<![\w.-])pom\.xml\b"), ("target/",)),
    (re.compile(r"(?<![\w.-])build\.gradle(?:\.kts)?\b"), ("build/", ".gradle/")),
    (re.compile(r"(?<![\w.-])package\.json\b"), ("node_modules/",)),
    (re.compile(r"(?<![\w.-])Cargo\.toml\b"), ("target/",)),
    (re.compile(r"[\w.-]+\.csproj\b"), ("bin/", "obj/")),
)


def _git_ignores(repo_root, out_dir):
    """True / False: a projekt `.gitignore`-ja kizárja-e az `out_dir` egy fájlját; None: nincs git."""
    try:
        r = subprocess.run(["git", "-C", str(repo_root), "check-ignore", "-q", "--no-index",
                            out_dir + "alespec-probe"], capture_output=True, timeout=20)
    except (OSError, subprocess.SubprocessError):
        return None
    return {0: True, 1: False}.get(r.returncode)


def check_build_output_ignored(plan_text, repo_root, f):
    """BO1 — a terv által megnevezett build-eszköz kimenete (`pom.xml` → `target/`, …) ki van zárva a
    `.gitignore`-ban, vagy a terv egy `.gitignore`-t említő sora megnevezi."""
    body = "\n".join(section_body(plan_text, sec(k)) for k in ("planned_changes", "config_build_changes",
                                                                 "new_dependencies"))
    ignore_lines = [l for l in plan_text.splitlines() if ".gitignore" in l]
    missing = []
    for rx, outs in BUILD_OUTPUTS:
        m = rx.search(body)
        if not m:
            continue
        for out in outs:
            if any(out.rstrip("/") + "/" in l or "`" + out.rstrip("/") + "`" in l for l in ignore_lines):
                continue
            ignored = _git_ignores(repo_root, out)
            if ignored is None:
                return
            if not ignored:
                missing.append((m.group(0), out))
    if missing:
        f.add("BO1", "03", ui("ag_bo1", v1=", ".join(f"`{b}` → `{o}`" for b, o in missing),
                              v2=sec("config_build_changes")))


def check_build_consumers(plan_text, conventions_path, repo_root, f):
    """BC1 — a cycle that builds the build system (`**<f_builds_build>:** yes` in the plan header): the build section
    (`[P-BUILD…]`) carries the build consumer inventory, and every Maven / Gradle / npm plugin or goal of the commands
    of the bound instances (`implement_check`, `validate_scan`) and of the `planned` rows stands in the build section
    or under *New dependencies*. Text level, deliberately weak: the main control is the inventory."""
    m = re.search(r"\*\*" + re.escape(fld("f_builds_build")) + r":\*\*\s*(\S+)", plan_text or "")
    if not m or m.group(1).strip("`.,").lower() not in ("igen", "yes"):
        return
    label = fld("f_build_consumers")
    entries = _pid_sections(plan_text, "planned_changes")
    build = [e for e in entries if e["id"].upper().startswith("P-BUILD") or label in "\n".join(e["lines"])]
    build_text = "\n".join(e["cim"] + "\n" + "\n".join(e["lines"]) for e in build)
    if label not in build_text:
        f.add("BC1", "03", ui("ag_bc1_inventory_missing", v1=fld("f_builds_build"), v2=label))
    seen_text = (build_text + "\n" + section_body(plan_text, sec("new_dependencies"))).lower()
    sources = [(cmd, ui("ag_bc1_src_plugin", name=name, point=point))
               for name, point, cmd in _plugin_run_commands(repo_root)]
    sources += [(cmd, ui("ag_bc1_src_planned", row=row)) for row, cmd in _planned_commands(conventions_path)]
    for cmd, src in sources:
        for tok in build_tokens(cmd):
            if tok.lower() not in seen_text:
                f.add("BC1", "03", ui("ag_bc1_not_built", cmd=cmd, src=src, tok=tok, v1=sec("new_dependencies")))

# ── the dry gate run of the planned categories (`--plan-categories`, the start of `03b`) ──
def parse_plan_categories(value):
    """`unit:local,e2e-dev:remote` → [(category, scope)]; None on a malformed value."""
    out = []
    for part in (value or "").split(","):
        cat, _, scope = part.strip().rpartition(":")
        if not cat or scope not in ("local", "remote"):
            return None
        out.append((cat.strip().strip("`"), scope))
    return out or None


def next_request_path(repo_root):
    """The next free `.alespec-requests/conventions-NN.md`."""
    nums = [int(m.group(1)) for p in Path(repo_root).glob(".alespec-requests/conventions-*.md")
            if (m := re.fullmatch(r"conventions-(\d+)\.md", p.name))]
    return f".alespec-requests/conventions-{max(nums, default=0) + 1:02d}.md"


def check_planned_categories(planned, plan_text, conventions_path, f):
    """KT2, EV5, EV10 on the planned categories, before the machine table exists: the dictionary contains them; a
    planned remote category does not run a command of `conventions.md` pointing to a local host; a cycle with a
    non-local target has a remote category. Returns the categories missing from the dictionary."""
    from doc_parsers import parse_matrix
    try:
        conv_text = Path(conventions_path).read_text(encoding="utf-8")
    except (OSError, TypeError):
        conv_text = ""
    declared = declared_test_categories(conv_text) if conv_text else None
    unknown = [c for c, _ in planned if declared is not None and c.lower() not in declared]
    for cat in unknown:
        f.add("KT2", "03b", ui("ag_pc_kt2", v1=cat, v2=fld("f_test_categories")))
    rows = {(r.get("kategoria") or "").strip().strip("`").lower(): r
            for r in parse_matrix(conv_text, section=sec("cv_test_execution"))} if conv_text else {}
    for cat, scope in planned:
        row = rows.get(cat.lower())
        hit = LOCAL_HOST_RE.search(row.get("parancs") or "") if row and scope == "remote" else None
        if hit:
            f.add("EV5", "03b", ui("ag_pc_ev5", cat=cat, v1=hit.group(0)))
    target, local_only = _target_env(plan_text)
    if target and not local_only and not any(scope == "remote" for _, scope in planned):
        f.add("EV10", "03b", ui("ag_pc_ev10", target=target))
    return unknown


def run_plan_categories(cycle, value, conventions_path, repo_root):
    """`--plan-categories`: the dry run; on a KT2 finding the request-file proposal with the exact command."""
    planned = parse_plan_categories(value)
    if planned is None:
        print(ui("ag_pc_usage", v1=value), file=sys.stderr)
        return 2
    plan_path = cycle / "plan.md"
    plan_text = read(plan_path) if plan_path.is_file() else ""
    f = Findings()
    unknown = check_planned_categories(planned, plan_text, conventions_path, f)
    if not f.items:
        print(ui("ag_pc_ok", v1=", ".join(f"`{c}:{s}`" for c, s in planned)))
        return 0
    print(f"## {st('must_fix')}")
    for code, phase, message in f.items:
        print(ui("ag_item", code=code, phase=phase, message=message))
    if unknown:
        path = next_request_path(repo_root)
        cats = ", ".join(f"`{c}`" for c in unknown)
        print("\n" + ui("ag_pc_request_head", path=path, cmd=commands(ui("ag_pc_request_cmd", path=path))) + "\n")
        print(ui("ag_pc_request_body", v1=sec("cv_test_execution"), v2=fld("f_test_categories"), cats=cats,
                 cycle=cycle.name))
    return 1

def _load_input_from_next():
    """The `input-from-next.py` module (a hyphenated name: loaded by path)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("input_from_next", Path(__file__).resolve().parent / "input-from-next.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# A gyakorló profil: gyakorló telepítésben a kapu csak a megtartott szabályokat méri. A mérés
# (szabályonként): MARAD, amire későbbi fázis vagy script épít — P1 (`[P-…]`), P2–P5 és a `plan_coverage`
# (a `04`), TI1 / TI2 / TS6 (a `TS-` / `TC-` névtér), a gépi futtatási tábla és PH1–PH3, KT2 (a
# `run-tests.py`), a cél-környezet (EV1–EV5, C6 — a deploy), D1 / D2 (a DoD — a `07` és a `dod-check`),
# GA1 és a `02` két bélyeg-módja, TMP (a roadmap), DA (a deploy), WB / NX (az írási határ, a visszaküldés).
# KIMARAD (a rövid gyakorló dokumentum ezekre nem épít): az alábbi tábla; a kötelező tábla hiánya (S1)
# pedig akkor, ha a szakasz „nincs használva” jelölésű.
TRAINING_SKIPPED = frozenset({
    "C1", "C2", "C3", "S3", "TS7", "SC2", "SC3", "C4", "KF2", "HT2", "HT3",
    "TS1", "TS2", "TS3", "TS4", "TS5", "TS8", "V2", "TA1", "TR1", "TR2", "TR3", "TR4", "TT1",
    "EV8", "EV9", "EV10", "WY1",
})


# A kétszintű gyakorló profil: a TERVEZÉSI fázisokban (`--plan-code-only`, `--plan-only`, a `04` záró teljes
# futása — `--emit-slices` / `--iteration` nélkül) gyakorló telepítésben csak azok a szabályok blokkolnak,
# amelyek által védett szerkezetet egy későbbi script olvas; a többi megtartott szabály tétele `Suggested`. A
# mérés szabályonként (a szabály ellenőrző függvényének `sec` / `fld` kulcsai, és hogy melyik másik script olvassa
# őket): a `[P-…]` lánc (P1–P5) és a tasks jelölései, parancsai (T1–T6, TX1) a `06` scriptjeinek; a `TS-` / `TC-`
# névtér (TI1, TI2, TS6), a gépi futtatási tábla (TP4/b, PH1–PH3, KT2, A1) a `run-tests.py`-nak; a DoD (D1, D2) a
# `validate-gate-check.py`-nak és a `dod-check`-nek; a környezet és a deploy (C6, EV1–EV5, EV11, EV12, DA1–DA4,
# HT1) a `run-tests.py`-nak és a `ds22-gate-check.py`-nak; a bélyeg (GA1) és a verziólépés (VS1) a
# `phase-commit.py`-nak és a `version-bump.py`-nak; a roadmap ideiglenes szerkezetei (TMP1–TMP5) a
# `roadmap-merge.py`-nak; a forrás-pontok (SRC1), a visszaküldés (NX4, NX6), az útvonal-formátum (R1), a
# konfiguráció-mozgatás (G1), az építő ciklus leltára (BC1) és a kötelező táblák (S1) a későbbi kapuknak; a
# build-kimenet kizárása (BO1) a `phase-commit.py`-nak (a ki nem zárt kimenet minden fázis-commitnál `OUTSIDE`).
# Egyetlen script sem olvassa — tehát a tervezési fázisban `Suggested`: A2 (fájl:sor horgonyok), A3 (a dokumentum
# hangja), C5 (a visszaállítás állapota), C7 (a deploy-konfiguráció forrása), FT1 (nyitott feltevés), V1 (a spec
# artefaktumának átvétele). A gyakorló `05` a teljes gyakorló profillal mér.
TRAINING_BLOCKING = frozenset({
    "P1", "P2", "P3", "P4", "P5", "TI1", "TI2", "TS6", "TP4/b", "PH1", "PH2", "PH3", "G1", "KT2",
    "D1", "D2", "T1", "T2", "T3", "T4", "T5", "T6", "TX1", "NX4", "NX6", "R1",
    "TMP1", "TMP2", "TMP3", "TMP4", "TMP5", "SRC1", "BC1",
    "GA1", "VS1", "C6", "EV1", "EV2", "EV3", "EV4", "EV5", "EV11", "EV12", "DA1", "DA2", "DA3", "DA4",
    "HT1", "A1", "S1", "BO1",
})


def demote_for_planning(f):
    """A tervezési fázis gyakorló profilja: a `TRAINING_BLOCKING`-on kívüli blokkoló tétel `Suggested` lesz
    (`f.demoted`); a darabszám."""
    keep = [i for i in f.items if i[0] in TRAINING_BLOCKING]
    f.demoted = [i for i in f.items if i[0] not in TRAINING_BLOCKING]
    f.items = keep
    return len(f.demoted)


GATE_STAMP = "gate-stamp.json"
_STAMP_RANK = {"--plan-code-only": 0, "--plan-only": 1, "full": 2}


def _stamp_body(text):
    """A dokumentum törzse a lenyomathoz: a gyakorló figyelmeztetés és a fejléc gépi sorai (a státusz, a
    `<field:f_gate_code>` és a `<field:f_gate>` bélyeg) nélkül — ezeket a fázis a kapu `PASS`-a után írja."""
    from training_banner import strip_banner
    labels = [re.escape(fld(k)) for k in ("f_status", "f_gate_code", "f_gate")]
    line_re = re.compile(r"^\s*[-*]?\s*\*\*(?:" + "|".join(labels) + r"):?\*\*.*$")
    return "\n".join(l for l in strip_banner(text or "").splitlines() if not line_re.match(l))


def stamp_digest(docs):
    """A lenyomat: dokumentumonként a törzs sha256-ja, és a kapu-script saját hash-e."""
    import hashlib
    out = {name: hashlib.sha256(_stamp_body(text).encode("utf-8")).hexdigest() for name, text in docs.items()}
    out["_script"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    return out


def stamp_valid(cycle, mode, digest):
    """Igaz, ha az `analyze/gate-stamp.json` legalább ilyen széles módú PASS-mérést rögzít ugyanezekre a
    törzsekre (a szűkebb mód dokumentumai mind benne vannak a digestben)."""
    try:
        data = json.loads((cycle / ANALYZE_DIR_NAME / GATE_STAMP).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    if not isinstance(data, dict) or _STAMP_RANK.get(data.get("mode"), -1) < _STAMP_RANK[mode]:
        return False
    old = data.get("digest") or {}
    return all(old.get(k) == v for k, v in digest.items())


def write_stamp(cycle, mode, digest):
    path = cycle / ANALYZE_DIR_NAME / GATE_STAMP
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"mode": mode, "digest": digest}, indent=2) + "\n", encoding="utf-8")
    return path


def apply_training_profile(f, spec_text, plan_text, tasks_text, training=None):
    """Gyakorló telepítésben kiszűri a ki nem mért szabályok tételeit (`TRAINING_SKIPPED`) és a jelölt
    szakasz hiányát (S1); rendes telepítésben nem nyúl semmihez."""
    if training is None:
        from training_banner import training_mode
        training = training_mode()
    if not training:
        return
    from doc_parsers import training_unused_sections
    marked = set()
    for text in (spec_text, plan_text, tasks_text):
        marked |= training_unused_sections(text)
    def keep(item):
        code, _phase, message = item
        if code in TRAINING_SKIPPED:
            return False
        low = (message or "").lower()
        return not (code == "S1" and any(m in low for m in marked))
    dropped = len(f.items) + len(f.suggestions)
    f.items = [i for i in f.items if keep(i)]
    f.suggestions = [i for i in f.suggestions if keep(i)]
    dropped -= len(f.items) + len(f.suggestions)
    if dropped:
        print(ui("ag_training_profile", n=dropped, v1=", ".join(sorted(marked)) or "—"))


def main():
    _force_utf8_output()
    parser = argparse.ArgumentParser(description=ui("ag_h_desc"))
    parser.add_argument("cycle_dir", help=ui("ag_h009"))
    parser.add_argument("--repo-root", default=".", help=ui("ag_h010"))
    parser.add_argument("--conventions", default="conventions.md",
                        help=ui("ag_h011"))
    parser.add_argument(
        "--plan-only",
        action="store_true",
        help=ui("ag_h012"),
    )
    parser.add_argument(
        "--plan-code-only",
        action="store_true",
        help=ui("ag_h013"),
    )
    parser.add_argument(
        "--paths-only",
        action="store_true",
        help=ui("ag_h014"),
    )
    parser.add_argument(
        "--http-only",
        action="store_true",
        help=ui("ag_h015"),
    )
    parser.add_argument(
        "--temp-only",
        action="store_true",
        help=ui("ag_h016"),
    )
    parser.add_argument(
        "--emit-slices",
        action="store_true",
        help=ui("ag_h017"),
    )
    parser.add_argument(
        "--iteration",
        type=int,
        metavar="N",
        help=ui("ag_h018"),
    )
    parser.add_argument(
        "--since",
        metavar="COMMIT|auto",
        help=ui("ag_h019"),
    )
    parser.add_argument(
        "--rerun-check",
        action="store_true",
        help=ui("ag_h020"),
    )
    parser.add_argument(
        "--archive-run",
        action="store_true",
        help=ui("ag_h021"),
    )
    parser.add_argument(
        "--report-only",
        action="store_true",
        help=ui("ag_h022"),
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help=ui("ag_h_verbose"),
    )
    parser.add_argument("--plan-categories", metavar="CAT:local|remote,…", help=ui("ag_h_plan_categories"))
    args = parser.parse_args()

    # A `--plan-code-only` a `--plan-only` SZŰKEBB esete: örökli a szemantikáját
    # (a tasks.md-t üresként kezeli), és azon felül kihagyja a teszt-oldali
    # checkeket. A két flag együttes megadása NEM hiba.
    code_only = args.plan_code_only
    if code_only:
        args.plan_only = True

    # 11.8 — használati hiba. A `--report-only` és a `--paths-only` ÖNÁLLÓ,
    # minimál üzemmódok: lentebb korábban térnek vissza, mint ahol a plan-kapuk
    # egyáltalán lefutnának. Egy `--plan-code-only --report-only` hívás így
    # CSENDBEN mást csinálna, mint amit a hívó gondol — ezért explicit hiba.
    if (args.plan_only or code_only) and (args.report_only or args.paths_only or args.temp_only):
        other = ("--report-only" if args.report_only else
                 "--paths-only" if args.paths_only else "--temp-only")
        mode = "--plan-code-only" if code_only else "--plan-only"
        print(ui("ag_mode_conflict", mode=mode, other=other), file=sys.stderr)
        return 2

    cycle = Path(args.cycle_dir)
    if not cycle.is_dir():
        print(ui("ag_no_cycle_dir", cycle=cycle), file=sys.stderr)
        return 2

    if args.plan_categories is not None:
        return run_plan_categories(cycle, args.plan_categories, Path(args.conventions), Path(args.repo_root))
    if args.rerun_check:
        return rerun_check(cycle)
    if args.archive_run:
        return archive_run(cycle)

    # `--report-only`: az analyze-riport kapuja (RC1-RC10) — lásd a `check_report`
    # fejléc-kommentjét. Önálló, minimál ág, mint a `--paths-only`: nem igényli a
    # spec/plan/tasks hármast, csak az analyze/ almappa két riportfájlját.
    if args.report_only:
        report_path = cycle / ANALYZE_DIR_NAME / "analyze-report.md"
        if not report_path.is_file():
            print(ui("ag_report_missing", report_path=report_path), file=sys.stderr)
            return 2
        f = Findings()
        check_report(cycle, read(report_path), f)
        print(f"REPORT-GATE: {len(f)} {st('must_fix')}")
        for code, phase, message in f.suggestions:
            print(ui("ag_warning", code=code, message=message))
        if f.items:
            print(f"\n## {st('must_fix')}")
            for code, phase, message in f.items:
                print(ui("ag_item", code=code, phase=phase, message=message))
            return 1
        print(ui("ag_no_blocking"))
        return 0

    spec_path, plan_path, tasks_path = cycle / "spec.md", cycle / "plan.md", cycle / "tasks.md"

    # `--http-only`: a quick-flow belépőjének figyelmeztetése (a `HT1` szabálya, kapu nélkül:
    # a quick-flow-ban nincs `TLS-kapcsolatok` tábla és nincs tervezési kapu).
    if args.http_only:
        target = next((p for p in (cycle / "spec-plan.md", plan_path) if p.is_file()), None)
        if target is None:
            print(ui("ag_no_plan_doc", cycle=cycle), file=sys.stderr)
            return 2
        f = Findings()
        check_http_everywhere("", read(target), Path(args.conventions), f)
        for _code, _phase, message in f.items:
            print(ui("ag_ht1_warning") + message.replace("plan.md:", f"{target.name}:"))
        if not f.items:
            print(ui("ag_ht1_ok", name=target.name))
        return 0

    # `--paths-only`: önálló, minimál üzemmód az R1-re. Azért van külön ága, hogy a
    # 02 lezárása előtt is futtatható legyen — ott a plan.md és a tasks.md még nem
    # létezik, tehát a teljes kapu (és a `--plan-only` is) elvérezne az
    # előfeltétel-ellenőrzésen. Shift-left: az abszolút útvonal ott derüljön ki,
    # ahol keletkezett, ne két fázissal később.
    if args.paths_only:
        # A quick-flow spec+terv összevont artefaktuma a `spec-plan.md` (a név mondja
        # ki, hogy a két dokumentum ott egy) — a kapu ezért mindkét nevet elfogadja;
        # a régi, átnevezés előtt indult ciklusokban a fájl `spec.md`.
        quick_spec_path = cycle / "spec-plan.md"
        present = [(name, path, phase) for name, path, phase in
                   (("spec.md", spec_path, "02"),
                    ("spec-plan.md", quick_spec_path, ui("ag_qf_phase1")),
                    ("plan.md", plan_path, "03"),
                    ("tasks.md", tasks_path, "04")) if path.is_file()]
        if not present:
            print(ui("ag_no_docs", cycle=cycle), file=sys.stderr)
            return 2
        f = Findings()
        check_path_format([(name, read(path), phase, path) for name, path, phase in present],
                          Path(args.repo_root), f)
        # VS1 a quick-flow-ban is: ott ez az egyetlen tartalmi kapu (QF11)
        for name, path, _phase in present:
            if name in ("plan.md", "spec-plan.md"):
                check_version_step(read(path), f, name)
        names = ", ".join(name for name, _, _ in present)
        if f.items:
            print(ui("ag_r1_title", names=names))
            print(f"PATHS-GATE: {len(f)} {st('must_fix')}\n")
            for code, phase, message in f.items:
                print(ui("ag_item", code=code, phase=phase, message=message))
            return 1
        print(ui("ag_r1_pass", names=names))
        return 0

    # `--temp-only`: önálló, minimál üzemmód a TMP1–TMP5-re — a `02`
    # lezárásakor fut, amikor a plan és a tasks még nem létezik.
    if args.temp_only:
        if not spec_path.is_file():
            print(ui("ag_temp_needs_spec", spec_path=spec_path),
                  file=sys.stderr)
            return 2
        f = Findings()
        check_temp_structures(read(spec_path), cycle, f)
        check_open_assumptions(read(spec_path), f)
        check_source_sections(cycle, {"spec.md": read(spec_path), "roadmap.md": read_optional(cycle.parent / "roadmap.md")},
                              f, points=("cycle_open_sources", "spec_sources"))
        if f.items:
            print(f"TEMP-GATE (TMP1–TMP5, FT1, SRC1): {len(f)} {st('must_fix')}\n")
            for code, phase, message in f.items:
                print(ui("ag_item", code=code, phase=phase, message=message))
            return 1
        print(ui("ag_temp_gate_pass"))
        return 0

    required = (spec_path, plan_path) if args.plan_only else (spec_path, plan_path, tasks_path)
    for p in required:
        if not p.is_file():
            docs = ui("ag_c029") if args.plan_only else ui("ag_c030")
            print(ui("ag_doc_missing", p=p, docs=docs), file=sys.stderr)
            return 2

    # Az el nem döntött (`undecided`) mező, amelyet a terv kapuja olvas (az architektúra, a
    # teszt-riport, a HTTPS): a kapu nem talál ki helyette értéket — a mező, a javaslat és a
    # pótlás parancsa mellett `exit 2`.
    # A jelölővel bíró `conventions.md`-ből hiányzó `## Architektúra` szakasz is el nem
    # döntött (nem „nincs előírás”) — de egy már jóváhagyott tervet (egy régebbi ciklus `05`-je)
    # nem állít meg: ott figyelmeztetés, a pótlás parancsával.
    from doc_parsers import missing_sections, stop_if_undecided
    try:
        conv_text = Path(args.conventions).read_text(encoding="utf-8")
    except OSError:
        conv_text = ""
    missing = missing_sections(conv_text)
    for key in ("architecture", "test_report", "https"):
        if key == "architecture" and key in missing and plan_path.is_file() \
                and not _at_blocking(read(plan_path)):
            print("⚠ " + ui("ag_arch_section_missing_approved", v1=missing[key],
                            cmd="/as-project-setup architecture"), file=sys.stderr)
            continue
        if stop_if_undecided(key, Path(args.conventions)):
            return 2

    spec_text, plan_text = read(spec_path), read(plan_path)
    # `--plan-only` módban (a TELJES plan kapuja, a 03b lezárása) a tasks-oldalt
    # üresként kezeljük: így a tasks.md-t igénylő checkek nem adnak hamis
    # találatot, a spec+plan oldal viszont a 03 lezárásakor is lefut
    # (shift-left: a hiba ott derül ki, ahol keletkezett). A `--plan-code-only`
    # (a 03a lezárása) ezen felül a teszt-oldali checkeket is kihagyja.
    tasks_text = "" if args.plan_only else read(tasks_path)

    # A gyakorló tervezési kapu: gyakorló telepítésben a tervezési mód (a `03a`, `03b`, `04`
    # hívásai; a `05` köre a `--emit-slices` / `--iteration` kapcsolóval a teljes profillal mér, újrahasználat nélkül)
    # a változatlan dokumentumokat nem méri újra, és csak a script-kritikus szabályokon blokkol.
    from training_banner import training_mode
    gate_mode = "--plan-code-only" if code_only else "--plan-only" if args.plan_only else "full"
    planning = (training_mode() and not (args.emit_slices or args.iteration is not None
                                         or args.since or args.verbose))
    stamp_docs = {"spec.md": spec_text, "plan.md": plan_text, "conventions.md": conv_text}
    if not args.plan_only:
        stamp_docs["tasks.md"] = tasks_text
    digest = stamp_digest(stamp_docs) if planning else None
    if planning and stamp_valid(cycle, gate_mode, digest):
        print(ui("ag_stamp_reused", mode=gate_mode, path=cycle / ANALYZE_DIR_NAME / GATE_STAMP))
        return 0
    f = Findings()

    known_ids = check_plan_ids(plan_text, f)
    check_dod(spec_text, f)
    check_open_assumptions(spec_text, f)
    check_send_back(cycle, f, code_only=code_only)
    check_required_tables(
        plan_text,
        REQUIRED_PLAN_CODE_TABLES if code_only else REQUIRED_PLAN_TABLES,
        f, "plan.md",
    )
    check_scope_gate(plan_text, f)
    check_version_step(plan_text, f)
    check_config_lifecycle(plan_text, f, code_only=code_only)
    check_config_effect(spec_text, plan_text, f, code_only=code_only)
    check_deploy_config_source(plan_text, Path(args.repo_root), f)
    check_deploy_affected(plan_text, Path(args.conventions), f)
    check_self_deploys(plan_text, f)
    check_dev_deploy_validation(plan_text, Path(args.conventions), Path(args.repo_root), f, code_only=code_only)
    check_http_everywhere(spec_text, plan_text, Path(args.conventions), f)
    check_tls_connections(plan_text, Path(args.conventions), f, plan_only=not code_only)
    check_env_coordinates(plan_text, f)
    check_build_consumers(plan_text, Path(args.conventions), Path(args.repo_root), f)
    check_build_output_ignored(plan_text, Path(args.repo_root), f)
    if not code_only:
        check_no_running_env(plan_text, f)
    # SRC1: a `--plan-code-only` (a 03a) a kód-felet, a `--plan-only` (a 03b) a két terv-felet, a
    # teljes futás (a 05) a spec-et is
    check_source_sections(cycle, {"spec.md": spec_text, "plan.md": plan_text,
                                  "roadmap.md": read_optional(cycle.parent / "roadmap.md")}, f,
                          points=("plan_code_sources",) if code_only
                          else ("plan_code_sources", "plan_test_sources") if args.plan_only else None)

    if not args.plan_only:
        check_temp_structures(spec_text, cycle, f)
        referenced = check_task_references(tasks_text, known_ids, f)
        check_plan_coverage(tasks_text, known_ids, referenced, f)
        check_markers(tasks_text, f)
        check_parallel_symmetry(tasks_text, f)
        check_parallel_missing(tasks_text, f)
        check_task_command_placeholders(tasks_text, f)
        check_required_tables(tasks_text, REQUIRED_TASKS_TABLES, f, "tasks.md")
        check_rollback_state(tasks_text, f)

    # `code_only` módban a lefedettségi lánc (C1/S3) NEM fut: egy kizárólag
    # teszttel igazolt `DoD-NN` a kód-fél lezárásakor még nem lehet lefedve —
    # a check ott hamis FAIL-t adna. A `03b` lezárásakor a `--plan-only` ezt
    # teljes egészében méri, tehát nem veszik el.
    if not code_only:
        check_coverage_chain(spec_text, plan_text, tasks_text, known_ids, f, plan_only=args.plan_only)
        check_spec_artifact_transfer(spec_text, plan_text, f)
    else:
        # A tábla FORMÁJA (S3: minden sor egy `[P-…]` szekciót nevez meg) a kód-félé: a `03b`
        # a kód-fél sorait nem írhatja át, egy itt elmaradt lelet a `03a`-hoz kerülne vissza.
        check_reverse_coverage_ids(plan_text, f)
    check_gate_config_moves(plan_text, tasks_text, Path(args.conventions), f)
    check_path_format(
        [("spec.md", spec_text, "02", spec_path), ("plan.md", plan_text, "03", plan_path)]
        + ([] if args.plan_only else [("tasks.md", tasks_text, "04", tasks_path)]),
        Path(args.repo_root), f,
    )
    # A teszt-oldali checkek a `03b` lezárásának tárgyai — `code_only` módban
    # a mért szekciók (teszt-forgatókönyvek, gépi tábla, adatlapok) még nem
    # léteznek, tehát minden találatuk hamis lenne.
    if not code_only:
        check_test_section_volume(spec_text, plan_text, f)
        check_test_scenarios(spec_text, plan_text, f)
        check_scenario_scope(plan_text, f)
        check_spec_coverage_scenarios(plan_text, f)
        check_test_artifact_datasheet(plan_text, f)
        check_ts_http_blocks(plan_text, f)
        check_run_table_schema(plan_text, f)
        check_run_table_phase(plan_text, f, plan_only=args.plan_only,
                              conventions_path=Path(args.conventions))
        check_run_table_cells(plan_text, f, tasks_text)
        check_run_table_categories(plan_text, Path(args.conventions), f)
        check_remote_validate_order(plan_text, Path(args.conventions), f)
        check_deployment_subsection(plan_text, Path(args.conventions), f)
        check_dev_test_presence(plan_text, Path(args.conventions), f)
        check_dev_test_env(plan_text, f)
        check_deploy_trial_row(plan_text, Path(args.conventions), f)
        check_smoke_config(plan_text, Path(args.conventions), Path(args.repo_root), f)
        check_test_ids(plan_text, f)
        check_test_reuse(plan_text, Path(args.repo_root), f, Path(args.conventions))
    if code_only:
        check_gate_stamp(plan_text, f, field="f_gate_code",
                         status_key="ready_for_test_plan", mode="--plan-code-only")
    else:
        check_gate_stamp(plan_text, f)
    if not args.plan_only:
        check_test_task_coverage(plan_text, tasks_text, f)
        check_check_output_collisions(tasks_text, f)
        check_task_test_refs(plan_text, tasks_text, f)
    check_planned_change_purpose(plan_text, f)
    check_architecture(plan_text, Path(args.conventions), f)
    check_decision_table(plan_text, f)
    check_target_environment(plan_text, f, code_only=code_only)
    check_judgment_candidates(plan_text, tasks_text, f)

    repo_root = Path(args.repo_root)
    # A futtatott artefaktumok (teszt-parancsok belépési pontjai) a teszt-félben
    # keletkeznek — `code_only` módban nincs mit mérni.
    if not code_only:
        check_executed_artifacts(plan_text, tasks_text, repo_root, f, plan_only=args.plan_only)
    check_plan_anchors(plan_text, repo_root, f, cycle_dir=cycle)
    check_artifact_voice(
        [("spec.md", spec_text, "02"), ("plan.md", plan_text, "03"), ("tasks.md", tasks_text, "04")], f
    )

    if code_only:
        print(ui("ag_mode_code_only"))
    # A kapu tételei a riportban `G-NN` azonosítót kapnak: a blokkolók
    # `Must fix`-ek (kód nélkül is — gépi ellenőrzés), a nem blokkolók
    # `Nice to have`-ek. A számozás egy futáson belül folyamatos; a
    # `--iteration N` futás ugyanezt a listát a `analyze/iter-NN/` mappába is
    # kiírja (a riport-kapu ebből ellenőrzi, hogy egyetlen kapu-tétel sem tűnt el).
    apply_training_profile(f, spec_text, plan_text, tasks_text)
    demoted = demote_for_planning(f) if planning else 0
    gate_items = number_gate_items(f)
    # Tömör kimenet a kapu-módokban: a hívó fázisnak a blokkoló tételek és az összesítő sor
    # kell (a lefedettségi mátrix és a leltár a `05` diagnózisáé). A `--emit-slices`, az
    # `--iteration` (a `05` köre) és a `--verbose` a teljes kimenetet adja, változatlanul.
    terse = not (args.verbose or args.emit_slices or args.iteration is not None)
    print(f"ANALYZE-GATE: {len(f)} {st('must_fix')}, {len(f.suggestions)} {st('nice_to_have')}")

    if f.items:
        print(f"\n## {st('must_fix')}")
        for gid, sev, code, phase, message in gate_items:
            if sev == "must":
                print(ui("ag_gate_item", gid=gid, code=code, phase=phase, message=message))

    if demoted:
        print(ui("ag_training_demoted", n=demoted, v1=st("suggested")))
        print(f"\n## {st('suggested')}")
        for code, phase, message in f.demoted:
            print(ui("ag_item", code=code, phase=phase, message=message))

    if f.suggestions and not terse:
        print(ui("ag_nice_heading", v1=st('nice_to_have')))
        for gid, sev, code, phase, message in gate_items:
            if sev == "nice":
                print(ui("ag_gate_item", gid=gid, code=code, phase=phase, message=message))

    matrix = [m for kind, m in f.inventory if kind.startswith("MATRIX")]
    support = [m for kind, m in f.inventory if kind.startswith("SUPPORT")]
    rest = [(k, m) for k, m in f.inventory if not kind_is_table(k)]

    if matrix and not terse:
        print(f"\n## {sec('coverage_matrix')}")
        print(ui("ag_matrix_verbatim", v1=sec('an_plan_coverage')))
        print(ui("ag_matrix_verbatim2", v1=fld('f_covered')))
        print(ui("ag_matrix_verbatim3"))
        for i, row in enumerate(matrix):
            print(row)
            if i == 0:
                print("|---|---|---|---|---|")
        if len(support) > 1:
            print(f"\n**{sec('an_supporting')}**\n")
            for i, row in enumerate(support):
                print(row)
                if i == 0:
                    print("|---|---|---|")

    if args.iteration is not None:
        record = write_gate_record(cycle, args.iteration, gate_items, plan_text + "\n" + tasks_text)
        print(ui("ag_gate_log", record=record))

    if rest and not terse:
        print(ui("ag_inventory_heading"))
        print(ui("ag_inventory_hint"))
        print(ui("ag_inventory_hint2"))
        for kind, message in rest:
            print(f"{kind_label(kind)} {message}")

    if args.emit_slices and not args.plan_only:
        changed, since_note = None, None
        if args.since:
            changed, since_note = changed_lines_since(cycle, args.since)
        written = emit_slices(cycle, {
            "spec.md": spec_text, "plan.md": plan_text, "tasks.md": tasks_text,
            "conventions.md": read(Path(args.conventions)) if Path(args.conventions).is_file() else "",
        }, changed=changed, since=since_note)
        print(ui("ag_slices_heading"))
        print(ui("ag_slices_hint"))
        print(ui("ag_slices_hint2"))
        if args.since:
            print(ui("ag_change_slice", since_note=since_note))
        for name, path, scope, missing in written:
            if path is None:
                print(ui("ag_slice_unchanged", name=name))
                continue
            print(f"[SZELET] {name} → {path} ({scope})")
            if missing:
                print(ui("ag_slice_missing_sections", v1='; '.join(missing)))
    elif args.emit_slices and args.plan_only:
        mode = "--plan-code-only" if code_only else "--plan-only"
        print(ui("ag_slices_skipped", mode=mode))

    if terse:
        print(ui("ag_terse_summary", verdict="PASS" if not f.items else "FAIL", n=len(f),
                 must=st('must_fix'), m=len(f.suggestions), nice=st('nice_to_have')))
    if not f.items:
        if planning:
            print(ui("ag_stamp_written", path=write_stamp(cycle, gate_mode, digest)))
        print(ui("ag_no_blocking_mech"))
        return 0
    print(ui("ag_items_with_target", v1=st('must_fix')))
    return 1


if __name__ == "__main__":
    sys.exit(main())
