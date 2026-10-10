# `list22` — A keretrendszer saját tesztkészlete: feladatlista és állapot

> Az `improvements/improvement-cycles/improve-list22.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `improve-list22` (a `main` `0a66800`-ról). A végrehajtás csak validálás után, a Felhasználó jelére indul.

## A. Felvétel

- [x] a téma felvéve, a Felhasználó döntései rögzítve (2026-10-06, az `improve-list21` munkafáján)
- [x] saját ág (`improve-list22`) a frissített `main`-ről; a lista az új sablonra igazítva, gépi fejléccel (2026-10-10)

## B. Specifikáció

- [x] első mérés (2.2) és második mérés (2.3) (2026-10-06)
- [x] `Q1` → a `pwsh` mindig `podman`-konténerből (`D6`)
- [x] `Q2` → sosem kézzel, a hatókör a módosításból (`D2`, `D9`)
- [x] `Q3` → a legacy sor csak T0 + T1, egyetlen indokolt kivétellel
- [x] `Q4` → minden nyelven és platformon; a kör maga határozza meg a tesztjeit; három típus (`D2`, `D8`, `D11`, `D12`)
- [x] `Q5` → a mátrix a telepítő listáiból (`D13`)
- [x] `Q6` → `skip` csak névre szóló felmentéssel (`D4`)
- [x] `Q7` → prompt × projekt nyelv, négy pár, izoláltan (`D11`)
- [x] `Q8` → a T3 a `models.json` modelljeivel (`D1`)
- [x] `Q9` → a legkisebb bizonyító halmaz, legfeljebb 1 óra (`D8`, `D14`)
- [x] `Q10` → tervezési követelmény + kemény leállítás 60 percnél (`D14`)
- [x] `Q11` → a kiinduló állapotok frissessége a kör dolga (`D15`)
- [x] `Q12` → a `D1`, `D4`, `D5`, `D10` jóváhagyva
- [x] `Q13` → a tesztterv gépi blokkban (`D16`)
- [x] `Q14` → teljes engedély az eldobható másolatban, EX1 külön (`D17`)
- [x] `Q15` → a CI-út: `--selftest`, valódi hívás, `ci-run-review-merge.sh` (`D18`)
- [x] `Q16` → a két hiba ebben a körben (`D19`, `D20`)
- [x] újramérés a mai `main`-en (2.1, 2026-10-10): `D19` kivezetve (a `list20.2` végrehajtotta), `D20` pontosítva; új `D21`, `D22`
- [ ] `Q17` — más körök fixture-jeinek átvétele (`L20.2-D6`, a `list20.1` valódi bemenetei)
- [ ] validálás (`/asdev-validate-improvement improve-list22`)

## C. Végrehajtás

### P1. Váz

- [ ] `tests/run-framework-test.py --type smoke|regression|full` (`D11`), `--auto [--base <ref>]` a hatókör-szabállyal és a teljes-mátrix küszöbbel (`D2`, `D9`), `--dry-run` (`D2`)
- [ ] a kör tervének beolvasása: a `framework-test` blokk, `--plan`, alapból a branch nevéből (`improve-listNN[.M]`, `bugfix/<slug>`); hiányzó vagy hibás blokk → `fail`; a terv csak bővíthet, a `summary.md` mindkettőt kiírja (`D12`, `D16`)
- [ ] a legacy sor T2–T3-kivétele indokkal, minden `summary.md`-ben (`Q3`)
- [ ] szűkítő kapcsolók csak fejlesztéshez; `--accept` a referencia-kimenethez; kör lezárásához szűkített futás nem érvényes
- [ ] eredmény: `tests/results/<időbélyeg>-<típus>/` + `latest`, `summary.json` (a terv útjával és a git-committal), `summary.md`, `cases/<id>.log`; a `skip` mindig indokolt (`D4`)
- [ ] a mátrix a telepítő listáiból, a darabszám a `summary.md`-ben (`D13`)
- [ ] ütemező: platformonként sor, párhuzamosan a kéréskorlátig; esetenkénti időkorlát; becslés indulás előtt; kemény leállítás 60 percnél (`D14`)
- [ ] felmentés nélküli `skip` → nem nulla kilépési kód (`D4`)
- [ ] engedély-módok platformonként egy helyen (`D17`)
- [ ] minden eset saját ideiglenes másolatban (`D14`)
- [ ] ennek a listának a 6.1-es szakasza `framework-test` blokkot kap (`type: full`, felmentés nélkül) (`D16`)
- [ ] `.gitignore`: `tests/results/`; `ale-spec-directory-structure.md` 1.1: a `tests/` sora (`D3`)

### P9. A script-üzenetek nyelve (`D20`) — a `P1` után, a `P2` előtt

- [ ] a `P9` előtti `hu` kimenet rögzítése: a script-hívások (hibaágakkal) egy `--project-lang hu` telepítésben
- [ ] a Python-scriptek kiírásai a nyelvi tábla `ui` részéből, egy közös segéddel a `lang_keys.py`-n át; a `prompts/ci/` maradék sorai a `ui_text` mintára (~638 sor, 34 fájl)
- [ ] `prompts/lang/status-keys.json` `ui`: az új kulcsok mindkét nyelven
- [ ] T0 statikus kapu: a nyelvi táblán kívüli ékezetes szöveg kiíró hívásban → `fail`
- [ ] doksi: `docs/hu/installation.md` 136. / `docs/en/installation.md` 135. sor; `ale-spec-directory-structure.md` 134., 221. sor
- [ ] a `hu` kimenet a rögzítettel szó szerint egyezik

### P2. T0 – telepítési mátrix

- [ ] a teljes mátrix (ma 144) telepítése ideiglenes mappába, friss mappában, `__pycache__` nélkül
- [ ] fájlfa, frontmatter platformonként, feloldott hivatkozások, kibontatlan helyőrző nincs
- [ ] a `.alespec-*` mappák README-je (`D22`)
- [ ] referencia hash-jegyzékként (`tests/golden/manifest.txt`), eltérésnél tartalmi diff a `<base>` újratelepítéséből; `--accept` (`D4`)
- [ ] az `acceptance-check.sh` törlése; a hivatkozásai: `install-helper.py:242`, `ale-spec-directory-structure.md:127`, `meta-improve-prompts.md:179` (`D10`)
- [ ] a kiinduló állapotok a keret szerkezeti kapuin; elavult → `fail` (`D15`)
- [ ] teljesség-ellenőrzés halmazként; kivétel csak a legacy T2–T3 (`D5`)

### P3. T1 – a telepítők ágai

- [ ] `bats`: mind a 11 kapcsoló és a `-h` jó és hibás értékkel, minden hibaág (`exit 2` + üzenet)
- [ ] interaktív menük stdin-ről; `--force`; `history`; `centralized` → `.ci/`; `--ci-agent-permissions`; `--docs-base-url` / `--docs-url-template`; régi Antigravity-kapcsoló
- [ ] Pester az `install.ps1`-re azonos eset-azonosítókkal, `podman`-konténerben (`Containerfile`, rögzített címke); `podman` vagy image nélkül `fail` (`D6`)
- [ ] egyezésvizsgálat: `.sh` és `.ps1` ugyanazt a fát hozza létre
- [ ] `.ci/ci-run-skill.sh --selftest` minden `centralized` telepítésen; `ci-status.sh` eset (`D18`)

### P4. Fixture

- [ ] `tests/fixture/` — minimális, függőség nélküli projekt (`D3`)
- [ ] kiinduló állapot-pillanatképek skillenként, minimálisak (`D14`)
- [ ] a `Q17` válasza szerinti átvett fixture-ök

### P5. T2 – betöltési próba

- [ ] a 2.3 engedély-módjainak és felsorolásának újramérése a mai CLI-verziókon; az `agy agents` üres kimenetének oka
- [ ] a `codex` mérése a Felhasználó gépén (a parancs a lista 2.3-ában)
- [ ] felsorolás: `claude` `init`, máshol modell-kérdés vagy skillenkénti hívás; a négy nyelvpáron, izoláltan (`D11`)
- [ ] indítás: minden subagent minden platformon, a telepített modellel
- [ ] a `copilot` statikus-kontextus üzenete → `fail`
- [ ] CI-ágensenként (öt) egy valódi hívás a `ci-run-skill.sh`-n át; `command` rögzített tesztsablonnal (`D18`)
- [ ] hiányzó hitelesítés → indokolt `skip`, a lezárásnál felmentés nélkül piros (`D4`)

### P6. T3 – viselkedési próba

- [ ] skillenként egy eset a fixture-ön, a keret kapuival, a `models.json` modelljeivel (`D1`)
- [ ] válaszlap a kérdező skillekhez; `gh`-csonk és csupasz távoli; a fixture `conventions.md`-je helyi telepítési paranccsal, `Sonar mode: none`-nal és a próba-telepítés kimondott állapotával
- [ ] egy újrapróbálás bukásnál, mindkét futás az eredményben
- [ ] EX1-esetek korlátozott engedéllyel (`D17`)
- [ ] a `ci-run-review-merge.sh` esete (`D18`)

### P7. Dokumentáció és a fejlesztői eszközök

- [ ] `improvements/framework-development.md`: 1. szakasz új sora, 5. szakasz, új 6. „A keret tesztjei” (`D7`)
- [ ] meta-prompt: „Feladatod” — az elv, a „Tesztelés” alszakasz, a kör végi futás (`D8`, `D16`)
- [ ] meta-prompt: 469. sor „tizenkét” → „tizenhárom”, új 13. pont (`D8`)
- [ ] `asdev-common.md` 6.: `### 6.1 Tesztelés` a fő körnél és a hibajavításnál (`D21`)
- [ ] `asdev-create-improvement-spec`, `asdev-report-bug`, `asdev-create-spec-from-issue`: a „Tesztelés” kitöltése `--dry-run`-nal (`D21`)
- [ ] `asdev-impl-improvement-from-spec`: a keret-teszt a zárás előtt, azonosító a Naplóba, pirosnál megállás (`D21`)
- [ ] `improvement-gate.py can-merge`: zöld futás erre a listára és a csúcsra; `asdev-merge-and-release` és `improvements/README.md` (`D21`)
- [ ] `improvement-validator.md`: új ellenőrző pont a teszttervre (`D21`)

### P8. Próba

- [ ] `E1`–`E9` (a lista 6. szakasza)
- [ ] `E10`: a teljes `full` zöld, felmentés nélkül, 1 órán belül; a mérésből a párhuzamosság felső határa, az esetenkénti időkorlát és a `D9` küszöbe (`D14`)
- [ ] `E11`: a szöveges kapuk és az állapot-tábla zöld
- [ ] a lezáráskor „A promptok aktuális állapota” bekezdés a meta-promptban

## D. Beolvasztás

- [ ] `can-merge`, merge a `main`-be (`/asdev-merge-and-release improve-list22`)
- [ ] `chore: improvement-status` a `main`-en
- [ ] release-döntés (a Felhasználóé)
