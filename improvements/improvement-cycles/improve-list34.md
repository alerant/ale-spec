# `list34` — A telepítés kipróbálása a validálásban: ciklusonkénti döntés a terv írásakor

> **Állapot:** `Specifikáció alatt` (2026-11-29) — a kérdések lezárva, validálásra vár
> **Branch:** `improve-list34`
>
> **A cél** (a Felhasználó, 2026-11-29, a `brainstorm: 14` beszélgetésben): a kérdés az volt, *„ha van telepítő
> artifact is a ciklusban, akkor jelenleg kötelező a telepítés is az implement fázisban és vagy a validate-ben?”*
> A válasz után a döntés: *„ne legyen kötelező a validate-ben sem, kérdezzen rá még a terv írásakor, hogy legyen e”*;
> a hatókör: *„B legyen”* (a „nem” a próba-telepítést, a `package-smoke`-ot és a dev deployt is kikapcsolja);
> a mezők: *„1-es legyen”* (a tény-mező marad, mellé egy külön döntés-mező); a gyors út: *„a)”* (a quick-flow
> is kérdez, a `spec-plan.md` írásakor).
> Kiinduló `main`: `90ed050` (a `list33` beolvasztva).

## 1. A kör hatóköre

**Benne van:**

- egy új tervmező, döntés: **`Telepítés kipróbálása a validálásban: igen | nem — <indok>`** (`f_deploy_trial`);
  a `03a` a `<sec:plan_deployment>` alszakaszban, a quick-flow a `spec-plan.md`-ben írja, és **csak akkor kérdez rá**,
  ha a ciklus a telepítést érinti (`L34-D1`, `L34-D5`);
- `nem` mellett a validálás teljes körében kimarad a **próba-telepítés** (3/b), a **`package-smoke`** sor és a
  **dev deploy** (3/c), a lépés-táblában kimondott okkal (`L34-D2`, `L34-D3`);
- a döntés egy helyen: a `run-tests.py` egy új függvénye, amelyet a `--sandbox`, a `--dev-deploy`, a PS1, a
  `--deploy-affected` és a `validate-gate-check.py` egyaránt hív (`L34-D2`);
- a tervezési kapu (`analyze-gate-check.py`): a döntés-mező kötelező `Telepítést érint: igen` mellett (`DA1`), és
  `nem`-nél a `DA2`–`DA4` nem követel sort / mezőt (`L34-D4`);
- a validálás belépője: hiányzó döntés-mezőnél (régi terv) megáll, a pótlás parancsával (`L34-D7`);
- a promptok mindkét nyelven (`03a`, `03b`, `07-validate`, `validate-quick-flow`, `quick-flow`, a közös blokkok),
  a lang-kulcsok, a T0-esetek, a dokumentáció.

**Nincs benne:**

- a **tény-mező** (`Telepítést érint`) és a mérése (`DA1` jel-felismerés, a `07` belépőjének drift-kapuja) — változatlan;
- a **`06`** — ma sem telepít (a fázisvégi tábla-futás `ROW-SKIP` sora marad); az opcionális
  `A ciklus maga telepít` mező változatlan;
- a **`09` ciklusvégi deploy + dev-teszt** — kötelező marad (`Q3`: „a)”, 2026-11-29);
- a projekt-szintű `conventions.md` mezők (`Dev deploy a validálásban`, `Próba-telepítés állapota`, `package-smoke: none`) — változatlanok;
- a gyakorló változat (`training/07-validate`, `training/validate-quick-flow`) — ott a próba-telepítés és a dev
  deploy ma sem fut; csak az ellenőrzési lista 14. pontja szerint nézzük át (`L34-D8`).

## 2. A mért állapot (2026-11-29, `main` `90ed050`)

### 2.1 A 06 — nincs telepítés

- `prompts/skills-hu/06-implement.md:429` — a fázisvégi gépi tábla-futásban a telepítést igénylő sor (`dev-test`,
  `sandbox`) kimarad: `ROW-SKIP: <kategória> — telepítést igényel, a validálás futtatja`.
- `prompts/skills-hu/06-implement.md:211` — IM1: csak explicit deploy-taskra és nem ellenőrizhető környezetre kérdez.
- `prompts/skills-hu/03a-write-code-plan.md:356-361` — az opcionális `A ciklus maga telepít` (`f_self_deploys`) mező
  az egyetlen út, amelyen a `06` telepít.

### 2.2 A tény-mező és a kapuja

- `prompts/skills-hu/03a-write-code-plan.md:334-341` — `Telepítést érint` (`f_deploy_affected`) kötelező, ha a projekt
  kezeli a telepítést; `igen`-nél *„a telepítés kipróbálása a ciklus saját, tesztelt feladata: a validálás teljes köre
  próba-telepítést futtat (vagy … `package-smoke`-ot)”* — ez a mondat a mai kötelezettség forrása.
- `prompts/scripts/analyze-gate-check.py:1471-1500` (`DA1`) — a `cv_deploy_conditions` jeleiből mér; jel mellett a
  hiányzó mező vagy a `nem` Must fix.
- `prompts/scripts/validate-gate-check.py:1495-1511` — a validálás belépője: a diff a `files` mintákra esik, a mező
  nem `igen` → megáll (drift, `07-validate.md:111`).
- `prompts/scripts/doc_parsers.py:895-922` — `deploy_affected_field` / `_yes_no_field`: az `igen|nem — <indok>` alak
  közös olvasója (`self_deploys_field`, `plan_dev_deploy_field` is ezt használja).

### 2.3 Ahol a validálás a tényből dönt — egy közös pont

`prompts/scripts/run-tests.py:1357-1367` `cycle_deploy_affected(cycle, conv)` — teljes flow-ban a `plan.md` mezője,
quick-flow-ban a `quick_flow_deploy_affected` (`:1530-1550`: a diff + a `spec-plan.md` backtickes útvonalai a `files`
mintákra). Hívói:

| hívó | hely | mit dönt |
|---|---|---|
| `sandbox_entry` | `run-tests.py:1588` | a 3/b próba-telepítés fut-e |
| `dev_deploy_decision` | `run-tests.py:1767` | a 3/c dev deploy fut-e |
| `--deploy-affected` | `run-tests.py:2248, 2281` | a quick-flow validálásának `IGEN`/`NEM` sora (`validate-quick-flow.md:105-110`) |
| a várt kategóriák | `validate-gate-check.py:1082-1088` | a `sandbox` kategória a kör várt eredményei közé kerül-e |

### 2.4 A `package-smoke` és a PS1

- `prompts/skills-hu/03b-write-test-plan.md:394` — `ready` deploy mellett a `package-smoke` sor **minden ciklusban**
  kötelező (a projekt-táblából örökölhető), fázisa `validate`; kivétel csak a `conventions.md` `package-smoke: none — …`.
- `prompts/skills-hu/03b-write-test-plan.md:395` — `Telepítést érint: igen` + próba-cél nélkül a `package-smoke` a
  telepítéshez hasonló konfigurációval fut, `Smoke-konfiguráció` mezővel (`DA3`).
- `prompts/scripts/run-tests.py:1983-2002` `package_smoke_finding` (PS1, projekt-szintű, a ciklustól független) és
  `:2033-2053` `package_smoke_trial_finding` (PS1, ha a terv `igen`).
- `prompts/scripts/analyze-gate-check.py:1524-1547` (`DA2`: a `sandbox` vagy `package-smoke` sor), `:1550-1585`
  (`DA3`: a `Smoke-konfiguráció`).

### 2.5 A tervben már van egy dev-deploy mező — de csak visszhang

- `prompts/skills-hu/03a-write-code-plan.md:345-353` — a terv `Dev deploy a validálásban` (`f_dev_deploy_validate`)
  mezője; `prompts/scripts/analyze-gate-check.py:1587-1615` (`DA4`): ha a projekt kéri, a terv mezője **kötelezően
  `igen`** (a `nem` Must fix).
- `prompts/scripts/run-tests.py:1751-1778` `dev_deploy_decision` a terv mezőjét **nem olvassa** — csak a
  `conventions.md`-t (`grep -n plan_dev_deploy_field prompts/scripts/*.py`: egyetlen hívó, a `DA4`). A mező tehát ma
  a projekt beállításának visszhangja, ciklusonként nem dönt.

### 2.6 A quick-flow

- `docs/hu/lightweight-flow.md:146` — *„A `spec-plan.md` nem kap mezőt erről”*: a `validate-quick-flow` belépője a
  diffből dönt (`run-tests.py --deploy-affected`, `validate-quick-flow.md:105-110`), `IGEN` → kötelező próba.
- A telepített `as-quick-flow` mérete (mérve, `install.sh … --sdd-mode isolated` a scratchpadbe):
  **`hu` 440, `en` 442 sor** — a 445-ös határig 5 / 3 sor van (7/q).

### 2.7 A gyakorló változat

- `prompts/skills-hu/training/07-validate.md:73, 157, 187-193` és `training/validate-quick-flow.md:56, 134, 183-189` —
  a 3/b és a 3/c gyakorló módban nem fut (`--skip-category "sandbox|…"`, `"dev-deploy|…"`). A `package-smoke` sor
  ott is fut (a `validate` fázisú sorok közt).

### 2.8 A `09`

- `prompts/skills-hu/09-merge-deploy-test.md:49` — van deploy-szakasz → a beolvasztás előtt deploy + dev-teszt,
  a ciklus érintettségétől függetlenül; segédkód-ciklusnál kimarad (`:164`). Ez a „nem” utáni egyetlen telepítési
  próba (a Felhasználó tudomásul vette a `brainstorm: 14`-ben).

## 3. Döntések

**`L34-D1` — új döntés-mező a tervben, a tény mellett.** A `03a` `<sec:plan_deployment>` alszakaszában, a
`Telepítést érint` után: `**Telepítés kipróbálása a validálásban:** igen | nem — <indok>` (lang-kulcs
`f_deploy_trial`; en: `Deploy trial during validation`). Csak `Telepítést érint: igen` mellett kötelező; `nem`-nél
nem íródik. A `03a` a mező megírása előtt **a Felhasználótól kérdezi** — kontextussal (mi változik a telepítésben,
mi futna a validálásban: próba-telepítés vagy `package-smoke`, és ha a projekt kéri, dev deploy; mennyi idő), a két
út következményével és **mindig az `igen` ajánlásával** (`Q2`: „a)”, 2026-11-29 — a mai védelem marad alapnak,
a `nem` tudatos, indokolt választás). `nem`-nél az indok mellett egy mondat a maradék kockázatról: a
telepítési készlet hibája legkorábban a ciklusvég deployjában derül ki. *Alap:* 2.2, a Felhasználó „1-es legyen”.

**`L34-D2` — egy döntési pont a scriptben.** A `run-tests.py` új függvénye: `cycle_deploy_trial(cycle, conv, repo)`
→ `(fut-e, ok)` = `cycle_deploy_affected` **és** a döntés-mező nem `nem`. A 2.3 táblájának mind a négy hívója erre
vált (`sandbox_entry`, `dev_deploy_decision`, `--deploy-affected`, `validate-gate-check` várt kategóriái); a
`cycle_deploy_affected` a tény kérdésére marad (a drift-kapu, a `DA1`). A kimaradás oka szó szerint:
`a terv döntése: <Telepítés kipróbálása a validálásban>: nem — <indok>`. Az új parser: `doc_parsers.deploy_trial_field`
(a `_yes_no_field`-re épül). *Alap:* 2.3.

**`L34-D3` — `nem` → mindhárom lépés kimarad.** (a) 3/b: `sandbox_entry` `exit 0`, kimondott kimaradás; (b) 3/c:
`dev_deploy_decision` kimarad (`False, <ok>`); (c) a `package-smoke` kategóriájú sorok a kör tábla-futásában nem
indulnak, a `results.json`-ban `kimaradt` státusszal és az okkal (a `--skip-category` mai alakja szerint, 2.7), és a
PS1 (`package_smoke_finding`, `package_smoke_trial_finding`) erre a ciklusra nem jelez. A lépés-táblában mindhárom
sor `<status:skipped> — a terv döntése: nem — <indok>`. *Alap:* 2.4, a Felhasználó „B legyen”. **A telepítést nem
érintő ciklusban a projekt-szintű PS1 és a `package-smoke` sor változatlan** — ott nincs kérdés, a sor fut (`Q1`:
„a)”, 2026-11-29); a `03a` / `03b` szövege kimondja, hogy a „nem” csak az érintett ciklus kipróbálását kapcsolja ki.

**`L34-D4` — a tervezési kapu.** `analyze-gate-check.py`: (a) `DA1` — `Telepítést érint: igen` mellett a döntés-mező
hiánya, ismeretlen szava vagy indok nélküli `nem` Must fix (`03`); (b) `DA2`, `DA3`, `DA4` csak `igen`-nél él (`nem`-nél
nem kér `sandbox` / `package-smoke` sort, `Smoke-konfiguráció`-t, dev-deploy mezőket). A `03b` `DA2`/`DA3` szövege
ehhez igazodik. *Alap:* 2.2, 2.4, 2.5.

**`L34-D5` — a quick-flow is kérdez.** A `quick-flow` a `spec-plan.md` írásakor, ha a tervezett útvonalak a
`cv_deploy_conditions` `files` mintáira esnek (a `run-tests.py --deploy-affected <ciklus>` már a `spec-plan.md`
útvonalait is nézi, 2.6), ugyanazzal a kérdéssel és mezővel. A `validate-quick-flow` a `--deploy-affected` kimenetét
olvassa, amely két sort ír: a tényt (`DEPLOY-AFFECTED: yes|no — <ok>`) és a döntést (`DEPLOY-TRIAL: yes|no — <ok>`);
a kilépő kód a döntésé (`0` = a kipróbálás fut). **Quick-flow-ban a hiányzó mező = `igen`** (a mai viselkedés; a
gyors útnak nincs tervezési kapuja, amely kérné). A `quick-flow` telepített mérete ≤ 445 sor mindkét nyelven: a
szabály legfeljebb 3 sor, a helyét egy meglévő bekezdés tömörítése adja (7/q). *Alap:* 2.6, a Felhasználó „a)”.

**`L34-D6` — a terv mai `Dev deploy a validálásban` mezője.** Marad a dev deploy részlete, de csak a döntés-mező
`igen`-je mellett kötelező (`DA4`); a `03a` szövege kimondja, hogy a dev deployról ciklusonként a döntés-mező dönt
(a `nem` a dev deployt is kikapcsolja). A `run-tests.py` továbbra sem olvassa (a döntés a `L34-D2` pontján megy át).
*Alap:* 2.5.

**`L34-D7` — régi terv: nincs visszafelé kompatibilitás.** A validálás belépője (`validate-gate-check.py --stage start`)
teljes flow-ban: `Telepítést érint: igen`, és a döntés-mező hiányzik → megáll, egy ✗ ponttal és a pótlás útjával
(a drift: a `03a` megkérdezi a Felhasználót, és a mezőt a terv telepítési alszakaszába írja) — a mező nem kap
csendes alapértéket. A kiadás ezért **MAJOR** (új kötelező mező, a futó ciklusok tervét pótolni kell); a kiadási
jegyzet „frissítés meglévő projektben” része kimondja. *Alap:* a „nincs visszafelé kompatibilitás” elv.

**`L34-D8` — változatlanul marad:** a `06` (`ROW-SKIP`, `A ciklus maga telepít`), a `09`, a projekt-szintű
`conventions.md` mezők, a gyakorló változat (ott a 3/b és a 3/c ma sem fut; a `package-smoke` a gyakorló módban a
`L34-D3` (c) szabálya szerint kimarad `nem`-nél — a tábla-futás közös). *Alap:* 2.1, 2.7, 2.8.

## 4. Kérdések

| # | kérdés | állapot | válasz → hová |
|---|---|---|---|
| `Q1` | A projekt-szintű PS1: `ready` deploy mellett a `package-smoke` ma **minden** ciklusban fut, a telepítést nem érintőben is. Maradjon így (a kör csak az érintett ciklusokra szól), vagy a nem érintett ciklusban is kapcsolható legyen? | lezárva | „a)” (2026-11-29): maradjon — a nem érintett ciklusban a `package-smoke` fut, kérdés nélkül → `L34-D3` |
| `Q2` | A `03a` / `quick-flow` kérdésének ajánlása: mit javasoljon alapból? | lezárva | „a)” (2026-11-29): mindig az `igen`-t → `L34-D1`, `L34-D5` |
| `Q3` | A `09` ciklusvégi deploy + dev-teszt kötelező marad? | lezárva | „a)” (2026-11-29): kötelező marad — a „nem” utáni védőháló → `L34-D8` |

## 5. Végrehajtási csomagok

| csomag | mit | döntés |
|---|---|---|
| `P1` | a scriptek: `doc_parsers.deploy_trial_field`; `run-tests.py` `cycle_deploy_trial` és a négy hívó, a `--deploy-affected` két sora, a `package-smoke` kimaradása, a PS1; `validate-gate-check.py` (várt kategóriák, a hiányzó mező ✗ pontja); a lang-kulcsok (`status-keys.json`: `f_deploy_trial`, a kimaradás és a ✗ pont üzenetei, mindkét nyelven) | D2, D3, D5, D7 |
| `P2` | `analyze-gate-check.py`: `DA1` a döntés-mezőre, `DA2`–`DA4` csak `igen`-nél | D4, D6 |
| `P3` | T0-esetek (`tests/lib/t0scripts.py`): `run-tests` — `deploy-trial-no-sandbox`, `deploy-trial-no-dev-deploy`, `deploy-trial-no-package-smoke`, `deploy-affected-two-lines`, `quick-flow-missing-field-yes`; `analyze-gate-check` — `da1-trial-missing`, `da1-trial-no-without-reason`, `da2-da4-off-on-no`; `validate-gate-check` — `start-trial-missing`, `expected-no-sandbox-on-no` | D2–D7 |
| `P4` | a promptok mindkét nyelven: `03a` (a mező, a kérdés, a kalibrációs minta, a `Dev deploy a validálásban` mondata), `03b` (`DA2`/`DA3`, a `package-smoke` és a `sandbox` sor feltétele), `07-validate` (`:111` drift, `:137` PS1, `:139-150` a dev-deploy megerősítése), `validate-quick-flow` (`:105-126`), `quick-flow` (a kérdés, ≤ 445 sor), `shared-*/validate-steps.md` (3/b, 3/c), `validate-round.md` (a teljes kör sora), `quality-check-plan-code.md`, `quality-check-plan-test.md`, `fix-mode-plan.md`, `agents-*/as-analyzer.md`; a gyakorló változat átnézése | D1, D3–D6, D8 |
| `P5` | a dokumentáció (9. szakasz), a meta-prompt („A promptok aktuális állapota”, a `list34` sora), `framework-development.md` (ha érintett — mérve: nem) | — |
| `P6` | záró söprés: a „kötelező próba-telepítés” régi mondatai a promptokban és a doksiban; a kör tesztje | — |

## 6. Elfogadási próbák

- **`E1`** — egy próba-projektben (`ready` deploy, próba-cél `sandbox`) a terv `Telepítést érint: igen` +
  `Telepítés kipróbálása a validálásban: nem — …`: a `run-tests.py --sandbox` `exit 0`, a kimenet a terv döntését
  nevezi; a `--dev-deploy --dry-run` `DEV-DEPLOY: skip — a terv döntése …`.
- **`E2`** — ugyanott próba-cél nélkül: a `package-smoke` sor nem indul, a `results.json`-ban `kimaradt` az okkal;
  a `run-tests.py --lint` nem ad PS1-et.
- **`E3`** — a döntés-mező `igen`: a mai viselkedés változatlan (a T0 mai `sandbox` / `dev-deploy` / PS1 esetei zöldek).
- **`E4`** — `Telepítést érint: igen`, döntés-mező nélkül: az `analyze-gate-check.py` `DA1` Must fix; a
  `validate-gate-check.py --stage start` `exit 1` a pótlás útjával.
- **`E5`** — quick-flow: a `--deploy-affected` két sort ír; a mező nélkül `DEPLOY-TRIAL: yes`; `nem`-mel `exit 1`.
- **`E6`** — a telepített `as-quick-flow` ≤ 445 sor (`hu`, `en`); `lang-parity-check.py` (+`--strict`),
  `docs-tree-check.py`, `product-text-check.py --check` zöld.
- **`E7`** — a söprés: `grep -rn "a telepítés kipróbálása a ciklus saját, tesztelt feladata" prompts docs` — csak
  az `igen` ágára szóló alakban marad.

### 6.1 Tesztelés

A kör scriptet (`run-tests.py`, `analyze-gate-check.py`, `validate-gate-check.py`, `doc_parsers.py`), promptot és
lang-kulcsot változtat — telepítő-kapcsolót, platformot, CI-ágenst nem. A tokenmentes rétegek fedik: a T0 a telepítést
minden platformon és nyelvpáron (a prompt- és kulcs-változás a referencia-jegyzékben jelenik meg — `--accept`, a
Naplóban megnevezve), a `P3` új T0-esetei a script-ágakat. A végigfutás (`e2e`) nem kell: a fő lánc fixture-je nem
kezel telepítést (nincs deploy-szakasz), így a végigfutás az új ágat nem érintené. Felmentett `skip` nincs.

A `python3 tests/run-framework-test.py --auto --dry-run --plan improvements/improvement-cycles/improve-list34.md`
kimenete (2026-11-29):

```
Keret-teszt — típus: auto; terv: improvements/improvement-cycles/improve-list34.md (type: auto)
  rétegek: T0; T1; T1′
  mátrix (T0, T1): 6 platform × 2 prompt-nyelv × 2 projekt-nyelv × (izolált + 5 CI-ágens) = 144
  esetek: 965; becsült idő: 12.3 perc
```

```framework-test
type: auto
skip_exemptions: []
```

A `type: e2e` csak a Felhasználó kérésére: a végigfutás tokenbe kerül (legfeljebb 2,30 USD, egy lépés ismétlésére
további legfeljebb 1 USD, ~20 perc), ezért a kör alapból a tokenmentes rétegekkel zár.

## 7. Napló

- 2026-11-29 — felvétel a `brainstorm: 14` alapján; a tények újramérve a `main` `90ed050`-on. Új mérés a
  beszélgetéshez képest: a tervben már van `Dev deploy a validálásban` mező, de a validálás nem olvassa (2.5 → `L34-D6`);
  a `package-smoke` projekt-szinten minden ciklusban fut (2.4 → `Q1`); a quick-flow-nak 5 / 3 sora maradt (2.6).
- 2026-11-29 — `Q1` lezárva: „a)” — a nem érintett ciklusban a `package-smoke` marad (→ `L34-D3`).
- 2026-11-29 — `Q2` lezárva: „a)” — a kérdés mindig az `igen`-t ajánlja (→ `L34-D1`).
- 2026-11-29 — `Q3` lezárva: „a)” — a `09` ciklusvégi deploy kötelező marad (→ `L34-D8`). Minden kérdés lezárva.

## 8. Végrehajtási utasítás

1. A `can-implement` kapu zöld (`improvement-gate.py can-implement improvements/improvement-cycles/improve-list34.md`).
2. Sorrend: `P1` → `P2` → `P3` → `P4` → `P5` → `P6`; csomagonként egy commit (`feat|docs: improve-list34 Pk — …`),
   előtte a kötelező ellenőrzések (`framework-development.md` 1.) és a csomag T0-szintje.
3. A `P4` után a telepített `as-quick-flow` mérete (`E6`); 445 fölött a `P4` nem zárul.
4. A kör végén `python3 tests/run-framework-test.py --auto --plan improvements/improvement-cycles/improve-list34.md`;
   a referencia-jegyzék változását `--accept`-tel, a Naplóban megnevezve.
5. Megállás: ha egy döntés a végrehajtás közben nem tartható (például a `package-smoke` kimaradása a tábla-futásban
   nem oldható meg a `--skip-category` útján), a Felhasználó dönt.

## 9. Dokumentáció

Mérés: `grep -nE "érinti a telepítést|Telepítést érint|telepítést érint|próba-telepítés|package-smoke"` a `docs/{hu,en}`,
a nyitólapok, az `ale-spec-directory-structure.md`, a `framework-development.md` és a meta-prompt fölött (2026-11-29).
Az `en` oldal mindig a `hu` párja, ugyanabban a csomagban.

| oldal | szakasz | változás | döntés |
|---|---|---|---|
| `docs/{hu,en}/full-flow.md` | „A telepítést érintő ciklus” (`hu :242`) | a döntés-mező, a `03a` kérdése, `nem` → mi marad ki, a maradék kockázat | D1, D3 |
| `docs/{hu,en}/lightweight-flow.md` | „A telepítést érintő quick-flow ciklus” (`hu :146`) | a *„nem kap mezőt”* mondat helyett a mező és a kérdés; hiányzó mező = `igen` | D5 |
| `docs/{hu,en}/alespec-sdlc.md` | „A telepítés kipróbálása mindkét ágon” (`hu :25`), „A dev deploy a validálásban” (`:27`), a teljes kör 3. pontja (`:274`) | a ciklusonkénti döntés; a `package-smoke` feltétele | D1, D3, D6 |
| `docs/{hu,en}/conventions.md` | „Telepítést érintő változások: mikor telepít a validálás” (`hu :215-242`), a döntési tábla (`:242`) | a táblába a terv döntése mint feltétel; `nem` → „a tesztek; próba-telepítés, `package-smoke` és dev deploy nincs” | D3 |
| `docs/{hu,en}/quality-gates.md` | „A próba-telepítés sora”, „A dev deploy sora” (`hu :59-61`), „A telepítést érintő ciklus” (`:246`) | a kimaradás új oka; a `DA1` új tétele, `DA2`–`DA4` feltétele | D3, D4 |
| `docs/{hu,en}/self-healing-loops.md` | a próba-telepítés és a dev deploy bekezdése (`hu :123-125`) | a feltételbe a terv döntése | D3 |
| `docs/{hu,en}/cycle-artifacts.md` | `plan.md` sora (`hu :15`), a `dev-deploy/` és a `sandbox` sora (`:42-43`) | „csak telepítést érintő ciklus …, ha a terv döntése `igen`” | D1, D3 |
| `docs/{hu,en}/process-diagram.md` | a 07 ága (`hu :136`) | az él felirata: „… érinti, és a terv döntése `igen`” | D3 |
| `docs/{hu,en}/centralized-ci.md` | „A próba-telepítés a PR körében” (`hu :96`), a validálás sora (`:189`) | a feltételbe a terv döntése | D3 |
| `docs/{hu,en}/troubleshooting.md` | „A validálás dev deployja kimaradt …” sora (`hu :52`); a szójegyzék `DA1`–`DA4` sora (`:106`) | új ok: a terv döntése; a `DA1` új tétele | D3, D4 |
| `docs/{hu,en}/upgrade.md` | a frissítés teendői | a futó ciklus terve: a döntés-mező pótlása (a validálás belépője megáll nélküle) | D7 |
| `README.md`, `README-HU.md` | a 7. fázis sora (`HU :230`), „A validálás …” bekezdés (`HU :262`) | „ha a ciklus a telepítést érinti, és a terv így dönt” | D1, D3 |
| `ale-spec-directory-structure.md` | a `plan.md` / `spec-plan.md` mezői, a `sandbox` / `dev-deploy` mappák (49 találat — a végrehajtás soronként nézi) | a döntés-mező megemlítése, ahol a `Telepítést érint` áll | D1 |
| `docs/{hu,en}/skills-and-agents.md` | a `03a` (`hu :14`), `03b` (`:15`) sora | mérve: a mezőket nem sorolja — **nem érintett** (a végrehajtás grep-pel megerősíti) | — |
| `docs/{hu,en}/installation.md`, `existing-project.md`, `living-docs.md`, `plugins.md` | a `.alespec-hooks/sandbox.sh` váza; „Ne hagyd `undecided`-on a deployt” | mérve: a projekt beállításáról szólnak, nem a ciklus döntéséről — **nem érintett** | — |
| `improvements/framework-development.md` | — | mérve: telepítési fogalom nincs benne — **nem érintett** | — |
| `improvements/meta-improve-prompts.md` | „A promptok aktuális állapota”, a deploy-szabályok (21 találat) | a `list34` összefoglaló sora; a „telepítést érintő ciklus kötelező próbája” mondatai a döntés-mezővel | D1–D7 |
