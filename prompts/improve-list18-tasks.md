# `list18` — feladatlista és állapot

> A `prompts/improve-list18.md` minden döntésének és érintett fájljának végrehajtási állapota.
> `[x]` = kész, `[ ]` = hátra van. Minden tétel mellett a forrás (`L18-Dn`, `Qn`, szakaszszám).
> A csomagolást és a sorrendet a forrásdokumentum **6.** szakasza rögzíti (`P1`–`P7` és a `P5b`, `P5c`, `P5d`, a végén a `P8` lezárás); a csomagok sorrendje itt is az.
> **Minden csomag végén:** `lang-parity-check.py` (default + `--strict`) · `docs-tree-check.py` ·
> `product-text-check.py` · ágens-változásnál `sync-gemini-agents.py` · quick-flow-változásnál a telepített méret ≤ 445 sor
> mindkét nyelven · napló-sor a forrás 7.-ében · **STOP**. Commit csak kérésre.
> **A végrehajtás csak a Felhasználó kifejezett jelére indul.** Amíg ez nem történt meg, ebben a fájlban minden végrehajtási tétel `[ ]`.

---

## A. Tervezés (a forrásdokumentum)

- [x] Hatókör (0.1), a mért állapot (2.1–2.25)
- [x] Döntések (3.: `L18-D1`–`D48`), elvetett alternatívák (4.)
- [x] Végrehajtási csomagok és sorrend (6.)
- [x] `Q1` → `L18-D8` · `Q2` → `L18-D7` · `Q3` → `L18-D14` · `Q4` → `L18-D28` · `Q5` → `L18-D29` · `Q6` → `L18-D25` · `Q7` → `L18-D38` · `Q8` → `L18-D39` · `Q9` → `L18-D38` · `Q10` → `L18-D44`
- [x] Mérés: a helyi Sonar auth nélkül (`2.10`) — az alapbeállítás `401`; token nélkül a `SONAR_FORCEAUTHENTICATION=false` és az `Anyone` csoport `scan` + `provisioning` joga kell; a token API-ból is előállítható
- [x] Mérés: a validálási hurok számlálója (`2.24`, `L18-D32`) — a kilépő kódok egyeznek a leírással, legfeljebb 7 kör
- [x] Mérés: a telepítő a `prompts/scripts/` összes `*.py` és `*.sh` fájlját másolja (`install-helper.py:209-229`)
- [x] Mérés: a `Fázis` oszlop kezelése (`2.26`–`2.28`) — a `run-tests.py --dry-run` egyezik az oszloppal; a fázis csak a gépi táblában látszik; a `remote` + `validate` páros kockázat
- [x] Mérés: a deploy leírása és használata (`2.29`–`2.30`) — a `conventions.md` szekció, a `09` 3. lépése; a ciklus tervében nem szerepel
- [x] Mérés: a deploy-szekció szerkezete és gépi olvasói (`2.31`) — az al-címsorok a mai olvasókat nem törik
- [x] Mérés: a tesztrepó elérése (`2.25`) — a git eléri, a `gh` a `berkiadam` fiókkal nem; a megoldás a repóra szűkített fine-grained token (`L18-D38`)

---

## P1. Az `Implementálás folyamatban` státusz kivezetése (1. téma, `L18-D1`–`D9`)

- [x] `skills-hu/06-implement.md` és `skills-en/06-implement.md` — az „Implementálás közben: `<status:implement_in_progress>`” sor törlése (`:360`); egyetlen státuszváltás marad (`L18-D1`, `D2`)
- [x] ugyanott a záró commit kiegészítése: `cycle-status.py … --write` a státuszírás után, a `cycle-status.md` a `git add` listában (`L18-D9`); a belépő kapu (`:40`) változatlan
- [x] `shared-hu/reopen-on-input.md` és `shared-en/reopen-on-input.md` — a `04` sorából az `implement_in_progress` törlése (`L18-D3`)
- [x] `lang/status-keys.json` — az `implement_in_progress` kulcs törlése HU és EN szeletben (`L18-D4`)
- [x] `scripts/cycle-status.py` — a Megvalósítás sor `FOLYAMATBAN (kész/összes)` kijelzése, `print_cycle_phases` és `render_cycle_status`, teljes és quick-flow ciklusban (`L18-D5`, `D8`); a pipák nem írják felül a fejlécet (`L18-D6`)
- [x] a quick-flow ág változatlan (`2.4`) — ellenőrizve, a telepített `as-quick-flow` mérete nem változott
- [x] `grep -rn "implement_in_progress\|Implementálás folyamatban\|Implementation in progress" prompts docs` — nincs találat a termék fáin
- [x] próba (scratchpad): `cycle-status.py` három `tasks.md`-vel — `ready_for_implement` 0 pipával, résszel, `ready_for_validate`-tel — mindkét flow-ban
- [x] próba (scratchpad): a `06` belépő kapuja megszakadt futás után (`ready_for_implement`, részleges pipák) átengedi a folytatást
- [x] napló-sor · **STOP**

## P2. A `secrets/` mappa (4. téma, `L18-D19`–`D26`)

- [x] `scripts/secrets_env.py` — a betöltő: szövegként olvassa a `NÉV=érték` sorokat, csak exportál; az env var nyer; csak a nevet írja ki; hiányzó fájl nem hiba (`L18-D21`, `D26`)
- [x] bash-függvény a `ci/ci-run-review-merge.sh`-ban, ugyanazokkal a szabályokkal (`L18-D21`)
- [x] a betöltés bekötése: `sonar-gate.py`, `notify.py`, `static-checks.py`, `ci-run-review-merge.sh` (`L18-D26`)
- [x] telepítő: a célprojekt `secrets/` mappája és a `secrets/README.md` (csak nevek, érték sosem) (`L18-D19`) — a README forrásának helye (új `lang/<L>/` blokk) a végrehajtáskor mérendő
- [x] telepítő: a célprojekt `.gitignore`-jába a `secrets/*` + `!secrets/README.md` (`L18-D22`, `D25`)
- [x] telepítő: az ágens olvasási tilalma — Claude Code: `permissions.deny` a `secrets/**` útvonalra, a README kivételével; a többi platformon a README írja le (`L18-D25`)
- [x] a kódfázisok `secrets/`-ellenőrzése (`L18-D24`): az ellenőrzés alakja (új mód a `write-scope-check.py`-ban vagy külön kis script), és bekötése a `06`, `07`, `as-validate-quick-flow`, quick-flow záró commitjába és a `ci-run-review-merge.sh` `CE6` lépésébe
- [x] `lang/hu/00-init-project.md` és `lang/en/…`: a `## Környezeti változók` szekció a `secrets/` mappára mutat; a `notify.py` hibaüzenete is (`L18-D23`)
- [x] próba: a betöltő env var nélkül, env var mellett (az nyer), hiányzó fájllal; az érték a kimenetben sehol nem jelenik meg (ellenőrzés 7)
- [x] próba: egy követett `secrets/valami.env` a kódfázis záró commitja előtt `exit 1`-et ad
- [x] napló-sor · **STOP**

## P3. A Sonar: `Sonar mode`, `{cycle}` kulcs, két helyi út (2.–3. téma, `L18-D10`–`D18`, `D28`, `D29`, `D39`)

- [x] `lang/status-keys.json` — a `Sonar mode` mező és értékei (`local` · `central` · `none`), HU és EN (`L18-D29`)
- [x] `lang/hu/00-init-project.md` és `lang/en/…` — a `## Sonar` szekció `Sonar mode` mezője; a helyi szerver `podman run` parancsa és a két út (`L18-D13`, `D29`, `D39`)
- [x] `ci/ci-run-review-merge.sh` `CE-PRE` — a mód szerinti ellenőrzés: `local` → nincs token-követelés, de az elérés-ellenőrzés fut; `central` → a `SONAR_TOKEN` kötelező; `none` → kimarad; hiányzó vagy ismeretlen érték `exit 2` (`L18-D11`, `D12`, `D14`, `D29`)
- [x] `static-checks.py` — a `{cycle}` helyőrző és a közös kulcsképzés (`<projekt-kulcs>-cycle-NN`); `sonar-gate.py` ugyanazt a szabályt hívja (`L18-D28`)
- [x] `sonar-gate.py` — a `Sonar mode` olvasása; `none` esetén a riport kimondja a kimaradást (`L18-D29`)
- [x] próba, **(A) token nélkül:** friss konténer, `SONAR_FORCEAUTHENTICATION=false`, az `Anyone` csoport `scan` + `provisioning` joga, scanner, `sonar-gate.py`, `ci-run-review-merge.sh --local --dry-run` (`L18-D39`)
- [x] próba, **(B) automatikus tokennel:** friss konténer, a token API-ból, a `secrets/` fájlba, scanner, `sonar-gate.py`, `--local --dry-run` (`L18-D39`)
- [x] próba, **`central`:** token nélkül `exit 2`; a `{cycle}` kulcs két ciklusra két külön projektet ad
- [x] a telepített `as-quick-flow` mérete mindkét nyelven ≤ 445 sor (a Sonar-szabály nem kerül bele)
- [x] napló-sor · **STOP**

## P4. A `09b` roadmap-lezárásának sorrendje (`L18-D37`)

- [x] `skills-hu/09b-merge.md` és `skills-en/09b-merge.md` — a sorrend: merge-kapu → `✅` a roadmapban és `cycle-status.py --write` → commit és push a ciklus ágára → beolvasztás; megálláskor a roadmap érintetlen
- [x] `ci/ci-run-review-merge.sh` — ugyanez a lépés a `CE7` és a `CE8` között; a script fejlécének lépés-kód táblája frissül (`CE11`)
- [x] `skills-hu/09a-create-pr.md` és `-en` — a „roadmap még nyitott” szöveg konzisztens a 09b-vel
- [x] a `cycle-status.py` Merge sora KÉSZ, squash merge-nél is — a `P7` `as-merge` próbája mérte: a `main` friss klónján `● Merge → DONE`
- [x] napló-sor · **STOP**

## P5. A validálási hurok leírása (5. téma, `L18-D30`–`D32`)

- [x] mérés: a `failure-counter.py` szimulált futása (`L18-D32`, `2.24`) — a kilépő kódok egyeznek, legfeljebb 7 kör
- [x] `docs/hu/quality-gates.md:55` és `docs/en/…` — a pontatlan mondat javítása: a hurok a negyedik bukott körnél áll meg, akár gyors, akár teljes (`L18-D31`)
- [x] `docs/hu/self-healing-loops.md` és `docs/en/…` — az összefoglaló szakasz a 4.5-ben: a két számláló és a különbségük, a körök legfeljebbi száma (7), a piros–zöld váltakozás példa-ábrája, a STOP utáni újraindítás; a `validate` és a `pr-validate` egyaránt (`L18-D30`)
- [x] napló-sor · **STOP**

## P5b. A tesztek fázisa (7. téma, `L18-D40`–`D43`)

- [x] `Q10` lezárva → `L18-D44`: a `TS-NN` fejléc nem kap fázis-címkét (nincs új szintaxis, nincs új kapu-szabály; az `EV8`/`EV10` változatlan)
- [x] mérés: mit kap ma a `round-log.py` egy lépésről, és a `results.json` mit tartalmaz kategóriánként (`Környezet`, `Fázis`) (`L18-D40`)
- [x] `lang/hu/07-validate.md` és `lang/en/…` — a riport lépés-táblája kategóriánként kiírja a környezetet és a fázist (`L18-D40`)
- [x] `scripts/run-tests.py` / `round-log.py` — a kategória fázisának és környezetének átadása a riportnak, ha ma nem kerül oda (`L18-D40`)
- [x] `scripts/analyze-gate-check.py` — az `EV11` WARN: nem-lokális kategória `validate` fázissal, kimondott telepítés-sorrend nélkül (a ciklus saját telepítése az implementálásban, vagy az `Előfeltétel` a futó verziót ellenőrzi) (`L18-D41`)
- [x] `skills-hu/03b-write-test-plan.md` és `-en` — a `<field:f_phase>` bekezdés: a `remote` kategória alapértelmezett fázisa a `dev-test`, `validate` csak kimondott telepítés-sorrenddel; a `Végrehajtási sorrend` kiemeli a telepítő lépést (`L18-D42`)
- [x] próba (scratchpad): a `flowx-token-exchange-java` `cycle-01` planján az `EV11` figyelmeztet a `rest-e2e` + `validate` párosra; a `PR submission: yes` projektben nem szól hamisan (a `dev-test` nem érvényes)
- [x] a telepített `as-quick-flow` mérete nem változik (a quick-flow nem használja a plan táblát)
- [x] napló-sor · **STOP**

## P5c. A deploy a ciklus tervében (8. téma, `L18-D45`, `D46`)

- [x] `skills-hu/03a-write-code-plan.md` / `03b-write-test-plan.md` és `-en` — a `<sec:environment_coords>` alatt `Telepítés` alszakasz, ha `PR submission: no` és van valós `Build és deploy parancs`: a telepítés a `09`-ben, a validálás után; a parancs forrása a `conventions.md` (hivatkozás); a `dev-test` sorok; ha a ciklus módosítja a telepítést, az eltérés (`L18-D45`)
- [x] `scripts/analyze-gate-check.py` — WARN, ha a `Telepítés` alszakasz hiányzik a fenti feltételek mellett; a PR-es úton nem kötelező (`L18-D45`)
- [x] próba (scratchpad): a `flowx-token-exchange-java` `cycle-01` planján a WARN megjelenik; egy `PR submission: yes` projektnél nem szól hamisan
- [x] a telepített `as-quick-flow` mérete nem változik
- [x] napló-sor · **STOP**

## P5d. A deploy-szekció szerkezete (8. téma, `L18-D47`, `D48`)

- [x] `lang/hu/00-init-project.md` és `lang/en/…` — a `## Deploy a teszt-környezetre` sablon al-címsorokkal: `Hova`, `Előfeltételek`, `Előállítás`, `Ellenőrzés`, `Visszaállítás`; a meglévő mezők neve és alakja változatlan (`L18-D47`)
- [x] `lang/status-keys.json` — az új mezők és al-címsorok kulcsai HU és EN (`Engedélyezett célok`, `Hozzáférés`, `Előfeltétel-ellenőrzés`, `Szükséges eszközök`, `Szükséges titkok`, `Hálózat`, `Csomag tárolója`, `Mikor használandó` stb.) (`L18-D47`)
- [x] `00` interjú (`deploy-kerdes` horgony) — csoportonként, egyszerre egy csoportra kérdez rá (`L18-D48`)
- [x] `skills-hu/09-merge-deploy-test.md` és `-en` — az `Előfeltétel-ellenőrzés` a megerősítés előtt, az elvárt health-eredmény összevetése, a `Futó verzió lekérdezése` ↔ `VERSION`; az új mezők hiányában a mai viselkedés (`L18-D48`)
- [x] ellenőrzés: `run-tests.py` (`deploy_command`) és `analyze-gate-check.py` (`has_deploy`) a szerkezetes és a régi, lapos szekción is ugyanazt adja (scratchpad, két `conventions.md`)
- [x] próba: a `flowx-token-exchange-java` mai (lapos) szekcióján a `09` változatlanul fut (`--dry-run`-szintű átnézés); egy új, szerkezetes szekcióval az új mezőket használja
- [x] a telepített `as-quick-flow` mérete nem változik
- [x] napló-sor · **STOP**

## P6. A dokumentáció (`L18-D27`)

- [x] `docs/{hu,en}/conventions.md` — a teszt-környezeti telepítés szakasza (mezők, `{version}`, visszaállító parancs, `Futó verzió lekérdezése`), `full-flow.md` és `cycle-artifacts.md` hivatkozik rá (`L18-D46`)
- [x] `docs/{hu,en}/cycle-artifacts.md` és `quality-gates.md` — a „melyik teszt melyik fázisban fut” szakasz: a `Fázis` oszlop az egyetlen forrás, ki olvassa, hol látszik, és a `remote` + `validate` figyelmeztetés (`L18-D43`)
- [x] `docs/{hu,en}/centralized-ci.md` — az új helyi-Sonar példa (a 12. példa után, a két úttal), a 12. példa és a *Lokális mód* táblájának pontosítása, `:12` és `:333` (a 🚧 megszűnik), a titkok táblája, a példa-sorszámok és a hivatkozások frissítése (`L18-D10`, `D11`, `D13`, `D29`, `D39`)
- [x] `docs/{hu,en}/installation.md` — a telepítő új lépései: `secrets/`, `.gitignore`, `permissions.deny` (`L18-D25`)
- [x] `ale-spec-directory-structure.md` — a `secrets/` mappa és a README, a `secrets_env.py` (`L18-D19`, `D26`)
- [x] `docs/{hu,en}/conventions.md` — a `## Környezeti változók` és a `## Sonar` (`Sonar mode`) szekció (`L18-D23`, `D29`)
- [x] `docs/{hu,en}/cycle-artifacts.md`, `living-docs.md`, `self-healing-loops.md`, `README-HU.md` / `README.md` — a `grep` szerinti hivatkozások átnézése (`L18-D27`)
- [x] a `cycle-status` leírása a `docs/`-ban — a `(kész/összes)` kijelzés és a `06` záró commitjának `--write` lépése (mérendő, `L18-D8`, `D9`)
- [x] a `09a`/`09b` leírása a `docs/`-ban — a roadmap-sorrend (`L18-D37`)
- [x] `docs-tree-check.py` zöld (HU/EN paritás, példa-sorszámok, linkek) · `product-text-check.py` zöld
- [x] napló-sor · **STOP**

## P7. Élő próba a hét skillre (6. téma, `L18-D33`–`D38`) — az utolsó csomag

- [x] a tesztrepó előkészítése — _a token a `berkiadamalerant` fiókkal éri el a repót (ADMIN, squash engedélyezett, védelem nincs); a PR-skillek a valódi GitHubon is lefutottak (lásd a naplót)_ (`/home/adam/repositories/Alerant/ale-spec-test`): a token ellenőrzése (csak olvasás: `gh repo view`, `gh api repos/…`) — jogosultságok, squash merge, ághoz tartozó védelem; a repó kezdeti tartalma: a telepített keret, `conventions.md`, egy `PR submission: yes` ciklus (`L18-D38`)
- [x] `as-create-pr`: tiszta, felküldött ág → nyitott PR, a roadmap nyitott, a `cycle-status.md` commitolva; piszkos munkafán megáll (`L18-D34`) — _gh-csonk + helyi origin: tiszta ág → nyitott PR #1, a roadmap nyitott, a `cycle-status.md` commitolva; piszkos munkafán megállt, `gh pr create` nem hívódott_
- [x] `as-merge`: kihagyható validálás (`skipped.md`), javítható hiba, merge-ütközés (`exit 2`); a roadmap `✅` és a `cycle-status.md` a `main`-en is ott van, a Merge sor KÉSZ (`L18-D34`, `D37`) — _gh-csonk: kihagyott validálás (`skipped.md`) → squash merge; javítható hiba (3 kör, `implement-fixer`) → merge; a `main`-en ott a roadmap `✅`, a VERSION 0.2.0, a Merge sor `DONE` (D37 igazolva); merge-ütközés → megállt, a `main` érintetlen, a léptetés visszaállt; az interaktív skill nem ír `failed-validation-NN.md`-t, csak a CI-belépő (`exit 2`, `failed-validation-01.md`) — `L18-D50`_
- [x] `as-manual-test-plan`: teljes flow és quick-flow ciklus, `tervezett` és `as-built` mód; a `manual-test-gate-check.py` zöld (`L18-D34`) — _teljes flow és quick-flow, `tervezett` és `as-built`: a kapu mind a négy futásnál zöld (quick-flow-ban az `MG5`/`MG9` első körben bukott — `L18-D50`)_
- [x] `as-report-bug`: Ág 1 (teljes és quick-flow), Ág 2 (felfüggesztés + visszatérés) (`L18-D34`) — _Ág 1 (teljes és quick-flow) és Ág 2 (felfüggesztés, új ciklus-ág, roadmap-sor) rendben; a visszatérés részben szimulált_
- [x] `as-run-tests`: egy kategória `local` környezetben; a `dod-check.py` a `test-runs/` útvonalat `exit 2`-vel visszautasítja (`L18-D34`) — _`unit` `local`: `test-runs/unit/<időbélyeg>/local/`, `latest.json`, `"cycle": null`; a `dod-check.py` `exit 2`-vel visszautasítja a `test-runs/` útvonalat_
- [x] `as-synchronize-cycle`: A, B és C ág (`L18-D34`) — _A (+B), B, C ág (merge és rebase) rendben, jóváhagyott artefaktum nem íródott felül (md5)_
- [x] `as-validate-quick-flow`: PASS, javítható hiba, három javítás utáni bukás (`exit 3`), ismétlődő tétel (`exit 4`), `kör-mappa: pr-validate` és `javíthat: nem` (`L18-D34`, `D36`) — _PASS; javítható hiba (valódi hurok); `kör-mappa: pr-validate` + `javíthat: nem`; az `exit 3` és `exit 4` a valódi `failure-counter.py` kimenete, de scriptből hajtva (a valódi hurok nem produkálta, mert a lehetetlen tesztet a skill azonnal eszkalálta)_
- [x] a próba hibái az `L18-D49`-től új döntésként a listába, javítva vagy a hatókörön kívüliként kimondva (`L18-D35`)
- [x] az eredmény skillenként ebben a fájlban és a forrás 7.-ében (mit futtattam, mi lett, a kimenet fontos sorai) (`L18-D35`)
- [ ] _(a Felhasználóra vár)_ a tesztrepó tokenjének visszavonása a GitHubon (`L18-D38`)
- [x] napló-sor · **STOP**

## P8. Lezárás

- [x] `prompts/improve-list18.md` — a fejléc állapota VÉGREHAJTVA, napló-sor; a nyitott élő próbák, ha maradtak, itt
- [x] `prompts/meta-improve-prompts.md` — a „A promptok aktuális állapota” új bekezdése a `list18`-ról; a script-tábla frissítése (`secrets_env.py`, a `cycle-status.py` és a `ci-run-review-merge.sh` változásai)
- [x] a végső ellenőrzés (a forrás 6. szakasza, 1–9. pont) együtt lefut

---

## J. Tudatosan NEM csináljuk

- A fizetős (Developer+) Sonar branch- és PR-elemzése — későbbi kör, a kapu nyitva marad (`L18-D15`)
- A `Sonar mode: container` CI-ben (egy futásra elindított szerver) — csendben mást mér (`centralized-ci.md:333`)
- Külső, nem támogatott branch-plugin ajánlása (`L18-D15`)
- A `cycle-status.py` argumentum-feloldása (`41` / `cycle-41` → mappa) (`4.`)
- Visszafelé-kompatibilitás az `Implementálás folyamatban` fejlécű régi ciklusokra és a mező nélküli régi `## Sonar` szekcióra (`L18-D7`, `D29`)
- A `08` és a quick-flow `--write` lépése (`L18-D9` megjegyzés) — külön mérés és döntés
- Segédscript a helyi Sonar beállításához (`L18-D39`)
- A teljes GitHub CI/CD összerakása a tesztrepón — a következő kör témája
