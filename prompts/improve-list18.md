# Az implementálás státusza és a `cycle-status`, a Sonar (helyi és központi), a `secrets/` mappa, a validálási hurok leírása, élő próba a hét új skillre

> **Állapot: VÉGREHAJTVA (2026-10-05), két nyitott tétellel** — a `P1`–`P6` és a `P7` élő próbái lefutottak, a `P8` lezárva.
> Nyitva: (1) a PR-skillek a valódi `ale-spec-test` GitHub-repón is lefutottak (`L18-D51`, `D52`), a piszkos munkafás eset és a valódi javító hurok a PR-körben is (a forkos PR és az Azure nem); (2) a tesztrepó fine-grained tokenjének visszavonása a GitHubon (a Felhasználóra vár, `L18-D38`; a token a beszélgetésben látszott).
> A körön kívüli, a próbában talált hibák: `L18-D50`.
>
> | téma | állapot | döntések | nyitott |
> |---|---|---|---|
> | 1. az `Implementálás folyamatban` státusz kivezetése | kész | `L18-D1`–`D9` | — |
> | 2. lokális futás helyi (podmanos) Sonarral a `centralized-ci.md`-ben | kész | `L18-D10`–`D14`, `D39` | — |
> | 3. központi Sonar a validálásban és a PR körében — ciklusonkénti projekt-kulccsal | kész | `L18-D15`–`D18`, `D28`, `D29` | — |
> | 4. a `secrets/` mappa: a projekt titkai egy helyen, a scriptek töltik be | kész | `L18-D19`–`D26` | — |
> | 5. a validálási hurok dokumentációja: a két számláló, a körök száma, a piros–zöld váltakozás | kész | `L18-D30`–`D32` | — |
> | 6. élő próba a hét, élesben még nem futtatott skillre | kész | `L18-D33`–`D38` | — |
> | 7. a tesztek fázisa: hol látszik, és a `remote` + `validate` kockázat | kész | `L18-D40`–`D44` | — |
> | 8. a deploy a PR nélküli ciklusvégen: hol áll, és legyen minden ciklus tervében | kész | `L18-D45`–`D48` | — |
>
> Minden témát érint: `L18-D27` (a dokumentáció frissítése).
>
> *(A lista további témákkal bővülhet; a Felhasználó a `improve-list18-notes.md` fájlba is gyűjthet.)*

---

## 0. Hogyan használd ezt a dokumentumot

- **0.1** a kör hatóköre, **2.** a mért mai állapot `fájl:sor` hivatkozásokkal (a 2026-10-04-i állapotra; végrehajtás előtt újramérendő).
- **3.** a lezárt döntések. **Ezeket ne döntsd el újra másképp** — ha mégis kell, írd oda, mi változott.
- **4.** az elvetett alternatívák (ne javasold újra indok nélkül). **5.** a nyitott kérdések. **6.** a végrehajtás sorrendje és az ellenőrzés. **7.** a napló — ami ott nincs dátummal, az nem készült el. A tételes pipálólista: `prompts/improve-list18-tasks.md`.

## 0.1 A kör hatóköre

**1. téma — az `Implementálás folyamatban` státusz kivezetése.** A `06-implement` a `tasks.md` fejlécét
`Implementálásra kész`-ről `Implementálás folyamatban`-ra írja, amint elkezd dolgozni, és csak a végén
`Validálásra kész`-re. Ezt az átmeneti állapotot senki nem használja, viszont két helyen hibát okoz:
a `cycle-status.py` nem ismeri (ezért mutat téves fázis-sorokat), és a `06` saját belépő kapuja
sem engedi be vele a folytatást. A haladást a `tasks.md` pipái már pontosabban hordozzák, mint egy
státuszsor.

**Nem tartozik ide:** a státuszlánc többi tagja, a quick-flow (nem használta ezt az állapotot — lásd 2.4),
és minden, ami a `cycle-status.py` argumentum-feloldását érinti (lásd 4.).

**2. téma — lokális futás helyi Sonarral a `centralized-ci.md`-ben.** A `ci-run-review-merge.sh --local` a
fejlesztő gépén, a helyi `gh` és `claude` bejelentkezéssel, token nélkül fut; a doksi 12. példája ezt Sonar nélkül
mutatja. Cél egy példa, amelyben a fejlesztő előbb podmanban elindít egy helyi SonarQube-ot, utána ugyanezt a kört
futtatja a Sonar-réteggel együtt. **Csak a tervbe kerül** — a doksi és a script a végrehajtásig nem változik.

**3. téma — központi Sonar a validálásban (és a PR körében).** A validálás ma csak helyi Podman-Sonarral
számol (a `00` sablonja); a szervezet központi Sonarját ugyanúgy használni kell tudni, a fejlesztő gépén és a PR
körében is. **Csak a tervbe kerül** — kód, doksi és sablon a végrehajtásig nem változik.

**4. téma — a `secrets/` mappa.** A projekt titkai (a Sonar tokene, az értesítés titka, felhasználónév–jelszó
párok, más tokenek) ma szétszórva élnek: env varként, vagy kézzel betöltött `.env`-ben. Cél egy gitignore-olt
`secrets/` mappa, név–érték párokkal, amelyet a scriptek töltenek be, az ágens pedig sosem lát. **Csak a tervbe
kerül.**

**5. téma — a validálási hurok leírása a doksiban.** A hurok leállási szabályai (három javítási kísérlet, az ismétlődő tétel,
a gyors és a teljes kör) a promptokban és a scriptben pontosak, a doksiban viszont szétszórva és hiányosan állnak: nem
derül ki, miben különbözik a két számláló, legfeljebb hány kör lehet, és miért váltakozhat a piros és a zöld kör. Cél:
egy érthető leírás a megfelelő doksi-szakaszban. **Csak a tervbe kerül.**

**6. téma — élő próba a hét skillre.** A `list17` és a `list16` óta hét skill új vagy jelentősen átírt (`as-create-pr`,
`as-merge`, `as-manual-test-plan`, `as-report-bug`, `as-run-tests`, `as-synchronize-cycle`, `as-validate-quick-flow`).
Mindegyiket statikusan átnézték, de valódi ágenssel, eldobható projekten még nem futtatták végig (a `list17` `P9`-es élő
próbái közül ezek maradtak). **Csak a tervbe kerül.**

**7. téma — a tesztek fázisa.** A plan gépi futtatási táblájának `Fázis` oszlopa dönti el, melyik teszt melyik fázisban fut (`implement` · `validate` ·
`dev-test`). A futtatás és a kapuk ezt jól kezelik (2.26), az ember viszont a táblán kívül sehol nem látja, és egy `remote` teszt `validate` fázisban futhat
úgy, hogy a deploy csak később történik meg. Cél: a fázis legyen látható, és a kockázatos párosítás kapjon figyelmeztetést. **Csak a tervbe kerül.**

**8. téma — a deploy a PR nélküli (helyi) ciklusvégen.** A teszt-környezetre való telepítés leírása a projekt `conventions.md`-jében él (egyszer, a `00`-val), és
a ciklusvég `09` skillje használja. A ciklus tervében (`plan.md`) viszont sehol nem szerepel, hogy a ciklus végén telepítés lesz, és melyik tesztsorok futnak utána.
Cél: ez az információ minden ciklus tervében és a doksiban is megtalálható legyen. A `conventions.md` deploy-szekciója ma egy lapos mező-lista; kevés benne a szerkezet (hova, hogyan áll elő, hogyan ellenőrizhető, milyen előfeltételek vannak). **Csak a tervbe kerül.**

## 1. Az indíték (az 1. témáé; a többi téma indítéka a 0.1-ben áll)

2026-10-04-én a `flowx-token-exchange` projekt `cycle-41`-ére (teljes flow, a `06` félúton) lefuttatták
a `cycle-status`-t. A kimenet:

| fázis | a kimenet | a valóság |
|---|---|---|
| Task lista (`tasks.md`) | FOLYAMATBAN | kész (a lista jóváhagyott, 65 task) |
| Megvalósítás | MÉG NEM FUTOTT | folyamatban (48 / 65 pipa) |

A `tasks.md` fejlécében `**Státusz:** Implementálás folyamatban` áll. A Felhasználó észrevétele: egy
átmeneti állapotot nem kell státusszal rögzíteni — a haladás a pipákból látszik, és státuszt nem
írunk át „közben".

## 2. A mért mai állapot

**2.1 Ki írja az állapotot.** Egyedül a `06`: `skills-hu/06-implement.md:360` és `skills-en/06-implement.md:360`
(`Implementálás közben: <status:implement_in_progress>`). Más író nincs. A `ready_for_validate`-re a lépés a
`:361`-től írja át, ha minden task `[x]`.

**2.2 Ki olvassa.** Egyetlen script, kapu vagy skill sem ágazik rá (`grep -rn implement_in_progress` a
`prompts/scripts/`-ben nincs találat). A két említés:
- `shared-hu/reopen-on-input.md:17` és `shared-en/reopen-on-input.md:18` — a `04` sorában a „kész, ha a
  státusza" felsorolásban;
- `lang/status-keys.json:235` (HU) és `:647` (EN) — a kulcs maga.

**2.3 A `cycle-status.py` ettől téves.** A szkript a `tasks.md` státuszát hasonlítja össze
(`prompts/scripts/cycle-status.py`):
- Task lista (`:369-376`): csak `ready_for_implement` / `ready_for_validate` / `done` → KÉSZ; minden más
  (az `Implementálás folyamatban` is) → FOLYAMATBAN.
- Megvalósítás (`:399-407`): csak `ready_for_implement` → FOLYAMATBAN; az ismeretlen érték → MÉG NEM FUTOTT.
- A `count_checkboxes` (`:135`) csak a státusz nélküli, régi quick-flow listáknál fut (`:524`).

**2.4 A quick-flow nem érintett.** Az `as-quick-flow` a `tasks.md`-t `ready_for_implement`-ről egyből
`ready_for_validate`-re írja (`skills-hu/quick-flow.md:6`, `:61`), átmeneti állapot nélkül. A
`cycle-status.py` quick-flow ága (`:516-522`) tehát helyesen működik: `ready_for_implement` → FOLYAMATBAN.

**2.5 🔴 A `06` belépő kapuja ellentmond a saját folytatás-szabályának.**
- `skills-hu/06-implement.md:40`: „Ha a státusz **nem** `ready_for_implement`, ne kezdj implementálni."
- `:78`: „Folytatás megszakított futás után: az implementáció bármikor félbeszakadhat…" + döntési fa.

Egy megszakadt futás után a státusz `implement_in_progress` marad, így a kapu a folytatásnál **megállítaná**
a fázist, miközben a folytatás-szabály épp ezt az esetet írja le. (A `ready_for_implement` státuszú folytatás helyesen
működik, mert a belépő kapu átengedi. A `cycle-41` ténylegesen megszakadt-e és hogyan indult újra,
nem mért.)

**2.6 A `cycle-41` ténylegesen.** `tasks.md:3`: `Implementálás folyamatban`; 48 kipipált, 17 nyitott task.
Az utolsó commitok taskonként készülnek (`cycle-41: T047-T048 …`), tehát a pipák naprakészek.

### A 2. téma mérése (2026-10-04; olvasás, semmi nem futott)

**2.7** A `docs/{hu,en}/centralized-ci.md`-ben nincs podmanos Sonar-példa. A *Lokális mód* táblája (`:318-329`)
és a 12. példa (`:584-610`) Sonar nélküli; az 5. példa (`:447-452`) csak központi szervert mutat. A `:333` szerint a
`Sonar mode` mező `container` értéke (efemer szerver) under development, mert egy friss SonarQube-ban az „új kód"
az egész kódbázis.

**2.8** A keret a helyi Sonart a `00` sablonjában már ismeri (`prompts/lang/hu/00-init-project.md:295-316`): szerver
`podman run -d --name sonarqube -p 9000:9000 docker.io/library/sonarqube:community`, host URL
`http://localhost:9000`, token a `SONAR_TOKEN` env var, a scanner parancsa a statikus ellenőrzések listájában. A
`sonar-gate.py` az URL-t és a projekt kulcsát env varból, a `conventions.md`-ből vagy a
`sonar-project.properties`-ből veszi (`:60-82`). A scanner és a `sonar-gate.py` módosítása ehhez nem kell; a belépőé igen (2.9).

**2.9 🔴 A belépő a `--local` módban is Sonar-tokent követel, pedig a `sonar-gate.py` token nélkül is megy.**
Ha a `conventions.md`-ben van `## Sonar` szekció, a `ci-run-review-merge.sh` megköveteli a `SONAR_TOKEN`-t
(`:639-641`, `require_env`, a `--local` ágon kívül), különben `exit 2`; a `--local` csak a `GH_TOKEN`-t
(`:571-580`) és az ágens kulcsát (`:605-618`) váltja ki. A `sonar-gate.py` ezzel szemben a tokent csak akkor
küldi, ha van (`api_get`, `if token:`) — tehát az auth nélküli helyi szerverrel a kapu önmagában működik.
A 12. példa „env var és token nem kell" állítása így Sonarral nem igaz, és a helyi Sonar-használatot a belépő
tiltja le, nem a kapu.

**2.10 Mérve (2026-10-05; SonarQube Community Build 26.5.0, két ideiglenes `podman` konténer, a mérés végén törölve).**
- **A `00` sablon `podman run` parancsával (alapbeállítás) token nélkül semmi nem megy:** a Quality Gate lekérdezés (`/api/qualitygates/project_status`),
  a `/api/issues/search` és a scanner is `401`-et ad (`Failed to query server version … HTTP 401`).
- **`-e SONAR_FORCEAUTHENTICATION=false` mellett** a lekérdezések token nélkül `200`/`404` választ adnak (az olvasás szabad), de a **scanner még így is
  elbukik** (`You're not authorized to analyze this project or … to create it`): a névtelen felhasználónak nincs elemzési és projektlétrehozási joga.
- **Token nélkül akkor megy végig minden, ha a friss szerveren még a `Anyone` csoportnak megadjuk a `scan` és a `provisioning` jogot** (két API-hívás az
  alapértelmezett `admin:admin` fiókkal: `POST /api/permissions/add_group`, mindkettő `204`). Ezután a scanner `ANALYSIS SUCCESSFUL`, és a
  `sonar-gate.py --url … --project-key …` token nélkül `VERDICT: PASS`-t ad.
- **A token parancssorból is előállítható:** `POST /api/user_tokens/generate` (`admin:admin`) ad egy tokent, `200`.
- **„Új kód” frissen (egyetlen projekt):** az első elemzésnél a gate feltétel-listája üres (`conditions: []`, `status: OK`) — nincs alap, amihez viszonyítson, tehát
  az első elemzés üresen zöld. A második elemzéstől az alap az előző elemzés (`period.mode: PREVIOUS_VERSION`), és ekkor már `new_violations` stb. értékelődik
  (a próbában a második elemzés `ERROR` lett 4 új találattal). Ez árnyalja a `centralized-ci.md:333` állítását („az új kód az egész kódbázis”): mért viselkedés
  szerint nem az egészet értékeli, hanem **nincs értékelés** az első elemzésnél.

### A 3. téma mérése (2026-10-04)

**2.11 Mi működik ma központi szerverrel.** A scanner parancsa szabad szöveg a `conventions.md` statikus
ellenőrzési listájában (`static-checks.py`), és a `sonar-gate.py` az URL-t, a projekt kulcsát és a tokent
env varból vagy a `conventions.md` Sonar-szekciójából veszi, tehát egy központi szerverre mutató beállítás ma is
beírható. A `Sonar mode` mező (`central` · `container` · `none`) a doksiban szerepel, de nincs bekötve
(`centralized-ci.md:12`, `:333`).

**2.12 A riport helye egységes.** A `sonar-report.md` / `.html` a `test-report/<val-mappa>/round-NN/` mappába kerül
(`shared-hu/validate-round.md:73-84`); a `<val-mappa>` helyben `validate`, a PR körében `pr-validate`. Ez a
használt Sonar fajtájától független, nem módosul.

**2.13 Hol lehet ütközés.** A riport csak lenyomat, a `sonar-gate.py` a szerver projektjének aktuális állapotát
kérdezi le. A `--branch` kapcsolót (`:140`) a validálás nem adja át. Egy közös, központi projektbe két párhuzamos
ciklus vagy PR elemzése egymást írná felül, és a be nem olvasztott ág a fő ág elemzését módosítaná.

**2.14 A `static-checks.py` egyetlen helyőrzője a `{round}`** (`:147`); ciklus-helyőrző nincs. Egy ciklusonként
változó projekt-kulcs ma sem a scanner parancsába, sem a kapu hívásába nem írható be változatlan szöveggel.

**2.15 Forrás: a Sonar branch-kezelése (webes keresés, 2026-10-04).** A Community kiadás projektenként egyetlen
ágat elemez; a `sonar.branch.name` ott nem támogatott, a branch- és PR-elemzés a Developer és magasabb kiadásoké
([Sonar Community fórum](https://community.sonarsource.com/t/sonar-branch-usage-on-community-edition/16131)). A
plugin nélküli kerülőút: az elemzendő ághoz külön `projectKey`
([fórum](https://community.sonarsource.com/t/how-to-separate-the-branches-in-sonarqube/110621)). A közösségi
`mc1arke/sonarqube-community-branch-plugin` branch-elemzést ad, de a SonarSource nem támogatja
([GitHub](https://github.com/mc1arke/sonarqube-community-branch-plugin)). **Nem mért:** a Developer kiadás „új kód"
definíciója PR-nél, és az „új kód" jelentése egy ciklus első elemzésénél (a `centralized-ci.md:333` szerint egy
előzmény nélküli projektben az egész kódbázis).

### A 4. téma mérése (2026-10-05)

**2.16 Ma kézzel.** A `notify.py` hibaüzenete (`:189-190`) azt kéri: „lokálisan forrásold be a gitignore-olt `.env`-et,
CI-ben a titok-tár injektálja". A `00` sablonja egy `## Környezeti változók` szekciót említ egy projekt szintű
`.env` fájllal (`lang/hu/00-init-project.md:291-293`), a tokent pedig „SOHA ne írd ide, csak a változó nevét"
(`:306`). A `ci-run-review-merge.sh` `CE-PRE` szakasza a változó **nevét** ellenőrzi (`require_env`), az értékét soha
nem írja ki. Betöltő script nincs; a `.gitignore`-t a telepítő nem kezeli a célprojektben (`install-helper.py`).

### Az 5. téma mérése (2026-10-05; olvasás)

**2.17 Mit mér a kód.** `failure-counter.py:7-60` és `shared-hu/validate-loop.md:45-52`: (1) a **közös javítás-számláló** az aktuális
validálás bukott köreit számolja (gyors és teljes kört egyaránt), legfeljebb három javításig; a negyedik bukott kör `exit 3`;
(2) a **tételenkénti ismétlődés-számláló**: ha egy tétel a mostani körrel együtt háromszor bukott az aktuális validálásban,
`exit 4` (nem javítható eset, emberi döntés); (3) a zöld gyors kör nem fogyaszt és nem nulláz; (4) a `--result STOP` lezárja az
aktuális validálást, a következő futás nulláról számol. A teljes menet a `shared-hu/validate-round.md:47-52` ábráján áll.

**2.18 Mi van a doksiban.** A szabályok szétszórva: `docs/hu/quality-gates.md:46-55`, `self-healing-loops.md:127`, `:185`, `:190`,
`full-flow.md:94`, `:191`, `process-diagram.md:134-138`. Nincs benne: (a) a két számláló különbsége (költségvetés és gyors leállás);
(b) hány kör lehet legfeljebb (mérve, lásd 2.24: legfeljebb 7 kör, ha a hurok a leírás szerint megy); (c) miért válthat a piros és a zöld kör (a zöld gyors kör nem PASS, a megerősítő teljes kör bukhat); (d) hogy a STOP után
az ember általi újraindítás új validálás, tehát nulláról számol.

**2.19 Pontatlan megfogalmazás.** `quality-gates.md:55`: „`exit 3`-mal áll meg a harmadik javítás után is bukott **teljes** körnél".
A script szerint a bukott gyors kör is fogyaszt (`validate-round.md:56`, 2. szabály), tehát a negyedik bukott kör — akár gyors,
akár teljes — állítja meg a hurkot. A `validate-loop.md:52` megfogalmazása („a harmadik javítás után sincs zöld teljes kör") ezt
helyesen mondja ki.

### A 6. téma mérése (2026-10-05; olvasás)

**2.20 A módszernek van előzménye.** A `list17` a `03a` élő próbáját már így futtatta: telepített `claude`/`en`, eldobható projekt, a
kimenet a `-tasks.md` pipája mellé (`improve-list17-tasks.md:254`, `:272`). A hét skill nyitott élő próbája a `list17-tasks.md`
`P9`-es pipáinak megjegyzéseiben van (pl. `:232` — `report-bug` és `synchronize-cycle`, „élő futtatás kell hozzá").

**2.21 A skillek fájljai** (`prompts/skills-hu/` és `-en/`): `09a-create-pr.md`, `09b-merge.md`, `manual-test-plan.md`, `report-bug.md`,
`run-tests.md`, `synchronize-cycle.md`, `validate-quick-flow.md`. A fájlnév a telepítésben `as-<név>` parancs lesz.

**2.22 Mi kell a próbákhoz.** `as-create-pr` és `as-merge`: valódi távoli repó és `gh` bejelentkezés (nyitott PR, pipa, beolvasztás); a
többi skill egy eldobható, helyi projekttel megoldható. A `--local` mód és a `secrets/` (`L18-D19`) ezeket a próbákat egyszerűsíti.

**2.23 A `09b` roadmap-lezárásának sorrendje (olvasásból, élesben nem próbálva).** `skills-hu/09b-merge.md:188-194` az `5. Lezárás` lépésben,
a beolvasztás (`4.`, `gh pr merge … --squash`) **után** jelöli a roadmapot (`✅`) és generálja a `cycle-status.md`-t, commit és push
nélkül. A beolvasztás után egy ide írt commit a `main`-be nem jut el. A `ci-run-review-merge.sh`-ban nincs `roadmap` hivatkozás.
A `cycle-status.py` a Merge fázist a roadmap `✅`-jából (`is_roadmap_cycle_closed`), ennek hiányában a git-ág beolvasztottságából
(`is_cycle_branch_merged`, `merge-base --is-ancestor`) állapítja meg; squash merge-nél az ág commitjai nem ősei a `main`-nek, így a
Merge sor FOLYAMATBAN maradhat. Összevetés: a `09-merge-deploy-test.md:334-339` a roadmapot a beolvasztás előtt jelöli és commitolja;
a `09a-create-pr.md:125` szerint a roadmaphoz a `09b` nyúl.

**2.24 A validálási hurok számlálója (mérve 2026-10-05; `failure-counter.py`, szimulált `--result`/`--round-type` bejegyzések egy scratchpad-fájlon).**
- **Négy bukott kör, mind más tétel:** `0`, `0`, `0`, `3` — a negyedik bukott kör (a harmadik gyors) `exit 3`.
- **Piros–zöld váltakozás:** teljes FAIL → gyors PASS → teljes FAIL → gyors PASS → teljes FAIL → gyors PASS → teljes PASS: mind `0`, és a zárás után `--status`:
  „javítási kísérlet: 0/3”. A zöld gyors kör nem fogyaszt, a zöld teljes kör lezárja a validálást.
- **Ugyanaz a tétel háromszor:** `0`, `0`, `4` — a harmadik bukásnál `exit 4`.
- **STOP után:** a `--result STOP` lezárja a validálást; a következő bukás ismét `1/3`-ról indul.
- **A körök legfeljebbi száma:** a script a zöld köröket nem korlátozza; a szabály (a zöld gyors kör után kötelező teljes kör, `validate-round.md`) mellett a leghosszabb menet
  teljes FAIL – gyors PASS – teljes FAIL – gyors PASS – teljes FAIL – gyors PASS – teljes FAIL (`exit 3`) = **7 kör**, vagy ugyanennyi teljes PASS-szal lezárva. A korábbi
  becslés („legfeljebb 8”) ennél több volt.

**2.25 A tesztrepó elérése (mérve 2026-10-05).** `git ls-remote origin` az `ale-spec-test` repón sikeres (`exit 0`, a repó üres), a git a tárolt hitelesítéssel eléri.
A `gh` viszont csak a `GITHUB_TOKEN` környezeti változót ismeri (`berkiadam` fiók, `repo` és `workflow` jog); `gh repo view berkiadamalerant/ale-spec-test` erre
„Could not resolve to a Repository” hibát ad (a repó a `berkiadamalerant` fióké, privát). Az `as-create-pr` és az `as-merge` a `gh`-t használja (`gh pr create`,
`gh pr view`, `gh pr merge`), tehát a próbához a `gh`-nak a `berkiadamalerant` fiókkal vagy egy ahhoz hozzáférő fiókkal kell bejelentkeznie.

### A 7. téma mérése (2026-10-05)

**2.26 Ki veszi figyelembe a `Fázis` oszlopot (mérve a `flowx-token-exchange-java` `cycle-01` planján, `--dry-run`).** `run-tests.py --phase implement` → `unit`,
`coverage`; `--phase validate` → `unit`, `coverage`, `rest-e2e`; `--phase dev-test` → `rest-e2e` — pontosan az oszlop szerint (a projekt `git status`-a nem változott).
Az `analyze-gate-check.py` `PH1` szabálya a cellát kötelezővé és explicitté teszi, az ismeretlen értéket és a deploy-szekció nélküli `dev-test`-et FAIL-ra veti
(`:1996-2021`); a `validate-gate-check.py` `RUN1` szabálya a teljes körben megköveteli a plan minden `validate` fázisú kategóriájának lefutását. A skillek:
a `03b` írja (`<field:f_phase>`), a `06` `--phase implement`-tel, a `07` és a PR köre `--phase validate`-tel, a PR nélküli ciklusvég `--phase dev-test`-tel hívja.

**2.27 Hol látszik a fázis az embernek.** A `TS-NN` fejléc csak a környezetet jelöli (`[local]` / `[remote]`, `EV8`), a fázist nem; az `EV10` kapu a környezeti
címkét a gépi táblával veti össze, a fázisra nincs ilyen. A `lang/hu/07-validate.md` riport-sablonjában a „fázis” szó csak a hiba javasolt fázisánál szerepel
(`:152`, `:168`), a tesztkategóriák fázisánál nem. A `manual-test-plan` sablonjában (`lang/hu/manual-test-plan.md`) a tesztkategória fázisa nem szerepel. A fázist
tehát csak a plan `Gépi futtatási tábla` utolsó oszlopából lehet kiolvasni.

**2.28 A `remote` + `validate` páros (olvasásból).** A `flowx-token-exchange-java` `cycle-01` planján a `rest-e2e` (`remote`) fázisa `validate, dev-test`. A projekt
`conventions.md`-je szerint `PR submission: no`, és a deploy a ciklusvégen, a `/as-merge-deploy-test`-ben történik, a beolvasztás előtt — tehát a `validate` után. A
validálás ezért a még nem telepített állapoton is futhat; ha az előző telepítés él, a táblában lévő `Előfeltétel` health-check átmegy, és a teszt a régi verziót
ellenőrzi. Ha a ciklus saját telepítése (itt a `P-OPENSHIFT-DEPLOY`) már az implementálásban megtörténik, a páros rendben van — ezt a `tasks.md` mondja meg, nem mértem.
Nincs kapu, amely a `remote` kategória `validate` fázisát a telepítés időrendjéhez kötné. A `conventions.md`-ben viszont van `Futó verzió lekérdezése` parancs
(`oc get deployment … -o jsonpath=…image`), ami erre használható.

### A 8. téma mérése (2026-10-05)

**2.29 Hol van leírva a deploy.** (1) A projekt `conventions.md`-jének `## Deploy a teszt-környezetre` szekciója — a `00` állítja elő egy kérdéssel és sablonnal
(`lang/hu/00-init-project.md:159-173`, a kérdés horgonya `deploy-kerdes`); mezői: `Cél-környezet`, `Build és deploy parancs` (`{version}` helyőrzővel), `Csomag-címke`,
`Health-check`, `Rollout-időkorlát`, `Visszaállító parancs` (üresen a deploy NEM indul), és az opcionális `Futó verzió lekérdezése`. (2) A `09-merge-deploy-test.md` 3. lépése
(`:168-190`): megerősítés → deploy → health-check → dev-teszt → bizonyíték a `test-report/dev-test/` mappába; a deploy a beolvasztás előtt, a léptetés után fut. (3) A
`dev-test` fázis érvényessége: a `run-tests.py` és az `analyze-gate-check.py` csak akkor engedi, ha a `Build és deploy parancs` valós parancs. (4) A dokumentáció: `docs/hu/conventions.md:21`
(egy felsorolás-pont), `full-flow.md:108`, `:246`, `alespec-sdlc.md:16`, `cycle-artifacts.md:31`. Csak a PR nélküli ágon érvényes; PR-es úton a deploy a projekt CI/CD-jéé.

**2.30 Ami ciklusonként nem tér vissza.** A `03a`, `03b`, `04`, `06` közül csak a `03b` olvassa a deploy-szekciót, és ott is csak a `dev-test` fázis érvényességéhez. A plan
`Környezeti koordináták` (KO1) szekciója és a `Végrehajtási sorrend` nem mondja ki, hogy a ciklus végén telepítés lesz, mi a parancs forrása, és mely sorok futnak utána. Ha a
ciklus maga is telepítési lépést tervez (mint a `flowx-token-exchange-java` `cycle-01` `P-OPENSHIFT-DEPLOY` szakasza), az a `conventions.md` parancsától függetlenül, külön leírásként él, és eltérhet tőle.
A `Futó verzió lekérdezése` mező opcionális, és csak a `09` említi — az `L18-D41` ezért nem építhet rá kötelezően.

**2.31 A deploy-szekció szerkezete és a gépi olvasói (mérve).** A `flowx-token-exchange-java` `conventions.md`-jében a szekció lapos: néhány `**Mező:** érték` sor és egy hosszú tiltó mondat
(„Szigorú környezeti korlát”), csoportosítás nélkül; hiányzik belőle az előfeltételek leírása (bejelentkezés, eszközök, titkok, hálózat), a build és a telepítés külön lépése, az elvárt
eredmény és az ellenőrzés módja. A gépi olvasók a sorokat egyenként, szabályos kifejezéssel keresik (`run-tests.py:314-315` és `analyze-gate-check.py:2243-2246`: a `## Deploy…` szekción
belül egy `^\s*[-*]?\s*\*\*Mező:\*\*` alakú sor); a `### …` al-címsor nem szakítja meg a szekciót (`line.startswith("## ")` a `### `-ra nem igaz), így al-címsorokkal csoportosított szekció a
mai olvasókkal is változatlanul olvasható. A `09` a mezőket név szerint használja (`skills-hu/09-merge-deploy-test.md:172`); a `Visszaállító parancs` üresen blokkolja a deployt.

## 3. Lezárt döntések

- **`L18-D1` — a `tasks.md` státusza a `06` ideje alatt `Implementálásra kész` marad.** Az
  `implement_in_progress` állapot megszűnik. *(A Felhasználó döntése: státuszt nem írunk át
  „közben"; a haladás a pipákból látszik.)*
- **`L18-D2` — a `06` státusz-szekciója (`:358-362`, HU és EN)** egyetlen státuszváltást ír le: ha minden
  task `[x]`, a `tasks.md` → `ready_for_validate`, és ez a záró commit része. Az „Implementálás közben" sor
  törlődik. A belépő kapu (`:40`) változatlan, és így a megszakadás utáni folytatás is átmegy rajta (2.5). Ugyanezt a szekciót érinti az `L18-D9` is (a záró commit kiegészítése).
- **`L18-D3` — a `reopen-on-input.md` `04` sora** (HU `:17`, EN `:18`): az `implement_in_progress` kikerül a
  „kész, ha a státusza" felsorolásból. Az újranyitás menete nem változik.
- **`L18-D4` — a `lang/status-keys.json`** `implement_in_progress` kulcsa HU és EN szeletben is törlődik.
  Minden olvasóját az `L18-D2`–`D3` már eltávolította (2.2), a `lang-parity-check.py` ezt méri.
- **`L18-D5` — a `cycle-status.py` nem kap új státuszismeretet.** A teljes flow Megvalósítás sora a
  `ready_for_implement` állapotban FOLYAMATBAN marad (ez ma is így van, `:402`); a Task lista sora KÉSZ.
  A haladást a `count_checkboxes` adja a sorba (`(48/65)`); a kiírás formája `L18-D8`.
- **`L18-D6` — a státusz a fázist dönti el, a pipa csak a részletet.** A pipák nem írhatják felül a fejlécet
  (nem lesz „minden pipa kész → Megvalósítás KÉSZ"): a fázis lezárását a `06` státuszírása és a záró
  commit jelzi, az önbevallás-tiltás elve szerint. A pipák csak a `(kész / összes)` kijelzést adják.
- **`L18-D7` — régi ciklusok: a keret nem foglalkozik velük.** Az `Implementálás folyamatban` fejlécű
  `tasks.md` a keret egy korábbi generációjából való (a `cycle-41` is ilyen). Nincs
  visszafelé-kompatibilitási kód, nincs átírási útmutató a termékben. *(A Felhasználó döntése, 2026-10-04.)*
- **`L18-D8` — a haladás kijelzése: csak a Megvalósítás soron, `FOLYAMATBAN (kész/összes)` alakban.**
  Mind a terminál-kimenetben (`print_cycle_phases`), mind a generált `cycle-status.md` táblájában
  (`render_cycle_status`), a teljes és a quick-flow ciklusban egyaránt. A szám a `count_checkboxes`-ből
  jön. A commitolt `cycle-status.md` frissességét az `L18-D9` biztosítja. *(A Felhasználó döntése, 2026-10-04.)*
- **`L18-D9` — a `06` záró commitja újragenerálja a `cycle-status.md`-t.** Mérés (2026-10-04): a
  `cycle-status.py --write`-ot a `01`–`05`, `07`, `09`/`09a`/`09b`, az `as-manual-test-plan`, az `as-report-bug` és
  az `as-synchronize-cycle` hívja a fázis-záró commit előtt; a `06` és a `08` nem (a `skills-hu/06-implement.md`-ben
  és a `08-doc-sync.md`-ben nincs `cycle-status.py` hivatkozás). A `06` záró commitja (`:361-365`, HU és EN) kiegészül:
  `python3 <platform-scripts-mappa>/cycle-status.py specs/cycle-NN-<cycle-name> --write` a státuszírás után, a
  `cycle-status.md` pedig bekerül a `git add` listájába. A `06` taskonkénti commitjai **nem** generálnak:
  a szám a `06` végén és a következő fázis (`07`) záró commitjánál kerül a commitolt fájlba, a terminál-kimenet
  közben is friss. *(A Felhasználó döntése, 2026-10-04.)*
  **Nem tartozik ide:** a `08` és a quick-flow — az ő `--write`-hiányuk külön mérés és külön döntés (nem ennek a körnek a témája).

- **`L18-D10` — a `centralized-ci.md` új példát kap: lokális futás helyi Sonarral (podman).** *(A Felhasználó
  kérése.)* HU és EN. Tartalma: a Sonar indítása a `00` sablonja szerint, `SONAR_HOST_URL` / `SONAR_PROJECT_KEY`,
  majd `--local --dry-run` és `--local`. Kimondja, mi **nem** kell: `GH_TOKEN`,
  `ANTHROPIC_API_KEY` / `CLAUDE_CODE_OAUTH_TOKEN`, a git push tokenje, a `SONAR_TOKEN` (`L18-D11`). A példa a `Sonar mode: local` beállítással fut (`L18-D29`).
  A parancsokat a doksiba csak azután írom, hogy egy próba-projekten lefuttattam őket (podman, a `--local`
  bejelentkezésekkel). Az új példa sorszáma a 12. után jön, a későbbieké és a hivatkozásoké ennek megfelelően tolódik.
- **`L18-D11` — `--local` alatt a `SONAR_TOKEN` nem kötelező** *(a Felhasználó döntése: a helyi Sonar podmanban,
  auth nélkül fut, ahogy a validálásban is)*, **a `Sonar mode: local` esetén** (`L18-D18`, `D29`); a `central` módban a token `--local` alatt is kötelező. A 12. példa állítása és a *Lokális mód* táblája ennek megfelelően
  egészül ki: Claude-hoz, GitHubhoz, git-pushhoz és a helyi Sonarhoz sem kell token. CI-módban (`--local` nélkül)
  a `SONAR_TOKEN` kötelező marad.
- **`L18-D12` — a belépő `--local` módban nem követeli a tokent, hanem előre ellenőrzi a Sonar elérését**
  *(ágens-javaslat)*. A `ci-run-review-merge.sh` `CE-PRE` szakaszában (`:639-641`): `--local` esetén token nélkül a
  `require_env` kimarad; helyette egy olcsó próba (a `sonar-gate.py` hívása a kapu előtt, vagy egy
  `/api/system/status` lekérdezés a host URL-re) mondja meg a drága ágens-futás **előtt**, hogy a szerver elérhető,
  és hogy a projekt Quality Gate-je auth nélkül lekérdezhető. Ha nem: `exit 2`, a teendővel (`L18-D14`). Indok: egy központi, hitelesítést kérő Sonarra mutató `--local` futás különben a
  validálás közepén bukna, token nélkül, drága körök után. A `sonar-gate.py` változatlan.
- **`L18-D13` — a `00` sablonja és a `:333` bekezdés.** A `:333` egy mondatot kap: a helyi podmanos Sonar a
  fejlesztő saját döntése a gépén, nem a `container` mód. A `00` sablon `podman run` parancsa a 2.10 mérés
  szerint **nem elég** a `SONAR_FORCEAUTHENTICATION=false`-szal: a scannernek is jog kell. Hogy a helyi szerver token nélkül vagy automatikusan előállított tokennel fut, `Q8`.
- **`L18-D14` — ha `--local` alatt a Sonar auth nélkül nem érhető el, a belépő a `CE-PRE`-ben megáll `exit 2`-vel** *(a Felhasználó
  az ajánlást fogadta el)*, és kiírja a teendőt: a Sonar indítása auth nélkül (a `00` sablon `podman run` parancsa), vagy a
  `SONAR_TOKEN` megadása. A futás nem indul el token nélkül azzal a reménnyel, hogy a validálás Sonar-lépése majd bukik.

- **`L18-D15` — ebben a körben a keret nem kezel branchet a Sonarban.** *(A Felhasználó döntése.)* A központi Sonarnál
  nem használjuk a `sonar.branch.name`-et, a `sonar.pullrequest.*`-ot és a `--branch`-et: így Community kiadáson is működik,
  és nem kell plugin. A keret külső, nem támogatott plugint nem ajánl. **A fizetős (Developer+) kiadás branch- és PR-elemzése
  nincs kizárva, csak külön, későbbi körre marad.** Indokai: (1) a gépen nincs fizetős Sonar, így az nem próbálható ki, és
  kipróbálatlan parancs nem kerül a doksiba; (2) a változó nem egy mező: a fejlesztő gépén ág-elemzés, a PR körében
  PR-elemzés kell, szolgáltatónként (GitHub, Azure) eltérő `sonar.pullrequest.*` paraméterekkel, és az „új kód" a
  cél-ághoz viszonyítva fut — mindez a `validate` és a `pr-validate` mappa között is külön kezelést kíván; (3) a kör már
  hat témából áll. **A kapu nyitva marad:** a `Sonar mode` mező (`L18-D29`) és a közös kulcsképzés (`L18-D28`) úgy készül,
  hogy egy későbbi `Branch analysis` mező (`sonar.branch.name` a scanner parancsában, `--branch` a kapunak, a ciklusonkénti
  kulcs helyett) ráférjen, és ez a kör ezt semmivel nem zárja el.
- **`L18-D16` — központi Sonarnál minden ciklus saját projekt-kulcsot kap** *(ágens-javaslat)*, így két ciklus vagy PR
  elemzése nem ütközik, és a `main` elemzése nem sérül. A kulcs alakja és a beírás módja: `L18-D28`.
- **`L18-D17` — a riport helye és formája változatlan** (2.12): a `test-report/<val-mappa>/round-NN/` mappa a helyi és
  a központi Sonarnál is ugyanaz, a `validate` és a `pr-validate` között sincs különbség.
- **`L18-D18` — a `Sonar mode` mező bekötése** *(ágens-javaslat; véglegesítve: `L18-D29`)*: `local` (az `L18-D10`–`D14`
  podmanos, auth nélküli szerver) · `central` (token kötelező, ciklusonkénti projekt-kulcs) · `none`. Az `L18-D11`
  pontosodik: a `SONAR_TOKEN` `--local` alatt csak a **helyi, auth nélküli** szervernél marad el, a `central` módban
  kötelező — ezt az `L18-D12` előzetes ellenőrzése már kezeli.

- **`L18-D19` — a célprojekt gyökerében egy `secrets/` mappa él, benne egy `README.md`-vel** *(a Felhasználó döntése)*, akkor is,
  ha csak egyetlen titokfájl van benne. A README leírja, mi van a mappában, mi a fájlok alakja, ki tölti be, és mit nem szabad
  vele tenni (commitolni, megosztani, az ágensnek megmutatni). Csak a nevek szerepelnek benne, érték sosem.
- **`L18-D20` — a mappa tartalmaz titkot, bármilyet, a Sonar tokenjét is** *(a Felhasználó döntése)*: név–érték párok
  (`NÉV=érték`). A Claude- és GitHub-hitelesítés `--local` alatt továbbra is a helyi bejelentkezésből jön (`L18-D11`),
  oda csak az kerül, aminek nincs helyi bejelentkezése; de a mappa nem zárja ki ezeket sem.
- **`L18-D21` — a betöltés scriptekben történik, nem shell `source`-szal** *(ágens-javaslat)*. A `source` kódot hajt végre
  (idézőjelek, `$(…)`, `set -x` naplózás), ezért egy kis betöltő olvassa a sorokat szövegként, és csak exportál: egy
  Python-modul (a többi script `import`-tal használja, mint a `lang_keys`-t) és egy megfelelő bash-függvény a
  `ci-run-review-merge.sh`-hoz. Szabályai: (1) CI-ben vagy ha az env var már be van állítva, **az env var nyer**, a fájl nem
  írja felül; (2) csak a nevet írja ki, az értéket soha; (3) hiányzó fájl nem hiba (a CI így fájl nélkül fut).
- **`L18-D22` — az ágens nem olvashatja a titokfájlokat** *(ágens-javaslat)*. A `.gitignore` szabály: `secrets/*` és
  `!secrets/README.md`; a telepítő beírja a célprojekt `.gitignore`-jába. A promptok csak változónevekre hivatkoznak. Az
  ágens olvasási jogát a platform beállítása zárja ki a README kivételével (pl. a Claude Code `permissions.deny`
  szabálya a `secrets/**` útvonalra) — a telepítő állítja be: `L18-D25`.
- **`L18-D23` — a hivatkozás a változó nevével történik**: a `00` sablon `## Környezeti változók` szekciója és a
  `notify.py` hibaüzenete a `secrets/` mappára mutat a „forrásold be a `.env`-et" helyett.
- **`L18-D24` — a kódfázisok záró commitja előtt egy gyors ellenőrzés védi a `secrets/` mappát** *(a Felhasználó döntése, 2026-10-05)*: ha a `secrets/` alatt
  követett fájl van a `README.md`-n kívül (`git ls-files secrets/`), a fázis `exit 1`-gyel megáll, és kiírja a teendőt (`git rm --cached`, a fájl marad a
  lemezen). Indok: a `write-scope-check.py` a tervezési fázisok záró commitja előtt fut, és ott a ciklus mappáján kívüli változásként a `secrets/`-et is elkapja;
  a `06` és a `07` kódcommitjainál viszont nem fut, ott csak a `.gitignore` és az ágens olvasási tilalma védene. A hely: a `06` záró commitja, a `07` és az
  `as-validate-quick-flow` záró commitja (`shared/phase-commit.md`), a quick-flow záró commitjai és a `ci-run-review-merge.sh` bizonyíték-push lépése (`CE6`).
  A pontos hely-lista és az ellenőrzés alakja (új mód a `write-scope-check.py`-ban, vagy külön kis script) a végrehajtás része, a `P2` csomagban.
- **`L18-D25` — a telepítő beírja az ágens olvasási tilalmát** *(a Felhasználó döntése)*: ahol a platform beállítása
  ismer ilyen szabályt (Claude Code: `permissions.deny` a `secrets/**` útvonalra, a `secrets/README.md` kivételével), oda
  a telepítő felveszi; ahol nem, ott a README írja le, mit kell a fejlesztőnek kézzel beállítania. A telepítő a célprojekt
  `.gitignore`-jába is beírja a `secrets/*` + `!secrets/README.md` szabályt.
- **`L18-D26` — a betöltő kódja a script-mappában él, nem a `secrets/` mappában** *(ágens-javaslat)*. A `secrets/` kizárólag
  adat (a titokfájl) és a README: a `secrets/*` gitignore-szabály egy ott élő scriptet is kizárna a repóból, az ágens
  olvasási tilalma pedig összekeveredne a futtathatósággal. A Python-betöltő (`secrets_env.py`) a `prompts/scripts/`-ben
  áll a `lang_keys.py` mellett, és oda települ, ahová a többi script (`.claude/scripts` stb.); a bash-függvény a
  `prompts/ci/ci-run-review-merge.sh`-ban (`.ci/`). A scriptek az indulásukkor hívják: `sonar-gate.py`, `notify.py`,
  `static-checks.py` (a scanner a gyermekfolyamatként örökli az env varokat), a `ci-run-review-merge.sh`.
  Így az érték a scripten belül marad: az ágens a `python3 sonar-gate.py` kimenetét látja, a token értékét nem.
- **`L18-D27` — a dokumentáció frissítése a kör része** *(a Felhasználó kérése: ez külön jegyzendő)*. Minden téma
  (`L18-D1`–`D38`) érintett dokumentációs szakasza HU és EN nyelven frissül, és a `docs-tree-check.py` zöld. A `secrets/`
  (4. téma) esetén a mérés (`grep` a titok-, `.env`- és `SONAR_TOKEN`-hivatkozásokra, 2026-10-05) a következő fájlokat
  adta, ezek átnézendők: `ale-spec-directory-structure.md` (az új mappa, a README és a script-mappa betöltője),
  `docs/{hu,en}/installation.md` (a telepítő új lépése: `.gitignore` és `permissions.deny`),
  `docs/{hu,en}/centralized-ci.md` (a titkok táblája, a lokális mód példái), `docs/{hu,en}/conventions.md`
  (a `## Környezeti változók` szekció), `docs/{hu,en}/cycle-artifacts.md`, `docs/{hu,en}/living-docs.md`,
  `docs/{hu,en}/self-healing-loops.md`, `README-HU.md` / `README.md`. A 2. és 3. téma doksi-érintettsége az
  `L18-D10`–`D13`, `D18` alatt van felsorolva; az 1. téma `implement_in_progress`-hivatkozása a `docs/`-ban nem ad találatot, a `cycle-status` új kijelzésének (`L18-D8`, `D9`) doksi-érintettsége viszont **mérendő** (a `cycle-status` leírása a `docs/`-ban), és az `L18-D37` a `09b`/`09a` leírásait érinti.
- **`L18-D28` — a ciklus a projekt-kulcsba egy új `{cycle}` helyőrzővel kerül** *(a Felhasználó döntése)*. A scanner
  parancsában (a `conventions.md` statikus ellenőrzési listájának `sonar` sora) `{cycle}` áll, mint ma a `{round}`; a
  `static-checks.py` és a `sonar-gate.py` **ugyanabból a közös szabályból** képzi a kulcsot (`<projekt-kulcs>-cycle-NN`),
  így nem térhet el. A szabály helye (egy közös függvény, amit mindkettő hív) és a pontos alak a végrehajtás része;
  a `00` sablon központi Sonarra szóló példája és a doksi (`L18-D27`) ezt mutatja.
- **`L18-D29` — a `Sonar mode` mező most kerül be** *(a Felhasználó döntése)*: a `conventions.md` `## Sonar` szekciójába, a
  `00` sablonjába és a `status-keys.json`-ba (HU és EN), értékei `local` · `central` · `none`. A belépő
  (`ci-run-review-merge.sh`, `CE-PRE`) és a `sonar-gate.py` ebből dönt: `local` → nincs token-követelés (`L18-D11`,
  `D12`), de az előzetes elérés-ellenőrzés fut (`L18-D14`); `central` → a `SONAR_TOKEN` kötelező (a `secrets/` fájlból
  vagy env varból, `L18-D19`–`D21`) és a `{cycle}`-kulcs (`L18-D28`); `none` → a réteg kimarad, és ez látszik a riportban.
  **Implicit fallback nincs:** hiányzó vagy ismeretlen érték `exit 2`, a teendővel. A mező nélküli, régi `## Sonar`
  szekció (ma a megléte kapcsol be mindent) a keret egy korábbi generációja — kompatibilitási ág nincs (`L18-D7`).
  A `centralized-ci.md` `:12` és `:333` bekezdésében a 🚧 jelölés megszűnik (`L18-D27`).

- **`L18-D30` — a validálási hurok egy összefoglaló szakaszt kap** *(a Felhasználó kérése)* a `docs/{hu,en}/self-healing-loops.md`
  4.5-ös szakaszában (a hurok mechanikája ott él; a `quality-gates.md:55` oda mutat). Tartalma: (1) a két számláló és a különbségük
  — a közös javítás-számláló a költségvetés (három javítás), a tételenkénti ismétlődés-számláló a gyors leállás (ugyanaz a tétel
  háromszor); (2) hány kör lehet legfeljebb (mérve: 7), és mi a bukott és a zöld körök viszonya; (3) egy lefutott példa-ábra a piros–zöld
  váltakozásról (teljes FAIL → javítás → gyors FAIL → javítás → gyors zöld → teljes FAIL → … → teljes PASS), a kör típusával
  és a számlálók állásával körönként; (4) hogy a STOP utáni újraindítás új validálás. A szakasz a `helyben` (`validate`) és a PR
  körére (`pr-validate`) egyaránt érvényes, és ezt kimondja.
- **`L18-D31` — a pontatlan mondat javul** (2.19): `quality-gates.md:55` HU és EN — a hurok a **negyedik bukott körnél** áll meg (akár
  gyors, akár teljes), nem csak a „bukott teljes körnél".
- **`L18-D32` — a leírást a futtatás igazolja.** A doksiba a körök számát és a példa-ábrát csak azután írom, hogy a `failure-counter.py`-t és
  a `round-log.py`-t egy próba-ciklus tényleges (szimulált, `--result FAIL`/`PASS` bejegyzésekkel) menetén lefuttattam, és a mért
  kilépő kódok egyeznek a leírással. **Mérve 2026-10-05 (2.24):** a kilépő kódok egyeznek a leírással; a körök legfeljebbi száma 7 (nem 8). A doksi ezt a mért számot írja.

- **`L18-D33` — minden hét skill élő próbát kap** *(a Felhasználó döntése)*: telepített `claude`/`en` (a `list17` módszere szerint), eldobható projekten,
  valódi ágenssel. A próba a kör **utolsó** csomagja, a többi téma (`L18-D1`–`D32`, `D37`) megvalósítása után fut, így egyben regressziós ellenőrzés is a
  `cycle-status.py`, a `secrets/`, a `Sonar mode` és a validálási hurok módosításaira.
- **`L18-D34` — skillenként a forgatókönyv és az elfogadás** *(ágens-javaslat; a Felhasználó átnézi)*:

| skill | forgatókönyv | elfogadás |
|---|---|---|
| `as-create-pr` (09a) | tiszta, felküldött ciklus-ág, `PR submission: yes`; majd piszkos munkafával is | nyitott PR, a roadmap még nyitott, a `cycle-status.md` commitolva; piszkos fán a skill megáll |
| `as-merge` (09b) | a nyitott PR-en: a validálás kihagyható (`skipped.md`) esettel, javítható hibával, és merge-ütközéssel | a fő branch és a léptetés után a `pr-validate/` kör, beolvasztás; ütközésnél `exit 2` és hibaleírás; **a roadmap `✅` és a `cycle-status.md` a `main`-en is ott van a beolvasztás után** (`L18-D37`), a `cycle-status.py` Merge sora KÉSZ, squash merge-ben is |
| `as-manual-test-plan` | teljes flow ciklus (`analyze` PASS) és quick-flow ciklus (`Implementálásra kész`), `tervezett` és `as-built` mód | a `manual-test-gate-check.py` zöld, `TG-NN` csoportok konkrét hívásokkal, kétirányú `DoD-NN` lefedettség |
| `as-report-bug` | Ág 1 (teljes és quick-flow) és Ág 2 (felfüggesztés + visszatérés) | `bugfix-XX/bug-report.md`, vagy `suspended.md` + új ciklus-ág; a roadmap-sor `bugfix for MM` |
| `as-run-tests` | egy kategória `local` környezetben; majd a `test-runs/` útvonal átadása a `dod-check.py`-nak | `test-runs/<kategória>/<időbélyeg>/` fa, `latest.json`, `"cycle": null`; a `dod-check.py` `exit 2`-vel visszautasít |
| `as-synchronize-cycle` | A ág (`suspended.md`), B ág (be nem dolgozott `bugfix-XX/`), C ág (a fő branch előrébb) | a jelölő törölve, a friss fő branch behozva, a skill megmondja az újrajárandó fázist; felülírt jóváhagyott artefaktum nincs |
| `as-validate-quick-flow` | PASS; javítható hiba; három javítás után is bukó hiba; `kör-mappa: pr-validate`, `javíthat: nem` | `validation-report.md`, `round-NN/`, PASS esetén `tasks.md` → `Kész`; bukásnál `failed-validation-NN.md` |

- **`L18-D35` — a próba eredménye a `-tasks.md`-ben és a naplóban rögzül** skillenként: mit futtattam, mi lett, a kimenet fontos sorai. Ha a próba
  hibát talál, az új döntésként (`L18-D49`-től) kerül a listába és ebben a körben javul; ha a javítás a kör hatókörén kívül esik, a lista kimondja.
- **`L18-D36` — a próba az 5. téma számlálóit is kipróbálja** (`L18-D32`): az `as-validate-quick-flow` három javítás utáni bukó esete a
  `failure-counter.py` valódi `exit 3` / `exit 4` kimenetét adja, amit a doksi leírása a mérésből vesz át.
- **`L18-D37` — a `09b` roadmap-lezárása és a `cycle-status.md` a beolvasztás ELŐTT kerül a ciklus ágára** *(ágens-javaslat; a Felhasználó
  felvételre adott jelet)*. A sorrend: a merge-kapu (`3.`) zöld → a `✅` a roadmapban és a `cycle-status.py --write` → commit és push a
  ciklus ágára → a beolvasztás (`4.`). Így a lezárás a PR része, és a `main`-en is ott van. A `ci-run-review-merge.sh` ugyanezt a
  lépést kapja a `CE7` és a `CE8` között (`CE11`: a skill és a script lépései együtt változnak). **Megállásnál** (a `Megállás` szakasz) a
  roadmap érintetlen marad. A `L18-D34` `as-merge` próbája ezt méri. Ha az élő próba mást mutat, új döntés váltja.
- **`L18-D38` — a PR-skillek (`as-create-pr`, `as-merge`) próbájának helye a Felhasználó eldobható tesztrepója** *(a Felhasználó döntése, 2026-10-05)*:
  helyi mappa `/home/adam/repositories/Alerant/ale-spec-test`, távoli címe `https://github.com/berkiadamalerant/ale-spec-test.git`. A Felhasználó
  kimondta: ez az ágens homokozója, benne bármi megtehető — de **csak a próba idejére**; a specifikáció alatt nem nyúlunk hozzá. Mérés
  (2026-10-05, olvasás): a repó üres (a `main` ágon nincs commit), a `gh` a `berkiadam` fiókkal van bejelentkezve (`GITHUB_TOKEN`
  környezeti változóból), a távoli tulajdonos viszont `berkiadamalerant`. **Mérve (2.25):** a git eléri a repót, a `gh` (a `berkiadam` fiókkal) nem — a bejelentkezés kérdése `Q9`. **A `Q9` megoldása (a Felhasználó döntése, 2026-10-05):** a `berkiadamalerant` fiókban egy repóra szűkített fine-grained token készült (`ale-spec-test`, lejárat: 2026-10-12). A token értéke **nem kerül** a listába, fájlba vagy memóriába; a próba idejére a Felhasználó `GH_TOKEN` környezeti változóként adja a munkamenetnek. A token a beszélgetésben egyszer látszott, ezért a próba végén (vagy lejáratkor) visszavonandó. **A próba első lépése (nem futott le):** `gh repo view` és `gh api repos/…` (csak olvasás) a tokennel — a mért jogosultságok (Contents, Pull requests, Commit statuses írás), a squash merge engedélyezettsége és az ághoz tartozó védelem; hiányzó jog esetén a Felhasználó a tokent bővíti. A repó
  kezdeti tartalma (a telepített keret, `conventions.md`, egy `PR submission: yes` ciklus) a próba első lépése. A próba hibái az `L18-D49`-től számozódnak.
- **`L18-D39` — a helyi Sonart kétféleképp lehet használni, mindkettő támogatott és kipróbálandó** *(a Felhasználó döntése, 2026-10-05; a `Q8` lezárása)*:
  **(A) token nélkül:** a `podman run` kapja a `-e SONAR_FORCEAUTHENTICATION=false` kapcsolót, és a friss szerveren a `Anyone` csoport megkapja a `scan` és a
  `provisioning` jogot (két API-hívás); ekkor a scanner és a `sonar-gate.py` token nélkül fut (2.10). **(B) automatikusan előállított tokennel:** egy API-hívás
  (`POST /api/user_tokens/generate`) tokent ad, ez a `secrets/` fájlba kerül `SONAR_TOKEN` néven (`L18-D19`–`D21`), és a scanner, valamint a kapu ezt használja.
  A `Sonar mode: local` (`L18-D29`) mindkettőre érvényes. A belépő viselkedése (`L18-D12`, `D14`): ha a `SONAR_TOKEN` be van állítva, a kapu azt használja; ha
  nincs, az előzetes elérés-ellenőrzés auth nélkül fut, és `exit 2`, ha a szerver nem engedi. A `centralized-ci.md` példája (`L18-D10`) mindkét utat megmutatja, a
  beállító parancsokkal együtt; segédscript a beállításhoz ebben a körben nem készül *(ágens-javaslat)*. A két utat külön próbára vesszük (P3 és P7).
- **`L18-D40` — a validálási riport és a `run-tests.py` kimenete kiírja kategóriánként a környezetet és a fázist** *(ágens-javaslat)*. A riport lépés-táblája (a
  `lang/hu/07-validate.md` sablonja) egy sort kap minden lefutott kategóriára a `Környezet` és a `Fázis` értékével, a `results.json`-ból; így a kör után látszik, melyik
  teszt melyik fázisban és hol futott. Hogy a `round-log.py` ma milyen adatot kap a lépésről, a végrehajtáskor mérendő.
- **`L18-D41` — új figyelmeztetés a `remote` + `validate` párosra (`EV11`)** *(ágens-javaslat)*. Az `analyze-gate-check.py` WARN-t ad, ha egy nem-lokális kategória fázisa
  `validate`, és a plan nem mondja ki, hogy a céltelepítés a validálás előtt megtörténik: vagy a `Tervezett módosítások` ciklus-szintű telepítése az implementálásban, vagy
  az `Előfeltétel` a futó verziót ellenőrzi (a `conventions.md` `Futó verzió lekérdezése` parancsával). FAIL helyett WARN, mert a telepítés időrendje nem minden
  tervből gépileg eldönthető. A `03b` a `Fázis` cella szabályába ajánlást kap: a `remote` kategória alapértelmezett fázisa a `dev-test`; `validate` csak kimondott
  telepítés-sorrenddel.
- **`L18-D42` — a `03b` és a `lang`-blokkok szövege** *(ágens-javaslat)*: a `<field:f_phase>` bekezdés (`skills-hu/03b-write-test-plan.md:336` és `-en`) kimondja az `L18-D41`
  ajánlását és hogy a `TS-NN` mellett a fázis a gépi táblából olvasható; a `Végrehajtási sorrend` szakasz kiemeli, melyik lépés telepít.
- **`L18-D43` — a dokumentáció válaszol a kérdésre: melyik teszt melyik fázisban fut** *(a Felhasználó kérdése)*. `docs/{hu,en}/cycle-artifacts.md` (a plan táblái) és
  `quality-gates.md`: a `Fázis` oszlop az egyetlen forrás, kik olvassák (`run-tests.py`, `PH1`, `RUN1`), hol látszik (a riport, `L18-D40`), és a `remote` + `validate` páros
  figyelmeztetése (`L18-D41`). A plan-oldali címke nem készül (`L18-D44`).
- **`L18-D44` — a `TS-NN` fejléc nem kap fázis-címkét** *(a Felhasználó döntése, 2026-10-05; a `Q10` lezárása)*: a fázis a plan gépi futtatási táblájában marad, az egyetlen
  forrás. Az ember a validálási riportból (`L18-D40`) és a doksiból (`L18-D43`) látja; új szintaxis és új kapu-szabály (címke ↔ tábla) nem készül. Az `EV8`/`EV10` változatlan.
- **`L18-D45` — a plan `Környezeti koordináták` szekciója kimondja a ciklusvég telepítését** *(a Felhasználó igénye: ez minden ciklusban visszatérő információ legyen; a megoldás ágens-javaslat)*.
  Ha a projekt `PR submission: no` és a `conventions.md`-ben van valós `Build és deploy parancs`, a `03a`/`03b` a `<sec:environment_coords>` alá egy `Telepítés` alszakaszt ír: (1) hogy a
  telepítés a ciklusvégen, a `09`-ben történik, a validálás után; (2) a parancs forrása a `conventions.md` szekciója (**hivatkozás, nem másolat** — az érték egy helyen él); (3) mely `Fázis: dev-test`
  sorok futnak utána; (4) ha a ciklus maga módosítja a telepítési folyamatot, a `Tervezett módosítások` megmondja, eltér-e a `conventions.md` parancsától, és miért. Az `analyze-gate-check.py`
  WARN-t ad, ha ez a szekció hiányzik (az `L18-D41` `EV11`-jével együtt, WARN és nem FAIL, mert a hiány nem mindig hiba). PR-es úton (`PR submission: yes`) a szekció nem kötelező.
- **`L18-D46` — a dokumentáció egy helyen leírja a teszt-környezeti telepítést** *(ágens-javaslat)*: a `docs/{hu,en}/conventions.md` egy-pontos leírása szakasszá bővül (a mezők, az `{version}` helyőrző,
  a visszaállító parancs szerepe, a `Futó verzió lekérdezése` ajánlott a `remote` + `validate` párosnál, `L18-D41`), a `full-flow.md` és a `cycle-artifacts.md` pedig erre hivatkozik. Hangsúlyozza,
  hogy ez csak a PR nélküli ágon érvényes, és hogy minden ciklus terve hivatkozik rá (`L18-D45`).
- **`L18-D47` — a `conventions.md` deploy-szekciója al-címsorokkal csoportosított, szerkezetes lesz** *(a Felhasználó igénye; a mezőlista ágens-javaslat)*. A `00` sablonja (`lang/{hu,en}/00-init-project.md`)
  és a `status-keys.json` az alábbi csoportokat adja; a **meglévő mezők neve és alakja változatlan** (`**Mező:** érték`, lista- vagy sima sorként), tehát a mai olvasók (`run-tests.py`,
  `analyze-gate-check.py`, `09`) és a lapos, régi szekciók tovább működnek:
  - `### Hova` — `Cél-környezet` (klaszter, névtér, elérés), `Engedélyezett célok` (csak ezek érinthetők; a mai „Szigorú környezeti korlát” mondat helye);
  - `### Előfeltételek` — `Hozzáférés` (belépés módja), `Előfeltétel-ellenőrzés` (parancs és elvárt eredménye, pl. a bejelentkezés és a névtér), `Szükséges eszközök`, `Szükséges titkok`
    (változónevek, a `secrets/` mappából, `L18-D19`), `Hálózat`;
  - `### Előállítás` — `Build és deploy parancs` (a gépi olvasók ezt keresik), `Csomag-címke`, `Csomag tárolója`;
  - `### Ellenőrzés` — `Health-check` (parancs és **elvárt eredmény**), `Futó verzió lekérdezése` (és hogy a `VERSION`-nel kell egyeznie), `Rollout-időkorlát`;
  - `### Visszaállítás` — `Visszaállító parancs`, `Mikor használandó`.
  Az új mezők mind opcionálisak, kivéve a mai kötelezőket (`Build és deploy parancs`, `Visszaállító parancs`). Egy összefoglaló táblázatot (lépés – parancs – elvárt eredmény – hiba esetén)
  a szekció **nem** kap: az a mezők duplikációja lenne, és elcsúszna tőlük; a sorrendet a csoportok adják.
- **`L18-D48` — a `09` az új mezőket használja, ha vannak** *(ágens-javaslat)*: a deploy megerősítése **előtt** lefuttatja az `Előfeltétel-ellenőrzés` parancsot (gyors bukás, ha nincs belépve vagy rossz a névtér);
  a health-check után az **elvárt eredményt** veti össze a kimenettel; ha van `Futó verzió lekérdezése`, összeveti a `VERSION`-nel (a rossz verzió a dev-teszt bukása előtt kiderül). A mezők hiányában a `09`
  viselkedése a mai. A `00` interjúja (`deploy-kerdes` horgony) a csoportok szerint kérdez rá, egyszerre egy csoportra.

- **`L18-D49` — a próba talált hibák, javítva ebben a körben:** (1) a `round-log.py step` a kategória-lépés „elindult" sorát az `(környezet · fázis)` utótag előtti névre is illeszti (különben árva sor maradt; a `07` és a quick-flow validálás próbája); (2) a `secrets-check.py` hibaüzenete a projekt nyelvén szól (az `as-manual-test-plan` próbája); (3) a `sonar-gate.py` megvárja a szerver háttérfeldolgozását (a `P3` próbája, `L18-D32` melléktermék); (4) a `ci-run-review-merge.sh` ma először zárja a roadmapot (`CE7/b`, a `P4` próbája).
- **`L18-D50` — a próba talált hibák, a körön KÍVÜL (későbbi körre):** `manual-test-gate-check.py`: `MG5` quick-flow ciklusban `DoD-NN`-t követel, ahol nincs; `MG9` az `http` blokk mellé `curl`-t követel (a skill csak a fordított irányt írja elő); az `MG7` as-built ellenőrzés üresen is átmegy, ha az útvonalak listában állnak; a `cycle-status.py` quick-flow ciklusnál nem mutatja a kézi tesztterv sorát; az `as-synchronize-cycle` `Validálásra kész` állapotú quick-flow ciklust az `as-quick-flow`-ra irányítja az `as-validate-quick-flow` helyett; additív merge-ütközés kezelése nincs kimondva; a `09b` 2/c nem fedi a `ds22-gate-check.py` `exit 2`-jét (nincs `docs-generated/`); a javítás utáni írás-hatókör kapu a kör közben írt `validation-report.md`-t is listázza; a kategória-sor `(környezet · fázis)` utótagját semmi nem kényszeríti ki; a scriptek és a CI-napló kimenete angol projektben is magyar; a commit-üzenet formátumát és a kör időbélyegét (`date`) az ágens választja. Az `as-merge` interaktív változata merge-ütközésnél nem ír `failed-validation-NN.md`-t (csak a CI-belépő, `pr-round.py describe`) — ez a prompt szerinti tervezett viselkedés, az elfogadási szöveg volt pontatlan.

- **`L18-D51` — a `09b` elfogadja az üres `reviewDecision`-t, ha a szolgáltató beolvaszthatónak mondja** (`CLEAN` · `HAS_HOOKS` · `UNSTABLE`), és `UNKNOWN`-nál legfeljebb egy percig újrakérdez; minden más állapot továbbra is megállít. A valódi GitHub-próba találta (védelem nélküli privát repó).
- **`L18-D52` — `--local` módban a `ci-run-review-merge.sh` a cél-ágat a PR-ből olvassa** (`gh pr view --json baseRefName`), nem az `origin/HEAD`-ből, ha nincs `AS_BASE_REF`.

## 4. Elvetett alternatívák

- **A `cycle-status.py` bővítése az `Implementálás folyamatban` ismeretével** (Task lista → KÉSZ, Megvalósítás
  → FOLYAMATBAN). Elvetve: a tünetet kezeli, a 2.5 hibát nem, és egy olvasó nélküli állapotot tart életben.
- **A pipákból levezetni a fázis-állapotot** (`checked == total` → KÉSZ). Elvetve: a fejléc-státusz a
  kapuk bizonyítéka (`L18-D6`); a pipa egy `[CHECK]`-nél vagy kézi szerkesztésnél hamis lehet.
- **A `06` belépő kapujának kibővítése a két értékre** (`ready_for_implement` vagy `implement_in_progress`).
  Elvetve: kezelné a 2.5 hibát, de a haladásjelző státusz továbbra is felesleges lenne.
- **A `cycle-status.py` argumentum-feloldása** (`41` / `cycle-41` → mappa). Elvetve a scriptben: a
  szkript a skilltől mindig teljes mappanevet kap (`skills-hu/cycle-status.md:55`). Ha ez kell, a
  skill szövegének dolga, és ebben a körben nem téma.

- **Sonar (2.–3. téma):** (a) a `Sonar mode: container` (egy futásra elindított szerver CI-ben) — elvetve: előzmény nélkül az „új kód" az egész kódbázis,
  a gate csendben mást mér (`centralized-ci.md:333`); (b) a `SONAR_PROJECT_KEY` env var a ciklusonkénti kulcshoz — elvetve: a scanner és a kapu kulcsa
  eltérhetne (`L18-D28`); (c) a közösségi `mc1arke/sonarqube-community-branch-plugin` — elvetve: nem a SonarSource támogatja (`L18-D15`); (d) a Sonar
  token elhagyása `--local` alatt minden módban — elvetve: a központi szerverhez a token kell (`L18-D18`).
- **`secrets/` (4. téma):** (a) shell `source` a titokfájlra — elvetve: kódot hajt végre, a `set -x` kiírhatja az értéket (`L18-D21`); (b) a betöltő a
  `secrets/` mappában — elvetve: a `secrets/*` gitignore-szabály kizárná a repóból (`L18-D26`); (c) a titokfájl az ágens számára olvasható —
  elvetve: az érték a beszélgetés naplójába kerülne (`L18-D22`, `D25`); (d) a Claude- és GitHub-token a `secrets/`-be — nem kötelező: `--local` alatt a
  helyi bejelentkezés kiváltja (`L18-D20`).
- **Élő próba (6. téma):** (a) a PR-skillek próbája helyi „bare" repóval — elvetve: a `gh pr` parancsok és a szolgáltatói pipa nem próbálhatók; (b) a
  fizetős Sonar branch-elemzés ebben a körben — elvetve (`L18-D15`).

## 5. Nyitott kérdések

Nincs nyitott kérdés.

- **`Q8`** lezárva: `L18-D39` (a helyi Sonar token nélkül és automatikus tokennel is használható, mindkettő kipróbálandó).
- **`Q9`** lezárva: `L18-D38` (fine-grained token a tesztrepóra; a használata a próba része).

- **`Q10`** lezárva: `L18-D44` (a `TS-NN` fejléc nem kap fázis-címkét).

Lezárt kérdések: `Q1` → `L18-D8`, `Q2` → `L18-D7`, `Q3` → `L18-D14`, `Q4` → `L18-D28`, `Q5` → `L18-D29`, `Q6` → `L18-D25`, `Q7` → `L18-D38`, `Q8` → `L18-D39`, `Q9` → `L18-D38`, `Q10` → `L18-D44`.

**Végrehajtás előtt még mérendő:** a Developer kiadás „új kód” definíciója PR-nél (`2.15`, csak a későbbi branch-körhöz kell), és hogy be van-e kapcsolva a squash merge
az `ale-spec-test` repón (a próba első lépése, `L18-D38`). **Mérve:** a telepítő a `prompts/scripts/` összes `*.py` és `*.sh` fájlját másolja, a repó-karbantartó eszközök kizárási listájával
(`install-helper.py:209-229`) — az új `secrets_env.py` külön lépés nélkül települ.

## 6. Végrehajtás (a Felhasználó jelére) és ellenőrzés

A végrehajtás **csak a Felhasználó kifejezett jelére** indul. Sorrend (a `-tasks.md` pipái ezt követik):

- **P1 — az 1. téma** (`L18-D1`–`D9`): (1) `06` HU+EN (`D2`, `D9`), (2) `reopen-on-input` HU+EN (`D3`), (3) `status-keys.json` (`D4`), (4) `cycle-status.py` a
  `(kész/összes)` kijelzéssel (`D5`, `D8`), (5) ellenőrzés lent.
- **P2 — a `secrets/` (4. téma)** (`L18-D19`–`D26`): `secrets_env.py` és a bash-függvény; a kódfázisok `secrets/`-ellenőrzése (`D24`); a betöltés a scriptekbe; a telepítő (`.gitignore`, `permissions.deny`,
  a `secrets/README.md`); a `00` sablon és a `notify.py` hibaüzenete. **Előbb**, mert a Sonar-token betöltése erre épül.
- **P3 — a Sonar (2.–3. téma)** (`L18-D10`–`D18`, `D28`, `D29`): a `Sonar mode` mező, a `{cycle}` helyőrző és a közös kulcsképzés, a belépő `--local` ága és az
  elérés-ellenőrzés, a `00` sablon. Mérve (2.10). A helyi Sonar mindkét útja (`L18-D39`) külön ellenőrzendő: token nélkül és automatikus tokennel.
- **P4 — a `09b` roadmap-sorrend** (`L18-D37`): a skill és a `ci-run-review-merge.sh` `CE7`–`CE8` között (`CE11`: együtt változnak).
- **P5 — a validálási hurok leírása** (`L18-D30`–`D32`): előbb a szimulált mérés, utána a doksi.
- **P5b — a tesztek fázisa (7. téma)** (`L18-D40`–`D43`): a riport-sor (`D40`), az `EV11` figyelmeztetés (`D41`), a `03b` szöveg HU+EN (`D42`), a doksi (`D43`, a `P6`-ban).
- **P5c — a deploy a ciklus tervében (8. téma)** (`L18-D45`, `D46`): a `03a`/`03b` szöveg HU+EN, az `analyze-gate-check.py` WARN, a doksi (`D46`, a `P6`-ban).
- **P5d — a deploy-szekció szerkezete (8. téma)** (`L18-D47`, `D48`): `00` sablon és interjú HU+EN, `status-keys.json`, a `09` skill HU+EN; a gépi olvasók változatlanságának ellenőrzése.
- **P6 — a dokumentáció** (`L18-D27`): minden érintett fájl HU+EN, és `docs-tree-check.py` zöld.
- **P7 — az élő próba** (`L18-D33`–`D36`, `D38`): utolsó csomag; a hibák az `L18-D49`-től.
- **P8 — a lezárás:** a fejléc állapota VÉGREHAJTVA, a napló, a `meta-improve-prompts.md` új bekezdése és script-tábla-frissítése, a végső ellenőrzés együtt.

Ellenőrzés, csomagonként is, a végén együtt:
1. `lang-parity-check.py` default + `--strict`; `product-text-check.py`; `docs-tree-check.py`.
2. `grep -rn "implement_in_progress\|Implementálás folyamatban\|Implementation in progress" prompts docs` — nincs találat a termék fáin (a lezárt `improve-list*.md` fájlok kivételével).
3. A `cycle-status.py` próbája a scratchpadben, három `tasks.md`-vel: `ready_for_implement` 0 pipával, résszel, és `ready_for_validate`-tel — mindkét flow-ban.
4. A `06` belépő kapu próbája: megszakadt futás (`ready_for_implement`, részleges pipák) — a folytatás átmegy rajta.
5. **Quick-flow:** igaz-e ugyanez (2.4: ott nem volt az állapot, a szabály nem vihető át; a telepített `as-quick-flow` mérete mindkét nyelven ≤ 445 sor marad).
6. **Mindkét prompt-nyelvi fa** (`-hu` és `-en`) átvezetve; az ágens-kontraktus (`called_by`) nem változott, vagy naprakész.
7. A `secrets/` próbája: a betöltő env var nélkül, env var mellett (az nyer), hiányzó fájllal; az értéket sehol nem írja ki (kimenet-ellenőrzés).
8. A helyi Sonar két útja (`L18-D39`): (A) token nélkül, (B) automatikus tokennel — mindkettőnél friss konténer, scanner, `sonar-gate.py`, majd `ci-run-review-merge.sh --local --dry-run`; a kimenet egyezik a doksi példájával.
9. Az élő próba (`P7`) eredménye a `-tasks.md`-ben és a naplóban.

## 7. Napló

- **2026-10-04** — a lista megkezdve. A mérés (2.1–2.6) lefutott; a `cycle-41` `tasks.md`-je
  és a `06` belépő kapuja olvasva. `L18-D1` a Felhasználó döntése, `D2`–`D6` ágens-javaslat.
- **2026-10-04** — a `Q1` és `Q2` lezárva: `L18-D8` (kijelzés a Megvalósítás soron) és `L18-D7` (régi ciklusokkal nem foglalkozunk) a Felhasználó döntése.
- **2026-10-04** — `L18-D9` felvéve (a Felhasználó döntése): a mérés kimutatta, hogy a `06` záró commitja nem generálja újra a `cycle-status.md`-t; az `L18-D8` korábbi, „minden fázis-záró commitnál frissül” állítása pontatlan volt, javítva.
- **2026-10-04** — a 2. téma felvéve a tervbe (a Felhasználó kérése): `L18-D10`–`D13`, nyitott: `Q3`. Végrehajtás nem történt.
- **2026-10-04** — a Felhasználó pontosított: `--local` alatt a Sonarnak sem kell token (`L18-D11`). A korábbi „kód nem változik” megállapítás visszavonva: a belépő `--local` ága módosul (`L18-D12`).
- **2026-10-04** — `Q3` lezárva: `L18-D14` (a belépő a futás elején áll meg, ha a Sonar auth nélkül nem érhető el).
- **2026-10-04** — a 3. téma felvéve a tervbe (a Felhasználó kérése): mérés `2.11`–`2.15`, döntések `L18-D15`–`D18` (`D15` a Felhasználó döntése, a többi ágens-javaslat), nyitott: `Q4`, `Q5`. A Sonar branch-kezeléséről webes keresés készült (2.15).
- **2026-10-05** — a 4. téma felvéve a tervbe (a Felhasználó kérése): `L18-D19`–`D24` (`D19`, `D20` a Felhasználó döntése), nyitott: `Q6`.
- **2026-10-05** — `Q6` lezárva (a Felhasználó döntése): `L18-D25` (a telepítő beírja a tilalmat); a betöltő helye `L18-D26` (a script-mappában, nem a `secrets/` mappában).
- **2026-10-05** — `L18-D27` felvéve (a Felhasználó kérése): a dokumentáció frissítése minden témánál a kör része; a `secrets/` témához a mért fájllista rögzítve.
- **2026-10-05** — `Q4` lezárva (a Felhasználó döntése): `L18-D28` (új `{cycle}` helyőrző, a kulcsot egy közös szabály képzi).
- **2026-10-05** — `Q5` lezárva (a Felhasználó döntése): `L18-D29` (a `Sonar mode` mező most kerül be). A lista nyitott kérdés nélkül áll.
- **2026-10-05** — `L18-D15` átírva (a Felhasználó jóváhagyásával): a fizetős branch- és PR-elemzés nincs kizárva, csak későbbi körre marad; az okok és a nyitva hagyott kapu rögzítve.
- **2026-10-05** — az 5. téma felvéve a tervbe (a Felhasználó kérése): mérés `2.17`–`2.19`, döntések `L18-D30`–`D32`. A validálási hurok leírása a `self-healing-loops.md` 4.5-ös szakaszában készül.
- **2026-10-05** — a 6. téma felvéve a tervbe (a Felhasználó kérése): mérés `2.20`–`2.22`, döntések `L18-D33`–`D36` (`D33` a Felhasználó döntése), nyitott: `Q7`.
- **2026-10-05** — `L18-D37` felvéve (a Felhasználó jelére): a `09b` roadmap-lezárása a beolvasztás után történik, és nem jut a `main`-re (olvasásból); a javaslat a sorrend megfordítása; az `as-merge` próbájának elfogadási feltétele is kiegészült.
- **2026-10-05** — `Q7` lezárva (a Felhasználó döntése): `L18-D38` (a próba helye az `ale-spec-test` repó; az üres állapot és a fióknév-eltérés mérve, a jogosultság végrehajtás előtt ellenőrizendő).
- **2026-10-05** — a mérések lefutottak: `2.10` (a helyi Sonar token nélkül csak további beállításokkal megy, az alapbeállítás `401`; az „új kód” az első elemzésnél üres), `2.24` (a hurok számlálója egyezik a leírással, legfeljebb 7 kör), `2.25` (a `gh` nem éri el a tesztrepót). Nyitott: `Q8`.
- **2026-10-05** — `Q9` lezárva (a Felhasználó döntése): `L18-D38` (fine-grained token a tesztrepóra, lejárat 2026-10-12; a használata és az ellenőrzése a próba része, a lista és a memória a token értékét nem tartalmazza).
- **2026-10-05** — `Q8` lezárva (a Felhasználó döntése): `L18-D39` (a helyi Sonar token nélkül és automatikus tokennel is támogatott, mindkettőt le kell tesztelni). A lista nyitott kérdés nélkül áll.
- **2026-10-05** — a 7. téma felvéve a tervbe (a Felhasználó kérésére): mérés `2.26`–`2.28`, döntések `L18-D40`–`D43` (ágens-javaslat; `D43` a Felhasználó kérdéséből), nyitott: `Q10`. A próba hibáinak számozása az `L18-D49`-től indul.
- **2026-10-05** — `Q10` lezárva (a Felhasználó döntése): `L18-D44` (a `TS-NN` fejléc nem kap fázis-címkét). A próba hibáinak számozása az `L18-D49`-től indul. A lista nyitott kérdés nélkül áll.
- **2026-10-05** — a 8. téma felvéve a tervbe (a Felhasználó kérdésére): mérés `2.29`–`2.30`, döntések `L18-D45`, `D46` (ágens-javaslat a Felhasználó igénye alapján). A próba hibáinak számozása az `L18-D49`-től indul.
- **2026-10-05** — a Felhasználó kérte a deploy-szekció szerkezetesebbé tételét: mérés `2.31`, döntések `L18-D47`, `D48` (a mezőlista ágens-javaslat). A próba hibáinak számozása az `L18-D49`-től indul.
- **2026-10-05** — a Felhasználó jelére a végrehajtás indult. **P1 kész:** `06` HU+EN (az „Implementálás közben” sor törölve, a záró commit `cycle-status.py --write` + `cycle-status.md`), `reopen-on-input` HU+EN, `status-keys.json`, `cycle-status.py` (`FOLYAMATBAN (kész/összes)` a Megvalósítás soron, mindkét flow-ban; a `--write` fájl is). Ellenőrzés: `lang-parity-check` default + strict, `docs-tree-check`, `product-text-check` zöld; a `grep` a termék fáin üres; a scratchpad-próba (3 `tasks.md` × 2 flow) a várt kijelzést adta.
- **2026-10-05** — **P2 kész** (a Felhasználó: ne álljak meg a teljes végrehajtásig): `secrets_env.py` (szövegként olvas, env var nyer, csak a nevet írja ki), a bash `load_secrets` a `ci-run-review-merge.sh`-ban, bekötve a `sonar-gate.py`, `notify.py`, `static-checks.py` és a CI-belépő elejére; új `secrets-check.py` (`git ls-files secrets/`, `exit 1`) a `phase-commit.md` 2.a lépéseként (07, tervezési fázisok), a `06`, a `validate-quick-flow`, a `quick-flow` lezárásában és a CI `CE6`-ban; telepítő: `secrets/README.md` (`lang/<L>/secrets-readme.md`), `.gitignore`, Claude Code `permissions.deny`. **Eltérés a `D25`-től:** a deny-szabály a README-t is tiltja (`Read/Edit(./secrets/**)`), mert a Claude Code deny-szabálya kivételt nem ismer; a README a fejlesztőnek szól. A `00` sablon és a `notify.py` üzenete a `secrets/`-re mutat. Próbák: betöltő env var nélkül/mellett/hiányzó mappával, bash-párja, az érték sehol nem látszik, követett `secrets/local.env` → `exit 1`; a telepítés idempotens; az `as-quick-flow` 443 (HU) / 445 (EN) sor.
- **2026-10-05** — **P4 kész:** `09b` HU+EN — a sorrend merge-kapu → (`roadmap-close.py` + `cycle-status.py --write` + `secrets-check.py`, commit, push a ciklus ágára) → a szolgáltatói állapot → beolvasztás; megálláskor a roadmap érintetlen (ha a szolgáltatói jóváhagyásra várás áll meg, a lezárás már az ágon van — kimondva). **Pontosítás a D37-hez:** a `ci-run-review-merge.sh` eddig a roadmapot egyáltalán nem zárta (a `09b` ágens tette); új `roadmap-close.py` (idempotens, `exit 1`, ha nincs címsor) és `CE7/b` a `CE7` és `CE8` között; mivel a push új head SHA-t ad, a zöld pipa az új SHA-ra is kikerül (különben a kötelező check hiányozna a `--match-head-commit` merge-nél). A `09a` szövege konzisztens. A Merge sor KÉSZ-ének mérése a `P7` `as-merge` próbájában marad.
- **2026-10-05** — **P3 kész:** `sonar_common.py` (a `Sonar mode` olvasása — hiányzó/ismeretlen érték `exit 2`, `cycle-NN` kulcsképzés, elérés-ellenőrzés), `status-keys.json` `f_sonar_mode`, `static-checks.py` (`{cycle}`, `--cycle`, `none` → kihagyva), `sonar-gate.py` (mód, `central` → `<kulcs>-cycle-NN` + kötelező token, `none` → `VERDICT: SKIPPED`), `CE-PRE` mód szerint (`local --local` → elérés-ellenőrzés token nélkül; `local` CI-ben és `central` → token kötelező), a `00` sablon HU+EN (mód, két út, `{cycle}`), `validate-steps` SKIPPED-ág. **Élő próba podmannal (SonarQube Community, a Felhasználó `sonarqube` konténeréhez nem nyúltam):** (A) `SONAR_FORCEAUTHENTICATION=false` + `Anyone` `scan`/`provisioning` → scanner OK, `sonar-gate.py` PASS token nélkül, `--local --dry-run` `exit 0`, kimondva `Sonar (local): elérhető`; (B) alapbeállítású szerver: token nélkül a belépő `exit 2` (`401`), az API-ból generált token a `secrets/` fájlban → scanner (`-Dsonar.token=$SONAR_TOKEN`), kapu PASS, dry-run `exit 0`; a token értéke sehol nem került a riportba/naplóba; `central`: token nélkül `exit 2`, két ciklus két külön projekt (`probe-cycle-01`, `probe-cycle-02`); leállított szerver és hiányzó mód `exit 2` teendővel. **Próba-hibák (javítva):** (1) a scanner feltöltése után a kapu a szerver háttérfeldolgozása előtt `NONE`-t kapott, és hamis `FAIL-THRESHOLD`-ot adott → `sonar-gate.py` megvárja az elemzést (`/api/ce/component`, `--wait`, alap 120 s); (2) a sablon `Projekt kulcs (…)` sorát a régi parser nem ismerte fel → `read_url_and_key`; (3) SELinuxos gépen a scanner kötete `:z`-t kér (a sablon jelzi). Az `as-quick-flow` 443/445 sor.
- **2026-10-05** — **P5 kész:** `docs/{hu,en}/quality-gates.md` — a hurok a negyedik bukott körnél áll meg (gyors és teljes egyaránt); `self-healing-loops.md` 4.5 — a két számláló, legfeljebb 7 kör (a leghosszabb menet), a példa-tábla, PR-kör, STOP utáni újraindítás. A szimulált menet (`failure-counter.py`, 2 ciklusmappán) a leírást igazolta: a hat körös példa mind `exit 0`, a leghosszabb menet hetedik köre `exit 3`.
- **2026-10-05** — **P5b kész:** mérés — a `round-log.py step` szabad szöveget kap (nincs adat-átvétel), a `results.json` kategóriánként már hordozza a `kornyezet` és `fazis` mezőt, a `run-tests.py` kimenete viszont a fázist nem írta ki → most kiírja (`@ <környezet> · fázis: …`); a `validate-round.md` (HU+EN) kategóriánként külön lépés-sort ír elő környezettel és fázissal, a `07-validate` riport-sablon példasorai ezt mutatják; `analyze-gate-check.py` `EV11` (WARN; PR-es projektben nem szól; az `Előfeltétel` verzió-ellenőrzése vagy a "validálás előtt" kimondott sorrend felmenti); `03b` HU+EN (a `remote` alapfázisa `dev-test`, a `TS-NN` fejléc nem kap címkét, a `Végrehajtási sorrend` kiemeli a telepítő lépést). Próba a `flowx-token-exchange-java` `cycle-01` planjának scratchpad-másolatán: a mai (`dev-test`-only) terv nem kap hamis jelzést; `validate, dev-test`-re átírva az `EV11` figyelmeztet, `PR submission: yes` mellett nem. Az `as-quick-flow` mérete nem változott. A `manual-test-plan` sablonja a fázist nem tartalmazza — nem része a körnek.
- **2026-10-05** — **P5c kész:** `03a` HU+EN — új `Telepítés` alszakasz a `Környezeti koordináták` alatt (a ciklusvégi `09`-beli telepítés, a parancs forrása hivatkozással, a `dev-test` sorok, a ciklus saját telepítés-módosítása); `status-keys.json` `plan_deployment`; `03b` HU+EN nevesíti a `dev-test` sorokat; `analyze-gate-check.py` `EV12` (WARN). Próba a `flowx-token-exchange-java` `cycle-01` planján (scratchpad-másolat): a WARN megjelenik; `PR submission: yes` mellett és alszakasszal nem szól. Az `as-quick-flow` nem érintett.
- **2026-10-05** — **P5d kész:** `00` sablon HU+EN — a deploy-szekció al-címsorokkal (`Hova` · `Előfeltételek` · `Előállítás` · `Deploy-ellenőrzés` · `Visszaállítás`) és az új opcionális mezőkkel; a meglévő mezők neve/alakja változatlan; a `deploy-kerdes` interjú csoportonként, egyszerre egy csoportra kérdez; `status-keys.json` 5 szekció- és 8 mező-kulcs; `09` HU+EN (előfeltétel-ellenőrzés a megerősítés ELŐTT, elvárt health-eredmény összevetése, futó verzió ↔ `VERSION`; az új mezők hiányában a mai viselkedés). **Eltérés a D47 szövegétől:** az ellenőrzés csoport címsora `Deploy-ellenőrzés` (EN `Deploy verification`), mert a `lang-parity-check` [11.5] kétigazság-szabálya a status-kulcs értékét minden fájlban keresi, és az `Ellenőrzés` szó a `07-validate` HU sablonjában más értelemben is szerepel. Gépi olvasók: `run-tests.py` `deploy_command` és `analyze-gate-check.py` `deploy_command` ugyanazt adja a lapos és a szerkezetes szekción is (scratchpad, két `conventions.md`). Az `as-quick-flow` 443/445 sor.
- **2026-10-05** — **P6 kész (dokumentáció, HU+EN):** `conventions.md` (Sonar mode, Környezeti változók/`secrets/`, a deploy-szekció al-címsorai, új szakasz: *Deploy a teszt-környezetre: a telepítés egy helyen*), `cycle-artifacts.md` (a `Fázis` oszlop az egyetlen forrás, ki olvassa, a riportban látszik, `EV11`/`EV12`), `quality-gates.md` (`Sonar mode`, `SKIPPED`), `centralized-ci.md` (új 13. példa a helyi Sonarról két úttal; a 12. példa és a Lokális mód táblája pontosítva; a 🚧 megszűnt a `Sonar mode`-nál; `container` kimondva nem megvalósítottnak; a titkok táblája és a `secrets/` leírása; `CE7/b` a lépés-táblában és az ábrán; a példák 14. és 15. sorszámmal; a **mért** viselkedés felülírta a régi „friss szerveren az új kód az egész kódbázis” állítást — az első elemzésnél a gate üres), `installation.md` (`secrets/`, `.gitignore`, `permissions.deny`), `ale-spec-directory-structure.md` (új scriptek, `secrets/`, a roadmap-lezárás helye), `full-flow.md`, `skills-and-agents.md` (09b sorrend, `cycle-status` `(kész/összes)`). A `docs-tree-check` fejléc-horgonya: a `—` nem szerepelhet a hivatkozott fejlécben (a script és a GitHub másképp képez slugot) → a cím kettősponttal. `docs-tree-check.py`, `product-text-check.py`, `lang-parity-check.py` (default + strict) zöld.
- **2026-10-05** — **P7 lefutott** (három háttérágens, telepített `claude`/`en`, eldobható projektek): `as-run-tests` PASS; `as-validate-quick-flow` PASS, javítható hiba, `pr-validate` + `javíthat: nem` rendben, az `exit 3`/`4` scriptből hajtva; `as-manual-test-plan`, `as-report-bug`, `as-synchronize-cycle` minden ágon rendben; `as-create-pr` és `as-merge` **gh-csonkkal és helyi bare origin-nel** (a `GH_TOKEN` nem állt rendelkezésre, így a valódi `ale-spec-test` repón nem futott): nyitott PR, squash merge, a `main`-en a roadmap `✅`, VERSION 0.2.0, Merge sor `DONE`; merge-ütközésnél megállás, a `main` érintetlen; `ci-run-review-merge.sh --local --dry-run` `exit 0`, a nem-dry futás happy path `exit 0`, ütközésnél `exit 2` és `failed-validation-01.md`. A hibák: `L18-D49` (javítva), `L18-D50` (a körön kívül).
- **2026-10-05** — **P8: a lista VÉGREHAJTVA.** Nyitva marad: a PR-skillek próbája a valódi GitHub-tesztrepón (a csonk helyett), és a tesztrepó tokenjének visszavonása (a Felhasználóra vár). Nem commitoltam.
- **2026-10-05** — **Élő próba a valódi GitHub-tesztrepón** (`berkiadamalerant/ale-spec-test`, fine-grained token; a Felhasználó tmux-ból indította a beágyazott `claude`-ot, én a képernyőt és a GitHubot néztem). (1) `as-create-pr`: a `PR #1` nyitott, a roadmap nyitott, a `cycle-status.md` commitolva. (2) **Valódi hiba, javítva (`L18-D51`):** az `as-merge` a védelem nélküli privát repón megállt, mert a `reviewDecision` üres, a `mergeStateStatus` pedig `UNKNOWN` volt, a `09b` pedig csak `APPROVED`-et fogadott el (a saját PR-t nem is lehet jóváhagyni); a `09b` most elfogadja az üres `reviewDecision`-t `CLEAN`/`HAS_HOOKS`/`UNSTABLE` mellett, `UNKNOWN`-nál egy percig újrakérdez. Javítás után az `as-merge` végigment: a `PR #1` `MERGED`, a `main`-en egy squash commit, a roadmap `✅`, `VERSION` `0.2.0`, a Merge sor `DONE` (D37 valódi GitHubon igazolva). (3) `ci-run-review-merge.sh --local` teljes futás (valódi `as-validate` zöld körrel): `PR #2` `MERGED`, a pipa `success` a bizonyíték-commiton és a `CE7/b` utáni új SHA-n is, a `main`-en roadmap `✅`, `0.2.0`, `pr-validate/`, Merge és PR validation `DONE`. (4) **Valódi hiba, javítva (`L18-D52`):** `--local` módban a cél-ág az `origin/HEAD`-ből jött, ami a klónban a feature ágra mutatott (`cél-ág: feature/cycle-01-health`, téves kihagyási döntés) — most a PR `baseRefName`-éből olvassa. (5) Merge-ütközés: a CI-belépő `exit 2`, `failed-validation-01.md` (javasolt fázis: nincs, emberi döntés), PR-komment, piros pipa, a `main` érintetlen, a léptetés visszaállt; az interaktív `as-merge` ugyanott helyesen megállt, és nem oldotta fel, hanem megkérdezte. (6) A token kezdetben nem tudott PR-t és commit statust írni (`Resource not accessible`), a skill helyesen megállt; a Felhasználó bővítette. **Nem futott valódi GitHubon:** az `as-create-pr` piszkos munkafás esete, a javítható hiba valódi javító hurokkal a PR-körben (a csonkos próbán és a zöld CI-körön kívül), forkos PR, Azure.
- **2026-10-05** — **Valódi GitHub-próba, második kör.** (1) `as-create-pr` piszkos munkafán: megállt a munkafa-ellenőrzésnél és megkérdezett; PR nem nyílt, push nem történt. (2) **Valódi javító hurok a PR-körben** (`ci-run-review-merge.sh --local`, a teszt `"OK"` ≠ `"ok"` hibával): a `CE5` 1. kör teljes FAIL → `implement-fixer` → gyors PASS → teljes PASS (javítási kísérlet: 1), PR-komment a javításról (javított tétel, bizonyíték-mappák, „futtass `git pull`-t”), pipa a bizonyíték-commiton és a `CE7/b` utáni új SHA-n, `PR #4` `MERGED` (`exit 0`); a `main`-en a javított kód, `VERSION` `0.2.0`, roadmap `✅`, `pr-validate/` három körrel, Merge és PR validation `DONE`. Nyitva: forkos PR és Azure (valódi szolgáltatón nem futott), a tesztrepó tokenjének visszavonása.
- **2026-10-05** — **Valódi GitHub-próba, quick-flow a PR-körben** (`cycle-02_quick-flow_greeting`, kései hiba: `farewell` felkiáltójel nélkül; `ci-run-review-merge.sh --local`): a `CE5` az `as-validate-quick-flow`-t futtatta a `pr-validate/` mappába — teljes FAIL → javítás → gyors PASS → teljes PASS (javítási kísérlet: 1), RUN1 kapu zöld, a generált dokumentáció kapuja kimaradt (quick-flow), PR-komment, pipa a bizonyíték-commiton és a `CE7/b` utáni SHA-n; a `PR #5` `MERGED` (`exit 0`); a `main`-en a javított kód, `VERSION` `0.3.0`, a roadmapban `## Cycle 02 — Greeting (quick-flow) ✅`, `tasks.md` `Done`, a `cycle-status.py` `Status: DONE`, a PR validation sor `DONE`. A quick-flow névvel a `roadmap-close.py` és a `cycle-status.py` hibátlanul dolgozik. Nem futott valódi szolgáltatón: forkos PR, Azure.

