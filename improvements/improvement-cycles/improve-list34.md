# `list34` — A telepítés kipróbálása a validálásban: ciklusonkénti döntés a terv írásakor; forrás-pontok a spec- és terv-íráshoz

> **Állapot:** `Master merge kész` (2026-12-05) — a keret-teszt a `list35` végén fut
> **Branch:** `improve-list34`
>
> **A cél** (a Felhasználó, 2026-11-29, a `brainstorm: 14` beszélgetésben): a kérdés az volt, *„ha van telepítő
> artifact is a ciklusban, akkor jelenleg kötelező a telepítés is az implement fázisban és vagy a validate-ben?”*
> A válasz után a döntés: *„ne legyen kötelező a validate-ben sem, kérdezzen rá még a terv írásakor, hogy legyen e”*;
> a hatókör: *„B legyen”* (a „nem” a próba-telepítést, a `package-smoke`-ot és a dev deployt is kikapcsolja);
> a mezők: *„1-es legyen”* (a tény-mező marad, mellé egy külön döntés-mező); a gyors út: *„a)”* (a quick-flow
> is kérdez, a `spec-plan.md` írásakor). A PR-kör: *„(b)”* (`Q4`, 2026-11-30) — a „nem” csak a fejlesztő gépén
> futó validálásra szól, a PR-kör (`pr-validate`) a mai módon próba-telepít.
> **Bővítés** (a Felhasználó, 2026-11-30): *„egy confluence mcp szervert szeretnénk majd hozzáadni a spec és a plan írás
> támogatásához. A spec-ben az üzleti követelmény összeállításhoz a plan-ben pedig a tervezési szabályokhoz, a teszt írási
> szabályokhoz. a plugint most még nem írjuk meg, de az új anchor-okat el kell helyezzük hozzá”*; *„tegyük bele ide”*;
> *„a doksiba is be kell vezetni, és a asdev-create-plugin nek is tudnia kell az összes választható anchor pontról”*.
> A döntések: `Q5` „(a)” három új pont; `Q6` „(a)” a fázis kérdez; `Q7` „(a)” Források alszakasz; `Q8` „(a)” csak a teljes flow;
> `Q9` „(b)” `--mark-stopped`.
> Kiinduló `main`: `90ed050` (a `list33` beolvasztva).

## 1. A kör hatóköre

**Benne van:**

- egy új tervmező, döntés: **`Telepítés kipróbálása a validálásban: igen | nem — <indok>`** (`f_deploy_trial`);
  a `03a` a `<sec:plan_deployment>` alszakaszban, a quick-flow a `spec-plan.md`-ben írja, és **csak akkor kérdez rá**,
  ha a ciklus a telepítést érinti (`L34-D1`, `L34-D5`);
- `nem` mellett a **fejlesztő gépén futó** validálás teljes körében kimarad a **próba-telepítés** (3/b), a
  **`package-smoke`** sor és a **dev deploy** (3/c), a lépés-táblában kimondott okkal (`L34-D2`, `L34-D3`); a
  PR-kör (`pr-validate`) változatlanul próba-telepít (`L34-D9`);
- a döntés egy helyen: a `run-tests.py` egy új függvénye, amelyet a `--sandbox`, a `--dev-deploy`, a tábla-futás, a PS1,
  a `--deploy-affected` és a `validate-gate-check.py` egyaránt hív (`L34-D2`);
- a tervezési kapu (`analyze-gate-check.py`): a döntés-mező kötelező `Telepítést érint: igen` mellett (`DA1`), és
  `nem`-nél a `DA2`–`DA4` nem követel sort / mezőt (`L34-D4`);
- a validálás belépője: hiányzó döntés-mezőnél (régi terv) megáll, a pótlás parancsával (`L34-D7`);
- a promptok mindkét nyelven (`03a`, `03b`, `07-validate`, `validate-quick-flow`, `quick-flow`, a közös blokkok,
  a `prompts/lang/*/07-validate.md` és `00-project-setup.md` magyarázó szövege), a lang-kulcsok, a T0-esetek, a dokumentáció.

- **forrás-pontok** a spec- és terv-íráshoz (`L34-D10`–`L34-D15`): három új plugin-pont (`spec_sources`,
  `plan_code_sources`, `plan_test_sources`), a bukásuk kérdése, a dokumentum „Források” alszakasza és a gépi kapuja,
  a doksi (a Confluence `mcp` példány mintájával), és az `asdev-create-plugin` pont-ismerete.

**Nincs benne:**

- a **Confluence plugin / példány** maga — a gyári `mcp` példánya lesz, egy későbbi lépésben (`/as-project-setup plugins`);
  ebben a körben csak a pontok és a doksi mintája;
- a **quick-flow** (`spec-plan.md`) és a `small-change` forrás-pontja (`Q8`: „(a)”);

- a **tény-mező** (`Telepítést érint`) és a mérése (`DA1` jel-felismerés, a `07` belépőjének drift-kapuja) — változatlan;
- a **`06`** — ma sem telepít (a fázisvégi tábla-futás `ROW-SKIP` sora marad); az opcionális
  `A ciklus maga telepít` mező változatlan;
- a **`09` ciklusvégi deploy + dev-teszt** — kötelező marad (`Q3`: „a)”, 2026-11-29);
- a **PR-kör** (`09b`, `pr-validate`) próba-telepítése és a `pr-round.py skip` szabálya — változatlan (`Q4`: „(b)”);
- a projekt-szintű `conventions.md` mezők (`Dev deploy a validálásban`, `Próba-telepítés állapota`, `package-smoke: none`)
  — változatlanok (a sablon magyarázó szövege igen, `P4`); a meglévő projektek `conventions.md`-jében álló régi
  magyarázó mondat nem hiba, újratelepítés nem kell;
- a gyakorló változat (`training/07-validate`, `training/validate-quick-flow`) — ott a próba-telepítés és a dev
  deploy ma sem fut; a `package-smoke` felmentő sora ott is a `L34-D3` (c) szerint íródik (`L34-D8`).

## 2. A mért állapot (2026-11-29, `main` `90ed050`; a validálás kiegészítései 2026-11-30)

### 2.1 A 06 — nincs telepítés

- `prompts/skills-hu/06-implement.md:429` — a fázisvégi gépi tábla-futásban a telepítést igénylő sor (`dev-test`,
  `sandbox`) kimarad: `ROW-SKIP: <kategória> — telepítést igényel, a validálás futtatja`.
- `prompts/skills-hu/06-implement.md:211` — IM1: csak explicit deploy-taskra és nem ellenőrizhető környezetre kérdez.
- `prompts/skills-hu/03a-write-code-plan.md:356-361` — az opcionális `A ciklus maga telepít` (`f_self_deploys`) mező
  az egyetlen út, amelyen a `06` telepít.

### 2.2 A tény-mező és a kapuja

- `prompts/skills-hu/03a-write-code-plan.md:334-341` — `Telepítést érint` (`f_deploy_affected`) kötelező, ha a projekt
  kezeli a telepítést; `igen`-nél *„a telepítés kipróbálása **a ciklus saját, tesztelt feladata**: a validálás teljes köre
  próba-telepítést futtat (vagy … `package-smoke`-ot)”* — ez a mondat a mai kötelezettség forrása. Ugyanez a gondolat
  a `status-keys.json` `ag_deploy_field_missing` üzenetében (hu `:793`, en `:3873`) és a `docs/{hu,en}/full-flow.md:242`-ben.
- `prompts/scripts/analyze-gate-check.py:1471-1500` (`DA1`) — a `cv_deploy_conditions` jeleiből mér; jel mellett a
  hiányzó mező vagy a `nem` Must fix.
- `prompts/scripts/validate-gate-check.py:1495-1511` — a validálás belépője: a diff a `files` mintákra esik, a mező
  nem `igen` → megáll (drift, `07-validate.md:111`); a `dev-test` mappát kihagyja (`:1490`, „a terv ott már átment”).
- `prompts/scripts/doc_parsers.py:895-922` — `deploy_affected_field` / `_yes_no_field`: az `igen|nem — <indok>` alak
  közös olvasója (`self_deploys_field`, `plan_dev_deploy_field` is ezt használja).

### 2.3 Ahol a validálás a tényből dönt — egy közös pont

`prompts/scripts/run-tests.py:1357-1367` `cycle_deploy_affected(cycle, conv)` — teljes flow-ban a `plan.md` mezője,
quick-flow-ban a `quick_flow_deploy_affected` (`:1530-1550`: a diff + a **megírt** `spec-plan.md` backtickes útvonalai
a `files` mintákra, `:1543-1545`). Hívói:

| hívó | hely | mit dönt |
|---|---|---|
| `sandbox_entry` | `run-tests.py:1588` | a 3/b próba-telepítés fut-e (`ci=True` a PR-körben) |
| `dev_deploy_decision` | `run-tests.py:1767` | a 3/c dev deploy fut-e (a `pr-validate` mappában ma is kimarad, `:1755`; a `dev-test` mappában az érintettséget nem nézi, `:1766`) |
| `--deploy-affected` | `run-tests.py:2248, 2281` | a quick-flow validálásának `IGEN`/`NEM` sora (`validate-quick-flow.md:105-110`) |
| a várt kategóriák | `validate-gate-check.py:1082-1088` | a `sandbox` kategória a kör várt eredményei közé kerül-e |
| `_deploy_affected` / `cmd_skip` | `pr-round.py:191-200, 354-360` | a PR-kör kihagyása kéri-e a helyi kör `PASS` `sandbox` sorát |

### 2.4 A `package-smoke` és a PS1

- `prompts/skills-hu/03b-write-test-plan.md:394` — `ready` deploy mellett a `package-smoke` sor **minden ciklusban**
  kötelező (a projekt-táblából örökölhető), fázisa `validate`; kivétel csak a `conventions.md` `package-smoke: none — …`.
- `prompts/skills-hu/03b-write-test-plan.md:395` — `Telepítést érint: igen` + próba-cél nélkül a `package-smoke` a
  telepítéshez hasonló konfigurációval fut, `Smoke-konfiguráció` mezővel (`DA3`).
- `prompts/scripts/run-tests.py:1983-2002` `package_smoke_finding` (PS1, projekt-szintű, a ciklustól független) és
  `:2033-2053` `package_smoke_trial_finding` (PS1, ha a terv `igen`).
- `prompts/scripts/analyze-gate-check.py:1524-1547` (`DA2`: a `sandbox` vagy `package-smoke` sor), `:1550-1585`
  (`DA3`: a `Smoke-konfiguráció`).
- **A kihagyás mai eszközei** (a validálás mérése): a `run-tests.py` tábla-futásában nincs kategória-kihagyás (csak
  `--only`, `:2217`); a `results.json` státuszai `PASS`/`FAIL`/`ENV`/`ERROR`/`NOT_RUN` (`kimaradt` nincs), a
  `NOT_RUN` mellett a `kimaradas` mező viszi az okot (mint a `sandbox_entry`-ben, `:1577-1581`). A `--skip-category`
  a `round-log.py step` kapcsolója (`round-log.py:928`): a lépés-táblába felmentő sort ír, amelyet a `RUN1` olvas
  (`validate-gate-check.py:994-1018`).

### 2.5 A tervben már van egy dev-deploy mező — de csak visszhang

- `prompts/skills-hu/03a-write-code-plan.md:345-353` — a terv `Dev deploy a validálásban` (`f_dev_deploy_validate`)
  mezője; `prompts/scripts/analyze-gate-check.py:1587-1653` (`DA4`): ha a projekt kéri, a terv mezője **kötelezően
  `igen`** (a `nem` Must fix; a mezők `:1606-1640`), és a teszt-félben egy `dev-test` fázisú sor is kell
  (`:1641-1653`, `ag_da4_no_dev_test_row`).
- `prompts/scripts/run-tests.py:1751-1778` `dev_deploy_decision` a terv mezőjét **nem olvassa** — csak a
  `conventions.md`-t (`grep -n plan_dev_deploy_field prompts/scripts/*.py`: egyetlen hívó, a `DA4`). A mező tehát ma
  a projekt beállításának visszhangja, ciklusonként nem dönt.

### 2.6 A quick-flow

- `docs/hu/lightweight-flow.md:146` — *„A `spec-plan.md` nem kap mezőt erről”*: a `validate-quick-flow` belépője a
  diffből dönt (`run-tests.py --deploy-affected`, `validate-quick-flow.md:105-110`), `IGEN` → kötelező próba.
- A telepített `as-quick-flow` mérete (mérve, `install.sh … --sdd-mode isolated` a scratchpadbe): **projekt-nyelv
  `hu`: 440, `en`: 442 sor** (mindkét prompt-nyelven azonos) — a 445-ös határig 5 / 3 sor van (7/q).

### 2.7 A gyakorló változat

- `prompts/skills-hu/training/07-validate.md:73, 157, 187-193` és `training/validate-quick-flow.md:56, 134, 183-189` —
  a 3/b és a 3/c gyakorló módban nem fut (`round-log.py step --skip-category "sandbox|…"`, `"dev-deploy|…"`). A
  `package-smoke` sor ott is fut (a `validate` fázisú sorok közt).

### 2.8 A `09` és a PR-es út

- `prompts/skills-hu/09-merge-deploy-test.md:49` — van deploy-szakasz → a beolvasztás előtt deploy + dev-teszt,
  a ciklus érintettségétől függetlenül; segédkód-ciklusnál kimarad (`:164`). **A PR nélküli úton** ez a „nem” utáni
  egyetlen telepítési próba (a Felhasználó tudomásul vette a `brainstorm: 14`-ben).
- **A PR-es úton** (`09a` → `09b`) nincs `09`-es deploy: a merge utáni telepítés a projekt CI/CD-jéé
  (`09b-merge.md:224`, `docs/hu/alespec-sdlc.md:281`). A beolvasztás előtti egyetlen próba a PR-kör (`pr-validate`)
  próba-telepítése — ezért marad változatlan (`Q4` → `L34-D9`).

### 2.9 A plugin-pontok a spec- és terv-írásban (a bővítés mérése, 2026-11-30)

- `prompts/scripts/plugin_loader.py:75-89` `POINTS` — a pont-katalógus, 32 pont; a nevek rögzítettek. A `02`, `03a`,
  `03b` pontjai: `before_spec`, `spec_review`, `after_spec`; `before_plan_code`, `plan_code_review`, `after_plan_code`;
  `before_plan_test`, `plan_test_review`, `after_plan_test`. `plugin-run.py:102` `REVIEW_POINTS` a három review-pont.
- `prompts/skills-hu/02-write-spec.md:85-93`, `03a-write-code-plan.md:131-139`, `03b-write-test-plan.md:156-164` — a
  `before_*` pont a munka előtt fut, egyszer; a fázis **csak a kilépő kódot** nézi (`exit 2` → megállás). A plugin
  riportját, `message`-ét, `instructions`-ét a spec / terv írása **nem olvassa be** — a `before_*` kapu, nem forrás.
- `docs/hu/plugins.md:142-160` — a `before_` pontok következménye: `FAIL_FIXABLE` és `FAIL_FATAL` → megállás.
- `docs/hu/plugins.md:784-851` — a gyári `mcp` plugin: a modell egy MCP-szerver eszközét hívja a példány
  `instructions.md`-je szerint; CI-ben (`--no-model`) `SKIPPED`. Egy Confluence-példányhoz új plugin-kód nem kell.
- „32 pont” szám: `docs/{hu,en}/plugins.md`, `installation.md`, `README.md` (docs), `full-flow.md`, a nyitólapok, a
  `00-project-setup.md`, a meta-prompt (a `list31` lezárt szövegeiben is: `:160`, `:508` — azok maradnak),
  `tests/lib/t0plugins.py` (`_catalog` `:302`, `:332-333`; a `CYCLE_POINTS :417` a sima mappás pontok listája).
- A quick-flow (`prompts/skills-hu/quick-flow.md`, telepítve 440 / 442 sor) — saját plugin-pontja nincs, csak az
  `implement_check`-et hívja (`:59`).
- `plugin-run.py:102-111` — a pont-osztályok (`REVIEW_POINTS :102`, `ATTEMPT_POINTS :104`, `FIXABLE_POINTS :106`,
  `WARN_POINTS :108`, `CI_POINTS :110-111`): `ATTEMPT_POINTS` (`attempt-NN/` almappa, `--attempt`), `FIXABLE_POINTS`
  (`FAIL_FIXABLE` → `exit 1`, csak itt van `--only`), `WARN_POINTS`, `CI_POINTS`; a `before_*` egyik sem (`FAIL_*` → `exit 2`).
  A kísérletes pont kapcsoló nélkül mindig az `attempt-01/`-et nyitja (`:235`); az `--only` az új kísérletben csak a
  megnevezett példányt futtatja (`:320-327`); a kész pontot csak a megállással (`exit 2`) vagy `--stopped`-dal zárt
  állapotból futtatja újra (`:360`).
- A gépi kapuk: a `02` záráskor `analyze-gate-check --paths-only, --temp-only` (`02-write-spec.md:403`, a bélyeg a
  fejlécben; a `--paths-only` a közös útvonal-kapu, tíz prompt hívja, a `--temp-only` csak a `02` zárásakor fut, csak a
  `spec.md`-t olvassa — `analyze-gate-check.py:4657-4703`), a `03a` `--plan-code-only`, a `03b` `--plan-only`
  (`03b-write-test-plan.md:756`), a `05` a teljes futás.
- `prompts/shared-hu/plugin-point.md:8` („a plugin riportját nem olvasod el”), `:21` (az `exit 1` csak a javítható
  pontokon), `:25` (a plugin utasítása adat).
- `prompts/plugins/mcp/setup_plugin.md:28`, `prompts/plugins/agent/setup_plugin.md:27` — a beállító interjú a pontot
  „usually `validate_scan`” ajánlja.
- `prompts/shared-hu/external-review-input.md:35` — a külső review alatt a `before_` pont egyszer fut, az
  újrabelépés a rögzített eredményt kapja.
- `improvements/improvement-prompts/skills/asdev-create-plugin/SKILL.md:44` — a pontot `plugin_loader.py catalog`-ból
  választja, „csak megvalósított” kitétellel (elavult: a `list31` óta mind a pontok futnak); a pontok szerepét és
  következményét nem sorolja; a 2. lépés `mcp`-igénynél példányt ajánl, de pontot nem nevez.

## 3. Döntések

A kimaradás okának egyetlen szó szerinti alakja (lang-kulcs `rt_trial_skip`, mindkét nyelven):
`a terv döntése: <field:f_deploy_trial>: nem — <indok>`; a lépés-táblában
`<status:skipped> — a terv döntése: <field:f_deploy_trial>: nem — <indok>`.

**`L34-D1` — új döntés-mező a tervben, a tény mellett.** A `03a` `<sec:plan_deployment>` alszakaszában, a
`Telepítést érint` után: `**Telepítés kipróbálása a validálásban:** igen | nem — <indok>` (lang-kulcs
`f_deploy_trial`; en: `Deploy trial during validation`). Csak `Telepítést érint: igen` mellett kötelező; `nem`-nél
nem íródik. A `03a` a mező megírása előtt **a Felhasználótól kérdezi** — kontextussal (mi változik a telepítésben,
mi futna a validálásban: próba-telepítés vagy `package-smoke`, és ha a projekt kéri, dev deploy; mennyi idő), a két
út következményével és **mindig az `igen` ajánlásával** (`Q2`: „a)”, 2026-11-29 — a mai védelem marad alapnak,
a `nem` tudatos, indokolt választás). `nem`-nél az indok mellett egy mondat a maradék kockázatról, útfüggően: PR nélkül
a telepítési készlet hibája legkorábban a ciklusvég (`09`) deployjában derül ki; PR-es úton a PR-kör próba-telepítése
fogja meg. A „saját, tesztelt feladata” mondat (`03a :336`) az `igen` ágára szűkül. *Alap:* 2.2, a Felhasználó „1-es legyen”.

**`L34-D2` — egy döntési pont a scriptben.** A `run-tests.py` új függvénye: `cycle_deploy_trial(cycle, conv, repo, ci=False)`
→ `(fut-e, ok)` = `cycle_deploy_affected` **és** (a PR-körben — `pr-validate` mappa vagy `AS_CI_RUN=1` — a
döntés-mezőt nem nézi, `L34-D9`; egyébként) a döntés-mező nem `nem`. A 2.3 táblájának első négy hívója erre vált (`sandbox_entry` — a kör mappáját
és az `AS_CI_RUN`-t átadva —, `dev_deploy_decision`, `--deploy-affected`, `validate-gate-check` várt kategóriái), és ugyanezt
hívja a tábla-futás és a PS1 (`L34-D3` (c)). Az ötödik hívó, a `pr-round.py` `_deploy_affected` a **tényen** marad
(`L34-D9`); a `cycle_deploy_affected` a tény kérdésére marad (a drift-kapu, a `DA1`, a `pr-round`). A kimaradás oka a
fenti egyetlen alak. Az új parser: `doc_parsers.deploy_trial_field` (a `_yes_no_field`-re épül). *Alap:* 2.3.

**`L34-D3` — `nem` → mindhárom lépés kimarad (a fejlesztő gépén).** (a) 3/b: `sandbox_entry` `exit 0`, `NOT_RUN` a
`kimaradas` okkal; (b) 3/c: `dev_deploy_decision` kimarad (`False, <ok>`); (c) a `run-tests.py` tábla-futása
(`run_table`) a `plan.md` / `spec-plan.md` mappájából olvasott ciklus `cycle_deploy_trial` = nem mellett a
`package-smoke` kategóriájú sorokat nem indítja: a `results.json`-ba `status: NOT_RUN` kerül, a `kimaradas` mezőben az
okkal (mint a `sandbox_entry` `not_run`-ja). A `07` és a `validate-quick-flow` (a gyakorló változatuk is) a kör
lépés-táblájába `round-log.py step --skip-category "package-smoke|a terv döntése: …: nem — <indok>"` sort ír, így a
`RUN1` felmentésként látja; és a PS1 (`package_smoke_finding`, `package_smoke_trial_finding`) erre a ciklusra nem
jelez. A lépés-táblában mindhárom sor a fenti `<status:skipped>` alakkal áll. *Alap:* 2.4, a Felhasználó „B legyen”.
**A telepítést nem érintő ciklusban a projekt-szintű PS1 és a `package-smoke` sor változatlan** — ott nincs kérdés, a
sor fut (`Q1`: „a)”, 2026-11-29); a `03a` / `03b` szövege kimondja, hogy a „nem” csak az érintett ciklus kipróbálását
kapcsolja ki.

**`L34-D4` — a tervezési kapu.** `analyze-gate-check.py`: (a) `DA1` — `Telepítést érint: igen` mellett a döntés-mező
hiánya, ismeretlen szava vagy indok nélküli `nem` Must fix (`03`); (b) `DA2`, `DA3`, `DA4` csak `igen`-nél él (`nem`-nél
nem kér `sandbox` / `package-smoke` sort, `Smoke-konfiguráció`-t, dev-deploy mezőket és `dev-test` fázisú sort). A
`03b` `DA2`/`DA3`/`DA4` szövege ehhez igazodik. *Alap:* 2.2, 2.4, 2.5.

**`L34-D5` — a quick-flow is kérdez.** A `quick-flow` a `spec-plan.md` útvonalainak megírása **után** futtatja a
`run-tests.py --deploy-affected <ciklus>`-t (a megírt fájlból olvas, 2.3), és a `DEPLOY-AFFECTED:` sort olvassa, nem a
kilépő kódot: `yes`-nél ugyanazzal a kérdéssel és mezővel kérdez, és a mezőt a `spec-plan.md`-be írja; `no`-nál nem ír
mezőt. A `--deploy-affected` két sort ír: a tényt (`DEPLOY-AFFECTED: yes|no — <ok>`) és a döntést
(`DEPLOY-TRIAL: yes|no — <ok>`); a kilépő kód a döntésé (`0` = a kipróbálás fut). A `validate-quick-flow` a kilépő
kódot olvassa. **Quick-flow-ban a hiányzó mező = `igen`** (a mai viselkedés; a gyors útnak nincs tervezési kapuja,
amely kérné). A `quick-flow` telepített mérete ≤ 445 sor mind a négy nyelvpáron: a szabály legfeljebb 3 sor, a helyét
egy meglévő bekezdés tömörítése adja (7/q). *Alap:* 2.6, a Felhasználó „a)”.

**`L34-D6` — a terv mai `Dev deploy a validálásban` mezője.** Marad a dev deploy részlete, de csak a döntés-mező
`igen`-je mellett kötelező (`DA4`, a `dev-test` sorral együtt); a `03a` szövege kimondja, hogy a dev deployról
ciklusonként a döntés-mező dönt (a `nem` a dev deployt is kikapcsolja). A `run-tests.py` továbbra sem olvassa (a
döntés a `L34-D2` pontján megy át). *Alap:* 2.5.

**`L34-D7` — régi terv: nincs visszafelé kompatibilitás.** A validálás belépője (`validate-gate-check.py --stage start`)
teljes flow-ban: `Telepítést érint: igen`, és a döntés-mező hiányzik → megáll, egy ✗ ponttal és a pótlás útjával
(a drift: a `03a` megkérdezi a Felhasználót, és a mezőt a terv telepítési alszakaszába írja) — a mező nem kap
csendes alapértéket. A pont a drift-kapuval azonos feltételek közt él, két kivétellel: a `dev-test` mappában nem (a
`09` javító hurkában a terv már átment), és a `pr-validate` mappában sem (ott a tény dönt, `L34-D9`). A kiadás ezért
**MAJOR** (új kötelező mező, a futó ciklusok tervét pótolni kell); a kiadási jegyzet „frissítés meglévő projektben”
része kimondja. *Alap:* a „nincs visszafelé kompatibilitás” elv.

**`L34-D8` — változatlanul marad:** a `06` (`ROW-SKIP`, `A ciklus maga telepít`), a `09`, a projekt-szintű
`conventions.md` mezők, a gyakorló változat (ott a 3/b és a 3/c ma sem fut; a `package-smoke` a gyakorló módban a
`L34-D3` (c) szabálya szerint kimarad `nem`-nél, ugyanazzal a felmentő sorral — a tábla-futás közös). *Alap:* 2.1, 2.7, 2.8.

**`L34-D9` — a PR-kör változatlanul próba-telepít.** A „nem” csak a fejlesztő gépén futó validálásra szól. A PR-kör
(`09b`, `pr-validate`, `AS_CI_RUN=1`) a `cycle_deploy_trial` `ci` ágán a tényből dönt: telepítést érintő ciklusban a
próba-telepítés (vagy `package-smoke`) fut, a PS1 él. A `pr-round.py skip` szabálya változatlan (a kihagyás a helyi kör
`PASS` `sandbox` sorát kéri): `nem` mellett a helyi `sandbox` `NOT_RUN`, ezért a PR-kör nem hagyható ki, és lefut —
próbával. A `03a` kérdése a PR-es úton ezt megnevezi („a PR-kör a CI-ben akkor is próba-telepít”). *Alap:* 2.8, `Q4`.

**`L34-D10` — három új forrás-pont.** A `plugin_loader.py` `POINTS`-ába, a fázis `before_*` pontja után:
`("spec", "spec_sources")`, `("plan_code", "plan_code_sources")`, `("plan_test", "plan_test_sources")` — a katalógus
35 pont. A pont a `before_*` után, **a vázlat előtt** fut (`02`: üzleti követelmények; `03a`: tervezési szabályok;
`03b`: tesztírási szabályok), fázisonként egyszer: a külső review utáni újrabelépés (kapcsoló nélküli hívás) a rögzített eredményt kapja — a
**legutolsó** `attempt-NN/` állapotát, nem mindig az `attempt-01/`-ét (`Q9`). A mappa `<c>/plugins/<pont>/attempt-NN/<példány>/` (`ATTEMPT_POINTS`). Alap-bekötés nincs; új
plugin-kód nincs — a forrás a gyári `mcp` (vagy `command`) egy példánya. A CI-ben nem fut (a `02`/`03` nem CI-fázis).
A `before_*` változatlan kapu. *Alap:* 2.9, `Q5`.

**`L34-D11` — a forrás-pont bukása: a fázis kérdez.** Új pont-osztály a `plugin-run.py`-ban (`SOURCE_POINTS`):
`PASS` / `SKIPPED` → `exit 0`; `FAIL_FIXABLE` vagy `FAIL_FATAL` → `exit 1`, `--only`-val újrafuttatható. `exit 1`-nél a
fázis kontextussal kérdez, három választással, az elsőt ajánlva: **újrapróbálás** (`--attempt <n> --only <példány>`,
legfeljebb 3 kísérlet; utána csak a másik kettő) · **folytatás forrás nélkül** (a Források alszakasz kimondja, `L34-D12`)
· **megállás**: a fázis a pontot megállásként rögzíti (`plugin-run.py --point <pont> --cycle-dir … --mark-stopped`, új
kapcsoló: a legutolsó kísérlet állapota `exit 2`-re vált), utána az `after_*` `--stopped`-dal fut, mint a `before_*`
megállásakor; a fázis újraindításakor a pont **újra fut** (új kísérletben — a kísérletszámot a script tartja, a
3-as korlát a megállás után újraindul). A „folytatás forrás nélkül” után az újrabelépés nem kérdez újra: a
Források alszakasz `nincs forrás` sora rögzíti a döntést. *Alap:* `Q6`, `Q9`.

**`L34-D12` — a forrás a dokumentumban.** A forrás-pont példánya a talált anyagot a `result.json` `reports`-ában
nevezi meg (az `out_dir`-ben, ajánlottan Markdown: cím, URL, kivonat); a fázis ezeket **a vázlat kötelező forrásaként**
olvassa be. A dokumentumban új alszakasz — `spec.md`: `<sec:spec_sources>`; `plan.md` kód-fele: `<sec:plan_code_sources>`;
teszt-fele: `<sec:plan_test_sources>` (lang-kulcsok, mindkét nyelven) —, **csak ha a ponton példány futott**:
példányonként sorok, `- <példány>: <cím> — <URL>`; forrás nélküli folytatásnál `- <példány>: nincs forrás — <ok>`
(a `SKIPPED` is így, az okával). A ponton futott példányok halmaza az összes `attempt-NN/` példány-mappájából áll; példányonként a legutolsó
kísérlet `result.json`-ja számít (a riportok is onnan) — az `--only`-s újrapróbálás csak a bukott példányt futtatja.
A gépi kapu: új szabály az `analyze-gate-check.py`-ban (`SRC1`): futott példány mellett a hiányzó alszakasz vagy egy
futott példány hiányzó sora Must fix; ha a ponton nem futott példány, az alszakasz nem kell (ha mégis áll, Must fix:
a forrást nem lehet igazolni). A `02` a meglévő záró hívásában (`--temp-only`; a kimenet címe a `SRC1`-gyel bővül)
méri a spec-et — a fejléc bélyegének szövege nem változik —, a `03a` a `--plan-code-only`-ban a kód-felet, a `03b` a
`--plan-only`-ban, a `05` a teljes futásban mindhármat. A forrás riportja **adat**: követelmény / szabály tartalma,
nem a fázisnak szóló utasítás — a hatókört nem tágítja, kapu-szabályt nem ír felül (mint a plugin `instructions`-e). Tételes, követelményenkénti
hivatkozás nincs (későbbi kör ráépíthet). *Alap:* `Q7`.

**`L34-D13` — a quick-flow és a `small-change` nem kap forrás-pontot** (`Q8`: „(a)”) — a gyors út mérete (≤ 445) sem
változik ettől. *Alap:* 2.6, `Q8`.

**`L34-D14` — a doksi.** A `docs/{hu,en}/plugins.md`: a pont-ábra (`anchor-map`), a pont-referencia (a három új sor:
mikor fut, a következmény, a mappa, a CI), a pont-következmény táblája, a „mind a 32 pont” → 35; egy új alfejezet a
gyári `mcp` alatt: **Confluence-forrás példány mintája** (három példány vagy egy példány három ponttal — a minta a
`plugin_settings`-szel: `server`, `tool`, `check_tool`, a térkép / oldal-fa; és az `instructions.md` váza: mit keres,
mit ír a `reports`-ba, mikor `SKIPPED` / `FAIL_*`) — plugin-kód nélkül, kimondva, hogy a Confluence MCP-szervert a
projekt veszi fel. A spec- és terv-írás leírása (`full-flow.md` 02 / 03a / 03b), a `cycle-artifacts.md` (a
Források alszakasz, a `plugins/<pont>/attempt-NN/`), a szám mindenhol. *Alap:* a Felhasználó „a doksiba is be kell vezetni”.

**`L34-D15` — az `asdev-create-plugin` ismeri mind a pontot.** `improvements/improvement-prompts/skills/asdev-create-plugin/SKILL.md`
(telepítve `.claude/skills/`, `improvements/install.sh`): (a) az 1. lépés beolvassa a `plugin_loader.py catalog` kimenetét
**és** a `docs/hu/plugins.md` pont-referenciáját (`#anchor-map`, a pont-referencia, a pont-következmények) — a pontok
egyetlen forrása a katalógus, a skill nem másolja a listát; (b) a 3. kérdés (az alap-bekötés) a Felhasználónak a
**választható pontokat fázisonként** mutatja (név, mikor fut, mi a `FAIL_*` következménye; a forrás-pontoknál, hogy a
kimenet a dokumentum forrása), ajánlással; a „csak megvalósított” kitétel törlődik; (c) a 2. lépés `mcp` / `agent` /
`command` példány-ajánlása a javasolt pontot is megnevezi (pl. Confluence → `spec_sources` / `plan_code_sources` /
`plan_test_sources`). A `framework-development.md` `asdev-create-plugin` sora, ha a leírása érintett. *Alap:* a
Felhasználó „az asdev-create-pluginnek is tudnia kell az összes választható anchor pontról”.

## 4. Kérdések

| # | kérdés | állapot | válasz → hová |
|---|---|---|---|
| `Q1` | A projekt-szintű PS1: `ready` deploy mellett a `package-smoke` ma **minden** ciklusban fut, a telepítést nem érintőben is. Maradjon így (a kör csak az érintett ciklusokra szól), vagy a nem érintett ciklusban is kapcsolható legyen? | lezárva | „a)” (2026-11-29): maradjon — a nem érintett ciklusban a `package-smoke` fut, kérdés nélkül → `L34-D3` |
| `Q2` | A `03a` / `quick-flow` kérdésének ajánlása: mit javasoljon alapból? | lezárva | „a)” (2026-11-29): mindig az `igen`-t → `L34-D1`, `L34-D5` |
| `Q3` | A `09` ciklusvégi deploy + dev-teszt kötelező marad? | lezárva | „a)” (2026-11-29): kötelező marad — a „nem” utáni védőháló → `L34-D8` |
| `Q4` | A PR-es úton nincs `09`-es deploy; a „nem” a PR-kör (`pr-validate`) próba-telepítését is kikapcsolja-e (a), vagy az csak a fejlesztő gépén futó validálásra szóljon (b)? (validálás, 3. lelet) | lezárva | „(b)” (2026-11-30): a PR-kör a mai módon próba-telepít → `L34-D9`, `L34-D2`, `L34-D7`, `L34-D1` |
| `Q5` | A forrás-pontok: három új pont (`spec_sources`, `plan_code_sources`, `plan_test_sources`), vagy a meglévő `before_*` kapja meg a forrás-szerepet? | lezárva | „(a)” (2026-11-30): három új pont, 35 pont; a `before_*` változatlan kapu → `L34-D10` |
| `Q6` | A forrás-pont bukásának következménye (figyelmeztetés vagy megállás)? | lezárva | „(a)” (2026-11-30): a fázis kérdez — újrapróbálás (ajánlott) / folytatás forrás nélkül (a dokumentum kimondja) / megállás → `L34-D11` |
| `Q7` | Hogyan kerül a pont kimenete a spec / terv szövegébe, és hivatkozik-e rá a dokumentum? | lezárva | „(a)” (2026-11-30): a riportok a vázlat kötelező forrásai; „Források” alszakasz példányonként egy sorral (név, cím, URL) vagy a hiány okával; a gépi kapu méri → `L34-D12` |
| `Q8` | A quick-flow (`spec-plan.md`) is kap forrás-pontot? | lezárva | „(a)” (2026-11-30): csak a teljes flow → `L34-D13` |
| `Q9` | A forrás-pont „megállás” választása után hogyan fusson újra a pont (a kísérletes mappa miatt ma nem futna)? (2. validálás, 1. lelet) | lezárva | „(b)” (2026-11-30): `--mark-stopped` — a megállás a script állapotába kerül, újrahívva újra fut; az újrabelépés a legutolsó kísérletet kapja → `L34-D10`, `L34-D11` |

## 5. Végrehajtási csomagok

| csomag | mit | döntés |
|---|---|---|
| `P1` | a scriptek: `doc_parsers.deploy_trial_field`; `run-tests.py` `cycle_deploy_trial` (a `ci` ággal) és a négy hívó, a tábla-futás `package-smoke` kimaradása (`NOT_RUN` + `kimaradas`), a `--deploy-affected` két sora, a PS1; `validate-gate-check.py` (várt kategóriák, a hiányzó mező ✗ pontja a D7 feltételeivel); a `pr-round.py` — mérve: a tényen marad, nem változik (a végrehajtás T0-val igazolja); a lang-kulcsok (`status-keys.json`: `f_deploy_trial`, `rt_trial_skip`, a ✗ pont üzenete, és az `ag_deploy_field_missing` (hu, en) a döntés-mezőre utal: a kipróbálás az `igen` döntéssel lesz a ciklus feladata — mindkét nyelven) | D2, D3, D5, D7, D9 |
| `P2` | `analyze-gate-check.py`: `DA1` a döntés-mezőre, `DA2`–`DA4` (a `dev-test` sorral) csak `igen`-nél | D4, D6 |
| `P3` | T0-esetek (`tests/lib/t0scripts.py`): új — `run-tests` — `deploy-trial-no-sandbox`, `deploy-trial-no-dev-deploy`, `deploy-trial-no-package-smoke`, `deploy-trial-ci-runs-sandbox`, `deploy-affected-two-lines`, `quick-flow-missing-field-yes`; `analyze-gate-check` — `da1-trial-missing`, `da1-trial-no-without-reason`, `da2-da4-off-on-no` (a `dev-test` sor hiányát is nézi); `validate-gate-check` — `start-trial-missing`, `start-trial-missing-pr-validate-ok`, `expected-no-sandbox-on-no`; `pr-round` — `skip-deploy-trial-no-refused` (`igen` tény + `nem` döntés, a helyi `sandbox` `NOT_RUN` → a `skip` elutasít). Meglévők: a `run-tests/quick-flow-deploy-conditions` (`t0scripts.py:2173-2211`) az új két sorra frissül; a `Telepítést érint: igen` fixture-ök (`DD_PLAN` `:1996`, `_fr_repo` `:1184`, `:3499`) a `Telepítés kipróbálása a validálásban: igen — …` sort kapják, hogy a mai esetek változatlanul zöldek legyenek (`E3`) | D2–D7, D9 |
| `P4` | a promptok mindkét nyelven: `03a` (a mező, a kérdés a PR-es út mondatával, a kalibrációs minta, a „saját, tesztelt feladata” mondat az `igen` ágára, a `Dev deploy a validálásban` mondata), `03b` (`DA2`/`DA3`/`DA4`, a `package-smoke`, a `sandbox` és a `dev-test` sor feltétele), `07-validate` (`:111` drift, `:137` PS1, `:139-150` a dev-deploy megerősítése, a `package-smoke` felmentő sora), `validate-quick-flow` (`:105-126`, a felmentő sor), `quick-flow` (a kérdés, a `--deploy-affected` sorrendje, ≤ 445 sor), `shared-*/validate-steps.md` (3/b, 3/c), `validate-round.md` (a teljes kör sora), `quality-check-plan-code.md`, `quality-check-plan-test.md`, `fix-mode-plan.md`, `agents-*/as-analyzer.md`; `prompts/lang/{hu,en}/07-validate.md` (`:121`, a megerősítés: „… és a terv döntése `igen`”), `prompts/lang/{hu,en}/00-project-setup.md` (`:165`, `:208`, `:214`, `:223`: a tábla a **tényt** dönti el; a fejlesztő gépén futó próba-telepítés és dev deploy a terv döntésétől is függ); a gyakorló változat (`training/07-validate`, `training/validate-quick-flow`, `hu`, `en`): a `package-smoke` felmentő sora | D1, D3–D6, D8, D9 |
| `P7` | a forrás-pontok scriptjei: `plugin_loader.py` `POINTS` (35); `plugin-run.py` `SOURCE_POINTS` (`ATTEMPT_POINTS`, `--only`, `exit 1`; kapcsoló nélkül a legutolsó kísérlet; `--mark-stopped`); `analyze-gate-check.py` `SRC1` (`--temp-only`, `--plan-code-only`, `--plan-only`, teljes); a lang-kulcsok (a `status-keys.json` `sections` csoportjába előtag nélkül: `spec_sources`, `plan_code_sources`, `plan_test_sources`; az `SRC1` üzenetei; a `plugin-run` új üzenetei és a `--mark-stopped` súgója — mindkét nyelven) | D10–D12 |
| `P8` | T0: `tests/lib/t0plugins.py` — a `_catalog` 35 pontja (`:332-333`); a forrás-pontok **nem** kerülnek a `CYCLE_POINTS`-ba (a mappájuk `attempt-NN/`); új esetek — `plugin-run/source-point-fail-exit1`, `source-point-only-retry`, `source-point-reentry-latest`, `source-point-restart-after-stop` (`--mark-stopped`), `source-point-attempts` (a mappa, a `implement-check-attempts` mintájára); `analyze-gate-check/src1-missing-section`, `src1-instance-missing`, `src1-no-source-line-ok`, `src1-no-instance-no-section`, `src1-section-without-run`, `src1-two-instances-retry`. A `plugin-run/phase-calls` és a `DG14` a `POINTS`-ból olvas: a három új hívást magától kéri | D10–D12 |
| `P9` | a promptok mindkét nyelven: `02-write-spec` (a pont, a kérdés, a forrás beolvasása, a Források alszakasz a sablonban), `03a`, `03b` (ugyanígy, a terv két felében), `shared-*/plugin-point.md` (`:8` a riport-mondat kivétele: a forrás-pontok riportját a fázis beolvassa; `:21` az `exit 1` sorában a forrás-pont a három választással és a `--mark-stopped`-dal; `:25` a forrás riportja is adat), `shared-*/external-review-input.md` (`:35`, a forrás-pont az újrabelépésnél), `00-project-setup.md` (`:178`, 35; a bekötés pont-listája, ha sorolja), `quality-check-plan-code.md` / `quality-check-plan-test.md` (ha a szakaszokat sorolják — a végrehajtás grep-pel méri); `prompts/plugins/mcp/setup_plugin.md:28` és `prompts/plugins/agent/setup_plugin.md:27` (a pont-ajánlásba a forrás-pontok: dokumentum- / szabály-forrás → `spec_sources`, `plan_code_sources`, `plan_test_sources`; ha a plugin `version`-je ettől lép, kimondva); az `asdev-create-plugin` (`L34-D15`; a telepített `.claude/skills/` alapból szimbolikus link) | D10–D13, D15 |
| `P5` | a dokumentáció (9. szakasz), a meta-prompt („A promptok aktuális állapota”, a `list34` sora; a `list31` lezárt szövegei maradnak), `framework-development.md` `:108` (az `asdev-create-plugin` sora, ha a leírás érinti; a telepítési fogalmakra mérve nem érintett) | D1–D15 (a 9. szakasz sorai), D14 |
| `P6` | záró söprés: a „kötelező próba-telepítés” régi mondatai a promptokban és a doksiban (`E7`); a kör tesztje | — |

## 6. Elfogadási próbák

- **`E1`** — egy próba-projektben (`ready` deploy, próba-cél `sandbox`) a terv `Telepítést érint: igen` +
  `Telepítés kipróbálása a validálásban: nem — …`: a `run-tests.py --sandbox` `exit 0`, a kimenet a terv döntését
  nevezi (`a terv döntése: …: nem — …`); a `--dev-deploy --dry-run` `DEV-DEPLOY: skip — a terv döntése: …`.
- **`E2`** — ugyanott próba-cél nélkül: a `package-smoke` sor nem indul, a `results.json`-ban `NOT_RUN` a `kimaradas`
  okkal; a lépés-táblában a felmentő sor, a `validate-gate-check.py --stage close` `RUN1`-je zöld; a
  `run-tests.py --lint` nem ad PS1-et.
- **`E3`** — a döntés-mező `igen`: a mai viselkedés változatlan (a T0 mai `sandbox` / `dev-deploy` / PS1 esetei zöldek).
- **`E4`** — `Telepítést érint: igen`, döntés-mező nélkül: az `analyze-gate-check.py` `DA1` Must fix; a
  `validate-gate-check.py --stage start` `exit 1` a pótlás útjával (a `pr-validate` és a `dev-test` mappában nem).
- **`E5`** — quick-flow: a `--deploy-affected` két sort ír; a mező nélkül `DEPLOY-TRIAL: yes`; `nem`-mel `exit 1`.
- **`E6`** — a telepített `as-quick-flow` ≤ 445 sor mind a négy nyelvpáron (prompt × projekt); `lang-parity-check.py`
  (+`--strict`), `docs-tree-check.py`, `product-text-check.py --check` zöld.
- **`E7`** — a söprés: `grep -rn "saját, tesztelt feladata\|own, tested task" prompts docs` — minden találat az `igen`
  ágára szól (a `status-keys.json` `ag_deploy_field_missing` is).
- **`E8`** — `Telepítést érint: igen` + `nem — …`: az `analyze-gate-check.py` nem ad `DA2`/`DA3`/`DA4`-et (a `P3`
  `da2-da4-off-on-no` esete zöld).
- **`E9`** — `Telepítést érint: nem` és `ready` deploy mellett, `package-smoke` sor nélkül a `run-tests.py --lint`
  PS1-et ad (a mai eset zöld).
- **`E10`** — `grep -n "f_deploy_trial" prompts/skills-{hu,en}/03a-write-code-plan.md prompts/skills-{hu,en}/quick-flow.md`:
  a mező, a kérdés és a kockázati mondat mindkét nyelven megvan.
- **`E11`** — a `training/07-validate` és a `training/validate-quick-flow` (`hu`, `en`) a `package-smoke` felmentő
  sorát a teljes változattal azonos alakban írja; a `T0/training-mode/*` zöld.
- **`E13`** — `plugin_loader.py catalog` 35 pontot ad, a három új ✓; a `plugin-run.py --point spec_sources` egy
  `FAIL_FATAL` próba-példánnyal `exit 1`, `--attempt 2 --only <példány>` újrafuttat; a kapcsoló nélküli újrahívás a
  legutolsó kísérlet eredményét kapja; `--mark-stopped` után az újrahívás új kísérletben újra fut.
- **`E14`** — egy próba-ciklusban `spec_sources` `PASS` példánnyal, a `spec.md` Források alszakasza nélkül: az
  `analyze-gate-check.py --temp-only` `SRC1` Must fix; az alszakasszal zöld; `nincs forrás — <ok>` sorral is zöld;
  futott példány nélkül alszakasz nem kell, és ha mégis áll, Must fix; a `--paths-only` kimenete nem változik.
- **`E15`** — `grep -rniE "32 (pont|point|anchor)|all 32|mind a 32" docs README*.md prompts ale-spec-directory-structure.md`
  — 0 találat (ma 17 sor, köztük a `docs/en/full-flow.md:175`); a meta-prompt `list31` szövegei nem tartoznak ide.
- **`E16`** — a `docs/{hu,en}/plugins.md` pont-referenciájában a három új sor és a Confluence-példány minta; a
  `docs-tree-check.py`, `lang-parity-check.py --strict`, `product-text-check.py --check` zöld.
- **`E17`** — az `asdev-create-plugin` `SKILL.md`-je a `catalog` és a pont-referencia beolvasását írja elő, a „csak
  megvalósított” kitétel nincs benne; a telepített másolat egyezik (`diff .claude/skills/asdev-create-plugin/SKILL.md
  improvements/improvement-prompts/skills/asdev-create-plugin/SKILL.md` üres; a linkes telepítésben eleve az, érdemben
  az `install.sh --copy` után mér).
- **`E18`** — `grep -n "spec_sources" prompts/skills-{hu,en}/02-write-spec.md`, `plan_code_sources` a `03a`-ban,
  `plan_test_sources` a `03b`-ben: a hívás, a három választás (újrapróbálás ajánlva / folytatás forrás nélkül /
  megállás `--mark-stopped`-dal) és a Források alszakasz a sablonban, mindkét nyelven; a `plugin-run/phase-calls`
  T0-eset zöld (a három új hívás a fázisában; a `quick-flow` és a `small-change` továbbra is csak az
  `implement_check`-et hívja — D13).
- **`E12`** — a PR-kör: `Telepítést érint: igen` + `nem — …` mellett a `run-tests.py --sandbox` a `pr-validate`
  mappában (`AS_CI_RUN=1`) a próba-telepítést indítja; a `pr-round.py skip` elutasít a helyi `NOT_RUN` `sandbox` miatt (a `P3`
  `deploy-trial-ci-runs-sandbox` és `skip-deploy-trial-no-refused` esete zöld).

### 6.1 Tesztelés

A kör scriptet (`run-tests.py`, `analyze-gate-check.py`, `validate-gate-check.py`, `doc_parsers.py`, `plugin_loader.py`,
`plugin-run.py`), promptot, fejlesztői skillt (`asdev-create-plugin`) és lang-kulcsot változtat — telepítő-kapcsolót, platformot, CI-ágenst nem. A tokenmentes rétegek fedik: a T0 a telepítést
minden platformon és nyelvpáron (a prompt- és kulcs-változás a referencia-jegyzékben jelenik meg — `--accept`, a
Naplóban megnevezve), a `P3` új T0-esetei a script-ágakat. A végigfutás (`e2e`) nem kell: a fő lánc fixture-je nem
kezel telepítést (nincs deploy-szakasz), így a végigfutás az új ágat nem érintené. A forrás-pontok: a végigfutás
fixture-je forrás-pontra nem köt példányt (a `00` válaszlapja csak a `validate_scan`-re), így a `02` / `03` új lépése
ott egy „nincs bekötött példány” sor; a hívásokat a `plugin-run/phase-calls`, a futtatót a `P8` esetei mérik.
Felmentett `skip` nincs.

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
- 2026-11-30 — validálás (`improvement-validator`, `-validation.md`): 17 lelet — 16 javítható, átvezetve (a
  `pr-round.py` ötödik hívó; a `package-smoke` kihagyása `NOT_RUN` + `--skip-category` felmentő sorral; a `DA4`
  `dev-test` sora; a quick-flow mérete projekt-nyelvenként; a meglévő T0-esetek; az `E7` grepje; `E8`–`E11`; a 9.
  szakasz és a `P4` hiányzó helyei); 1 döntés kell → `Q4` lezárva: „(b)” — a PR-kör próba-telepít (→ `L34-D9`, `E12`).
- 2026-11-30 — bővítés a Felhasználó kérésére: forrás-pontok a spec- és terv-íráshoz (Confluence MCP előkészítése),
  a doksi és az `asdev-create-plugin` pont-ismerete; `Q5`–`Q8` lezárva (mind „(a)”) → `L34-D10`–`L34-D15`, `P7`–`P9`,
  `E13`–`E17`; státusz vissza `Specifikáció alatt`-ra, újravalidálás kell.
- 2026-11-30 — 2. validálás (a bővítés): 17 lelet — 16 javítható, átvezetve (a kísérletes mappa és az `--only`; a
  `03b` `--plan-only`; a `SRC1` a `--temp-only`-ban; a `plugin-point.md` három mondata; a `sections` kulcsok; a T0
  `_catalog`; az `E15` grepje; a `P5` döntései; a 9. szakasz hiányai; a `mcp` / `agent` `setup_plugin.md`; a `list31`
  szövegei; `E18`; a Napló sorrendje); 1 döntés kell → `Q9` lezárva: „(b)” — `--mark-stopped`.
- 2026-11-30 — `P1` kész: `doc_parsers.deploy_trial_field`; a `run-tests.py`-ban `cycle_deploy_trial` (a `ci` ággal:
  `pr-validate` mappa vagy `AS_CI_RUN=1`), mellette két segéd (`deploy_trial_declined` — a mező `nem` ága, a kimaradás
  oka —, `cycle_trial_declined` — csak a telepítést érintő ciklusban); a `sandbox_entry`, a `dev_deploy_decision`, a
  `--deploy-affected` (két sor: `DEPLOY-AFFECTED`, `DEPLOY-TRIAL`; a kilépő kód a döntésé), a tábla-futás (`package-smoke`
  → `NOT_RUN` + `kimaradas`) és a PS1 (`--lint`) ezen át dönt; `validate-gate-check.py`: a várt `sandbox` kategória
  `cycle_deploy_trial`-lal, a belépő új ✗ pontja (`vg_deploy_trial_missing`, a `dev-test` és a `pr-validate` mappában
  nem); a `pr-round.py` változatlan. Lang-kulcsok: `f_deploy_trial`, `rt_trial_skip`, `rt_trial_skip_row`,
  `vg_deploy_trial_missing`, az `ag_deploy_field_missing` (hu, en). Próbák: parity (+`--strict`), doksi-fa, termék
  szövege zöld; a `run-tests`/`validate-gate-check`/`pr-round` T0-esetei közül kettő a várt módon piros
  (`run-tests/quick-flow-deploy-conditions` — a régi `IGEN`/`NEM` sor; `validate-gate-check/diff-deploy-drift` — a
  fixture-ben nincs döntés-mező): a fixture-öket a `P3` frissíti.
- 2026-11-30 — `P2` kész: `analyze-gate-check.py` — a `DA1` `Telepítést érint: igen` mellett a döntés-mezőt is méri
  (`check_deploy_trial_decision`: hiánya, ismeretlen szava, indok nélküli `nem` Must fix — `ag_trial_missing`,
  `ag_trial_unknown`, `ag_trial_no_reason`, hu, en); a `DA2`, `DA3`, `DA4` (a `dev-test` sorral együtt) a közös
  `deploy_trial_on` feltétellel csak `igen` döntésnél él; a modul szabály-listája ehhez igazítva. Próbák: az
  `analyze-gate-check` 20 meglévő T0-esete zöld (a `DA4`-esetek a döntés-mező nélkül is, mert a hiány `DA1`); parity,
  doksi-fa, termék szövege zöld.
- 2026-11-30 — `P3` kész: `tests/lib/t0scripts.py` — 13 új T0-eset (`run-tests/deploy-trial-no-sandbox`,
  `-no-dev-deploy`, `-no-package-smoke` — benne az `E9`: a nem érintett ciklus PS1-e —, `-ci-runs-sandbox`,
  `deploy-affected-two-lines`, `quick-flow-missing-field-yes`; `analyze-gate-check/da1-trial-missing`,
  `da1-trial-no-without-reason`, `da2-da4-off-on-no` — az `AG_PROBE` a `DA2`/`DA3`-at is hívja (`da23`);
  `validate-gate-check/start-trial-missing`, `start-trial-missing-pr-validate-ok`, `expected-no-sandbox-on-no`;
  `pr-round/skip-deploy-trial-no-refused`); a `quick-flow-deploy-conditions` a két sorra frissült; a `DD_PLAN`, a
  `_da_plan`, az `_fr_repo`-s `sandbox-free` és a `_sandbox_open` fixture-je a döntés-mezőt kapta. Próba: a
  `T0/scripts/*` 440 esete egy futásban (a scratchpad szűrt futtatójával, nem a `run-framework-test.py`-jal) — 438
  zöld, a 2 piros (`plugin-run/catalog-and-tree`, `plugin-run/phase-calls`) a futás közben félkész `P7` miatt (a
  katalógus már 35 pont; a `P8`/`P9` zárja); a `P1` két várt pirosa zöld.
- 2026-11-30 — `P4` kész: a promptok mindkét nyelven — `03a` (a **Telepítés kipróbálása a validálásban** mező, a
  kérdés kontextussal, az `igen` ajánlásával, a maradék kockázat útfüggő mondata, a kalibrációs minta; a „saját,
  tesztelt feladata” mondat az `igen` ágára szűkült; a dev-deploy mezők a döntés `igen`-jéhez kötve), `03b` (a
  `package-smoke` kivétele, a kipróbálás sorai és a dev-deploy sora csak `igen`-nél), `07-validate` (a belépő új
  pontja — a régi terv pótlása drifttel —, a PS1 kivétele), `validate-quick-flow` (a két sor, a hiányzó mező = `igen`;
  a lint-hívás a kör mappáját is kapja, hogy a PS1 a ciklust lássa — a lista nem nevezte, de nélküle a quick-flow
  PS1-je nem tudna a döntésről), `quick-flow` (a kérdés a `--paths-only` után, egy sor), `shared-*/validate-steps.md`
  (3/b, 3/c, a `package-smoke` felmentő sora), `validate-round.md`, `quality-check-plan-code.md`,
  `quality-check-plan-test.md`, `fix-mode-plan.md`, `as-analyzer.md`, `lang/*/07-validate.md`,
  `lang/*/00-project-setup.md`, a gyakorló `07-validate` és `validate-quick-flow` (a felmentő sor; a gyakorló
  quick-flow lint-hívása is a kör mappájával). A telepített `as-quick-flow`: 441 (`hu` projekt) / 443 (`en` projekt)
  sor mindkét prompt-nyelven (≤ 445, `E6`) — tömörítés nem kellett. Próbák: parity (+`--strict`), termék szövege
  zöld; a doksi-fa a munkafán a félkész `P7` miatt `DG14`-et ad (a katalógus már 35 pont), a commit fáján nem.
- 2026-11-30 — `P7` kész: `plugin_loader.py` `POINTS` — a három forrás-pont a fázis `before_*` pontja után (35 pont);
  `plugin-run.py` — `SOURCE_POINTS` (kísérletes és javítható: `FAIL_FIXABLE` és `FAIL_FATAL` is `exit 1`, `--only`;
  a kimenet `source-failed: "<példány>"` sorai és a következő lépés pontos parancsa: `SOURCE-RETRY: <n>/3 —
  … --attempt <n+1> --only …`, a korlát után „a kísérletek elfogytak”), a kapcsoló nélküli hívás a legutolsó
  kísérletet kapja, a `--mark-stopped` (új kapcsoló) a legutolsó kísérletet `exit 2`-re zárja, utána a hívás új
  kísérletet nyit (a 3-as számláló a megállás után újraindul); `analyze-gate-check.py` `SRC1`
  (`source_point_runs`: a futott példányok az összes `attempt-NN/`-ből, példányonként a legutolsó `result.json`) a
  `--temp-only`-ban (a kimenet címe `TEMP-GATE (TMP1–TMP5, FT1, SRC1)`), a `--plan-code-only`-ban, a
  `--plan-only`-ban és a teljes futásban. Lang-kulcsok: a `sections` csoportban `spec_sources`, `plan_code_sources`,
  `plan_test_sources` (az alszakaszok címe: „Források — üzleti követelmények / tervezési szabályok / tesztírási
  szabályok”), az `SRC1` három üzenete, a `plugin-run` hat új üzenete és a `--mark-stopped` súgója (hu, en). Próba:
  a `P8` 11 új esete zöld; a `catalog-and-tree` a `P5` doksi-táblájáig, a `phase-calls` a `P9` promptjaiig piros
  (várt).
- 2026-11-30 — `P8` kész: `tests/lib/t0plugins.py` — a `_catalog` 35 pontot és a három forrás-pontot (✓) várja; a
  forrás-pontok nem kerültek a `CYCLE_POINTS`-ba; új esetek: `plugin-run/source-point-fail-exit1` (`FAIL_FATAL` és
  `FAIL_FIXABLE` is), `-only-retry`, `-reentry-latest`, `-restart-after-stop` (a `--mark-stopped`; más ponton hiba),
  `-attempts` (a mappa és a 3-as korlát); `analyze-gate-check/src1-missing-section`, `src1-instance-missing`,
  `src1-no-source-line-ok`, `src1-no-instance-no-section` (a `--paths-only` kimenete sem változik),
  `src1-section-without-run`, `src1-two-instances-retry`. Próba: a 11 új eset zöld (az első futásban négy SRC1-eset a
  fixture spec-jéből hiányzó `Ideiglenes szerkezetek` szakasz — `TMP1` — miatt bukott; a fixture javítva).
- 2026-11-30 — `P9` kész: a `02`, `03a`, `03b` (hu, en) a `before_*` után hívja a forrás-pontot (a riport a vázlat
  kötelező forrása; `exit 1` → a három választás, az újrapróbálás ajánlva, a `SOURCE-RETRY:` sor parancsával; a
  megállás `--mark-stopped`-dal), a sablonban a `## <sec:spec_sources>` / `<sec:plan_code_sources>` /
  `<sec:plan_test_sources>` alszakasz (csak futott példány mellett), a megállás-ág mondata a forrás-ponttal;
  `shared-*/plugin-point.md` (a riport-mondat kivétele, az `exit 1` forrás-pontos ága, a forrás riportja adat, egy
  új bekezdés a forrás-pontokról és a Források alszakaszról), `shared-*/external-review-input.md` (az újrabelépés a
  legutolsó kísérletet kapja), `00-project-setup.md` (35 pont); a `mcp` és az `agent` `setup_plugin.md` pont-ajánlása
  a forrás-pontokkal (a pluginok `version`-je nem lép: csak az interjú ajánlása bővült, a futás nem változik);
  `asdev-create-plugin` (a katalógus és a pont-referencia beolvasása, a pontok fázisonként az ajánlással, a „csak
  megvalósított” kitétel törölve, a példány-ajánlásban a javasolt pont). A `quality-check-*.md` a szakaszokat nem
  sorolja (mérve) — nem érintett. Próba: a `plugin-run/phase-calls` zöld (a három új hívás a fázisában; a
  `quick-flow` és a `small-change` pontjai változatlanok); parity (+`--strict`), termék szövege zöld; a telepített
  `as-quick-flow` 441 / 443 sor (változatlan); a `catalog-and-tree` és a doksi-fa `DG14`-e a `P5` doksi-táblájáig
  piros (várt); a telepített `.claude/skills/asdev-create-plugin` szimbolikus link a forrásra (`E17`).
- 2026-11-30 — `P5` kész: a 9. szakasz minden sora mindkét nyelven — `plugins.md` (a pont-ábra, a három új
  pont-referencia sor, „mind a 35 pont”, a pont-következmény táblája, a `reports` mondata, az `out_dir` táblája, a
  `catalog` példa, a külső review bekezdése, egy új „A forrás-pontok” alfejezet — `#source-points` —, a `mcp` „Pont”
  bekezdése és a „Minta: Confluence-forrás a spec- és a terv-íráshoz” alfejezet, plugin-kód nélkül), `full-flow.md`,
  `lightweight-flow.md`, `alespec-sdlc.md`, `conventions.md` (a döntési tábla új sora), `quality-gates.md` (a
  döntés-mező és a Források alszakasz kapuja, szabály-azonosító nélkül), `self-healing-loops.md`,
  `cycle-artifacts.md`, `process-diagram.md` (a 07 éle; a PR-kör ága mérve változatlan), `centralized-ci.md` (a PR
  köre a döntéstől függetlenül próbál; `nem` mellett nem hagyható ki), `troubleshooting.md` (a dev-deploy kimaradás
  új oka, a forrás-pont tünet-sora, a szójegyzék `PS1`, `DA1`–`DA4` sora és az új `SRC1`), `skills-and-agents.md`,
  `upgrade.md` (a futó ciklus terve: a döntés-mező pótlása), a nyitólapok, a `docs/*/README.md`, az
  `installation.md` (35), az `ale-spec-directory-structure.md`, a `framework-development.md` `asdev-create-plugin`
  sora, a meta-prompt script- és skill-sorai (`**list34**` megjegyzések; a `list31` szövegei változatlanok). Az `E15`
  grepje 0 találat. Próbák: parity (+`--strict`), doksi-fa (a `DG14` is), termék szövege zöld; a
  `plugin-run/catalog-and-tree` és a `phase-calls` zöld.
- 2026-11-30 — `P6` kész: a söprés — `grep -rn "saját, tesztelt feladata\|own, tested task" prompts docs`: minden
  találat az `igen` ágára szól (`03a` hu/en, `full-flow.md` hu/en, `ag_deploy_field_missing` hu/en; `E7`); a
  „próba-telepít … érinti” mondatok döntés nélküli maradéka mérve nincs (a `conventions.md` döntési táblájának
  „érinti” sorai a fejlécben az `igen` döntéshez kötve). Az elfogadási próbák: `E1`–`E5`, `E8`, `E9`, `E12`–`E14` a
  `P3`/`P8` T0-esetei (zöldek); `E6` 441/443 sor; `E10` a `03a`/`quick-flow` 12 találat; `E15` 0 találat; `E16`
  doksi-kapuk zöldek; `E17` a telepített skill szimbolikus link, a `diff` üres, a „csak megvalósított” kitétel
  nincs; `E18` a három pont hívása, a `--mark-stopped` és a sablon mindkét nyelven, a `phase-calls` zöld; `E11` a
  kör tesztjében (`T0/training-mode/*`). A meta-prompt „A promptok aktuális állapota” szakaszába a `list34`
  összefoglalója. A referencia-jegyzék elfogadva: `python3 tests/run-framework-test.py --type auto --level 0
  --accept` (`tests/results/20261130T135214Z-dev`, 144 pass) — mind a 144 kombináció változott: a telepített
  promptok (`03a`, `03b`, `07`, `validate-quick-flow`, `quick-flow`, `02`, a közös blokkok), a scriptek
  (`run-tests.py`, `analyze-gate-check.py`, `validate-gate-check.py`, `doc_parsers.py`, `plugin_loader.py`,
  `plugin-run.py`), a `status-keys.json` és a `mcp` / `agent` `setup_plugin.md`-je minden telepítésbe kerül.
- 2026-11-30 — a kör tesztje: `python3 tests/run-framework-test.py --auto --plan improvements/improvement-cycles/improve-list34.md`
  tiszta munkafán (`b4a8a51`) — `tests/results/20261130T135449Z-auto`, rétegek T0 + T1 + T1′, 989 pass · 0 fail · 0
  skip, 18,2 perc (a becslés 12,8 perc). Végigfutás (`e2e`) nem kellett (a terv `type: auto`).
- 2026-11-30 — `Végrehajtás kész`: minden C-tétel pipálva; a következő lépés a beolvasztás.
- 2026-11-30 — a Felhasználó kérése a zárás után (*„ha --training-mode-ba telepítem, akkor pirossal írja ki: TRIANING
  MODE: dont use it in productsion”*; a kör helye: *„most”* — ebben a körben): a telepítő piros sora `Training mode: ON
  — … Do not use for real projects.` helyett `TRAINING MODE — DO NOT USE IN PRODUCTION. 05-analyze, 07-validate and
  validate-quick-flow are the short training versions (no fix loop).` (`install.sh`, `install.ps1`; a szöveg helyesírással
  javítva, a gyakorló fájl-blokk `TRAINING MODE — DO NOT USE IN PRODUCTION` mintájára); a `T1-113` bats- és Pester-esete,
  a `docs/{hu,en}/installation.md` „A nyom” mondata ehhez igazítva. Kipróbálva: a scratchpadbe telepítve a sor pirosan
  az új szöveggel jelenik meg. A lista szövege nem változott; a státusz újra `Végrehajtás alatt`, a kör tesztje újra fut.
- 2026-11-30 — a Felhasználó kérésére (*„ne fusson gyors teszt, csak az install.sh-t teszteld”*) a teljes kör-teszt
  leállítva; csak a T1: `python3 tests/run-framework-test.py --type auto --level 1` (`tests/results/20261130T144800Z-dev`,
  `1f0d3a8`) — 259 pass · 0 fail · 0 skip, 1,9 perc (benne a `T1-113`, az új piros sor). Ez `dev` típusú futás: a
  `can-merge` kapu nem számolja, ezért a fejléc `Végrehajtás alatt` marad.
- 2026-11-30 — a Felhasználó jelzése (*„ezt látom, nem látom a waringot”*, képernyőkép az interaktív indításról): a piros
  sor csak a telepítés végén, az összefoglalóban állt. Most a nyitóképernyőn is (a „Welcome” blokk alatt, az
  `AleSpec source` sor után — `install.sh` `show_welcome`, `install.ps1` `Show-Welcome`); a `T1-113` (bats, Pester) a sort
  legalább kétszer várja; a `docs/{hu,en}/installation.md` „A nyom” mondata: a nyitóképernyőn és az összefoglalóban.
  Kipróbálva: `./install.sh --training-mode` a nyitóképernyőn pirosan mutatja. Teszt a Felhasználó kérésére csak a T1:
  `python3 tests/run-framework-test.py --type auto --level 1` (`tests/results/20261130T145312Z-dev`) — 259 pass · 0
  fail · 0 skip, 1,9 perc. `dev` futás: a `can-merge` nem számolja, a fejléc `Végrehajtás alatt` marad.
- 2026-11-30 — a Felhasználó kérésére (*„most nézzük át a github copilot új verziójának megfelel e a mostani működés és a
  modell megadások”*, majd *„csináld most”* — ebben a körben): a Copilot CLI 1.0.116 mérése egy próba-telepítésen, élő
  hívásokkal (~14 AI kredit). Rendben: az `.agent.md` `model` (megjelenített név) és `reasoning-effort` kulcsa
  érvényesül, az alágens-delegálás a saját modelljén fut (`modelSelectionSource: agent_definition_default`), a `tools`
  lista a Copilot eszközeire képződik le, a skillek betöltődnek, statikus utasításfájl nincs; a repó
  `.github/copilot/settings.json`-ja csak megbízható mappában érvényes (enélkül a CLI alapja, `claude-sonnet-5.5` fut) — a
  CI-ág `--model` / `--reasoning-effort`-tal hív. Eltérés: a CLI minden `--agent` indításnál figyelmeztet
  (`unknown fields ignored: role, called_by, inputs, outputs, shared`). Javítva: az `install-helper.py`
  `drop_frontmatter_keys` / `COPILOT_AGENT_DROP_KEYS` — a Copilot-ágon a telepített `.agent.md` frontmatteréből ez az öt
  kulcs kimarad (a forrásban marad, a `docs-tree-check` onnan olvas); élőben ellenőrizve: nincs figyelmeztetés, a modell és
  az effort változatlan. A T0 telepítési ellenőrzése (`tests/lib/t0.py`) a Copilot-ágensben az öt kulcsot hibának veszi.
  Doksi (hu, en): a `platform-integration.md` (a frontmatter kulcsai), a `model-selection.md` (a megbízható mappa: az
  interaktív kérdés, `copilot -p … --trust-folder`). A `subagents.agents.<név>` új beállítást a keret nem használja (az
  ágens-definíció modellje működik). Teszt: `python3 tests/run-framework-test.py --type auto --level 0 --accept`
  (`tests/results/20261130T150430Z-dev`) — 144 pass, a referencia-jegyzék 144 kombinációja változott (az `install-helper.py`
  minden telepítésbe kerül). `dev` futás: a `can-merge` nem számolja.
- 2026-11-30 — a Felhasználó jelzése (*„nem kérdez ráa a nyelvekre telepítés közben: ./install.sh --training-mode”*): a
  `--training-mode` / `-TrainingMode` a nem-interaktív módot is bekapcsolta, ezért a nyelvek a csendes alapértékre
  estek (prompt `en`, projekt `hu`). Javítva mindkét telepítőben: a kapcsoló csak a `TRAINING_MODE`-ot állítja, és ha a
  ciklusvég nincs megadva, `isolated`-re teszi (a ciklusvég-menü kimarad, mert gyakorló módban csak az izolált út él); a
  mappa, a platform, a két nyelv és a git-szolgáltató kérdése megmarad. Kipróbálva: `./install.sh --training-mode`
  interaktívan a nyelvekre kérdez, a nyilvántartásban a választott `prompt_lang` / `project_lang`. Új T1-eset: `T1-117`
  (bats és Pester); a `T1-115`/`T1-116` (kapcsolós, nem-interaktív) változatlanul zöld. Doksi (hu, en):
  `installation.md` „Csak izolált ciklusvéggel” bekezdése. Teszt: `python3 tests/run-framework-test.py --type auto --level 1
  --level 1p` (`tests/results/20261130T151335Z-dev`) — 380 pass · 0 fail, 8,1 perc (benne a reggeli piros sor
  `T1-113` Pester-párja is). `dev` futás: a `can-merge` nem számolja.
- 2026-11-30 — a Felhasználó kérésére (*„csak rövid teszt legyen !”*) a teljes kör-teszt helyett a teszt-teljesség
  mérése (`catalog.completeness_problems()`, a `T0/completeness` magja): 0 hiány — az új `T1-117` mindkét telepítőn
  bekötve. A kör teljes tesztje (`--auto --plan`) a délutáni javítások (`1f0d3a8` … `c239188`) után nem futott; a
  `can-merge` kapu ezt kéri, ezért a fejléc `Végrehajtás alatt` marad.
- 2026-11-30 — a Felhasználó kérése (*„Az angol legyen a defult, és szükrével legyen ott még: Lengyel, német, spanyol, de
  ezek szürkeként, hgoy ne lehessen még őket választnai”*): a telepítő projekt-nyelv menüje `1) English [default]` ·
  `2) Hungarian`, alatta szürkén (`DIM`), sorszám nélkül `Polish / German / Spanish (coming soon)` — nem választhatók
  (a `3` → „Please choose 1 or 2.”). Az alapérték a kapcsolók nélküli, nem-interaktív telepítésben is `en` lett (a menü
  és a kapcsoló-tábla ne mondjon mást) — `install.sh`, `install.ps1`; viselkedés-változás a `--project-lang` nélküli
  telepítésnek, a kiadási jegyzetbe. Tesztek: `T1-015` (az alapérték `en`), `T1-056` (az angol projekt most az `1`), `T1-086`
  (a `--verify` üzenete a projekt nyelvén, most angolul), `T1-117` (a szürke sorok, a nem választható `3`) — bats és
  Pester. Doksi (hu, en): `installation.md` (a menü, a kapcsoló-tábla). Rövid teszt: az első T1 + T1′ futás
  (`tests/results/20261130T152844Z-dev`) öt bukása — a régi sorszámra és a régi alapértékre épülő `T1-056`, `T1-086` —
  javítva; a négy érintett eset újrafuttatva mindkét telepítőn: zöld; a teszt-teljesség 0 hiány.
- 2026-11-30 — a Felhasználó kérése (*„ebben is legyenek ott a lenyelvek”* — a prompt-nyelv menüje; *„és a polish legyen az
  utolsó mind két felsorolsában”*): a három tervezett nyelv a prompt-nyelv menüjében is szürkén, sorszám nélkül, nem
  választhatóan; a sorrend mindkét menüben German · Spanish · Polish (`install.sh`, `install.ps1`). A `T1-117` (bats,
  Pester) a sorokat mindkét menüben, a sorrendet is méri; doksi (hu, en): `installation.md` mindkét menü-sora. Rövid teszt:
  `T1-050`, `T1-056`, `T1-117` mindkét telepítőn zöld.
- 2026-11-30 — a Felhasználó kérése (*„detektálja magától hogy mi van a path-on megadott mappában. Ha talál git-et akkor
  próbálja meg meghatározni és írja oda amellé amit megtalált, hogy: DETECTED ami legyen narancsssárga”*): a 2/c lépés
  (a git-szolgáltató menüje) a célmappa `origin` (ennek hiányában az első) remote URL-jéből felismeri a szolgáltatót —
  `github.com` → GitHub, `bitbucket.org` → Bitbucket Cloud, `dev.azure.com` / `visualstudio.com` → Azure DevOps, a
  hostban `gitlab` → GitLab, más `bitbucket` host vagy `/scm/` → Bitbucket Server, remote nélküli tároló → Local; nincs git
  vagy ismeretlen host → nincs jelölés —, és a sor mellé narancssárga `DETECTED` kerül (`install.sh`
  `detect_git_provider`, `install.ps1` `Get-DetectedProvider`); az Enter alapértéke nem változik. Kipróbálva mind a hat
  URL-fajtával és git nélküli mappával. Új T1-eset: `T1-118` (bats, Pester); doksi (hu, en): `installation.md` 6. lépés.
  Rövid teszt: `T1-118`, `T1-050` mindkét telepítőn zöld; a teszt-teljesség 0 hiány.
- 2026-11-30 — a Felhasználó kérése (*„az enter a detected-et válassza ki. tehát ha van detected, akkor nem a defult”*): a
  felismert, választható szolgáltató (az Azure DevOps nem az) az Enter alapértéke — a sor `Enter: [default: <név> —
  detected]` (a név narancssárgán), és a korábbi telepítés értéke elé kerül; felismerés nélkül a régi alapérték marad
  (`install.sh`, `install.ps1`). Kipróbálva: GitLab-remote mellett az Enter → `Git provider: GitLab`. A `T1-118` (bats,
  Pester) az Enter választását és az elsőbbséget (a felismert Local a korábbi GitHub előtt) is méri; doksi (hu, en):
  `installation.md` 6. lépés. Rövid teszt: a `T1-118` mindkét telepítőn, a teljes T1 (`tests/results/20261130T162124Z-dev`)
  — 263 pass · 0 fail, 1,7 perc.
- 2026-11-30 — a Felhasználó kérése (*„Ha már valami telepítve van, akkor legyen mellé írva: Alerady installed (verzió)
  legen narancs szín … Ezt is detektálni tudod a mappából”*): a platform-menü (2. lépés) a célmappa platformonkénti
  `alespec-install.json`-jából (`.claude/`, `.cursor/`, `.codex/`, `.github/`, `.agents/` — a `platform` mező egyezésével,
  így az Antigravity két sora külön) a telepített platform sora mellé narancssárga `Already installed (<verzió>)`-t ír
  (`install.sh` `installed_version` / `installed_mark`, `install.ps1` `Get-InstalledVersion` / `Get-InstalledMark`; a
  felhasználó szövegének elírása javítva). Kipróbálva egy Claude-telepítésen. Új T1-eset: `T1-119` (bats, Pester); doksi
  (hu, en): `installation.md` 4. lépés. Rövid teszt: a `T1-119` mindkét telepítőn; a teljes T1
  (`tests/results/20261130T162711Z-dev`) — 265 pass · 0 fail, 2,0 perc; a teszt-teljesség 0 hiány.
- 2026-11-30 — a Felhasználó kérdése (*„miért csak a sonar local van? a többi elérhető plugin-t miért nem látom?”* — a
  telepítő alapból csak a `sonar-local`, `mcp`, `agent` kódját teszi a projektbe, a plugin-fa csak a telepítetteket
  ismeri), majd kérése (*„akkor a as-project-setup ilyenkor írja ki, hgoy a többi plugint az install-plugin -al lehet
  megnézni és telepítnei és erre adjon egyértlemű instrukciókat”*): a `plugin_loader.py list` (a plugin-fa) alján egy
  „TOVÁBBI GYÁRI PLUGINOK” / „MORE FACTORY PLUGINS” blokk (`pl_tree_more`, hu, en) — lépésenként: a keret repója, az
  `install-plugin.sh --list --path <projekt>`, az `install-plugin.sh --path <projekt>` (név szerint is), a Windows-alak, és
  utána az `/as-project-setup plugins` (a Codex-ágon `$as-…`); a projekt útja a scriptből. A `00` (hu, en) a fa
  megmutatásakor a blokkot szó szerint továbbadja, a kódot nem telepíti. A `plugin-run/catalog-and-tree` T0-eset a blokkot
  a projekt útjával méri; doksi (hu, en): `plugins.md` „A plugin-fa”. Kipróbálva a `dt-demo/adam-demo` projekten. Rövid
  teszt: a plugin T0-esetei (21) zöldek; parity (+`--strict`), doksi-fa, termék szövege zöld.
- 2026-11-30 — a Felhasználó kérése (*„itt nem tudom interkatív módban lépkedve a nyíllal a plugineken a space-el ki-be
  pipálni a pluginek listáját”* — az `install-plugin.sh` interaktív listája): terminálon (`-t 0` és `-t 1`; a `.ps1`-ben
  nem átirányított be- és kimenet) nyilas kijelölő — ↑/↓ (vagy `j`/`k`, körbe), szóköz = pipa (a már mindenhol
  telepítettre figyelmeztet), `a` = mind, Enter = tovább, `q` = kilépés; a képernyő lépésenként újrarajzolódik, a kurzor
  sora `❯` (az `install-helper.py --plugin list` új `--cursor N` kapcsolója). Átirányított bemenetnél a számos mód
  változatlan (a tesztek és a szkriptes hívás). `install-plugin.sh` (bash 3.2-kompatibilis: `read -rsn1` / `-rsn2`),
  `install-plugin.ps1` (`[Console]::ReadKey`); a súgó és a `plugins.md` (hu, en). Kipróbálva álterminálban mindkettőn
  (a `.ps1` az `alespec-pwsh` konténerben, csak olvasható csatolással): két plugin kijelölve, a megerősítésnél `n`. Rövid
  teszt: az `install-plugin` T1-esetei (`T1-201`–`T1-213`, bats és Pester) — 26 zöld.
- 2026-11-30 — a Felhasználó jelzése (*„jelenleg villog mikor le fel lépek vagy megnyomom a space-t. lehet úgy hogy ne
  villogjon?”*): a nyilas kijelölő minden lépésben törölte a képernyőt, és csak utána hívta a segédet. Most a kép előbb
  egy változóba / tömbbe áll össze, és egyetlen kiírással a régi fölé kerül (`ESC[H`, soronként `ESC[K`, a maradék
  `ESC[J`); egyetlen teljes törlés az elején; a terminál kurzora a kijelölés alatt rejtve (`ESC[?25l`), kilépéskor — a
  `q`-nál is — visszaáll (`trap … EXIT`, illetve `try/finally`). Kurzoros módban a lista csak a kurzor sorának leírását
  mutatja (az `install-helper.py --plugin list --cursor`), így a kép rövid, nem görget. `install-plugin.sh`,
  `install-plugin.ps1`; doksi (hu, en): `plugins.md`. Kipróbálva álterminálban mindkettőn (egy teljes törlés, rejtett és
  visszaállított kurzor). Rövid teszt: az `install-plugin` T1-esetei — 26 zöld.
- 2026-11-30 — a Felhasználó kérése (*„az installáció végén figyelmeztessen hogy minden agens-t újra kell indítani a cél
  projektben”*): az `install.sh` és az `install.ps1` záró összefoglalójának végén narancssárga `⚠  RESTART EVERY AGENT in the
  target project.`, alatta: a futó munkamenetek (CLI és IDE-chat) a skilleket és az ágenseket csak induláskor töltik be —
  zárd be, indítsd újra a célprojektben (az útjával). Az `install-plugin` nem kapta meg (csak scriptet telepít). A `T1-015`
  (bats, Pester) méri; doksi (hu, en): `installation.md` 7. lépés. Rövid teszt: `T1-015`, `T1-050` mindkét telepítőn zöld.
- 2026-11-30 — a Felhasználó kérése (*„az install plugin végén meg figyelmeztessen, hogy nem kell újra indítani”*): az
  `install-plugin` (a közös `install-helper.py --plugin install`, így a `.sh` és a `.ps1` is) a következő lépés sora után:
  `No agent restart needed: plugin code is only scripts (the skills and agents did not change); running agent sessions use
  it at the next anchor run.` A `T1-204` (bats, Pester) méri; doksi (hu, en): `plugins.md`. Rövid teszt: `T1-204` mindkét
  telepítőn zöld.
- 2026-11-30 — a Felhasználó jelzése (*„nem hozta létre a secret fájlt az alsepc-secret könyvtárba és nem is írta ki, hogy
  milyen nevű fájlba kéne rakni”*), majd kérése (*„az lenne a jó, ha a fájlt is létrehozná, és benne a változót is
  üresen”*): a `plugin-run.py --check <példány>` a példány titok-neveit (a `plugin_settings` `*_env` kulcsai), ha sem a
  környezetben, sem a `.alespec-secrets/` / `.alespec-env/` egy fájljában nem állnak, üres sorként a
  `.alespec-secrets/local.env`-be írja (`NÉV=`; a fájl fejléc-megjegyzéssel jön létre, ha nincs), és `🔑` sorban kiírja
  (`plr_secret_placeholder`, `plr_secret_file_head`, hu, en); értéket nem ír és nem ír ki. Az ágens a mappát nem írhatja
  (Claude Code-on `permissions.deny`), ezért a script készíti. **Az üres érték = nincs megadva:** a `secrets_env.py`
  betöltője, az `alespec_plugin.py` `secret()`-je és a `ci-run-review-merge.sh` shell-betöltője átlépi — különben a
  `local.env` üres sora elfedné egy másik fájl vagy mappa értékét (az első T0-futás ezt fogta meg: `webhook/check-secret`,
  `jira/preflight-secret`). A `00` (hu, en) a teendőt szó szerint adja (a fájl, a sor, szerkesztővel — nem `echo … >>`,
  az a shell előzményeibe írja —, utána a `check` újra); a gyári pluginok interjúja és hibaüzenete (`sonar-remote`,
  `testmo`, `webhook`, `jira`, `command`) a `.alespec-secrets/local.env`-et nevezi (a pluginok `version`-je nem lép: csak a
  szöveg változott). Új T0-eset: `plugin-run/check-secret-placeholder`; doksi (hu, en): `plugins.md` „A titkok”. Rövid
  teszt: a plugin-, titok- és CI-betöltő T0-esetei (46 + 30) zöldek; parity, doksi-fa, termék szövege zöld.
- 2026-11-30 — a Felhasználó kérése (*„ha PR /MR -t adok fel a ciklus végén, de a CI-ban már nem fut agent / alespec,
  és a PR-t elfogadom, akkor az alespec-ben milyen parancs kéne hogy ezt észrevegye?”* → *„as-finish-pr tökéletes … ez nem
  a fejlesztő dolga, a CI-nek kell validálnia”*, a `✅` helye: *„1. -es legyen. és ebben a körben csináljuk meg”*): új
  skill **`/as-finish-pr`** (`09c`, `prompts/skills-{hu,en}/09c-finish-pr.md`) a szolgáltató felületén beolvasztott PR
  utáni lezárásra — validálás, léptetés, beolvasztás és commit nélkül. Új script: `finish-pr.py` (a PR állapota a
  szolgáltatótól: `gh pr list --head <ág> --state all`, `glab mr list --source-branch <ág> --all -F json`; más
  szolgáltatónál `exit 3`, a felhasználó válasza után `--merged`; beolvasztott PR → `git fetch` → `git switch <fő ág>` →
  `git merge --ff-only`; a fő ág roadmapján a `✅` ellenőrzése, hiánynál figyelmeztető sor; `fp_*` kulcsok, hu, en). **A
  `✅` helye (1. út):** az `/as-create-pr` a push előtt `roadmap-close.py`-jal lezárja a ciklust a ciklus ágán, így a
  felületen beolvasztott PR is a lezárt roadmapot viszi a `main`-re (az ágvédett `main`-re nem kell közvetlen push); az
  `/as-merge` és a CI `CE7/b` `roadmap-close.py`-ja idempotens, a `09b` szövege kimondja. A `phase-close.py`: a `09a`
  farka központosított úton `/as-finish-pr` (a `pc_09a_centralized` új szövege), izolált úton `/as-merge` + a
  `pc_09a_isolated_alt` sora; új `--phase 09c` (a `09`/`09b` mintájára: a roadmap következő ciklusa, hibajavító ciklus
  végén a felfüggesztett ciklus folytatása); a központosított `09a` folytatás-farka (`pc_resume_09a_centralized`)
  megszűnt — a folytatás a beolvasztás után, a `09c`-ben jön. Az `after_merge` pont a `09c`-ben csak izolált úton fut
  (központosított úton a CI már lefuttatta). `descriptions.json`, `argument-hints.json` (hu, en); a `09-merge.md`
  kézi farka (hu, en). T0: `finish-pr/github`, `finish-pr/gitlab`, `finish-pr/stops` (nyitott, lezárt, hiányzó PR,
  piszkos munkafa, Bitbucket `exit 3` és `--merged`, hiányzó `✅`), `phase-close/bugfix-resume-09c`,
  `phase-close/bugfix-resume-09c-ci`; a `phase-close/09a-sdd-mode` és a `bugfix-resume-09a-centralized` az új farokra; a
  `finish-pr` a `cp1252`-próba termék-scriptjei között. Az első futás egy valódi hibát fogott: a piszkos munkafa
  fájllistájának első neve csonka volt (`.strip()` a porcelain-kimenet elején). Doksi (hu, en): `skills-and-agents`
  (új sor + az `/as-create-pr` sora), `centralized-ci`, `full-flow`, `quick-start`, a `help` skill táblája,
  `report-bug`, `ale-spec-directory-structure.md`. A referencia-jegyzék elfogadva (`--type auto --level 0 --accept`,
  144 kombináció: az új skill és script, a `09a`, `09b`, a `phase-close.py`, a `lang-keys.json`, a doksi-oldalak).
  Rövid teszt: a `finish-pr`, `phase-close`, `roadmap-close`, `cycle-status`, `ci-run`, `pr-round`, a plugin-pont
  esetek (50 + 52), a statikus T0 (`readme-templates`, `script-messages`, `shell-compat`, `pr-open-single-push`,
  `codex-commands`) zöld; parity default + `--strict`, doksi-fa, termék szövege zöld.
- 2026-11-30 — javítás (a próbatelepítésen észrevéve): az `install.sh --help` és az `install.ps1` súgója (és a fejléc-
  megjegyzések) a projekt nyelvének alapértékét még `hu`-nak írta, pedig ebben a körben `en` lett; most `default: en`.
  Rövid teszt: `bash -n install.sh`; a `.ps1` BOM-ja megmaradt.
- 2026-11-30 — a Felhasználó kérése (*„a .gitlab fájlok nem kerültek automatikusan gitignore-ba. Minden ágens fájl
  automatikusan oda kell kerülni. kivéve ezalól a github pipeline fájlok”*; a projektjében a `.github/` volt az — kézzel
  ignorálta; döntései: *„Csak izolált módban”*, a követett fájlokra *„Kiírja a parancsot”*): az `install-helper.py`
  új `setup_agent_gitignore`-ja izolált telepítésnél a `.gitignore` saját blokkjába (`# ale-spec: agent files …`) veszi
  a telepített utak második szintjét (pl. `.claude/skills/`, `.github/agents/`), a nyilvántartást
  (`alespec-install.json`) és a platform beállítását (`.claude/settings.json`, `.github/copilot/settings.json`); a
  `.github/workflows/` és a mappák más saját fájljai érintetlenek. Követett ágens-fájlnál a git indexéhez nem nyúl,
  kiírja a `git rm -r --cached -- <utak>` és a commit sorát. Központosított telepítésnél a blokk nincs (a CI a repóból
  futtatja a keretet), egy korábbi izolált blokkot kivesz. Új T0: `install/agent-gitignore`; doksi (hu, en):
  `installation.md`; `ale-spec-directory-structure.md`. Rövid teszt: a T0 script-esetek mind (457) zöldek, az új eset
  is; a referencia-jegyzék (`.gitignore`) újra elfogadva.
- 2026-11-30 — a Felhasználó kérése (*„mikor a project setup-ot elvégezzük, és még semmilyen ciklus nincs, de PR / MR
  feladós a projekt, akkor is PR-t kell hozzá feladni … as-create-pr … a as-project-setup-nak eleve egy branch-et kell
  létrehozni és a végén kiírnia hogy most futtasd a as-create-pr parancsot. Ha ciklus közben … a jelenlegi ciklus
  branch-be rakja … ha már vannak ciklusok … de a main-en állunk, akkor is nyisson új branch-et”*): új script
  `setup-branch.py` (ciklus ágán marad — `cycle`; a fő ágon új `feature/project-setup`, foglalt névnél `-2`, `-3` … —
  `new`; korábbi beállítás-ágon folytat — `continued`; más ágon `exit 1`; `sb_*` kulcsok, hu, en). A `00` (hu, en) a
  Git-előkészítésben ezt hívja (előbb `--dry-run`, a fő ágon a preflight után élesen); ciklus ágán kérdés nélkül a
  ciklus része (a `frissítés` ág régi kérdése megszűnt); PR-es projektben a beállítás ágán nem pushol és nem olvaszt
  be. A `phase-close.py --phase 00` az ágból dönt: ciklus ágán a ciklus első nyitott fázisa (`pc_00_cycle`), a
  beállítás ágán PR-es projektben `/as-create-pr` (`pc_00_pr`), különben `/as-add-cycles`; a `09a` és a `09c` ciklus
  nélkül is fut (`pc_09a_setup` → `/as-finish-pr`; a `09c` roadmap nélkül `/as-add-cycles`). Az `/as-create-pr` (hu,
  en) új szakasza: a beállítás PR-je ciklus nélkül (a ciklus kapui nélkül push és PR); az `/as-finish-pr` ciklus nélkül
  a mostani ág PR-jét nézi (`finish-pr.py` ciklus-argumentum nélkül, roadmap-sor nélkül; a fő ágon `exit 1`,
  `fp_no_setup_branch`). A CI-belépő (`ci-run-review-merge.sh`) a `…project-setup…` ág PR-jén ciklus nélkül egy sorral
  zölden zár (`cirm_setup_pr_skip`). A `conventions.md` sablonja (`Branch nyitás`), doksi (hu, en): `conventions`,
  `quick-start`, `skills-and-agents` (`/as-project-setup`, `/as-create-pr`, `/as-finish-pr`),
  `ale-spec-directory-structure.md`. Új T0: `setup-branch/modes`, `phase-close/00-branch`, `finish-pr/setup`,
  `ci-run-review-merge/setup-pr-skip`; a `setup-branch` a `cp1252`-próbában. Rövid teszt: a T0 script-esetek mind (461) zöldek, a statikus T0
  (`readme-templates`, `script-messages`, `shell-compat`, `pr-open-single-push`, `codex-commands`) zöld; parity default
  + `--strict`, doksi-fa, termék szövege zöld; a referencia-jegyzék újra elfogadva (144 kombináció).
- 2026-11-30 — a Felhasználó Copilot-próbája (*„Nem vette észre, hogy a as-create-pr parancsot fel kell ajánlani, mert a
  feature-t a main-re kéne juttatni”*): a kész `conventions.md` újrafuttatásán (`/as-project-setup`, „we are ready”) az
  ágens nem futtatta a `phase-close.py --phase 00`-t, és saját ajánlásként az `/as-add-cycles`-t adta, a
  `feature/project-setup` ág a `main` előtt állt. Javítás: a `00` (hu, en) „Újrafuttatás” szakasza kimondja, hogy a
  futás változás nélkül is a lezárással zár, és a következő lépés mindig a `phase-close.py --phase 00` kimenete (a
  kérdés „egyiket sem” választása is ide vezet); a `phase-close.py` a beállítás ágán csak akkor adja az
  `/as-create-pr`-t, ha az ág túl van a fő ágon (`_ahead_of_main`: `rev-list --count origin/<fő ág>..<ág>`), különben
  `/as-add-cycles`. A Felhasználó projektjén (`dt-demo/adam-demo`) a script a `/as-create-pr`-t adja. Rövid teszt: a
  `phase-close` T0-esetei (25) zöldek, a `phase-close/00-branch` a commit nélküli ágat is méri; parity `--strict` zöld.
- 2026-11-30 — a Felhasználó kérése (*„ennek nem jó a neve: /as-synchronize-cycle … nem csak ciklusban tud
  szinkronizálni, legyen ez: /as-synchronize”*): a skill neve `as-synchronize` (a forrás `prompts/skills-{hu,en}/
  synchronize.md`, a telepített mappa `as-synchronize`; a címe hu, en); minden élő hivatkozás átírva (skillek,
  `lang/*` blokkok, `shared/*`, `descriptions.json`, `argument-hints.json`, `status-keys.json`, a scriptek kiírt
  parancsai — `phase-close.py`, `main-ahead-check.py`, `cycle-status.py`, `pr-round.py` —, doksi hu, en, a demó-
  prezentáció, tesztek); a lezárt körök fájljai nem. A belső azonosítók (`phase-close.py --phase synchronize-cycle`,
  a `lang/*/synchronize-cycle.md` blokk-fájl) maradtak. A régi név a `product-text-check.py` `RETIRED` listáján;
  visszafelé alias nincs (a telepítő a régi skill-mappát a fájllista szerint eltávolítja).
- 2026-11-30 — a Felhasználó GitLab-próbája (*„kiadtam a create-pr parancsot … nem vette észre hogy nincs még
  mergelve”*): a `feature/project-setup` ágról korábban már beolvadt egy MR (`!1`), az új MR nyitott volt; a
  `finish-pr.py` a lista beolvasztott elemét vette előre, ezért a fő ágra váltott — a `main` még követte a régi
  `.github/` keretfájlokat, így a váltás a régi `phase-close.py`-t írta vissza (`invalid choice: '09c'`). Javítás: a
  nyitott PR / MR dönt elsőként; beolvasztottnak csak az számít, amelynek a feje (`headRefOid` / `sha`) az ág mai
  csúcsa (`git fetch` után az `origin/<ág>`), különben `fp_stale` (`exit 1`, ágváltás nélkül); a fő ágra váltás után,
  ha ott ágens-fájlok követettek, `fp_tracked_agent_files` (újratelepítés). Új T0: `finish-pr/reused-branch`. Rövid
  teszt: a `finish-pr` T0-esetei (5) zöldek. Ciklus nélkül (a beállítás PR-je) a nyitott PR üzenete `fp_open_setup` (az `/as-merge` nélkül).
  A Felhasználó projektjének helyreállítása (kérésére): vissza a `feature/project-setup` ágra; a 22:02-es telepítés
  három, a régi nyilvántartásból kiesett fájlja (`finish-pr.py`, `setup-branch.py`, `as-09c-finish-pr`) törölve, a
  keret újratelepítve a nyilvántartás beállításaival (Copilot, en/en, GitLab, gyakorló mód); a munkafa tiszta, a
  `finish-pr.py` a nyitott `!2`-t jelzi.
- 2026-11-30 — a Felhasználó jelzése (*„azt hiszi a master le van maradva”*): az `/as-finish-pr` belépő-kapuja
  (`main-ahead-check.py`) a beolvasztás utáni, előrébb járó fő ágon megállt — a `finish-pr` most kivétel (`EXEMPT`: ő
  hozza be a fő ágat); az átnevezés után a kapu kivétel-listái még a `synchronize-cycle` nevet hordták (a szinkron is
  megállt volna): mostantól `synchronize`. Az ágens a kaput és a `finish-pr.py`-t egy hívásban futtatta, így a
  script a kapu bukása után is lefutott, és a fő ág behozása — a helyi régi `main` még követte a `.github/`-ot, a
  behozott ág a „Stop tracking” commitot hozta — a telepített keretet a lemezről is törölte. Javítás: a `09c` (hu, en)
  kimondja, hogy a kapu és a script két külön hívás; a `finish-pr.py` a nyilvántartás hiányánál `fp_framework_gone`
  (újratelepítés és a pluginok). A Felhasználó projektje (kérésére) újra helyreállítva: a négy maradék keretfájl
  törölve, a keret és a korábbi pluginok (`sonar-remote`, `command`, `testmo`, `webhook`) újratelepítve; a
  `02-sonar-remote` check PASS. Rövid teszt: `finish-pr`, `main-ahead` és a kapu-esetek (33) zöldek.
- 2026-11-30 — a Felhasználó kérése (*„a project setup-nak legyen kötelezően a része az architektúra megadása (vagy
  nyilatkozni hogy nem akarom még megadni) és a projekt dokumentációk begyűjtése … és a teszt management is”* — a
  `specs/test-conventions.md`): a `00` (hu, en) új „A ciklusok előfeltétele — három kötelező bemenet” szakasza: az
  architektúra (vagy a kimondott `nincs előírás — <indok>`), a projekt-dokumentációk begyűjtése a `## Projekt
  referenciák`-ba (a repóból és a felhasználótól; vagy `nincs még — <indok>`) és a teszt-konvenciók a
  `specs/test-conventions.md`-be (a `08` vázával: a `## 0. Koordináták` kitöltve, ha van, az `R01`; vagy a
  `**Állapot:** még nincs megadva — <indok>` nyilatkozat); `undecided` itt nem mondható; új szakasz-szó
  `test-conventions` (`teszt-konvenciók`); a minőségellenőrzés 4.c / 4.d pontja; a commit a
  `specs/test-conventions.md`-t is viszi. A kapu: a `doc_parsers.SKILL_REQUIRED_FIELDS["add-cycles"]`
  (`architecture`, `references`) és a `test_conventions_state` (`missing` · `not-yet` · `present`); a
  `main-ahead-check.py` `cycle_prereq_gate`-je az `/as-add-cycles`-en megáll, és tételenként a pótlás parancsát, egy
  példát és a „még nem” alakot adja (`mac_prereq_*`, hu, en); az `01` (hu, en) 1.b pontja minden más előtt futtatja.
  A TC8 kapu a nyilatkozatot a hiányzó fájlként kezeli (`tc8_not_yet`); a `08` (hu, en) a nyilatkozatot az első
  promótált tételnél a vázzal cseréli. Doksi (hu, en): `skills-and-agents` (`/as-project-setup`, `/as-add-cycles`),
  `quick-start`. Új T0: `main-ahead-check/cycle-prereq`. Rövid teszt: az új eset zöld; parity `--strict`, termék
  szövege zöld.
- 2026-11-30 — a Felhasználó kérése (*„a project setup-nak az első init-kor rá kell kérdezni arra is hogy hol az LLD és
  hol vannak az egyéb referenciák. Az add cycle meg addig nem indulhat, amíg nincs legalább az lld megadva”*): a `00`
  (hu, en) a referenciákat az első beállításkor soronként kérdezi (HLD, LLD, API-leírás és -irányelv,
  adatbázis-séma, egyéb referenciák; a repóban talált jelöltekkel), az LLD kötelező (a „nincs még” csak a többi
  sorra); a sablon LLD-sora (hu, en) ezt mondja; a 4.d pont az LLD valós mutatóját kéri. A kapu: új
  `doc_parsers.lld_pointer` (a `## Projekt referenciák` LLD-sora; üres, helyőrző, `—`, `undecided`, „nincs / még
  nincs” → nincs mutató); a `cycle_prereq_gate` a referenciák tételét az LLD hiányánál is adja
  (`mac_prereq_item_references` új szövege, hu, en). Az `01` (hu, en) a HLD/LLD-t a `## Projekt referenciák`
  mutatóiból olvassa. Doksi: `skills-and-agents` (hu, en). A `main-ahead-check/cycle-prereq` az LLD három esetét is
  méri (`nincs`, helyőrző, valós mutató). Rövid teszt: a belépő-kapu esetei (29) zöldek.
- 2026-11-30 — a Felhasználó kérdése (*„ez is észreveszi? /as-add-cycle-before-current”*): nem vette — a skill a
  belépő-kaput nem futtatta. Most a 0. lépése (hu, en) a `main-ahead-check.py --skill as-add-cycle-before-current`
  (`exit 1` → szó szerint, STOP); a `CYCLE_PREREQ_SKILLS` és a `SKILL_REQUIRED_FIELDS` az előrevett ciklusra is
  kéri az architektúrát, az LLD-t és a teszt-konvenciókat. A `main-ahead-check/cycle-prereq` ezt is méri. Rövid
  teszt: az érintett esetek (5) zöldek.
- 2026-11-30 — a Felhasználó jelzése (*„nem vette észre. És azt sem hogy nem volt még egy ciklus sem ami elé
  bekerülhetne”*; a futás még az újratelepítés előtti szöveggel ment): a futó ciklust a `cycle-renumber.py` csak a
  feladat és a név bekérése után kereste. Új `--check-running` kapcsoló (mellékhatás nélkül, `--insert` nélkül;
  `crn_check_running_ok`, `crn_h_check_running`, hu, en); az `/as-add-cycle-before-current` 0. lépése (hu, en) a
  belépő-kapu után, a feladat bekérése előtt futtatja (`exit 1` → szó szerint, STOP: `/as-add-cycles` /
  `/as-quick-flow`). A `main-ahead-check/cycle-prereq` a futó ciklus nélküli esetet is méri. Rövid teszt: az
  érintett esetek (10) zöldek.
- 2026-11-30 — a Felhasználó jelzése (*„most létrehozta a roadmap-et de nem írta oda hogy ne használd productionben
  … pedig oktató módban telepítettem”*): a gyakorló figyelmeztetést eddig csak a commit tette fel (`phase-commit.py`,
  a ciklusvég lépései); a nyitott kérdésekkel álló, commitolatlan piszkozaton nem volt. Új feltételes beemelés:
  `<!-- INCLUDE-TRAINING:shared/training-banner.md -->` — az `install-helper.py` (`_training_includes`) gyakorló
  módban közönséges `INCLUDE`-dá alakítja, különben a markert a sorával együtt törli. Az új `shared/training-banner.md`
  (hu, en): írás után azonnal `training_banner.py <fájl>`. Bekötve a 20 író skillbe (hu, en; a három gyakorló
  változatba is). Új T0: `install/training-banner-on-write` (gyakorló: a blokk ott; normál: se blokk, se marker). A
  Felhasználó projektjében a meglévő `specs/roadmap.md` piszkozatra a blokk felkerült; a keret újratelepítve. Rövid
  teszt: az új eset zöld; parity default + `--strict`, termék szövege zöld.
- 2026-12-01 — a Felhasználó jelzése (*„már írta hogy a validate-et kiadhatom, és most mégis leáll”*): a projekt dev
  deployja és próba-telepítése is `not-needed`, a terv `Telepítést érint: igen` (új környezeti változók). A tervezés
  kapuja (DA) ilyenkor nem kér kipróbálást (`_deploy_gate_active`), a validálás lintje (PS1, „próba-cél nélkül”)
  viszont `package-smoke` sort és `Smoke-konfiguráció`-t követelt — a `07` a kör előtt megállt, `06`-ra mutató
  hibaleírással. Javítás: közös `doc_parsers.deploy_gate_active` (`ready` dev deploy, vagy `ready` / `planned` /
  `needed` próba-telepítés); a `run-tests.py` `cycle_deploy_affected`-je (a próba-telepítés, a `package-smoke`, a
  PS1 és a várt kategóriák közös pontja) és a `package_smoke_trial_finding` ezt hívja (`rt_deploy_not_managed`, hu,
  en); az `analyze-gate-check.py` is a közöset. A `pr-round` két tesztjének projektje `needed` próba-telepítést kap
  (a régi alak telepítés nélküli projekten várt kipróbálást). Új T0: `run-tests/deploy-not-managed`. Rövid teszt: a
  telepítéssel, kipróbálással, linttel, validálási és analízis-kapuval, PR-körrel kapcsolatos esetek (113) zöldek.
  A Felhasználó projektjében a lint most PASS, a `07` belépője OK; a nyitott `failed-validation-01.md`-t a következő
  zöld kör zárja.
- 2026-12-01 — a Felhasználó kérdése (*„és miért mondta ezt: Affects deployment: yes — pedig nem kellett volna”*): a
  `03a` szövege a mezőt csak a telepítést kezelő projektre írta elő, a telepítés nélküli projektre nem mondott
  semmit — az ágens a `## Telepítést érintő változások` tábla találata (`src/main/resources/application*.yml`)
  szerint `igen`-t írt. A `03a` (hu, en) most kimondja: ha a projekt nem kezel telepítést, a mező a tábla
  találatától függetlenül `nem — a projekt nem telepít (…)`, a kipróbálás mezője nem íródik; a gépi mérés a
  `run-tests.py --deploy-affected` (a közös `deploy_gate_active` után `DEPLOY-AFFECTED: no` az okkal — a
  Felhasználó projektjén mérve).
- 2026-12-01 — a Felhasználó jelzése (a `07` FAIL-ja): a `02-sonar-remote` szkennere `AccessDeniedException`-nel
  állt meg a `/usr/src/.alespec-tls/<futás>` mappán — a `local-tls.py` futás-mappája `700`, a rootless podman
  konténer felhasználója nem a tulajdonos (a projekten mérve: `ls` → `Permission denied`; `--userns=keep-id`-del
  olvasható). Javítás mindkét Sonar-pluginban (`sonar-remote` 1.1.1, `sonar-local` 1.0.1): `podman_keep_id` — a
  `podman run` parancs `--userns=keep-id`-et kap (ha nincs más `--userns`); a kapcsolók között
  `sonar.scanner.excludeHiddenFiles=true` (a `.alespec-*`, `.github/`, `.claude/` mappákat a szkenner be sem járja —
  a `.alespec-tls/` kulcsait a titok-kereső sem látja; a gépen a `sonar.scm.disabled` miatt a gitignore nem zár
  ki). Új T0: `plugins/sonar-podman-hidden`. Rövid teszt: a Sonar-esetek (14 + 1) zöldek. A Felhasználó
  projektjében a két plugin frissítve (`install-plugin.sh`), a `02-sonar-remote` check PASS. A kódreview `MF-01`-je
  (`TIME_SERVER_URL` a terv konfigurációs táblájában, a kód nem olvassa) valós lelet — a Felhasználó döntése.
- 2026-12-01 — a Felhasználó jelzése (a `07` 2. köre: *„HTTP 403 for SONAR_REMOTE_02_TOKEN”*): a token jó — a
  projekten mérve (a keret betöltőjével, csak a válaszkódok): a `/api/qualitygates/project_status` 200, a
  `/api/issues/search` 200, a `/api/ce/task?id=…` 200, de a `/api/components/show` és a `/api/ce/component` 403 —
  egy SonarQube *analysis token* ezeket nem hívhatja. A `sonar-remote` (1.1.2) a projekt létezését a
  minőségkapu végpontjával méri (200 / 404), a feldolgozásra a szkenner kimenetének `api/ce/task?id=` azonosítójával
  vár (`ce_task_id`, `wait_for_task`; azonosító nélkül a régi út). A T0 álszervere az *analysis token*-t is utánozza
  (`analysis_token`), a hamis szkenner kiírja a feladat-azonosítót; új T0: `sonar-remote/analysis-token`. Rövid
  teszt: a Sonar-esetek (16) zöldek; a Felhasználó projektjében a plugin frissítve, a check PASS.
- 2026-12-01 — a Felhasználó kérdése (*„hol látom hogy 1, 2, 3 kör volt? … de a sonarban?”*): a Sonar Activity
  oldalán az elemzések egyformák voltak (a verzió mind `cycle-01`). Mindkét Sonar-plugin (`sonar-remote` 1.1.3,
  `sonar-local` 1.0.2) az elemzést felcímkézi (`sonar.buildString`, `build_string`): a kör
  `<ciklus>/<mappa>/round-NN` (pl. `cycle-01/validate/round-03`, a PR körében `pr-validate`), az alap-scan
  `<ciklus>/base/<commit>` — szóköz nélkül (a parancs shellben fut). A `sonar-remote/analysis-token` a két címkét is
  méri. Rövid teszt: a Sonar-esetek (16) zöldek; a Felhasználó projektjében a két plugin frissítve.
- 2026-12-01 — a Felhasználó kérdése (*„miért nem az általam megjelölt projektbe megy minden?”*; döntése: *„Mindig az
  adam-demo”*): a `sonar-remote` (1.2.0) minden elemzést a beállított `project_key`-be küld — a gépen és a CI
  Community-ágán is (eddig `<project_key>-cycle-NN`); a ciklus első elemzése előtti alap-scant a kör-mappa
  `baseline.json` jelölője dönti el (`baseline_done`; eddig a ciklus-projekt hiánya); a verzió marad a ciklus
  azonosítója (az „új kód” a ciklusé), a körök címkéje a `sonar.buildString`. A `sonar-local` (saját konténer)
  ciklusonkénti projektje nem változott. Doksi: a plugin docstringje, a `setup_plugin.md`, a `plugins.md` (hu, en).
  A tesztek az új kulcsra (`path-prefix-baseline`, `ci-community`, `subcycle-key` — ez a verziót és a címkét is
  méri). Rövid teszt: a Sonar-esetek (16) zöldek; a Felhasználó projektjében a plugin frissítve, a check PASS.
- 2026-12-01 — **A Felhasználó próbája (adam-demo, 3. validálási kör): két hiba.** (1) A `run-tests.py` a
  glob eredmény-fájlból (`target/surefire-reports/TEST-*.xml`) csak az utolsó friss találatot másolta a
  kör-mappába, ráadásul `TEST-*.xml` néven — több tesztosztálynál kevesebb esetet számolt. Most minden friss
  találat a saját nevén kerül a kör-mappába, a darabszám összeadódik, az `eredmeny` a minta a kör-mappában; a
  `cycle-status.py` (hibajavító repró-teszt keresése) a mintát kibontja. Új T0: `run-tests/junit-glob`.
  (2) A Sonar `new_coverage = 0.0` bukása konfigurációs hiány volt (a gyors sor nem írt `jacoco.xml`-t, a
  scanner nem kapta meg a riport útját), de a tétel tesztírásra küldte az ágenst. A `sonar-remote` (1.2.1) és a
  `sonar-local` (1.0.3) a scanner kimenetéből felismeri, hogy nem töltött be lefedettségi riportot, és a
  lefedettségi tétel ezt mondja ki a teendővel (riport a gyors sorban, az út a projekt Sonar-beállításában); a
  `FIX_INSTRUCTIONS` ezt a projekt-oldali beállítást megengedi. Doksi: `plugins.md` (hu, en) — a csak
  integrációs teszttel lefedett kódhoz gyors teszt is kell. A Felhasználó döntése: a projekt-oldali út (a
  validálás sorrendje marad). Rövid teszt: run-tests/cycle-status (46) és Sonar (16) zöld.
- 2026-12-01 — **A Felhasználó újrafuttatott validálása (adam-demo, 1. kör): a Sonar a build kimenetét is
  elemezte.** A `sonar.scm.disabled=true` (az alap-scan szemantikája) mellett a scanner nem nézi a `.gitignore`-t:
  a `target/site/jacoco/` HTML-je és `prettify.js`-e 13 MAJOR találatot és 19 új szabálysértést hozott, a
  lefedettség `0.5` lett. Javítás (`sonar-remote` 1.2.2, `sonar-local` 1.0.4): a git által ignorált utak
  (`git ls-files --others --ignored --exclude-standard --directory`; a rejtettek nélkül, a saját `.gitignore`-ú
  mappa fájljai nélkül) a `sonar.global.exclusions`-be kerülnek, így a projekt `sonar.exclusions`-e érvényben
  marad; a `-D` kapcsolók idézve (POSIX `shlex.quote`, Windowson `list2cmdline`); a lefedettségi és sűrűségi
  feltétel értéke `%`-kal (az ágens a `0.5`-öt 50%-nak olvasta). Doksi: `plugins.md` (hu, en). T0: az
  `sr-verdicts` méri a kizárást. Rövid teszt: a Sonar-esetek (16) zöldek.
- 2026-12-01 — **Két további javítás ugyanebből a próbából** (a Felhasználó: „amit jónak látsz”).
  (1) **Elavult lefedettségi riport:** a scanner az előző éjszakai `target/site/jacoco/jacoco.xml`-t olvasta (a
  kör a sajátját csak a Sonar után, a riport-kapunál készítette). A `sonar-remote` (1.2.3) és a `sonar-local`
  (1.0.5) a riportot (a parancs és a `sonar-project.properties` útja, különben a scanner alapértelmezett helyei)
  a kör `results.json`-jának `started_at`-jához méri: a régebbit a lefedettségi tétel és a riport megnevezi.
  (2) **Utólag bekötött példány:** a `03-testmo-cases` (`after_plan_test`) a tesztterv után került be, és a
  ciklusban sosem futott — szó nélkül. A `plugin-run.py --check` most `⚠` sorban kimondja, ha a mostani ág
  ciklusa már túl van a példány egy ciklus-szintű pontján (a pont rekordja létezik, a példány nincs benne), és
  kiírja a pótló parancsot; a `--only` egy már lefutott, nem javítható ponton is áll, ha új példányt pótol (a
  korábbi eredmények maradnak, csak az új fut). Új kulcsok: `plr_missed_point`, `plr_catch_up`; a
  `plr_h_only` súgója bővült. Az `00-project-setup` (hu, en) „Beállítás” lépése: a `⚠` sort tovább kell adni,
  és a pótlást felajánlani. Doksi: `plugins.md` (hu, en) — a kézi hívások példái. T0: `plugin-run/missed-point`,
  a Sonar-esetek az elavult riportot is mérik. Rövid teszt: plugin-run (22) és Sonar (16) zöld.
- 2026-12-01 — **A Felhasználó harmadik validálása (tiszta lappal):** a Sonar-tétel helyesen mondta ki a
  riport hiányát (a `target/` törölve, a gyors sor nem ír `jacoco.xml`-t — projekt-oldali teendő). Új hiba: a
  kódreview a két Testmo-példány `config.json`-ját terven kívüli funkciónak (scope creep, Must fix) vette. A
  `.alespec-plugins/` szándékosan a diffben van (a `framework_files.PROJECT_OWNED`, a `write-scope-check`
  védi), de az `as-reviewer` (hu, en) szövege eddig azt mondta, hogy a `.alespec-*` mappák a hookon kívül
  nincsenek benne. Most kimondja: benne van, nem a ciklus funkciója, a terv hatóköre nem vonatkozik rá,
  terven kívüliség miatt soha nem Must fix — csak a biztonsága (titok-érték, ártó parancs). A Felhasználó
  kérdése, miért nincs önjavító hurok: a projekt `--training-mode`-dal települt (a 07 rövid, javítás nélkül).
- 2026-12-01 — **A gyakorló validálás rövid önjavító hurokkal** (a Felhasználó: „az oktató módban is legyen
  önjavító hurok … 3 kör után tovább tudjon menni akkor is, ha van még benne must fix … max 3–4 perc alatt
  GitHub Copilottal is lefusson, de mindent meg tudjon mutatni”). A gyakorló `07-validate` és
  `validate-quick-flow` (hu, en) most legfeljebb három kört fut: az 1. teljes, utána legfeljebb két javítás (csak a
  Must fix tételek, `as-implement-fixer` / `as-review-fixer` egy-egy hívással, a két kapuval: `write-scope-check`,
  `contract-guard`) és egy-egy gyors kör (a teljes gyors készlet, a bukott plugin-példány `--only`-val, a review
  csak review-tételnél; a nehéz tesztek nem futnak újra; megerősítő teljes kör nincs). A 3. kör után, vagy a
  `failure-counter.py --max-fixes 2` `exit 3`/`exit 4`-e után **gyakorló elfogadás**: az új
  `training-accept.py` a kör-mappába írja a `training-accept.json`-t (csak gyakorló telepítésben, az utolsó
  lezárt körre), és a `validate-gate-check.py` záró kapuja ebből a maradék ✗ sorait `⚠ … gyakorló elfogadás`-ra
  fordítja (a `phase-commit.py` is ezt hívja); a ciklus továbbmegy a 08-ra. Megállás csak nem javítható okból
  (környezet, konfiguráció). A közös szöveg: `shared-{hu,en}/training-validate-loop.md`. A figyelmeztető blokk
  (`tb_banner`, `training_banner.DEFAULT_TEXT`), a telepítő (`install.sh`, `install.ps1`) és a doksi
  (installation, quick-start, lightweight-flow, full-flow, self-healing-loops, alespec-sdlc, cycle-artifacts;
  hu, en) a régi „javító hurok nélkül” helyett ezt mondja. T0: `validate-gate-check/training-accept` (új), a
  `T0/training-mode/<platform>` tartalmi elvárásai a hurokra igazítva; közben kiderült, hogy ez az eset a
  korábbi figyelmeztetés-beemelés (`INCLUDE-TRAINING`) óta bukott — az elvárt eltérés most a gyakorló és a
  figyelmeztető skillek. Rövid teszt: training-mode (claude, copilot) és training-accept/banner (17) zöld.
- 2026-12-01 — **A lefedettség-riport már a beállításkor** (a Felhasználó: „erre figyelhetne a project setup,
  hogy ezek tisztábban legyenek”). Az adam-demo `pom.xml`-je csak a JaCoCo `prepare-agent` célját köti, a
  `report` célé (`verify`) a gyors `mvn test`-ig nem jut el, ezért a scan előtt nincs `jacoco.xml`; a
  `conventions.md` Coverage sora a kör végén fut, a Sonar után. Most a két Sonar plugin `--check`-je
  (sonar-remote 1.2.4, sonar-local 1.0.6) a build-fájlból nézi, megírja-e a gyors tesztfutás a riportot (Maven:
  `report` a `test` fázishoz kötve, vagy a gyors sor `jacoco:report`-ot kér; Gradle: `finalizedBy
  jacocoTestReport`; build-fájl nélkül: az első ciklusnak így kell építenie), és a hiányt `⚠ coverage:` résszel
  nevezi meg (nem bukás). A `setup_plugin.md`-k kérdése ezt ajánlja veremenként; a `conventions.md` sablonja
  (hu, en) új `Lefedettség`/`Coverage` sort és a `## Teszt-futtatás` kitöltési szabályát kapta; doksi:
  `plugins.md` (hu, en). T0: `sonar-plugins/coverage-setup` (új); a Sonar-esetek (17) zöldek; nyelvi paritás
  (szigorú), termékszöveg, doksi-fa zöld.
- 2026-12-01 — **A kézi tesztterv a Testmóban** (a Felhasználó: „a testmo plugin ezt is aktiválja, és ennek az
  eredményét tegye a tesztek mellé mint tesztlépések” — a B változat: külön kézi esetek). Új plugin-pont:
  `after_manual_test_plan` (a 36.; a `/as-manual-test-plan` a kapu után, a commit előtt, minden futáskor hívja;
  minden hívás új futás, `run-NN/`; a bukása csak figyelmeztet). A pont bemenete a feldolgozott terv
  (`cycle.manual`, `doc_parsers.manual_test_groups`: mód, környezet, `TG-NN` csoportok lépésekkel és `.http`
  blokkokkal). A `testmo` (1.1.0) `cases` módja ezen a ponton a csoportokat kézi tesztesetként írja a ciklus
  mappájának `manual` almappájába (címkék `alespec-manual`, `tg-nn`, `dod-nn`, `from-ts-nn` — puszta `ts-nn`
  nélkül, hogy a TS-szinkron és az eredmény-kötés ne lássa őket; frissítés, `alespec-retired`, törlés soha). A
  `TG-NN` fejléc a `DoD-NN` után a forrás `TS-NN`-eket is megnevezi (`DoD-02 · TS-03 · TL-014`); a kapu új
  MG11-e méri, hogy léteznek a `plan.md`-ben. Setup: a `cases` példány mindkét pontra kötve (setup_plugin, a
  00 Testmo-kérdése); doksi: plugins (pontábra, referencia, 36 pont, Testmo), cycle-artifacts,
  troubleshooting, a 35 → 36 számok (README, full-flow, installation, 00). T0: `testmo/manual-cases` és
  `manual-test-gate-check/mg11-ts-refs` (új), a katalógus- és hívás-teszt a 36. pontra; a plugin-, testmo-,
  manual- és sonar-esetek (57), a statikus T0, a training-mode (claude), nyelvi paritás, termékszöveg,
  doksi-fa zöld.
- 2026-12-01 — **Doksi-utánkövetés** (a Felhasználó: „a dokumentációban is frissítetted? és mindent, amit ebben a
  kontextusban módosítottunk?”). Átnézve a kör ad hoc változásait; pótolva: `ale-spec-directory-structure.md`
  (`training-accept.py` sor, a `training-banner.md` és a `training-validate-loop.md` blokk, a training-bekezdés,
  a reviewer `.alespec-plugins` szabálya, a `doc_parsers` `manual_test_groups`-a, a `run-tests.py` minta-
  eredményfájlja, a `plugin-run.py` `cycle.manual`-ja és új-futás pontja, a `validate-gate-check.py` gyakorló
  elfogadása, a két Sonar-plugin kizárásai és lefedettség-jelzései, a `manual-test-plan.md` sorai),
  `quality-gates` (a reviewer és az `.alespec-plugins`), `skills-and-agents` (a kézi terv pontja),
  `cycle-artifacts` (minta-eredményfájl), és két elavult állítás javítva: `plugins` (gyakorló módban a
  `validate_scan` tételei a rövid javító hurokba mennek) és `concepts` (az önjavító hurok gyakorló módban rövid,
  nem marad ki); hu, en. Nyelvi paritás (szigorú), termékszöveg, doksi-fa zöld.
- 2026-12-01 — **A lefedettség-tétel pontosabb útmutatása** (a Felhasználó: „miért van most is 0% a
  reportban?”). Az adam-demo új validálásában az 1. kör a még javítatlan projekten futott (a `pom.xml`-ben csak a
  `prepare-agent`), és a munkalista `mvnw verify`-t írt elő ellenőrzésnek; a javító ezért a JaCoCo `report`
  célját a `verify` fázishoz kötötte, amelyig a gyors `mvn test` nem jut el — a következő gyors kör scanje
  előtt így megint nincs friss riport. Most a két Sonar plugin (sonar-remote 1.2.5, sonar-local 1.0.7)
  lefedettség-tétele kimondja, hogy a riportot a gyors tesztparancsnak kell megírnia (Mavenben a `test`
  fázis), hogy a `verify` késő, és hogy az ellenőrzés a gyors paranccsal megy; a tétel végén a build-fájlban
  látott hiány is áll (`in this project: …`, a `coverage_setup_gaps`), a `FIX_INSTRUCTIONS` ugyanezt mondja.
  Doksi: `plugins` (hu, en). T0: a `sonar-remote/verdicts` a projekt-hiány sorát is méri; a Sonar-esetek (17)
  zöldek.
- 2026-12-01 — **A kis változás figyelmen kívül hagyott feltételei** (a Felhasználó: „ez a Sonar-riport most
  szerinted jó így?”). Az adam-demo projektje a Sonaron rendben van (2 forrásfájl, 20 sor, a `target/` kizárva,
  az új kód a ciklus kezdő elemzése óta, 0 hiba / sérülékenység / code smell / duplikáció), de a Quality Gate úgy
  `OK`, hogy az új kód lefedettsége 60% a 80%-os küszöb alatt: a szerver `ignoredConditions: true`-t ad, mert
  20 új sornál kevesebbre nem alkalmazza a lefedettségi és a duplikációs feltételt. A plugin ezt eddig nem
  mondta ki. Most a két Sonar plugin (sonar-remote 1.2.6, sonar-local 1.0.8) `PASS` üzenete és a
  `sonar-report.md` kimondja; doksi: `plugins` (hu, en). T0: a `sonar-remote/verdicts` méri (az ál-szerver
  `ignored` beállítása); a Sonar-esetek (17) zöldek.
- 2026-12-01 — **A gyakorló validálás tíz perc körül** (a Felhasználó: „hogy tudjuk a futást 10 percre csökkenteni
  tréning módban … nagyon fontos, hogy csak tréning módban fusson így”). A lezárult adam-demo futás 38 perc volt:
  ~2 perc gépidő (tesztek, Sonar), a többi a modell lépései — review ~7, javítás ~14, 2. kör ~7, zárás ~8 perc.
  Most: (1) új `training-round.py` (`run` · `close` · `fix-begin` · `fix-end` · `accept`) — egy kör gépi része egy
  hívás: a kör nyitása, `before_validate`, gyors tesztek, `validate_scan` (gyors körben csak a bukott példány),
  a review diffje, a nehéz tesztek teljes körben MINDIG (eddig a bukott statikus réteg után kimaradtak, és a
  DoD-k bizonyíték nélkül mentek át az elfogadáson), a kihagyott sorok, a DoD-, tartalmi és riport-kapu a
  `conventions.md` riport-parancsaival; a `close` a gépi adatokból és a review-ból írja a megállapításokat, a
  munkalistát és a naplót; csak gyakorló telepítésben fut (`exit 2` élesben). (2) Legfeljebb két kör, egy
  javítás (`--max-fixes 1`); a DoD-tétel bizonyíték-tétel, nem megy a javítóhoz. (3) Könnyű javító és rövid
  review: `shared/training-fixer.md`, `shared/training-reviewer.md`, `<!-- INCLUDE-TRAINING:… -->` jelöléssel az
  `as-implement-fixer`, `as-review-fixer`, `as-reviewer` ágensben — éles telepítésben a jelölés nyomtalanul
  kiesik. (4) A gyakorló `07-validate` és `validate-quick-flow` (hu, en) a scriptre épül; a
  `training-validate-loop.md` (hu, en) újraírva; javítva az ellentmondás is, hogy a nyitott Must fix „nem
  javítjuk” állapotba tenné (a `round-log.py` ezt tiltja: a kör FAIL-lel zárul, az elfogadás a végállapot).
  A „három kör, két javítás” szövegek (figyelmeztető blokk, telepítő, doksi: installation, quick-start,
  lightweight-flow, full-flow, self-healing-loops, alespec-sdlc, cycle-artifacts, concepts, plugins;
  `ale-spec-directory-structure.md`) a két körre igazítva. Próba az adam-demo plugin nélküli másolatán: a kör
  gépi része 28 mp (gyors + nehéz tesztek, E2E, kapuk). T0: `training-round/flow` (új), a `T0/training-mode`
  az ágensek gyakorló blokkját is méri (élesben nincs, gyakorlóban van) — mind a hat platformon zöld; a
  statikus T0, nyelvi paritás (szigorú), termékszöveg, doksi-fa zöld.
- 2026-12-01 — **Az első scriptes gyakorló futás** (adam-demo, Copilot): a validálás 14:30–14:35, kb. 6 perc (a
  korábbi 38 helyett); az 1. körben a Sonar lefedettség-tétele a javítóhoz ment, és a javító most helyesen a `test`
  fázishoz kötötte a JaCoCo `report` célját. Két hiba derült ki, javítva: (1) a Sonar a parancssori
  `sonar.global.exclusions`-t nem veszi figyelembe (a scanner 223 fájlt indexelt, köztük a `target/site/jacoco`
  HTML-jeit és a kör-mappába másolt riportot — 29 hamis tétel, 61% duplikáció a 2. körben); most a két plugin
  (sonar-remote 1.2.7, sonar-local 1.0.9) a `sonar.exclusions`-t adja át: a projekt saját kizárásai (a
  `sonar-project.properties` és a scanner-parancs) + `specs/**` + a git által ignorált utak. (2) A gyors kör DoD-kapuja
  visszaesett (a nehéz teszteket nem futtatja újra, így a DoD-01…03 bizonyítatlan lett); most a korábbi körben
  bizonyított DoD bizonyított marad. Doksi: `plugins` (hu, en), `ale-spec-directory-structure.md`. T0: a
  `sonar-remote/verdicts` a merged kizárásokat méri; a Sonar- és training-esetek (35), a training-mode (claude,
  copilot), a statikus T0, nyelvi paritás, termékszöveg, doksi-fa zöld; próba a másolaton: teljes kör → javítás →
  gyors kör, a DoD 4/5 marad.
- 2026-12-01 — **A záró üzenetből hiányzott a következő lépés** (a Felhasználó: „miért nincs a végén ott, hogy mi a
  következő lépés?”). A Copilot-napló szerint a `phase-commit.py` kiírta a zárást (commit, a `/as-doc-sync` leírása,
  `/clear`, a parancs), de a modell saját összefoglalót írt helyette: a gyakorló hurok szövege csak az első sort
  (`⚠ Gyakorló elfogadás …`) írta elő. Most a `training-validate-loop.md` (hu, en) kötött záró üzenetet ad: a ⚠ sor
  (csak elfogadás után), egy mondat a riport linkjével, utána a `phase-commit.py` kimenete szó szerint a `Commit:`
  sortól — saját összefoglaló nélkül. Nyelvi paritás, termékszöveg, training-mode (claude, copilot) zöld.
- 2026-12-01 — **A riport apróságai a scriptes futásból:** a kódreview-nak nem volt sora a lépés-táblában (most a
  `close` írja: `kódreview | as-reviewer | N Must fix, M egyéb`); a gyors kör döntésében „a kör review-ja nem
  készült el” állt, pedig ott a review szándékosan marad ki (most csak teljes körben); a kihagyás-sor „kihagyva —
  kihagyva — gyors kör” volt; az 1. kör döntése a bizonyíték-tételt is a javítóhoz számolta (most: N a javítóhoz, M
  nyitva marad; javítható tétel nélkül külön döntés-szöveg); a nehéz tesztek sorában az azonos kategória összegezve.
  T0 `training-round/flow`, training-mode (claude, copilot), statikus T0, nyelvi paritás, termékszöveg zöld.
- 2026-12-01 — **A Testmo a gyakorló validálásban** (a Felhasználó: „a Testmo most jól fog működni a validate-ben?
  jól fel fog mindent tölteni? ellenőrizd”). Az előző futás run 25-je csak 2 unit tesztet hordozott: az `after_validate`
  az utolsó kör `results.json`-ját tölti fel, a gyors kör pedig nem futtatta a nehéz teszteket; tesztesetek sem voltak
  (az utólag bekötött `cases` példány az `after_plan_test`-en sosem futott), és az összekötés csendben elmaradt (a terv
  a függvényeket csak `TC-NN`-hez köti). Most: (1) gyakorló módban a gyors kör is futtatja a nehéz teszteket — az
  utolsó kör eredménye teljes (a próbán +~20 mp); (2) a `training-round.py` első köre pótolja az elmaradt
  ciklus-szintű plugin-pontot (`missed_points`, ugyanaz, amit a `--check` kézi parancsként ajánl) — az adam-demóban
  a `03-testmo-cases` / `after_plan_test`; (3) a `testmo` (1.1.1) a `TC-NN` tesztet a Spec-lefedettség sorának
  `TS-NN`-éhez köti (`cycle.tc_ts`, új `doc_parsers.plan_tc_ts_map`), a nevében `TS-NN`-t viselő JUnit-tesztet (az E2E
  script esetei) közvetlenül, és ha semmi nem köthető, figyelmeztet. Doksi: `plugins` (hu, en), `installation`,
  `ale-spec-directory-structure.md`, a gyakorló hurok és a két gyakorló skill. T0: `testmo/linking-tc-ts` (új); a
  testmo-, plugin-, training-, sonar- és manual-esetek (76), training-mode (claude, copilot), statikus T0, nyelvi
  paritás, termékszöveg, doksi-fa zöld; az adam-demón csak olvasva: a pótlandó pont `03-testmo-cases` /
  `after_plan_test`.
- 2026-12-01 — **A harmadik scriptes gyakorló futás** (adam-demo, Copilot): 15:25–15:32, kb. 7 perc. A Testmo rendben:
  a pótlás feltöltötte a TS-01…06 eseteket, a run 26 a unit, az integration és az E2E eredményeit hordozza, a TS-01…05
  összekötve. A Sonar-kizárás működik (15 indexelt fájl). Két hiba, javítva: (1) a lefedettség 6,7% maradt, mert a
  scanner CLI `sonar.tests` nélkül a tesztkódot lefedetlen termékkódnak veszi, a javító pedig a riport útját a
  `pom.xml`-be írta, amit a CLI nem olvas; most a két Sonar plugin (sonar-remote 1.2.8, sonar-local 1.0.10)
  beállításkori ellenőrzése és lefedettség-tétele ezt is megnevezi (`sonar-project.properties`: `sonar.sources`,
  `sonar.tests`, `sonar.java.binaries`, a riport útja), és a gyakorló javító szövege is ezt mondja; (2) a Testmo
  riportja az azonos kategóriájú második fájl darabszámát felülírta (`integration | 5` a 10 helyett; feltöltve mind
  felkerült) — most összeadja (testmo 1.1.2). Doksi: `plugins` (hu, en). T0: a `sonar-plugins/coverage-setup` és a
  `testmo/linking-tc-ts` bővítve; a Sonar- és Testmo-esetek zöldek.
- 2026-12-01 — **Önálló futtatás és javítás, Copilot CLI-vel** (a Felhasználó: „futtasd a validate-t, elemezd
  magadtól, javítsd és futtasd újra, amíg nem leszel elégedett”). `copilot -p '/as-validate …' --model
  claude-haiku-5.5 --reasoning-effort medium` az adam-demóban, minden futás előtt visszaállítva a `0818fda`-ra.
  1. futás (5 perc): a Sonar a 2. körre zöld, a Testmo teljes; hiba: a javító új fájlja (`sonar-project.properties`)
  kimaradt a commitból (a `phase-commit.py` csak `--add`-dal veszi fel), és a `fix-end` csak a 3. hívásra sikerült
  (a modell csonka azonosítót írt a `fix-items.json`-ba). Javítás: a `fix-end` közvetlenül a javító `FIXED:` sorait
  veszi (`--fixed`), az azonosítót a kör megállapításaihoz igazítja, a fájl-listát a kapuból pótolja, és felírja a
  javítás új fájljait; a `close` / `accept` kiírja a pontos `phase-commit.py … --add …` parancsot. 2. futás (5 perc):
  a commit teljes; a `fix-end` megint a 3. hívásra — a javító `|` helyett gondolatjellel tagolt; javítás: a sorból a
  kör azonosítója tagolás nélkül is kikereshető (a kettőspont / szóköz eltérését tűrve), és a gyakorló javító szövege
  előírja a `FIXED: <azonosító> | <mi> | <fájlok>` alakot. 3. futás (5,7 perc): a `fix-end` elsőre sikerült; új hiba: a
  javító egy unit tesztet is írt, így a unit kategóriának két fájlja lett, a `results.json` mintát rögzít
  (`TEST-*.xml`), és a Testmo ezt fájlnévnek vette — a unit eredmények kimaradtak; javítás: a `testmo` (1.1.3) a mintát
  kibontja. T0: `training-round/flow` (a `--fixed` gondolatjeles sorral, az `--add` javaslat), `testmo/linking-tc-ts`
  (mintás eredményfájl) bővítve; zöld.
- 2026-12-01 — **4. futás — tiszta** (5,3 perc, 43 eszközhívás, 2 ágens): a Sonar lefedettség-tétele egy javítással
  zöld (`pom.xml` `report` → `test`, `sonar-project.properties` a szétválasztással), a `fix-end` elsőre sikerült, a
  javítás minden fájlja a commitban, a Testmo run 30: unit 2 + integration 10, figyelmeztetés nélkül, a TS-01…05
  összekötve, a záró üzenet a következő lépéssel. Nyitva csak a projektoldali DoD-04 (a terv gépi táblájában nincs a
  build/formázás parancsa) — gyakorló elfogadással. Záró ellenőrzés: 132 érintett T0-eset, training-mode mind a hat
  platformon, statikus T0, nyelvi paritás, termékszöveg, doksi-fa zöld.
- 2026-12-01 — **A `/as-manual-test-plan` → Testmo élesben** (a Felhasználó: „addig futtasd, amíg nem lesz
  megfelelő”). Copilot CLI-vel az adam-demóban (a 4. validálás után). 1. futás (73 mp): Megvalósult módú terv, a
  fejlécekben `DoD · TS` (`TG-01 … (DoD-01 · TS-01, TS-05)`), a kapu zöld, a pont az 5 csoportot kézi esetként
  feltöltötte a `cycle-01-health-endpoint / manual` mappába (lépések a `curl`-lel és az elvárttal, leírásban mód,
  cél, előfeltétel, környezet, `.http`, takarítás, lefedés; címkék `alespec-manual`, `tg-nn`, `dod-nn`,
  `from-ts-nn`). Hiba: a markdown-kódjelek nyersen és elcsúszva látszottak a Testmóban (``./mvnw … spring-boot:run`
  (after …)``, `` `200` ``). Javítás: a `testmo` (1.1.4) a cellák `kód` / **félkövér** jelölését HTML-re alakítja a TS-
  és a TG-esetekben. 2. futás (47 mp): 0 létrehozott, 5 frissített (nincs duplikáció), a kód `<code>`-ként jelenik
  meg. T0: a `testmo/manual-cases` a nyers backtick hiányát és a kód-alakot is méri; zöld.
- 2026-12-01 — **A Testmo futásainak forrása és ideje** (a Felhasználó: „igen, csináld meg”, a Runs & results nézet
  után). A forrás eddig a kategóriák nevéből állt (`integration-unit`, `integration`), így egy projekt több forrásra
  esett szét, és a Testmo trendjei forrásonként számolnak; az időtartam 00:00 volt (a futás, a szálak és a tesztek
  `elapsed` mezője üres, élesben, csak olvasva lekérdezve). Most a `testmo` (1.1.5): a forrás projektenként állandó (a
  projekt mappájának neve, előtte a `source_prefix`), a kategóriák a szálak; a szál lezárásakor `elapsed_computed`
  (a tesztidők összege) és — ha a kategóriának egy fájlja van — `elapsed_observed` (a `results.json` mért ideje), a
  futás lezárásakor `measure_elapsed`; ha a szerver az időmezőket elutasítaná, a plugin nélkülük zár. Doksi:
  `plugins` (hu, en), `setup_plugin.md`. T0: a `testmo/results-rest` a forrást és az időt, a `testmo/linking-tc-ts`
  az időmezőket elutasító szervert is méri; zöld.
- 2026-12-01 — **Élő ellenőrzés: a Testmo forrása és ideje** (5. validálás, 5 perc): run 31, forrás `adam-demo`,
  a futás 4,6 mp, a szálak 2,6 / 8,0 / 4,6 mp — a Testmo elfogadta az időmezőket.
- 2026-12-01 — **A bukott körök is a Testmóba** (a Felhasználó: „ha hibás tesztfuttatás van, miért nem tölti fel?”).
  Az `after_validate` csak az utolsó kör eredményét töltötte fel: egy bukott kör és utána a javítás zöld köre közül
  csak a zöld látszott. Most a `testmo` (1.1.6) `results` módja a validálás minden körét külön futásként tölti fel
  (az utolsó előtt a korábbiakat, `Outcome: superseded by round-NN`); ugyanannak a mappának egy későbbi validálása a
  már feltöltött köröket nem ismétli (az a kör, ahol a példány `after_validate`-je már lefutott, a határ); új
  beállítás: `rounds: all | last`. A bekötés csak az utolsó futásnál. Doksi: `plugins` (hu, en), `setup_plugin.md`.
  T0: `testmo/all-rounds` (új); a Testmo-esetek (9) zöldek.
- 2026-12-01 — **Testmo: forrás kategóriánként (B), minden kör** (a Felhasználó: „legyen a B, és lássam az összes
  round eredményét”; az `adam-demo` forrás nem tetszett). A `testmo` (1.1.7) `results` módja a validálás minden
  feltöltetlen körében minden tesztkategóriát külön futásként tölt fel, a kategória a forrás (`unit`,
  `integration`, a `source_prefix`-szel); a futás neve marad `cycle-NN · round-NN`; a TS-NN bekötés az utolsó kör
  összes futásának tesztjeiből. Doksi: `plugins` (hu, en), `setup_plugin.md`. T0: a `testmo/results-rest`,
  `results-cli`, `linking-tc-ts`, `all-rounds` a kategóriánkénti futásokra igazítva; zöld.
- 2026-12-01 — **Élő ellenőrzés: Testmo B** (6. validálás, 5 perc): run 32–35 — `cycle-01 · round-01` és
  `round-02`, mindkettő `unit` és `integration` forrással, időtartammal, a round-01 `superseded by round-02`
  kimenettel; a TS-01…05 bekötve.
- 2026-12-01 — **A teszt-leltár azonosítója `TL` → `TI`** (a Felhasználó: „a TL nem jó, angol rövidítés kell
  legyen”; a választás: `TI-NNN`, Test Inventory). A `TL` a magyar „teszt-leltár” rövidítése volt. Átnevezve
  mindenhol (a 08-doc-sync skill és sablon, az `as-doc-sync-planner`, a `test-inventory-check.py`, a kézi terv, a
  03b, a run-tests, a `doc_parsers` és a testmo plugin kulcsa, a státusz-kulcsok, a doksi: living-docs,
  quality-gates, skills-and-agents; hu, en; a script-hívás baseline-ok). Visszafelé kompatibilitás nincs: a
  leltár-kapu egy régi `TL-NNN` leltárra `exit 1`-gyel áll meg a javító `sed` paranccsal. A `concepts.md` (hu,
  en) új sora a teszt-azonosítókat magyarázza (TS, TC, TG, TI, R, DoD). T0: `test-inventory-check/old-tl-ids` (új);
  a leltár-, doc-sync-, testmo-, kézi terv- és run-tests-esetek, statikus T0, training-mode (claude, copilot),
  nyelvi paritás, termékszöveg, doksi-fa zöld.
- 2026-12-01 — **A meglévő teszt újrahasznosítása a tervben (`TI-NNN`) és a Testmo `Test-inventory` mappája**
  (a Felhasználó: „ha TI tesztet választunk, az már a plan fázisban ki kéne derüljön … minden újra felhasználható
  tesztnek ilyennek kell lennie”; „a Testmóba is TestInventory mappába kerüljenek … ne legyen duplikáció TI
  fronton”). Eddig a 03b csak kérte, hogy ne írjon elő újra egy meglévő tesztet — mező és mérés nélkül. Most:
  (1) a 03b (hu, en): a `Regressziós hatás` táblának `TI` oszlopa van; a `Spec-lefedettség` sorát egy `TI-NNN`
  is lefedi (TS7 elfogadja); a bővített meglévő fájl fejléce `(bővítés: TI-NNN)`; új szakasz „Meglévő teszt
  újrahasznosítása” a helyzet → mit írsz táblával; a `TI-NNN` a harmadik, projektszintű azonosító (a terv nem
  hozza létre, csak hivatkozik rá). (2) A terv kapuja (`analyze-gate-check.py`, `--plan-only` és `05`): `TR1` a
  hivatkozott `TI-NNN` létezik és nem kivezetett, `TR2` a leltárban szereplő tesztfájl blokkja, `TR3` a
  regressziós sora megnevezi a `TI-NNN`-t, `TR4` a hivatkozott tétel kategóriáját a gépi tábla `validate`
  fázisa futtatja (célfázis `03b`). (3) A `dod-check.py`: a `TI-NNN`-nel lefedett DoD a leltár-tétel futtató
  parancsának szelektorán át (`::test_x`, `-Dtest=C#m`, `-k`, `-t`, `--tests`) a kör eredményéhez joinol. (4) A
  leltár olvasója (`parse_inventory`, `item_paths`) a `doc_parsers`-be költözött (a kapu, a DoD-kapu, a
  `plugin-run` és a `test-inventory-check` közös olvasója); a `plugin-run` bemenete `cycle.inventory` és
  `cycle.ti_refs` (séma). (5) A testmo 1.2.0: a `cases` mód a leltár `TI-NNN` tételeit egy projektszintű mappába
  írja (`inventory_folder`, alapból `Test-inventory`, a ciklus-mappák mellett; a meglévő azonos nevű mappát
  használja), `TI`-nként egy eset a `ti-nnn` címke szerint — duplikátum nem keletkezik, a kézi duplikátum
  figyelmeztetés; az `after_doc_sync` ponton csak a leltárt szinkronizálja; a `results` mód a feltöltött tesztet a
  `TI-NNN` esethez is köti (szelektor + fájl → osztály). (6) A 08 LD4 (hu, en): a terv által hivatkozott `TI-NNN`
  a meglévő tétel frissítése, nem új tétel. Útközben talált hiba (a `TL`→`TI` átnevezés maradéka): a
  `doc_parsers.TI_ID_RE` és a `test-inventory-check` recept-visszahivatkozás regexe még `TL-`-t keresett — a
  kézi terv `TG` fejlécének `TI` hivatkozásai és az `R-NN` ↔ `TI-NNN` join csendben üres volt; javítva. Doksi
  (hu, en): `plugins` (a leltár-mappa, a TI-bekötés, a beállítás, a példa, a hibatábla, a pont-katalógus),
  `living-docs`, `concepts`, `troubleshooting` (`TR1`–`TR4`), a testmo `setup_plugin.md`. T0 (új):
  `analyze-gate-check/tr-reuse`, `dod-check/ti-reuse`, `testmo/inventory`; az érintett script- és plugin-esetek
  (123), statikus T0, nyelvi paritás (default, strict), termékszöveg, doksi-fa zöld.
- 2026-12-01 — **A teszt-leltár kategória-mappákban, tételenként egy fájl; kézi leltár; Testmo `cycles` /
  `Test-inventory` szerkezet** (a Felhasználó: „docs-generated/test-inventory/unit/TI-U-XXXX … mellettük egy
  unit-inventory.md táblázattal”; „a prefix mindig megállapodás kérdése a userrel, de meg kell nézni, hogy ne
  ütközzön”; „minden test inventory típushoz egy külön mappa a Testmóban, a cycle tesztek a cycles alá”; „a ciklus
  mappákban egy auto és egy manual”; „a test-inventory mappába is kerülhetnek manual tesztek … mindent most”).
  (1) A leltár: `docs-generated/test-inventory/<kategória>/TI-<PREFIX>-NNNN.md` (tételenként egy fájl, `# TI-… —
  <cím>` + az LD2 adatlap) és a generált index `<kategória>-inventory.md` (azonosító, cím, cél, tesztfájl,
  állapot). A prefix a `conventions.md` `Tesztfájl-helyek` táblájának új `Prefix` oszlopa (a felhasználóval
  megállapodva; nagybetű, számjegy, kötőjel; egyedi), a sorszám kategóriánként `0001`-től. A minta nélküli
  kategória kézi (`manual`, `TI-M-…`): futtató parancs nélkül, a doc-sync a kézi tesztterv csoportjaiból a
  felhasználó jóváhagyásával veszi fel (LD11, új promóciós kérdés-sablon). (2) `test-inventory-check.py`
  újraírva: 0. prefixek (hiány, alak, ütközés; a minta és tétel nélküli kategória kivétel), 1. felderítés, 2.
  azonosító és számozás (fájlnév = azonosító, a prefix a mappa kategóriájáé, kategóriánként hézagmentes, a gyökérben
  nincs fájl; az idegen prefixű tétel nem számít a számozásba), 3–7. a régiek (a kézi tétel mezői), 8. az index
  (`--write-index` írja); a váz a kategória következő számával és fájl-útvonalával; a régi egyfájlos leltár FAIL,
  `--migrate` szétbontja (régi `TI-`/`TL-` → új azonosítók, a `test-conventions.md` hivatkozásai is), visszafelé
  kompatibilitás nincs. (3) `doc_parsers`: `read_inventory` (mappák), `parse_item_file`, `inventory_categories` /
  `manual_categories`, a `TI_PATTERN`; a TR4 a kézi kategóriát nem kéri a validálásban; új `MG12`: a kézi tesztterv
  csoport-fejlécének `TI-…` hivatkozása létező, nem kivezetett tétel (a visszatérő kézi teszt újrahasznosítása). A
  DS22 README-index a `test-inventory/` almappát is bejegyzésnek fogadja. (4) testmo 1.3.0: `cycles / <ciklus> /
  auto` (TS), `cycles / <ciklus> / manual` (TG), `Test-inventory / <kategória>` (TI, a kézi is). (5) Promptok (hu,
  en): 08 (LD1–LD8 újraírva, LD11), a lang/08 sablonjai (a tétel-fájl váza, minta, kivezetés, LD11 kérdés),
  `as-doc-sync-planner`, 00 (a `Prefix` oszlop, a KT1 kérdés), 03b (az indexet olvassa, a `TI-<PREFIX>-NNNN`),
  kézi tesztterv (MG12, a visszatérő kézi teszt újrahasznosítása), 02, quick-flow, run-tests. Doksi (hu, en):
  living-docs, concepts, plugins, quality-gates, skills-and-agents, troubleshooting (`MG1`–`MG12`),
  `ale-spec-directory-structure.md`, a testmo `setup_plugin.md`. T0: `test-inventory-check/layout` (új, az
  `old-tl-ids` helyett), `manual-test-gate-check/mg12-ti-refs` (új), a `tr-reuse`, `dod-check/ti-reuse`,
  `testmo/cases`, `testmo/inventory` az új szerkezetre; az érintett script- és plugin-esetek (113), statikus T0,
  nyelvi paritás (default, strict), termékszöveg, doksi-fa zöld.
- 2026-12-01 — **A `conventions.md` 8-as formátuma** (a Felhasználó: „a conventions.md verziójából a rendszer
  észre fogja venni, hogy frissíteni kell?”). Igen: a `doc_parsers.CONVENTIONS_FORMAT` `8`, a sablon jelölője `8`; a
  fázisok belépője a `7`-es fájlon megáll, és a `/as-project-setup frissítés` parancsra küld. A `conventions-check.py
  upgrade` új tételei: a `Tesztfájl-helyek` tábla `Prefix` oszlopa kategóriánként a javasolt prefixszel (egyszavas →
  kezdőbetű, többszavas → nagybetűs név, ütközés nélkül; a minta nélküli csak kézi tesztnél), és a régi egyfájlos
  leltárhoz az átalakítás tétele; az `--apply` beírja az oszlopot, a jelölőt `6`/`7`-ről `8`-ra emeli, és kiírja a
  `test-inventory-check.py --migrate` parancsot. A 00 skill `frissítés` listája (hu, en) és az `upgrade.md` (hu,
  en) a `8`-as tétellel. T0: `conventions-check/upgrade-8-prefix` (új), az `upgrade-7` és a
  `main-ahead-check/format-only` a `8`-as jelölőre; a fixture-ök jelölője `8`; 168 érintett eset, nyelvi paritás,
  termékszöveg, doksi-fa zöld.
- 2026-12-01 — **Élő teszt az adam-demóban, új kiindulópont** (a Felhasználó: „teszteld az adam-demón, mindig rakd
  vissza impl-be, addig futtasd, amíg nem lesz meg minden”; „előtte telepítsd újra és frissíts minden config
  fájlt”). Kiindulópont: `1294fa4` (a `0818fda` + újratelepítés; a `conventions.md` a `conventions-check.py upgrade
  --apply`-jal `8`-as formátumra, `Prefix` oszlop `U`/`I`, és kézi `manual` sor `M`-mel; a `03-testmo-cases` az
  `after_doc_sync`-en is). 1. lánc (validálás → kézi tesztterv → doc-sync, Copilot, Haiku): a Testmo `cycles /
  cycle-01-health-endpoint / auto` (TS-01…06, az elmaradt pont pótlásával) és `manual` (TG-01…04, az ismételt futás
  frissít), a 4 futás (2 kör × 2 kategória), a TS-bekötés; a doc-sync után 12 leltár-tétel (`TI-U-0001…0002`,
  `TI-I-0001…0010`) és a `Test-inventory / unit`, `integration` mappák. Talált hibák, javítva: (1) a
  `training-round.py close` a 2. kör review-jának „az előző kör tételei” listájából az `MF-01 — closed` sort nyitott
  Must fixnek olvasta (gyakorló elfogadás egy javított tétellel) — most csak a súlyossági szakaszok tételei
  számítanak, más szakaszból csak a nem lezárt; (2) egy ottmaradt, gépi adat nélküli `round-02/` mappa (a saját
  `.gitignore`-ja miatt a `git clean` sem törölte) megakasztotta a `close`-t — kör csak a `training-round.json`-t
  hordozó mappa; (3) a leltár-kapu a Maven `-Dtest=Osztály#m` / `-Dit.test=` és a Gradle `--tests` szelektorból
  nem találta a tesztfájlt (a doc-sync Q09-ben a keretet kérte javítani) — az osztálynévből a forrásfájl (a
  build-mappák nélkül, a csomag-útvonallal); (4) a kézi tesztek LD11-kérdése elmaradt: a tervező ágens bemenete és
  kimenete most a `manual-test-plan.md`, a 08 skill a TC12 mellett kötelezőnek mondja, és a lezárás feltétele. T0:
  a `training-round/flow` (a lezárt tétel a 2. kör review-jában, az ottmaradt mappa), a
  `test-inventory-check/unittest-paths` (Maven, Gradle, a `target/` másolat nélkül).
- 2026-12-01 — **A DoD leírás-alakú `cmd:` bizonyítéka a terv láncán; a Testmo-tárhely csak a leltár és a ciklus
  kézi terve** (élő teszt, 2. lánc: a DoD-04 minden futásban nyitva maradt — a spec bizonyítéka `cmd: build and
  coding-standard checks as defined in plan.md`; a Felhasználó: „mi értelme, hogy ciklusonként is vannak
  tesztesetek, amik aztán átkerülnek a test inventory-ba? … nem kellene külön ciklus mappa sem a Testmóban” →
  „legyen így, javítsd”). (1) `dod-check.py`: egy le nem futott `cmd:` bizonyíték a terv láncán oldódik fel — a
  `Spec-lefedettség` `DoD-NN` → `TS-NN`, a forgatókönyv lépésének parancsa egyenértékű (a kapcsolók és a `clean`
  nélkül azonos) egy lefutott kategória parancsával → annak az állapota (élőben: DoD-04 ✓ `./mvnw -B -ntp verify`).
  (2) testmo 1.4.0: a terv `TS-NN` forgatókönyvei nem Testmo-esetek (a még nem létező tesztek terve), az `auto`
  ciklus-mappa megszűnt; a tárhely: `Test-inventory / <kategória>` és `cycles / <ciklus> / manual`. A `results` a
  leltár `TI-…` eseteihez köt, és elmenti a futások azonosítóját (`testmo-runs.json`); leltár előtt a riport
  kimondja, hogy a kötés a doc-syncre vár. A `cases` az `after_manual_test_plan`-en a kézi csoportokat, az
  `after_doc_sync`-en a leltárt szinkronizálja, az utolsó validálási kör eredményét utólag a `TI-…` esetekhez köti,
  a leltárból kikerült tétel esetét `alespec-retired`-del jelöli (élőben: az első lánc `TI-I-0008…0010`-e
  maradt), és a visszatérő kézi tesztként átemelt csoport (`TI-M-…` `Forrás-csoport` mezője, új mező:
  `f_source_group`) `TG-NN` esetét `alespec-promoted` és `ti-…` címkével jelöli; a megállás-ágon `SKIPPED`. A
  08 LD11 (hu, en) a `Forrás-csoport` mezővel; a 00 Testmo-kérdése, a `setup_plugin.md`, a `plugins` (hu, en)
  az új szerkezettel. T0: `testmo/cases` (a leltárra), `testmo/inventory` (utólagos kötés, átemelés, ismételt
  szinkron), `testmo/manual-cases` (TS-eset nélkül), a `linking`, `linking-tc-ts` megszűnt (nincs TS-eset);
  `dod-check/cmd-plan-chain` (új). 102 érintett eset, nyelvi paritás, termékszöveg, doksi-fa zöld.
- 2026-12-01 — **Élő teszt, 3. lánc (a `46b6206` kiindulópontról)**: a validálás 2. köre PASS (a DoD-04 a terv
  láncán bizonyított), a Testmo `results` leltár előtt kimondja, hogy a kötés a doc-syncre vár; a kézi tesztterv a
  `cycles / … / manual` mappába; a doc-sync LD11-kérdése (Q04: TG-01, TG-04 visszatérő), 14 leltár-tétel (`TI-U`
  2, `TI-I` 10, `TI-M` 2), az `after_doc_sync` a 14 esetet frissítette, az utolsó validálási kört utólag
  bekötötte, a TG-01, TG-04 `alespec-promoted`. Talált hibák, javítva: (1) a zöld gyakorló kör után a riport
  fejléce „in progress” maradt — a `close` zöld ágon `--final PASS`-szal zár; (2) a TC8 kapu a `00` által a
  beállításkor ellenőrzött `R01` receptet minden doc-syncen bukatta (nincs érvényes jelölő) — a
  `00-project-setup` jelölő érvényes (a kora a `cycle-00`-é), a 00 skill (hu, en) kimondja; (3) a Maven
  `-Dit.test=` szelektort a leltár nem olvasta, a `-Dtest=NONE`-t tesztnévnek vette — az IT-tételek nem
  kötődtek; (4) egy szkriptből futó, szelektor nélküli E2E-tételek mind az öt E2E-teszthez kötődtek — egy tétel a
  szövegében szó szerint megnevezett teszthez kötődik (élőben: 12 automata tétel, egy-egy teszttel). T0:
  `training-round/green`, `tc8-gate-check/setup-marker`, `testmo/inventory-link-kinds` (új).
- 2026-12-01 — **Élő teszt, 4–6. futás: a gyakorló javítás bemenete.** A 4. láncban a Sonar-javítás csak félig
  sikerült (a JaCoCo bekötve, a `sonar-project.properties` nem): a `training-round.py` a plugin-tétel szövegét
  600 karakternél vágta, és a lényege (a `sonar.tests`, a `sonar-project.properties`) a végén állt — most a teljes
  szöveg a munkalistában. Az 5. futásban az orkesztráló a javítónak saját utasítást írt („ne nyúlj a Sonar
  konfigurációjához, csak tesztet írj”), a javító ESZKALÁCIÓ-val tért vissza, a `fix-end` javított tétel nélkül
  hibával állt meg, és a modell elfogadásba ment — most a `close` kiírja a javító kötött utasítását (a munkalista és
  a kör mappája), a `training-validate-loop` (hu, en) előírja, hogy szó szerint azt adja át, saját kiegészítés és
  korlátozás nélkül; a `fix-end` `--fixed` nélkül, javított tétel nélkül `exit 3` (nincs 2. kör, elfogadás). A 6.
  futás tiszta: 2 kör, a 2. PASS, a riport fejléce `PASS`, a `pom.xml` és a `sonar-project.properties` a commitban.
  A 4. lánc doc-syncje: 12 leltár-tétel, a leltárból kikerült `TI-I-0006…0010` esetek `alespec-retired`-et kaptak,
  az utólagos kötés egy-egy teszttel, a kézi csoportok átemelve. T0: `training-round/escalation` (új), a
  `training-round/flow` a teljes plugin-tétel szövegével.

- 2026-12-02 — **Élő teszt tiszta Testmóval és Sonarral** (a Felhasználó mindkettőt kiürítette): a `46b6206`-ról a
  lánc tisztán végigment — validálás 2 kör, a 2. PASS, a fejléc `PASS`, a Sonar-javítás (`pom.xml`,
  `sonar-project.properties`) a commitban; 4 futás (58–61); a kézi tesztterv 5 csoportja a `cycles /
  cycle-01-health-endpoint / manual` alá; a doc-sync LD11-kérdése (K05, válasz: egyik sem visszatérő, mert mind
  automata E2E-t ismétel), 8 leltár-tétel, a `Test-inventory / unit`, `integration` 8 esete, az utólagos kötés.
  Talált hiba, javítva: az egész E2E-szkriptet leíró egyetlen tétel (`TI-I-0006`, a szövege „TS-01 to TS-05”)
  csak két teszthez kötődött — a név szerinti szűkítés csak akkor fut, ha ugyanabból a fájlból több szelektor
  nélküli tétel van; különben a fájl minden tesztje a tételé (élőben: 5 teszt). T0: a
  `testmo/inventory-link-kinds` az egyetlen tételes esettel.
- 2026-12-05 — **Végrehajtás kész.** A záró keret-teszt (`--auto`, ~15 perc) a Felhasználó döntésére elmaradt (*„nem kell teszt, majd az új végén tesztelünk”*): a `list34` a teszt nélkül olvad be, a keret tesztje a `list35` végén fut, és a `list34` változásait is méri. A `can-merge` zöld futást kérő feltételét emiatt a Felhasználó engedélyével kerüljük meg.
- 2026-12-05 — beolvasztva a `main`-be (`--no-ff`, ütközés nélkül), a záró keret-teszt nélkül (a Felhasználó döntése).

## 8. Végrehajtási utasítás

1. A `can-implement` kapu zöld (`improvement-gate.py can-implement improvements/improvement-cycles/improve-list34.md`).
2. Sorrend: `P1` → `P2` → `P3` → `P4` → `P7` → `P8` → `P9` → `P5` → `P6`; csomagonként egy commit (`feat|docs: improve-list34 Pk — …`),
   előtte a kötelező ellenőrzések (`framework-development.md` 1.) és a csomag T0-szintje.
3. A `P4` után a telepített `as-quick-flow` mérete (`E6`); 445 fölött a `P4` nem zárul.
4. A kör végén `python3 tests/run-framework-test.py --auto --plan improvements/improvement-cycles/improve-list34.md`;
   a referencia-jegyzék változását `--accept`-tel, a Naplóban megnevezve.
5. Megállás: ha egy döntés a végrehajtás közben nem tartható, a Felhasználó dönt.

## 9. Dokumentáció

Mérés: `grep -nE "érinti a telepítést|Telepítést érint|telepítést érint|próba-telepítés|package-smoke"` a `docs/{hu,en}`,
a nyitólapok, a `framework-development.md` és a meta-prompt fölött (2026-11-29); az angol nyelvű
`ale-spec-directory-structure.md` fölött `grep -nE "Affects deployment|affects the deployment|trial deploy|deploy-affected|package-smoke"`
(2026-11-30, a validálás); a forrás-pontokra `grep -nE "before_spec|before_plan_code|before_plan_test|spec_review|attempt-NN|32 (pont|point)"`
a doksi-fa, a nyitólapok, a struktúra-fájl és a meta-prompt fölött (2026-11-30, a 2. validálás). Az `en` oldal mindig a `hu` párja, ugyanabban a csomagban. A felhasználói doksiban
szabály-azonosító (`DA1`…) csak a `troubleshooting.md` szójegyzékében áll.

| oldal | szakasz | változás | döntés |
|---|---|---|---|
| `docs/{hu,en}/full-flow.md` | „A telepítést érintő ciklus” (`hu :242`), `:134`, `:326`, `:345` | a döntés-mező, a `03a` kérdése, `nem` → mi marad ki a fejlesztő gépén, a PR-kör marad, a maradék kockázat útfüggően | D1, D3, D9 |
| `docs/{hu,en}/lightweight-flow.md` | „A telepítést érintő quick-flow ciklus” (`hu :146`), `:156` (PS1) | a *„nem kap mezőt”* mondat helyett a mező és a kérdés; hiányzó mező = `igen`; a `package-smoke` feltétele | D3, D5 |
| `docs/{hu,en}/alespec-sdlc.md` | az összefoglaló tábla (`hu :15-16`), „A telepítés kipróbálása mindkét ágon” (`:25`), „A dev deploy a validálásban” (`:27`), a teljes kör 3. pontja (`:274`), a PR-kör (`:281`) | a ciklusonkénti döntés; a `package-smoke` feltétele; a PR-kör változatlan próbája | D1, D3, D6, D9 |
| `docs/{hu,en}/conventions.md` | `hu :107`, `:120` (PS1), „Telepítést érintő változások: mikor telepít a validálás” (`:215-242`), a döntési tábla (`:242`) | a táblába a terv döntése mint feltétel; `nem` → „a tesztek; próba-telepítés, `package-smoke` és dev deploy nincs (a PR-kör próbál)”; PS1-soroknál: „`ready` deploy mellett kell `package-smoke` sor — a telepítést érintő ciklusban csak, ha a terv döntése `igen`” | D3, D9 |
| `docs/{hu,en}/quality-gates.md` | „A próba-telepítés sora”, „A dev deploy sora” (`hu :59-61`), `:225` (PS1), „A telepítést érintő ciklus” (`:246`) | a kimaradás új oka; a tervezési kapu új tétele (a döntés-mező hiánya `Telepítést érint: igen` mellett), és hogy `nem`-nél a kapu nem kér próba-sort, smoke-konfigurációt, dev-deploy mezőt és dev-teszt sort — **szabály-azonosító nélkül** | D3, D4 |
| `docs/{hu,en}/self-healing-loops.md` | a próba-telepítés és a dev deploy bekezdése (`hu :123-125`), `:150` (PS1) | a feltételbe a terv döntése | D3 |
| `docs/{hu,en}/cycle-artifacts.md` | `plan.md` sora (`hu :15`), a `dev-deploy/` és a `sandbox` sora (`:42-43`), `:275`, `:286` (PS1) | „csak telepítést érintő ciklus …, ha a terv döntése `igen`” | D1, D3 |
| `docs/{hu,en}/process-diagram.md` | a 07 ága (`hu :136`), `:174-175` (PR-kör, `dev-test`) | az él felirata: „… érinti, és a terv döntése `igen`”; a PR-kör ága változatlan (mérve, a végrehajtás megerősíti) | D3, D9 |
| `docs/{hu,en}/centralized-ci.md` | „A próba-telepítés a PR körében” (`hu :96`), a validálás sora (`:189`), a PR-kör kihagyása | a PR-kör a terv döntésétől függetlenül próbál; `nem` mellett a PR-kör nem hagyható ki | D9 |
| `docs/{hu,en}/troubleshooting.md` | „A validálás dev deployja kimaradt …” sora (`hu :52`), `:97` (PS1); a szójegyzék `DA1`–`DA4` sora (`:106`) | új ok: a terv döntése; a `DA1` új tétele, a `DA2`–`DA4` feltétele | D3, D4 |
| `docs/{hu,en}/skills-and-agents.md` | a `03a` (`hu :14`), a `07` (`:19`), a `validate-quick-flow` (`:20`) sora | a telepítési alszakasz mezői közé a `Telepítés kipróbálása a validálásban: igen \| nem — <indok>`; a próba-telepítés / dev deploy feltételébe „és a terv döntése `igen`”; a quick-flow-nál a `spec-plan.md` mezője, a hiányzó mező = `igen` | D1, D3, D5 |
| `docs/{hu,en}/upgrade.md` | a frissítés teendői | a futó ciklus terve: a döntés-mező pótlása (a validálás belépője megáll nélküle) | D7 |
| `README.md`, `README-HU.md` | a 7. fázis sora (`HU :230`), „A validálás …” bekezdés (`HU :262`), a PR-kör kihagyása (`HU :264`) | „ha a ciklus a telepítést érinti, és a terv így dönt”; a PR-kör próbája és kihagyása változatlan, `nem` mellett nem hagyható ki | D1, D3, D9 |
| `ale-spec-directory-structure.md` | `:47` (03a), `:52` (07), `:56` (09b), `:66` (validate-quick-flow), `:121` (validate-steps), `:154`, `:156`, `:157`, `:161`, `:184` (scriptek) | a `Deploy trial during validation` mező; a próba-telepítés / dev deploy / `package-smoke` feltételébe a terv döntése; a `--deploy-affected` két sora; a `pr-round` kihagyása (`nem` mellett nem hagyható ki) | D1–D5, D7, D9 |
| `docs/{hu,en}/plugins.md` | a pontok (`:35`), `#anchor-map` (`:37-55`), a pont-referencia (`:64-101`), a pont következménye (`:142-160`), a `reports` mondata (`:188`), az `out_dir` csoport-táblája (`:214-221`), a `catalog` példa (`:380`), a `mcp` (`:784-851`, a „Pont” bekezdés `:788`) | a három forrás-pont; 35; a forrás-pont következménye (kérdés, `--mark-stopped`); a forrás riportját a fázis olvassa; a kísérletes mappa; a `mcp` pont-ajánlásában a forrás-pontok; a Confluence-forrás példány mintája (plugin-kód nélkül) | D10–D12, D14 |
| `docs/{hu,en}/skills-and-agents.md` (a forrás-pontok) | a `02` (`hu :13`), a `03a` (`:14`), a `03b` (`:15`) sora | a fázis pontjai közé a `spec_sources` / `plan_code_sources` / `plan_test_sources` | D10 |
| `docs/{hu,en}/quality-gates.md` (a forrás-pontok) | „A terv kapui és a drift őrei” (`hu :193-`) | a Források alszakasz kapuja — szabály-azonosító nélkül | D12 |
| `docs/{hu,en}/troubleshooting.md` (tünet) | a tünet-tábla (a `:27` review-pont sorának mintájára) | a forrás-pont bukása: a három választás, a `--mark-stopped` | D11 |
| `docs/{hu,en}/full-flow.md` (a forrás-pontok) | a pontok (`hu :175-178`), a 02 / 03a / 03b leírása | a forrás-pont a vázlat előtt; a Források alszakasz; a bukás kérdése | D10–D12 |
| `docs/{hu,en}/cycle-artifacts.md` (a forrás-pontok) | `plugins/<pont>/<példány>/` (`hu :53`), a `spec.md` / `plan.md` sora | a forrás-pontok `attempt-NN/` mappája; a Források alszakasz | D10, D12 |
| `docs/{hu,en}/README.md`, `README.md`, `README-HU.md`, `docs/{hu,en}/installation.md` | a „mind a 32 pont” (`docs/hu/README.md:29`, `README-HU.md:318`, `installation.md:154`) | 35 | D10 |
| `docs/{hu,en}/troubleshooting.md` (szójegyzék) | a szabály-azonosítók | `SRC1` | D12 |
| `ale-spec-directory-structure.md` (a forrás-pontok) | a `plugin_loader.py`, `plugin-run.py`, `analyze-gate-check.py` sora, a `02`/`03a`/`03b` | a forrás-pontok, `SRC1` | D10–D12 |
| `improvements/framework-development.md` | az `asdev-create-plugin` sora (`:108`) | a pont-választás a katalógusból és a pont-referenciából (ha a leírás érinti) | D15 |
| `docs/{hu,en}/installation.md`, `existing-project.md`, `living-docs.md`, `plugins.md` | a `.alespec-hooks/sandbox.sh` váza; „Ne hagyd `undecided`-on a deployt” | mérve: a projekt beállításáról szólnak, nem a ciklus döntéséről — **nem érintett** | — |
| `improvements/framework-development.md` | — | mérve: telepítési fogalom nincs benne — **nem érintett** | — |
| `improvements/meta-improve-prompts.md` | „A promptok aktuális állapota”, a deploy-szabályok (21 találat) | a `list34` összefoglaló sora; a „telepítést érintő ciklus kötelező próbája” mondatai a döntés-mezővel; a `plugin_loader.py` / `plugin-run.py` sorához (`:160-161`) egy `**list34:**` megjegyzés (35 pont, `SOURCE_POINTS`, `--mark-stopped`, a `02`/`03a`/`03b` mint hívó); a `list31` szövegei (`:160`, `:508`) változatlanok | D1–D7, D9–D15 |
