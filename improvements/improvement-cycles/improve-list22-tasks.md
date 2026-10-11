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
- [x] `Q17` → más körök próbabemenetei nem kerülnek át (`D3`)
- [x] `Q18` → a `can-merge` gépileg zöld futást kér (`D21`)
- [x] `Q19` → a „Tesztelés” a sablonban `### 6.1` alszakasz (`D21`)
- [x] `Q20` → a `.alespec-*` README-őr a T0 része (`D22`)
- [x] `Q21` → a `codex` mérve a validálás előtt (2.1): felsorolás és kilétet bizonyító indítás ✓
- [x] `Q22` → az `--auto` saját `auto` típus, a `D9` hatókörével
- [x] `Q23` → a `--dry-run` a terv `paths:` mezőjéből számol; a végén a tényleges módosítással összevetve
- [x] `Q24` → a zöld futás commitja a csúcs őse, azóta csak a kör saját fájljai változtak
- [x] `Q25` → a kimenet jelölői is a projekt nyelvén, a promptokban `<ui:…>` token
- [x] `Q26` → a meta-prompt krónika-bekezdése a keret-teszt előtt, a csomagok utolsó commitjában
- [x] validálás (`/asdev-validate-improvement improve-list22`): 3 kör, 34 lelet, `Q22`–`Q26` (2026-10-10)

## C. Végrehajtás

### P1. Váz

- [x] `tests/run-framework-test.py --type smoke|regression|full` (`D11`), `--auto [--base <ref>]` a hatókör-szabállyal és a teljes-mátrix küszöbbel (`D2`, `D9`), `--dry-run` (`D2`)
- [x] a kör tervének beolvasása: a `framework-test` blokk, `--plan`, alapból a branch nevéből (`improve-listNN[.M]`, `bugfix/<slug>`); hiányzó vagy hibás blokk → `fail`; a terv csak bővíthet, a `summary.md` mindkettőt kiírja (`D12`, `D16`)
- [x] a legacy sor T2–T3-kivétele indokkal, minden `summary.md`-ben (`Q3`)
- [x] szűkítő kapcsolók csak fejlesztéshez; `--accept` a referencia-kimenethez; kör lezárásához szűkített futás nem érvényes
- [x] a blokk `paths:` mezője: a `--dry-run` ebből számol tiszta ágon; a végén a tényleges `git diff`-fel unióban, a `paths:`-on kívüli fájlok a `summary.md`-ben (`Q23`)
- [x] az `--auto` saját `auto` típus, a `D9` hatókörével (`Q22`)
- [x] a `summary.json` `dirty` mezője (a futáskor piszkos fájlok) (`D4`, `D21`)
- [x] eredmény: `tests/results/<időbélyeg>-<típus>/` + `latest`, `summary.json` (a terv útjával és a git-committal), `summary.md`, `cases/<id>.log`; a `skip` mindig indokolt (`D4`)
- [x] a mátrix a telepítő listáiból, a darabszám a `summary.md`-ben (`D13`)
- [x] ütemező: platformonként sor, párhuzamosan a kéréskorlátig; esetenkénti időkorlát; becslés indulás előtt; kemény leállítás 60 percnél (`D14`)
- [x] felmentés nélküli `skip` → nem nulla kilépési kód (`D4`)
- [x] engedély-módok és a `codex` `SSL_CERT_FILE`-ja platformonként egy helyen (`D17`)
- [x] minden eset saját ideiglenes másolatban (`D14`)
- [x] a 6.1-es `framework-test` blokk beolvasása (a blokk már a specifikációban áll); `--type` terv nélkül is fut, `null` terv-úttal (`D16`)
- [x] `.gitignore`: `tests/results/`; `ale-spec-directory-structure.md` 1.1: a `tests/` sora (`D3`)

### P9. A script-üzenetek nyelve (`D20`) — a `P1` után, a `P2` előtt

- [x] a rögzített hívás-lista (`tests/`): minden script hibás-argumentumos hívása és `--help`-je, `cycle-status.py` a fixture-ön, `ci-run-skill.sh --selftest`, `ci-run-review-merge.sh --local --dry-run`; a `P9` előtti `hu` kimenet rögzítése, a változó részek helyőrzővel
- [x] a Python-scriptek kiírásai a meglévő `lang_keys.ui()`-n át (a segéd a formázott és a hiányzó kulcsú esettel bővül); a `prompts/ci/` maradék sorai a `ui_text` mintára (~638 sor, 34 fájl)
- [x] `prompts/lang/status-keys.json` `ui`: az új kulcsok mindkét nyelven
- [x] a promptokban idézett kimenet-jelölők: a pontos jegyzék, `<ui:…>` token a `skills-*`, `shared-*`, `agents-*` fán mindkét nyelven, a feloldás az `install-helper.py`-ban (`_LANG_TOKEN_RE`/`_GROUPS` `:639–640`), a paritás a `lang-parity-check.py`-ban (`TOKEN_RE`/`TOKEN_GROUPS` `:52–53`) az `ui` csoporttal (`Q25`)
- [x] T0 statikus kapu: a nyelvi táblán kívüli ékezetes szöveg kiíró hívásban → `fail` (a `hu` értékkel egyező tartalék-szöveg nem hiba)
- [x] doksi: `docs/hu/installation.md` 136. / `docs/en/installation.md` 135. sor; `docs/{hu,en}/centralized-ci.md` 410. sor; a `docs/en/centralized-ci.md` kimenet-részletei (447–459., 610–628., 657.) angolul, valódi futásból; `ale-spec-directory-structure.md` 121., 134., 179., 221. sor; meta-prompt 64., 77–79., 160. sor
- [x] a telepítő angol projekt-nyelvi figyelmeztetése törlődik (`install.sh:427–433`, `install.ps1:519–527`); `docs/hu/installation.md:138` / `docs/en/installation.md:137` megjegyzése törlődik; a nyitólapok „38 Python-fájl” száma nem változik
- [x] a `hu` kimenet a rögzítettel bájtra egyezik (helyőrzők után)

### P2. T0 – telepítési mátrix

- [x] a teljes mátrix (ma 144) telepítése ideiglenes mappába, friss mappában, `__pycache__` nélkül
- [x] fájlfa, frontmatter platformonként, feloldott hivatkozások, kibontatlan helyőrző nincs
- [x] a `.alespec-*` mappák README-je: a meglévő mappák a telepítés után, és az `ALESPEC_READMES` sablonjai mindkét nyelven (`D22`)
- [x] referencia hash-jegyzékként (`tests/golden/manifest.txt`), eltérésnél tartalmi diff a `<base>` újratelepítéséből; `--accept` (`D4`)
- [x] az `acceptance-check.sh` törlése; a hivatkozásai: `install-helper.py:242`, `ale-spec-directory-structure.md:127`, `meta-improve-prompts.md:179` (`D10`)
- [x] a kiinduló állapotok a keret szerkezeti kapuin; elavult → `fail` (`D15`)
- [x] teljesség-ellenőrzés halmazként; kivétel csak a legacy T2–T3 (`D5`)

### P3. T1 – a telepítők ágai

- [x] `bats`: mind a 11 kapcsoló és a `-h` jó és hibás értékkel, minden hibaág (`exit 2` + üzenet)
- [x] interaktív menük stdin-ről; `--force`; `history`; `centralized` → `.ci/`; `--ci-agent-permissions`; `--docs-base-url` / `--docs-url-template`; régi Antigravity-kapcsoló
- [x] Pester az `install.ps1`-re azonos eset-azonosítókkal, `podman`-konténerben (`Containerfile`, rögzített címke); `podman` vagy image nélkül `fail` (`D6`)
- [x] egyezésvizsgálat: `.sh` és `.ps1` ugyanazt a fát hozza létre
- [x] `.ci/ci-run-skill.sh --selftest` minden `centralized` telepítésen; `ci-status.sh` eset (`D18`)

### P4. Fixture

- [x] `tests/fixture/` — minimális, függőség nélküli projekt (`D3`)
- [x] kiinduló állapot-pillanatképek skillenként, minimálisak (`D14`)

### P5. T2 – betöltési próba

- [x] a 2.3 engedély-módjainak és felsorolásának újramérése a mai CLI-verziókon; az `agy agents` üres kimenetének oka
- [x] felsorolás: `claude` `init`, máshol modell-kérdés vagy skillenkénti hívás; a négy nyelvpáron, izoláltan (`D11`)
- [x] indítás: minden subagent minden platformon, a telepített modellel, kilétet bizonyító jellel (első fejléc + modell); a `codex`-en a skillek delegáló megfogalmazásával is (2.1)
- [x] a `copilot` statikus-kontextus üzenete → `fail`
- [x] CI-ágensenként (öt) egy valódi hívás a `ci-run-skill.sh`-n át; `command` rögzített tesztsablonnal (`D18`)
- [x] hiányzó hitelesítés → indokolt `skip`, a lezárásnál felmentés nélkül piros (`D4`)

### P6. T3 – viselkedési próba

- [x] skillenként egy eset a fixture-ön, a keret kapuival, a `models.json` modelljeivel (`D1`)
- [x] válaszlap a kérdező skillekhez; `gh`-csonk és csupasz távoli; a fixture `conventions.md`-je helyi telepítési paranccsal, `Sonar mode: none`-nal és a próba-telepítés kimondott állapotával
- [x] egy újrapróbálás bukásnál, mindkét futás az eredményben
- [x] EX1-esetek korlátozott engedéllyel (`D17`)
- [x] a `ci-run-review-merge.sh` esete (`D18`)

### P7. Dokumentáció és a fejlesztői eszközök

- [x] `improvements/framework-development.md`: 1. szakasz új sora és „A sorrend kapui” (32.), 5. szakasz, új 6. „A keret tesztjei” (`D7`, `D21`)
- [x] meta-prompt: „Feladatod” — az elv, a „Tesztelés” alszakasz, a kör végi futás (`D8`, `D16`)
- [x] meta-prompt: 469. sor „tizenkét” → „tizenhárom”, új 13. pont; 451. sor a tesztekkel (`D7`, `D8`)
- [x] `asdev-common.md` 6.: `### 6.1 Tesztelés` a fő körnél és a hibajavításnál, az elfogadási próbák `T1 …` → `E1 …`; 53. sor, a kapuk (`D21`)
- [x] `asdev-create-improvement-spec`, `asdev-report-bug`, `asdev-create-spec-from-issue`: a „Tesztelés” kitöltése: a `framework-test` blokk (a `paths:` a csomagok fájljaiból) és a `--auto --dry-run --plan <lista>` hatóköre (`D21`, `Q23`)
- [x] `asdev-impl-improvement-from-spec`: a keret-teszt a csomagok végén és a zárás előtt (36., 52., 80–86. sor), a krónika-bekezdés a teszt előtt, a záró commit csak kör-fájl, azonosító a Naplóba, pirosnál megállás (`D21`, `Q24`, `Q26`)
- [x] `improvement-gate.py can-merge`: zöld futás erre a listára, a commitja a csúcs őse, azóta csak kör-fájl változott (`Q24`); `asdev-merge-and-release`, `improvements/README.md` (21., 23., 44., 45., 78. sor), `ale-spec-directory-structure.md` 25. sor (`D21`)
- [x] `improvement-validator.md`: új ellenőrző pont a teszttervre (`D21`)

### P8. Próba

- [x] `E1`
- [x] `E2`
- [x] `E3`
- [x] `E4`
- [x] `E5`
- [x] `E6`
- [x] `E7`
- [x] `E8`
- [x] `E9`
- [x] `E12`
- [x] `E13`
- [x] `E14`
- [x] `E15`
- [x] `E16`
- [x] `E17`
- [x] mérő `full` futás: a párhuzamosság felső határa, az esetenkénti időkorlát és a `D9` küszöbe a futtatóba (`D14`)
- [x] „A promptok aktuális állapota” bekezdés a meta-promptban; a mért értékekkel együtt a `P8` csomag-commitja (`Q26`)
- [ ] `E10`: a végső `full` zöld a `P8` csomag-commitján, felmentés nélkül, 1 órán belül (`Q24`)
- [x] `E11`: a szöveges kapuk és az állapot-tábla zöld

## D. Beolvasztás

- [x] `can-merge`, merge a `main`-be (`/asdev-merge-and-release improve-list22`) — kézzel, a kapu nélkül (a Felhasználó döntése)
- [ ] `chore: improvement-status` a `main`-en
- [x] release-döntés (a Felhasználóé): nincs release
