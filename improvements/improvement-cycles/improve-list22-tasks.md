# `list22` — feladatlista és állapot

> A `improvements/improvement-cycles/improve-list22.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> **Sorrend:** a `list20` és a `list21` végrehajtása után (a `list21` fut előbb, a Felhasználó döntése, 2026-10-06). Saját branch: `improve-list22`. **A csomagok sorrendje:** `P1` → `P9` → `P2` → `P3` → `P4` → `P5` → `P6` → `P7` → `P8`.
> **Minden csomag végén:** `lang-parity-check.py` (default + `--strict`) · `docs-tree-check.py` · `product-text-check.py` · a `P2` után a `tests/run-framework-test.py` addig elkészült szintjei · napló-sor a forrás 7.-ében. Commit csak kérésre.
> **A végrehajtás csak a Felhasználó kifejezett jelére indul.**

---

## A. Felvétel és specifikáció

- [x] a téma felvéve, a Felhasználó döntései rögzítve (2026-10-06)
- [x] rétegek, döntés-javaslatok (`L22-D1`–`D9`), elvetett alternatívák
- [x] `Q1` → a `pwsh` mindig `podman`-konténerből, `skip` nélkül (`D6`) · `Q2` → sosem kézzel, a hatókört a kör a módosításból számolja (`D2`, `D9`)
- [x] mérés: telepítési mátrix (idő, méret), a CLI-k felsorolási lehetősége, a T3 akadályai (2026-10-06)
- [x] `Q3` → a legacy sor csak T0 + T1, egyetlen indokolt kivétellel · `Q4` → minden nyelven és platformon (`D11`), a kör maga határozza meg a tesztjeit (`D12`), a futtató három típussal, ember is futtathatja (`D2`)
- [x] `Q5`–`Q12` (2026-10-06): mátrix a telepítő listáiból (`D13`) · `skip` csak névre szóló felmentéssel (`D4`) · T2–T3 a prompt × projekt nyelv négy párosításán, izoláltan (`D11`) · T3 a `models.json` modelljeivel (`D1`) · legfeljebb 1 óra, maximális párhuzamosság, a legkisebb bizonyító halmaz (`D8`, `D14`) · a kiinduló állapotok frissessége (`D15`)
- [x] a döntések véglegesítése (`D1`, `D4`, `D5`, `D10` jóváhagyva, `Q12`)
- [x] konzisztencia-ellenőrzés; `Q13`–`Q15`: tesztterv gépi blokkban (`D16`), engedélyek (`D17`), a CI-út (`D18`) (2026-10-06)
- [x] második mérés (2.1): engedély-módok, T2-felsorolás és -indítás, párhuzamosság, `pwsh`-image, `install.ps1` egyezés, CI `--selftest`; két valódi hiba (`copilot` kontextus, magyar script-üzenetek) (2026-10-06)
- [x] `Q16` → a két hibát ez a kör javítja (`D19`, `D20`, `P9`)
- [x] konzisztencia- és dokumentum-ellenőrzés: a lista 6.2-je minden érintett dokumentumot felsorol (2026-10-06)
- [ ] a `codex` mérése (a Felhasználó gépén, a céges tanúsítvány miatt: a parancs a lista 7. naplójában) — a `P5` előtt

## P1. Váz

- [ ] `tests/run-framework-test.py --type smoke|regression|full` (`D11`) és `--auto [--base <ref>]` — a minimális hatókör a módosításból, a szabály egy helyen, a teljes-mátrix küszöbbel (`D2`, `D9`)
- [ ] a kör teszt-tervének beolvasása: a „Tesztelés” szakasz `framework-test` blokkja, `--plan improvements/improvement-cycles/improve-listNN.md`, alapból a branch nevéből; hiányzó vagy hibás blokk → `fail` (`D16`); csak bővíthet, a futás a bővebbet futtatja, a `summary.md` mindkettőt kiírja (`D12`)
- [ ] a legacy sor T2–T3-kivétele a futtatóban, indokkal, minden `summary.md`-ben látszik (`Q3`)
- [ ] szűkítő kapcsolók csak fejlesztéshez (`--level`, `--platform`, `--skill`, `--prompt-lang`, `--project-lang`), és `--accept` a referencia-kimenethez; kör lezárásához szűkített futás nem érvényes
- [ ] a `summary.md` elején a kiszámolt hatókör és az oka
- [ ] eredmény: `tests/results/<időbélyeg>-<típus>/` + `latest`, `summary.json`, `summary.md`, `cases/<id>.log`; a `skip` mindig indokolt (`D4`)
- [ ] a mátrix a telepítő listáiból (platformok, nyelvek, `SUPPORTED_CI_AGENTS`), a darabszám a `summary.md`-ben (`D13`)
- [ ] ütemező: platformonként sor, a platformok és a platformon belüli esetek párhuzamosan a kéréskorlátig; esetenkénti időkorlát (`fail`); becslés indulás előtt; kemény leállítás 60 percnél (`fail`, a le nem futott esetek listájával), nem kapcsolható ki (`D14`)
- [ ] `skip` a lezárásnál piros, kivéve a kör „Tesztelés” szakaszának névre szóló felmentését; felmentés nélküli `skip`-nél nem nulla kilépési kód (`D4`)
- [ ] engedély-módok platformonként egy helyen: a legengedékenyebb fejetlen mód (`D17`)
- [ ] minden eset saját ideiglenes másolatban (`D14`)
- [ ] ennek a listának a 6.1-es szakasza `framework-test` blokkot kap (`type: full`, felmentés nélkül) (`D16`)
- [ ] `.gitignore`: `tests/results/`

## P2. T0 – telepítési mátrix

- [ ] a teljes mátrix (`D13`; a `list21` után 6 × 2 × 2 × 6 = 144) telepítése ideiglenes mappába
- [ ] fájlfa, frontmatter platformonként, feloldott hivatkozások, kibontatlan helyőrző nincs
- [ ] referencia hash-jegyzékként (`tests/golden/manifest.txt`), eltérésnél tartalmi diff a `<base>` újratelepítéséből; `--accept` az elfogadáshoz, a kör módosításával nem magyarázott változás a naplóban megnevezve (`D4`)
- [ ] az `acceptance-check.sh` törlése (az `ale-spec-directory-structure.md` 127. sorának kivétel-listája is); a hivatkozásai (`install-helper.py` kizáró lista, `ale-spec-directory-structure.md`, `meta-improve-prompts.md`) átírva vagy törölve (`D10`)
- [ ] a fixture kiinduló állapotai a keret szerkezeti kapuin; elavult állapot → `fail` (`D15`)
- [ ] teljesség-ellenőrzés halmazként: skill → T2+T3 eset, subagent → T2 eset, platform és CI-ágens → legalább egy eset, kapcsoló és `error`-üzenet → T1 eset; kivétel csak a legacy T2–T3 (`D5`)

## P3. T1 – a telepítők ágai

- [ ] `bats`: minden kapcsoló jó és hibás értékkel, minden hibaág (`exit 2` + üzenet)
- [ ] interaktív menük stdin-ről; `--force`; `history`; `centralized` → `.ci/`; régi Antigravity-kapcsoló
- [ ] Pester az `install.ps1`-re azonos eset-azonosítókkal, mindig `podman`-konténerben (rögzített image-címke); `podman` vagy image nélkül `fail` teendővel, nem `skip` (`D6`)
- [ ] egyezésvizsgálat: `.sh` és `.ps1` ugyanazt a fát hozza létre
- [ ] `.ci/ci-run-skill.sh --selftest` minden `centralized` telepítésen; `ci-status.sh` eset (`D18`)

## P4. Fixture

- [ ] `tests/fixture/` — minimális, függőség nélküli projekt (`D3`)
- [ ] kiinduló állapot-pillanatképek skillenként, minimálisak: a skill legkisebb, még bizonyító szelete fusson belőlük (`D14`)

## P5. T2 – betöltési próba

- [ ] felsorolás: ahol a CLI gépileg kiírja (`claude` `init`), egy hívás platformonként és nyelvenként, halmaz-egyezés; máshol skillenkénti hívás; az `agy agents` üres kimenetének okát megmérni
- [ ] indítás: minden subagent minden platformon elindul egy egyszavas feladattal, a telepített frontmatter szerinti modellel (a fő munkamenet olcsó modellel)
- [ ] CI-ágensenként egy valódi, rövid skill-hívás a `ci-run-skill.sh`-n át, a négy nyelvpáron; a `command` ág rögzített tesztsablonnal (`D18`)
- [ ] a négy nyelvpáron (prompt × projekt), izolált módban (`D11`)
- [ ] hiányzó hitelesítés → indokolt `skip`, a lezárásnál felmentés nélkül piros (`D4`)

## P6. T3 – viselkedési próba

- [ ] skillenként egy eset a fixture-ön, a keret kapuival mint orákulummal, a telepített `models.json` modelljeivel (`D1`)
- [ ] kérdező skillekhez válaszlap; GitHub-függőkhöz `gh`-csonk és helyi csupasz távoli; a fixture `conventions.md`-je helyi telepítési paranccsal és `Sonar mode: none`-nal
- [ ] egy újrapróbálás bukásnál, mindkét futás az eredményben
- [ ] EX1-esetek korlátozott engedéllyel, platformonként, ahol kifejezhető (`D17`)
- [ ] a `ci-run-review-merge.sh` esete `gh`-csonkkal és helyi csupasz távolival (`D18`)
- [ ] az érintett skillek a `D9` szerint (közvetlen módosítás, beemelt blokk, subagent, script), minden platformon és a négy nyelvpáron (`D11`)

## P7. Dokumentáció

- [ ] `framework-development.md` az `improvements/` mappában: a `framework-test` blokk sémája (`D16`), az engedély-módok (`D17`), a CI-út esetei (`D18`), a mátrix képlete (`D13`), az órás korlát és az ütemezés (`D14`), a `skip`-felmentés (`D4`), a kiinduló állapotok frissítése (`D15`); improve-listák és a `-tasks.md`, a kör „Tesztelés” szakasza (`D12`), a tesztek rétegei és típusai (`D11`), futtatás — a kör zárása és a kézi futtatás példákkal — és a hatókör-szabály (`D9`), a `podman`-követelmény, eredmények helye és formátuma, új teszteset írása (`D7`)
- [ ] meta-prompt: az elv (a legkisebb esethalmaz, amely igazolja, hogy semmi nem romlott el; legfeljebb 1 óra, maximális párhuzamossággal; a kiválasztott eset nyelvre és platformra nem szűkül; a projektben előjövő hiba drágább); minden lista kötelező „Tesztelés” szakasza `framework-test` blokkal (`D16`), benne a `skip`-felmentések és a frissítendő kiinduló állapotok; a kör végén `tests/run-framework-test.py` a kör tervével, eredmény-azonosító, számolt és futott hatókör a naplóba, piros futással nincs lezárás; hivatkozás a `framework-development.md`-re (`D8`, `D12`)
- [ ] meta-prompt: a „Bármit is módosítasz” lista tizenharmadik pontja (a tesztterv szerinti zöld futás, eset az új skillhez/subagenthez/kapcsolóhoz/CI-ágenshez), a „tizenkét” → „tizenhárom”; a 179. sor `acceptance-check.sh`-hivatkozása (`D8`, `D10`)
- [ ] `improvements/framework-development.md` a `product-text-check.py` `ROOT_FILES` listáján kívül marad (`D7`)

## Tesztelés (ennek a körnek a saját terve, `D12`)

- [ ] a kör végén `full` 1 órán belül, `skip`-felmentés nélkül (a kör maga a tesztkészlet; a referencia-kimenet első felvétele)

## P9. A mérésben talált két hiba (`D19`, `D20`) — a `P1` után, a `P2` és a `P5` előtt

- [ ] a VS Code-beli Copilot Chat mérése a `.github/skills/` formával; eltérésnél doksi + a Felhasználó dönt
- [ ] telepítő (`install-helper.py`, `install.sh`, `install.ps1`): `copilot` → `.github/skills/<név>/SKILL.md`; a régi `as-*.instructions.md` eltávolítása `--force`-szal, üzenettel
- [ ] dokumentáció a `copilot` új helyével (a lista 6.2): `docs/{hu,en}/platform-integration.md` (13.), `docs/{hu,en}/installation.md` (telepítési leírás hu 82./en 81.; meghívás `@as-…` → `/as-…` hu 121./en 120.), `docs/{hu,en}/model-selection.md` (36., a `SKILL.md` `model`-mezőjének mérésével), `ale-spec-directory-structure.md` (197.)
- [ ] T2: a `copilot` statikus-kontextus üzenete → `fail`
- [ ] a telepített scriptek minden kiírása a nyelvi tábla `ui` részéből (~636 sor, 31 fájl, köztük a `prompts/ci/` belépői), mindkét nyelven
- [ ] T0 statikus kapu: nyelvi táblán kívüli ékezetes szöveg kiíró hívásban → `fail`
- [ ] dokumentáció a script-üzenetek nyelvéről (a lista 6.2): `docs/{hu,en}/installation.md` „a kapu-scriptek is követik a projekt nyelvét” (hu 114./en 113.), `ale-spec-directory-structure.md` (129., 201.)
- [ ] a magyar kimenet változatlan: ugyanazok a script-hívások (hibaágakkal) egy `--project-lang hu` telepítésben a `P9` előtt és után szó szerint egyeznek
- [ ] `lang-parity-check.py` (default + `--strict`), `product-text-check.py`, `docs-tree-check.py` zöld

## P8. Próba

- [ ] szándékosan elrontott skill → T0 vagy T3 jelez
- [ ] szándékosan elrontott subagent-frontmatter (ismeretlen eszköznév) → T0/T2 jelez
- [ ] szándékosan elrontott telepítő-ág → T1 jelez
- [ ] a `D9` hatókör-szabálya a `tests/` és a csak-dokumentációs változásra is (`P1`-ben megírva, itt kipróbálva)
- [ ] a lezáráskor: „A promptok aktuális állapota” bekezdés a meta-promptban a `list22`-ről (a két javítással, `D19`, `D20`)
- [ ] a teljes készlet zöld futása 1 órán belül, az azonosító a naplóban; a mérésből a párhuzamosság felső határa, az esetenkénti időkorlát és a `D9` küszöbe (`D14`)
