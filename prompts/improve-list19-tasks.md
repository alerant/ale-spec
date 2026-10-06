# `list19` — feladatlista és állapot

> A `prompts/improve-list19.md` minden döntésének és érintett fájljának végrehajtási állapota.
> `[x]` = kész, `[ ]` = hátra van. Minden tétel mellett a forrás (`L19-Dn`, `Qn`, szakaszszám).
> A csomagolást és a sorrendet a forrásdokumentum **6.** szakasza rögzíti (`P1`–`P8`, köztük `P2b`, `P2c`); a csomagok sorrendje itt is az.
> **Minden csomag végén:** `lang-parity-check.py` (default + `--strict`) · `docs-tree-check.py` ·
> `product-text-check.py` · ágens-változásnál `sync-gemini-agents.py` (előbb írás, utána `--check`) · napló-sor a forrás 7.-ében.
> A quick-flow-t a kör nem érinti (nincs fixere); a telepített `as-quick-flow` mérete mindkét nyelven ≤ 445 sor marad — a végén egyszer mérve.
> **A végrehajtás csak a Felhasználó kifejezett jelére indul**, csomagonként. Commit csak kérésre. Branch: `improve-list19`.

---

## A. Tervezés (a forrásdokumentum)

- [x] Hatókör (0.1), indíték (1.), a mért állapot (2.1–2.9, köztük 2.1/b és 2.7/b)
- [x] Konzisztencia-ellenőrzés a forráson és ezen a listán (2026-10-06)
- [x] Döntések (3.: `L19-D1`–`D7`), elvetett alternatívák (4.)
- [x] Végrehajtási csomagok és sorrend (6.)
- [x] `Q1` → `D5/a` most, a vágás később · `Q2` → 60 hívás (`D2/iv`) · `Q3` → szó szerinti átadás (`D3/a`, `D1/e`) · `Q4` → EN `toolNames` kapuval (`D4`) · `Q5` → `flash` + `low` marad
- [x] Mérés: a jelentés állításai egyenként (`2.1`)
- [x] Mérés: a fixer és az orchestrátor futási naplója (`2.1/b`) — 45 hívás; a fő ok az orchestrátor hibás többlet-konkrétuma; a szerkesztési hibák oka a behúzás; a lassulás szolgáltatói
- [x] Mérés: a `plan-fixer` összetétele (`2.2`) és a kapu önmagyarázó kimenete (`2.3`)
- [x] Mérés: a `toolNames` nem kötelező (`2.1/b e`); az EN tükör az `init commit` óta a váz alapértékét hordozza, 12 ágensből 9-nél eltér (`2.6`)
- [x] Mérés: az orchestrátor nem írta ki a `javítás alatt` állapotot (`2.7`); a projekt telepítésének kora (`2.7/b`)
- [x] Mérés: ellentmondó pontok a fixerek kapu-blokkjaiban (`2.9`) — `plan-fixer`: két szerep-határ + `CD1`/`IP1`/`GS2`; `spec-fixer`: `CD1` + 2 × `IP1`; `tasks-fixer`: `IP1`

---

## P1. Mérések (`6.` P1)

- [x] lezárva 2026-10-05 — nyitott mérés nincs; a maradék két összevetés a `P4` és a `P2c` része

---

## P2. A fegyelmi blokk (`L19-D1`, `L19-D2`)

- [x] `shared-hu/fixer-discipline.md` — új blokk, platformfüggetlen szóhasználattal (nincs `view_file`/`replace_file_content` eszköznév):
  - [x] (a) a kapu az ítélőszék: a keret scriptjeinek forrását nem olvasod; szerkesztés → kapu → a kimenet szerint javítás (`D1/a`, 2.3)
  - [x] (b) dokumentumot csak a szerkesztő eszköz ír; shell-lel olvasni szabad (`D1/b`)
  - [x] (c) a cél-szöveg horgonya behúzás nélküli, egyedi szövegrész; „nem található” hibánál újraolvasás és rövidebb cél-szöveg, ugyanazt nem küldöd újra; a sorszámok a diagnózis állapotára vonatkoznak (`D1/c`)
  - [x] (d) a már megtett javítást nem írod újra, jelented (`D1/d`)
  - [x] (e) ellentmondó utasításnál a terv és a séma nyer, az eltérés egy sorban jelentve, nyomozás nélkül (`D1/e`)
  - [x] vészfékek: 3 egymás utáni hibás szerkesztés · a keret telepített fájljainak (scriptek, skillek, ágens-promptok) megnyitása — a projekt saját fájljai (`conventions.md`, a terv által hivatkozott forrásfájlok) olvashatók · a kapu a második futás után is a saját tételt jelzi · **60** hívás (`D2`, `Q2`)
  - [x] a jelentés a meglévő „nem tudtam kezelni” ágon, a részleges szerkesztések felsorolásával; nem `Knn` (`D2`)
  - [x] hang: szabályonként egy mondat + egy mondat indoklás, felkiáltójeles tiltás és esettörténet nélkül (`D1`, „Hang”)
- [x] `shared-en/fixer-discipline.md` — ugyanez angolul, azonos szerkezettel és imperatívusz-darabszámmal
- [x] `agents-{hu,en}/spec-fixer.md`, `plan-fixer.md`, `tasks-fixer.md` — frontmatter `shared:` + `<!-- INCLUDE:shared/fixer-discipline.md -->`
- [x] a 06 fixerei (`implement-fixer`, `review-fixer`) NEM kapják meg (0.1)
- [x] `sync-gemini-agents.py` (írás, majd `--check`)
- [x] a termék szövegében nincs `list19`, `L19-D…`, `7/<betű>` hivatkozás (`product-text-check.py`)
- [x] napló-sor

## P2b. A két ellenőrző pont hangja (`L19-D7`)

- [x] `shared-hu/quality-check-plan-test.md` `:11` (EV1–EV5) és `:15` (TP4/b) — a tények maradnak (oszlop-sorrend és -nevek, a `Típus`/`Eredményfájl` értéke, a `run-tests.py` fix pozíciói, egy mondatban a következmény; cél-host a parancsban, probe, `localhost`-tilalom); kimarad az esettörténet és a nagybetűs kiemelés; utalás a kapu cellát megnevező kimenetére
- [x] `shared-en/quality-check-plan-test.md` — ugyanez
- [x] a régi és az új szöveg tény-listájának összevetése (semmi nem veszhet el)
- [x] a `2.3` gate-mérés megismételve a scratchpadben
- [x] `grep -i -E 'éles ciklus|real cycle|live cycle'` a fixerekbe beemelt blokkokon üres (`6.` ellenőrzés 8.)
- [x] napló-sor

## P2c. A fixerek kapu-részhalmaza (`L19-D5/a`, `Q1`)

- [x] a telepítő `#horgony`-kezelésének mérése (`write-boundary.md#wb-rule` mintája) — hogyan jelöl ki egy blokk-részt
- [x] `shared-{hu,en}/quality-check-plan-code.md` és `quality-check-plan-test.md` — horgonyok, amelyekkel a fixer kihagyja: a két szerep-határt (`code:54`, `test:35`), a `CD1`-et, a két `IP1`-et, a `GS2`/`GS2/a`-t
- [x] `agents-{hu,en}/plan-fixer.md` — a részhalmazok beemelése + egy szerep-mondat: fix-módban a terv mindkét felét javíthatod, a `[P-…]` azonosítókat megőrzöd
- [x] `shared-{hu,en}/quality-check-spec.md` — a `CD1` és a két `IP1` kihagyása a `spec-fixer`-ből; a `KX2` pont bemenet-felsorolása fix-módban nélkül
- [x] `shared-{hu,en}/quality-check-tasks.md` — az `IP1` kihagyása a `tasks-fixer`-ből
- [x] `agents-{hu,en}/spec-fixer.md`, `tasks-fixer.md` — a részhalmazok beemelése
- [x] a `03a`, `03b`, `02`, `04` skill telepített szövege **bájtra változatlan** (build előtte–utána, HU+EN)
- [x] a három fixer telepített mérete előtte–utána (Antigravity, Claude; HU+EN), összevetve a `2.2` táblával
- [x] `sync-gemini-agents.py` (írás, majd `--check`)
- [x] napló-sor

## P3. A hívó oldal — a kör legfontosabb csomagja (`L19-D3`, `Q3`)

- [x] `skills-{hu,en}/05-analyze.md` „Fixer-subagent indítása”: a tételek és a riport részletes blokkja **szó szerint**, saját „hogyan javítsd” és saját konkrétum (cím, útvonal, oszlopnév, parancs) nélkül, egy mondatos indoklással (`D3/a`)
- [x] ugyanott: az `analyze-task.md` „Mit kell tenni” mezője nem lehet konkrétabb a riport `Hogyan lenne helyes` mezőjénél (`D3/a`)
- [x] ugyanott: egy mondat a `Hol` mezők sorszámainak érvényességéről (`D3/b`)
- [x] ugyanott: a fixer indításának **első lépése** a fejléc „Aktuális lépés” sora és a tételek `javítás alatt` állapota (`D3/c`, 2.7)
- [x] ugyanott: a scriptek forrása az orchestrátornak sem olvasnivaló; a riport kapu-hibáját a `--report-only` kimenete szerint javítja (`D3/d`)
- [x] a `lang/<L>/05-analyze.md` sablonjai és az `analyze-task.md` sablon érintettségének ellenőrzése (ha a „Mit kell tenni” szövege ott él)
- [x] napló-sor

## P4. Az eszközlista (`L19-D4`, `Q4`)

- [x] a HU `toolNames` ↔ az ágensek `.md` frontmatter `tools:` listájának összevetése (névleképezés: `Bash` → `run_command`, `Read` → `view_file`, `Edit`/`Write` → a szerkesztő eszközök, `Grep` → `grep_search`, `Glob` → `list_dir`/`Glob`) — dönt arról, hogy a kapu a frontmatterből is ellenőrizzen-e
- [x] `agents-en/gemini-agent/*/agent.json` — a 9 eltérő `toolNames` (`plan-fixer`, `spec-fixer`, `tasks-fixer`, `implement-fixer`, `review-fixer`, `test-runner`, `doc-sync-planner`, `reviewer`, `researcher`) a HU szerint; a másik 3 (`analyzer`, `analyzer-exec`, `test-reviewer`) egyezik (2.6)
- [x] `scripts/sync-gemini-agents.py` — a `--check` a `toolNames` HU↔EN eltérését DRIFT-ként jelzi (és az új-ágens váz alapértéke nem marad csendben)
- [x] a script próbája: szándékos eltérés → DRIFT; helyreállítva → tiszta
- [x] napló-sor

## P5. A méret — a `Q1` szerint most nincs további vágás

- [x] döntés: a `test-scenario-design.md` és minden további vágás az újrajátszás (`P7`) után (`Q1`)

## P6. A dokumentáció (HU+EN)

- [x] `docs/{hu,en}/self-healing-loops.md` — a fixer fegyelme (a kapu mint ítélőszék, vészfékek, 60 hívás), a szó szerinti átadás, a leállított fixer folytatása, a szolgáltatói lassulás felismerése a naplóból (`D3/e`)
- [x] `docs/{hu,en}/skills-and-agents.md` — a dokumentum-fixerek közös fegyelmi blokkja
- [x] `docs-tree-check.py`, `product-text-check.py` zöld
- [x] napló-sor

## P7. Az újrajátszás (`L19-D6`) — a Felhasználó indítja

- [ ] a flowx-projekt újratelepítése a kör végén épülő változatra (Antigravity, `en` prompt / `hu` projekt)
- [ ] a 3. iteráció kiinduló állapotának visszaállítása egy másolaton (a fixer naplójának 47–87. lépése szerint)
- [ ] elfogadás: a három tétel javítva · `kapu: tiszta` · nincs olvasás a `.agents/scripts/` alól · shell nem ír dokumentumot · az orchestrátor üzenete szó szerinti, saját konkrétum nélkül · a fixer indítása előtt a riport fejléce és a `javítás alatt` frissült · ≤ 60 hívás · nincs 3 egymás utáni szerkesztési hiba
- [ ] jegyzőkönyv: hívásonkénti idő és `cache_read_tokens` a naplóból (az idő nem elfogadási feltétel)
- [ ] az eredmény alapján a `Q1` (vágás) és a `Q5` (modell) újranyitása, ha kell
- [ ] napló-sor

## P8. A lezárás

- [x] a forrás fejléce: VÉGREHAJTVA, a témák állapota
- [x] `meta-improve-prompts.md` — új bekezdés a „A promptok aktuális állapota” alá (a tanulsággal együtt)
- [x] a tanulság (a hívó kitalált konkrétuma ellentmondást szül, a fixer azt kezdi feloldani; a kapu az ítélőszék) a tervezési elvek közé — `7/r` (a Felhasználó jóváhagyásával, 2026-10-06)
- [x] a meta-prompt script-táblája, ha a `sync-gemini-agents.py` új ellenőrzést kapott
- [x] végső ellenőrzés együtt: `lang-parity-check.py` (default + `--strict`), `product-text-check.py`, `docs-tree-check.py`, `sync-gemini-agents.py --check`; a telepített `as-quick-flow` ≤ 445 sor mindkét nyelven; a `called_by` listák változatlanok; az új blokk nem lépett be a 06 fixereibe (`6.` ellenőrzés 4–5.)
- [x] megszakadás-tűrés: az `05` szövege szerint egy leállított fixer folytatása az `analyze-task.md`-ből indul, és a már megtett javítást az újraindított fixer jelzi (`D1/d`, `D3/c`; `6.` ellenőrzés 6.)
- [x] napló-sor
