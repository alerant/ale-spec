# spec-kit és ale-spec a használatban: összesítő

**Kérdés:** mit kap és mit csinál a **felhasználó**, egy fejlesztő vagy csapat, a saját projektjén az egyik és a másik kerettel? Mit csinál jobban a spec-kit, mi hiányzik az ale-spec-ből, mi rossz benne, és miben sokkal jobb a spec-kit?
**Állapot:** spec-kit `04437605` (2026-10-09, `specify-cli 1.1.4.dev0`); ale-spec a 2026-10-11-i állapot.
**Jelölés:** súly = mennyit számít a felhasználónak (nagy / közepes / kicsi); költség = S (≤ fél nap) / M (1–3 nap) / L (egy kör vagy több). A szögletes hivatkozás a részletes riport tételére mutat, pl. `[7/§3]` = `cmp-7-hasznalat.md` 3. szakasz, `[4/1.1]` = `cmp-4-cli-install.md` 1.1.

| Fájl | Mit néz |
|---|---|
| `cmp-7-hasznalat.md` | **a fő riport:** tíz használati helyzet végigjárva mindkét keretben, a felhasználó szemszögéből, emberi-lépés becsléssel |
| `cmp-1-templates.md` | amit az ágens a felhasználónál végrehajt: a parancsok és az artefaktum-sablonok |
| `cmp-2-scripts.md` | a célprojektben futó scriptek (branch, commit, preflight, Windows) |
| `cmp-3-extensibility.md` | testreszabás, hookok, a hibajavítás és az ötletelés eszközei |
| `cmp-4-cli-install.md` | telepítés, frissítés, eltávolítás, platformok |
| `cmp-5-docs.md` | a felhasználói dokumentáció (a riport végén néhány tétel a keret fejlesztőinek szól, azok a mellékletbe kerültek) |
| `cmp-6-tests-ci.md` | **melléklet:** a keret saját tesztjei, CI-je és kiadása. Nem a felhasználói összevetés része; csak az a két telepítési hiba került át belőle a fő részbe, amely a felhasználót közvetlenül éri |

---

## Az összkép

A két keret **más felhasználót képzel el**. A spec-kit egy fejlesztőt, aki az AI-ágensét strukturáltabban akarja használni: kevés parancs, kevés kérdés, a jóváhagyás az ő saját szokása, a minőség nagyrészt az ágens önértékelésén és a fejlesztő figyelmén múlik. Az ale-spec egy csapatot, amelyik **bizonyítékot** akar: minden fázis jóváhagyással és commitolt státusszal zárul, a teszt kötelező és előre megtervezett, a PASS-t script mondja ki, a végén élő dokumentáció és beolvasztott ág áll.

Ennek az ára a **súrlódás**. Egy közepes funkció a spec-kitben kb. 6–25, az ale-spec-ben kb. 40–60 emberi lépés. Az első beállítás az ale-spec-ben egy 20–35 kérdéses interjú, a spec-kitben egyetlen parancs. A pár soros változásnak nincs igazán könnyű útja, a frissítés kézi lépésekkel járó újratelepítés, testreszabásra pedig egyetlen tartós eszköz van, a `conventions.md`. **Az ale-spec előnye valódi és megtartandó; a hátrányai nagyrészt a súrlódásban vannak, és ez a szigor feladása nélkül csökkenthető.** `[7/§0]`

### Helyzetenként

| Helyzet | spec-kit | ale-spec | Ki nyer |
|---|---|---|---|
| 1. Első használat | 2 terminál- és 1 chat-parancs, előfeltétel-lista, alkotmány szabad szöveggel | repó-klón, telepítő 4 kérdéssel, 20–35 kérdéses projekt-beállítás; előfeltétel-lista nincs, a telepítési oldal migrációs dobozokkal kezd | **spec-kit** |
| 2. Közepes funkció | 5–11 parancs, korlátos kérdések ajánlással; a teszt opcionális, merge-lépés nincs | 10 fázis + `/clear`, korlátlan és csupasz kérdések; kötelező teszt, review, kapuk, merge | **menetben spec-kit, minőségben ale-spec** |
| 3. Kis módosítás | nincs kötelező út; `lean` preset | quick-flow: 3–4 parancs, 4–6 jóváhagyás, ciklusmappa | **spec-kit** |
| 4. Hibajavítás | assess → fix → test, `verified/partial/failed` ítélet | report-bug → ciklus vagy quick-flow, reprodukáló `[RED]` teszt, felfüggesztés és szinkron | **döntetlen** (gyors javításnál spec-kit, tartósan ale-spec) |
| 5. Meglévő kódbázis | külön útmutató: határolt első változás, szabály a bizonyítékból | nincs útmutató; a doc-sync bootstrap a roadmapból indul, ami ilyenkor nincs | **spec-kit** |
| 6. Megszakítás, párhuzam, csapat | `tasks.md` pipák, `feature.json`; párhuzam-szabály nincs | státusz + commit minden fázisnál, `cycle-status`; PR-kör; az implementációs sáv egyszálú | **ale-spec** (a párhuzamban túl szigorú) |
| 7. Testreszabás | bővítmény, preset, felülírás, hook | `conventions.md` (erős), `models.json`, sandbox-hook; sablon-felülírás nincs, az újratelepítés felülír | **spec-kit** |
| 8. Frissítés | `self upgrade`, manifest alapján, a helyi módosítást védi | `git pull` + `--force` + kézi lépések; nincs verzió-ellenőrzés, a helyi módosítást felülírja | **spec-kit** |
| 9. Több platform | 41 integráció, több egyszerre, `switch/use` | 5 platform, mért viselkedéssel; a Codex és az Antigravity kizárja egymást | **szélességben spec-kit, mélységben ale-spec** |
| 10. Végeredmény | spec, terv, tasks, kód; teszt opcionális, a „Converged” csak a chatben áll | commitolt bizonyíték-lánc, review, riportok, élő doksi, beolvasztott ág | **ale-spec**, nagy különbséggel |

### Egy közepes funkció emberi igénye (becslés a promptokból, nem mért munkamenetből) `[7/§11]`

| | spec-kit, rövid út | spec-kit, teljes út | ale-spec, teljes flow |
|---|---|---|---|
| Beírt parancs | 5–7 | 9–11 | 19 (10 fázisparancs + 9 `/clear`) |
| Kérdésre adott válasz | 0–1 | 6–11 | 20–40 |
| Kötelező jóváhagyás | 0 | 0–1 | 8–9 |
| **Összesen** | **~6–9** | **~18–25** | **~40–60** |

A jóváhagyások egy része (spec, terv) valódi érték. A mechanikus rész viszont csökkenthető anélkül, hogy a bizonyíték sérülne: a `/clear` és a parancs beírása, a ciklusnév jóváhagyása, és a csupasz kérdések miatti visszakérdezés.

---

## 1. Mi van jobban megcsinálva a spec-kitben, és átvehető?

| # | Tétel | spec-kit | ale-spec ma | Átvétel | Súly | Költség |
|---|---|---|---|---|---|---|
| 1.1 | **A kérdés alakja és száma.** Önálló kérdő mondat, „miért számít”, 2–4 opció, indokolt ajánlás, „ok” = elfogadás; fázisonként kb. 5 kérdés, a többi alapértéket feltevésként sorolja fel | `clarify.md:129–178`, `specify.md:128, 296–316` | a spec- és a plan-kérdés sablonja csupasz (`lang/hu/02-write-spec.md:11–16`, `03a-write-code-plan.md:11–16`: `K01 — [kérdés szövege]`), pedig a `tasks` és a `08` már a jó alakot használja; a kérdések száma nincs korlátozva, a sorrendjük sincs megadva | a két sablon a `questions-tasks` alakjára + „Miért számít” + `mind ok`; sorrend hatás szerint; `## Feltevések (jóváhagyandó)` szakasz a spec-ben `[7/§13-1] [1/1.1–1.3]` | **nagy** | S–M |
| 1.2 | **Könnyű első beállítás** | egyetlen `/speckit-constitution` | a `00` 20–35 kérdést tesz fel egyenként, Sonar, deploy, értesítés és HTTPS témában | fokozatos `00`: minimális maggal zárul, a többi „később” lehet, és az első fázis, amelynek szüksége van rá, kérdezi meg `[7/§13-2]` | **nagy** | M |
| 1.3 | **Védett frissítés:** hash-manifest, megállás helyi módosításnál, az elavult fájlok törlése, eltávolítás, verzió-ellenőrzés | `integrations/manifest.py`, `command_upgrade.py`, `command_uninstall.py`, `self check` | nincs fájllista; a `--force` szó nélkül felülír; a megszűnt subagent és script bent marad a projektben; eltávolítás nincs | `files: {path: sha256}` az `alespec-install.json`-ba → módosítás-felismerés → takarítás → `--uninstall` → `/as-version --verify/--check` `[4/1.1–1.4] [7/§8]` | **nagy** | M |
| 1.4 | **Belépés:** „mit akarsz csinálni?” tábla, előfeltételek, valódi quick start végigvitt példával, külön `upgrade.md` | `README.md:21–34`, `docs/quickstart.md` (Taskify), `docs/upgrade.md` | a README parancstáblával kezd; a quick start csak parancslista; az `installation.md` három migrációs dobozzal indul; előfeltétel-lista nincs; a `demo/` üres | belépő tábla, előfeltétel-lista, `upgrade.md`, végigvitt példa `[5/1.1–1.3] [7/§13-8]` | **nagy** | S–M |
| 1.5 | **Útmutató meglévő kódbázishoz** | `docs/guides/existing-projects.md` | nincs; a `docs-generated/` bootstrapja a roadmapból indul | `docs/hu/existing-project.md` + a dokumentáció felépítése a kódból `[7/§5] [7/§13-5]` | **nagy** | S + M |
| 1.6 | **A gépies lépéseket script végzi** (ciklusszám, branch-nyitás, preflight, commit) | `create-new-feature-branch.sh/.py`, `auto-commit.sh` | ezeket próza írja elő, és az LLM hajtja végre (`01-add-cycles.md:116–125, 318`, `git-preflight.md:34–78`, `phase-commit.md:24–44`). Ez lassú, hibázhat, és párhuzamos ciklusoknál számütközést okozhat | `cycle-open.py`, `phase-commit.py`, `git-preflight.py --json` `[2/1.1, 1.2, 1.7]` | **nagy** | M |
| 1.7 | **A bemenet adat, nem utasítás**; titok-kitakarás | `speckit.bug.assess.md`, `speckit.assess.intake.md` | nincs ilyen szabály; az `as-report-bug` a bemásolt logot titok-ellenőrzés nélkül commitolja | `shared/untrusted-input.md` + `secrets-check` a `report-bug` commitja előtt `[3/1.3]` | közepes | S |
| 1.8 | **Ítélet a hibáról** kódírás előtt (valós hiba / elvárt viselkedés / duplikátum, súlyosság), és a javítás után `verified/partial/failed` | `extensions/bug/*` | nincs ítélet; egy félreértés is felfüggesztheti a futó ciklust | `Ítélet` + `Súlyosság` mező, „repró nélkül nem verified” `[3/1.4] [7/§4]` | közepes | S–M |
| 1.9 | **„Nem csináljuk” mint jó kimenet** az ötletelésben | `extensions/assess/*` | az `as-brainstorm` csak „tovább” vagy „még nem” kimenettel zárul | „nem csináljuk” alternatíva, ellenérvek, sikermérő, `rejected` státusz `[3/1.5]` | közepes | S |
| 1.10 | **Python-hívás Windowson**: a parancsot ténylegesen lefuttatva választja ki (`py -3` is), és ASCII-tartalékot ad, ha a kimenet nem tud UTF-8-at | `common.sh:95–129, 408–428`, `setup_tasks.py:62–78` | az `install.ps1` a jelenlétből dönt; 20 script `→`/`✅` jelet ír UTF-8 beállítás nélkül | `<python-cmd>` beégetve, közös `reconfigure` `[2/1.4, 1.5]` | közepes | S |
| 1.11 | **LLM-szöveg fájlon át, nem shell-argumentumként** | `auto-commit.sh` `--message-file` | a `JAVÍTVA:` sorok idézőjelben mennek a `round-log.py`-ba, és a backtick vagy a `$` elrontja a hívást | `--items-file` `[2/1.6]` | közepes | S–M |
| 1.12 | **Egyszerűség- és döntés-tábla a tervben** | `plan-template.md:106–113`, `research.md` | az elvetett, egyszerűbb alternatívát semmi nem kéri | `03a`: Döntés / Elvetett egyszerűbb / Miért nem elég `[1/1.5–1.6]` | közepes | M |
| 1.13 | **Terminológiai sodródás** mint analizátor-pont | `analyze.md:148` | csak az eltérő értéket fogja meg, az ugyanarra a fogalomra használt eltérő nevet nem | egy pont az `analyzer.md`-ben `[1/1.7]` | kicsi–közepes | S |
| 1.14 | **`argument-hint`** a Claude-skillekben | `integrations/claude/__init__.py` | nincs, pedig a skillek strukturált argumentumot várnak | `descriptions.json` mellé `[4/1.8]` | kicsi | S |

---

## 2. Mi van meg a spec-kitben, ami az ale-spec-ben nincs?

| # | Funkció | spec-kit | Érdemes? | Súly | Költség |
|---|---|---|---|---|---|
| 2.1 | **Könnyű út a pár soros változáshoz** | `presets/lean` | **igen**: harmadik út a `quick-flow` mellett, ciklusmappa nélkül, egy jóváhagyással a diffre, gyors ellenőrzésekkel és méret-őrrel `[7/§3] [7/§13-3]` | **nagy** | M |
| 2.2 | **Projekt-szintű felülírás**, amely túléli az újratelepítést | `presets/ARCHITECTURE.md`, `overrides/` | **igen, szűken**: `.alespec-overrides/`, csak `append`/`prepend`, horgonyhoz kötve; a teljes csere eltörné a kapuk szerződését `[3/1.1]` | **nagy** | M |
| 2.3 | **Eltávolítás** és **platformváltás** | `uninstall`, `switch` | igen, az 1.3-ra építve `[4/2.1–2.2]` | közepes | S |
| 2.4 | **Hookok a fázisok határán** (pl. Jira, értesítés) | `before_*/after_*` | igen, de determinisztikusan: `.alespec-hooks/phase-closed.sh`, a `sandbox.sh` szerződésével; a spec-kit prózai hookja nem kell `[3/1.6]` | közepes | M |
| 2.5 | **Egyoldalas záró összefoglaló** a ciklus végén | `converge.md:188–201` | igen: DoD-pontok bizonyíték-linkkel, nyitott tételek, „ezt a három fájlt nyisd meg” `[7/§13-9]` | közepes | S |
| 2.6 | **Párhuzamos munka szabadabban** | nem korlátoz | igen: a `PW1` egyszálúsága legyen kapcsolható projekt-beállításként `[7/§6] [7/§13-10]` | közepes | M |
| 2.7 | **Sok platform**, `generic` célmappa | 41 integráció | csak egy `generic` platform a nem támogatott ágensekhez; a modell-injektálás ott nem működik `[4/2.6] [7/§9]` | közepes | M |
| 2.8 | **Natív ágens-hook** a titkok védelmére (pl. `PreToolUse`) | `events/__init__.py` | célzottan: a `.alespec-secrets/` olvasási tiltása ma csak Claude-on gépi; a többi platformon mérni kell, hogy blokkol-e `[4/2.5]` | közepes | M |
| 2.9 | **Követelmény-checklist szakterületenként**, a reviewer pipálja | `checklist.md` | csak konkrét igény esetén `[1/2.3]` | közepes | M |
| 2.10 | **Fej nélküli lánc-futtatás** | `workflow run speckit` | részben: a `05–08` szakaszra; a tervezés szándékosan emberi jóváhagyáshoz kötött `[3/4.3]` | közepes | M |
| 2.11 | **Taskok exportja issue-követőbe** | `taskstoissues` | csak hookként (2.4) `[1/2.5]` | kicsi | M |
| 2.12 | **Deklarált minimális Python-verzió** | `requires-python` | igen: a doksiban és a telepítőben `[6/2.3]` | közepes | S |
| 2.13 | Branch-név sablon, `--dry-run`, 244 bájtos korlát | `create-new-feature-branch.sh` | belefér az 1.6-ba `[2/2.6–2.8]` | kicsi | S |

---

## 3. Mi van az ale-spec-ben rosszul a spec-kithez képest?

| # | Hiba | Hely | Súly | Költség |
|---|---|---|---|---|
| 3.1 | **Az `install.sh` macOS-en elhasal:** bash 4-es `${x,,}` szintaxist használ, a macOS gyári bash 3.2 erre „bad substitution” hibát ad, és a telepítő épp az interaktív megerősítéseknél áll meg. A doksi macOS-t ígér. *(Újramérve.)* | `install.sh:299, 551, 630, 830` | **nagy** | S |
| 3.2 | **Az `install.ps1` valószínűleg hibás Windows PowerShell 5.1 alatt:** BOM nélküli UTF-8, 7557 nem-ASCII bájttal, és `—` jel idézőjeles stringekben. *(Újramérve; valódi Windowson még nem próbáltuk ki.)* | `install.ps1` | **nagy** | S |
| 3.3 | **A frissítés felülírja a helyben módosított fájlokat, és a megszűnt fájlokat nem takarítja el** | `install.sh:569, 581`; `install-helper.py:228, 1000` | **nagy** | M (1.3) |
| 3.4 | **A spec- és a plan-kérdés csupasz**, épp a két legtöbbet kérdező fázisban; a kérdezésnek nincs kimondott „elég volt” feltétele | `lang/hu/02-write-spec.md:11–16`, `03a…:11–16` | **nagy** | S |
| 3.5 | **A gépies lépéseket az LLM végzi**, ellentmondva a keret saját „script dönt” elvének | lásd 1.6 | **nagy** | M |
| 3.6 | **A státuszsor ellentmond a kiadásnak:** a README szerint „alpha, nincs stabil kiadás”, a `v1.0.0` címke stabil kiadás *(újramérve)* | `README.md:24`, `README-HU.md:24` | **nagy** (első benyomás) | S |
| 3.7 | **A telepítési oldal migrációval kezdődik**, és előfeltétel-lista sincs | `docs/*/installation.md:7–11` | **nagy** | S |
| 3.8 | **Névütközés:** a 12 subagent névtér nélkül települ (`reviewer`, `researcher`…), és a projekt saját azonos nevű ágensét figyelmeztetés nélkül felülírja; a scriptek a közös `.claude/scripts/`-be kerülnek | `install-helper.py:1361, 228` | közepes–nagy | S (ellenőrzés) / M (`as-` előtag, törő változás) |
| 3.9 | **Az `as-report-bug` titok-ellenőrzés nélkül commitol**, és nem ítéli meg előbb, valóban hiba-e | `skills-hu/report-bug.md` | közepes | S |
| 3.10 | **Ismert vakfolt:** a `<sec:components_behavior>` követelményei csak `DoD-NN`-nel követhetők a láncon, és ezt az analyzer maga is LLM-ítéletre bízza | `02-write-spec.md:184–192`, `analyzer.md:102` | közepes | M |
| 3.11 | **Windows:** a Python-választás jelenlét alapú, és 20 script nem állít be UTF-8 kimenetet | lásd 1.10 | közepes (Windowson mérendő) | S |
| 3.12 | **Csendes kihagyás hiányzó scriptnél** („a lépés kimarad”) | `phase-commit.md:26, 31` | kicsi–közepes | S |
| 3.13 | **Codex-hívási alak:** a spec-kit szerint a Codex `$skill` alakot vár, az ale-spec minden platformon `/as-…`-t ír a záró üzenetbe. Codex-munkamenetben meg kell mérni. | `phase-close.py:190`, `platform-integration.md:101` | közepes | S |
| 3.14 | **Rendetlen repó:** a `demo/` üres, az `as-mine/SKILL.md` tartalma „x”, a `docs/talks/`-ban belső jegyzetek vannak *(újramérve)* | gyökér | közepes | S |
| 3.15 | **A doksi egy szétvágott monolit számozását viszi tovább**, és kb. 190 belső szabály-azonosító áll benne szójegyzék nélkül | `docs/*` | közepes | S / M |
| 3.16 | **„Symlink” szöveg**, pedig a telepítő másol; zip-ből telepítve a verzió `null` | `install.sh:6, 151`, `install.ps1:196`, `installation.md`; `install-helper.py:1599` | kicsi | S |

---

## 4. Miben sokkal jobb a spec-kit?

1. **A felhasználó ideje.** Kevesebb parancs, kérdés-plafon, ajánlásos kérdés egy betűvel megválaszolva, egyparancsos első beállítás, könnyű út a kis változáshoz. Egy közepes funkció ~6–25 emberi lépés, az ale-spec-ben ~40–60. `[7/§11] [1/4.2]`
2. **Frissítés és telepítési életciklus.** A hash-manifest védi a helyi módosítást, eltakarítja a megszűnt fájlokat, és van eltávolítás és platformváltás is. Az ale-spec-ben a frissítés annyi, hogy „írj felül mindent”. `[4/4.1] [7/§8]`
3. **Belépés és dokumentáció.** Belépő tábla, háromsoros indulás, végigvitt példa, `upgrade.md` hibaelhárítással, útmutató meglévő kódbázishoz, hét nyilvános végigvitt projekt. `[5/4.1, 4.3] [7/§1, §5]`
4. **Testreszabás fork nélkül.** Preset, felülírás, hook; az ale-spec-ben minden testreszabás a keret forrásának módosítását jelenti. `[3/4.1]`
5. **Platformok száma és a több platform együttes használata.** `[4/4.2] [7/§9]`
6. **Védekezés a beolvasott tartalom ellen.** `[3/4.2]`

---

## 5. Miben jobb az ale-spec?

- **A végeredmény megbízható.** A teszt kötelező és a kód előtt megtervezett, van független review, a PASS-t script mondja ki, a `DoD → terv → task → bizonyíték` lánc gépi és commitolt. A spec-kitben a teszt **opcionális** (`tasks-template.md:12`), a „Converged” teszt nélkül csak állítás. `[7/§10]`
- **Önjavító hurkok:** a talált hibát a keret maga javítja, rögzített leállással. A spec-kit `analyze`-e csak jelent, a javíttatás a felhasználóra marad.
- **Fázishatárok jóváhagyással és committal:** egy rossz spec nem csúszik át a tervbe, és a munka bármikor megszakítható és folytatható.
- **Csapatmunka és párhuzamos ciklusok:** worktree, a fő branch előreszaladásának kezelése, roadmap-merge, PR-kör, felfüggesztés és szinkron hibajavításkor.
- **A ciklus a merge-ig tart:** verzió-léptetés, dev-teszt, merge, roadmap-lezárás. A spec-kitben a merge a kereten kívül marad.
- **Élő, as-built dokumentáció** (`docs-generated/`), drift-nyilvántartással.
- **Két nyelv:** a prompt és a projekt nyelve külön állítható, a scriptek üzenetei is a projekt nyelvén szólnak.
- **Az ágensek platform-natív telepítése** modellel és efforttal, mért platform-specifikus viselkedéssel; a telepítéshez nem kell hálózat.
- **A commit szűk és ellenőrzött**, előtte titok-ellenőrzés fut. A spec-kit `git add .`-tal mindent commitol.

---

## 6. Amit NEM érdemes átvenni

- **Az opcionális tesztet és a jóváhagyás nélküli fázisváltást.** A súrlódást a kérdések alakján és számán, valamint a mechanikus lépések gépesítésén kell csökkenteni, nem a jóváhagyások és a tesztek rovására.
- **A csak olvasó `analyze`-t** és **a kereten kívüli merge-et**.
- **A katalógusokat, a bundle-okat, az általános workflow-motort** (~16 500 sor, a szállított workflow-k mind lineárisak), a prózában végrehajtott hookokat, a teljes `replace`/`wrap` felülírást.
- **A letöltés-biztonságot, a hitelesítés-szolgáltatókat és az MCP-szervert**: az ale-spec nem tölt le semmit.
- **A bash/ps/py hármas scriptkészletet**: egyetlen Python-implementáció a jobb.
- **A „találgass, legfeljebb 3 kérdés” elvet** (helyette: feltevések, jóváhagyásra), a `converge` hozzáfűző modelljét (ütközne a drift-kezeléssel), a pontozótáblás döntést.
- **A `/clear`-t nem kell elhagyni**, mert a hosszú munkamenet romlása ellen működik; legfeljebb egyszerűsíteni lehet.

---

## 7. Javasolt sorrend

1. **Azonnali javítás (S):** 3.1 macOS bash, 3.2 Windows PowerShell, 3.6 státuszsor, 3.14 takarítás, 3.16 symlink-szöveg, 3.13 a Codex mérése.
2. **A felhasználó ideje (S–M):** 1.1 kérdés-alak, sorrend és feltevések; 1.2 fokozatos projekt-beállítás; 2.5 záró összefoglaló.
3. **Frissítés (M):** 1.3 hash-manifest → módosítás-felismerés → takarítás → `--uninstall` → `--check`; 3.8 ütközés-ellenőrzés; 1.4 `upgrade.md`.
4. **Belépés (S–M):** 1.4 belépő tábla, előfeltételek, valódi quick start; 1.5 útmutató meglévő kódbázishoz; 3.15 számozás és szójegyzék.
5. **Gépesítés (M):** 1.6 `cycle-open.py`, `phase-commit.py`, `git-preflight.py`; 1.11 `--items-file`; 3.12; 1.10 Windows.
6. **Kis feladatok és hibák (M):** 2.1 könnyű út; 1.7–1.9 bemenet-higiénia, ítélet a hibáról, „nem csináljuk”.
7. **Igény szerint (M–L):** 2.2 felülírás, 2.4 fázis-hook, 2.6 párhuzam-kapcsoló, 2.7 `generic` platform, 1.12–1.13, 3.10, 2.9–2.10, végigvitt példa-projekt.

---

## Melléklet: a keret saját fejlesztését érintő leletek

Ezek nem a felhasználói összevetés részei. Arról szólnak, hogyan fejlesztjük és teszteljük magát az ale-spec-et; ott merültek fel, ahol a spec-kit saját repóját is végignéztük. Részletek: `cmp-6-tests-ci.md`, valamint a `cmp-5-docs.md` és a `cmp-4-cli-install.md` néhány tétele.

- A kapu-scripteknek (~28 ezer sor) nincs egységtesztje; a spec-kitben minden determinisztikus kódhoz van pozitív és negatív teszt. `[6/3.3]`
- Nincs statikus őr a telepítőkre (shellcheck, bash 4-tiltás, `.ps1`-kódolás). A 3.1 és a 3.2 hibát ezek fognák meg. `[6/1.3]`
- Nincs távoli CI macOS-re és Windowsra, ezért a két telepítő ezeken a rendszereken teszteletlen. `[6/2.1]`
- Egy korábbi prompt-javítás megmaradását nem őrzi teszt (a spec-kitben vannak issue-hoz kötött regressziós tesztek). `[6/1.1]`
- A kiadáshoz nincs gépi ellenőrzés, és a repóban nincs `CHANGELOG.md`. `[6/1.5] [5/1.4]`
- A keret repójában nincs `AGENTS.md`, és a fejlesztői dokumentáció csak magyarul van meg. `[5/1.5, 3.7]`
- A telepítő platform-logikája két shell-nyelven duplikálva van. `[4/1.5, 3.5]`
