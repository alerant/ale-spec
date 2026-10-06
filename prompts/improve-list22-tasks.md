# `list22` — feladatlista és állapot

> A `prompts/improve-list22.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> **Sorrend:** a `list20` végrehajtása után, a `list21` előtt. Saját branch: `improve-list22`.
> **Minden csomag végén:** `lang-parity-check.py` (default + `--strict`) · `docs-tree-check.py` · `product-text-check.py` · a `P2` után a `tests/run-framework-test.py` addig elkészült szintjei · napló-sor a forrás 7.-ében. Commit csak kérésre.
> **A végrehajtás csak a Felhasználó kifejezett jelére indul.**

---

## A. Felvétel és specifikáció

- [x] a téma felvéve, a Felhasználó döntései rögzítve (2026-10-06)
- [x] rétegek, döntés-javaslatok (`L22-D1`–`D9`), elvetett alternatívák
- [x] `Q1` → a `pwsh` mindig `podman`-konténerből, `skip` nélkül (`D6`) · `Q2` → sosem kézzel, a hatókört a kör a módosításból számolja (`D2`, `D9`)
- [x] mérés: telepítési mátrix (idő, méret), a CLI-k felsorolási lehetősége, a T3 akadályai (2026-10-06)
- [x] `Q3` → a legacy sor csak T0 + T1, egyetlen indokolt kivétellel · `Q4` → minden nyelven és platformon (`D11`), a kör maga határozza meg a tesztjeit (`D12`), a futtató három típussal, ember is futtathatja (`D2`)
- [ ] a döntések véglegesítése

## P1. Váz

- [ ] `tests/run-framework-test.py --type smoke|regression|full` (`D11`) és `--auto [--base <ref>]` — a minimális hatókör a módosításból, a szabály egy helyen, a teljes-mátrix küszöbbel (`D2`, `D9`)
- [ ] a kör teszt-tervének beolvasása (a lista „Tesztelés” szakasza): csak bővíthet, a futás a bővebbet futtatja, a `summary.md` mindkettőt kiírja (`D12`)
- [ ] a legacy sor T2–T3-kivétele a futtatóban, indokkal, minden `summary.md`-ben látszik (`Q3`)
- [ ] szűkítő kapcsolók csak fejlesztéshez (`--level`, `--platform`, `--skill`, `--lang`), és `--accept` a referencia-kimenethez; kör lezárásához szűkített futás nem érvényes
- [ ] a `summary.md` elején a kiszámolt hatókör és az oka
- [ ] eredmény: `tests/results/<időbélyeg>-<szint>/` + `latest`, `summary.json`, `summary.md`, `cases/<id>.log`; a `skip` mindig indokolt (`D4`)
- [ ] `.gitignore`: `tests/results/`

## P2. T0 – telepítési mátrix

- [ ] mind a 120 kombináció (6 platform × 2 × 2 × 5 SDD/CI-ág) telepítése ideiglenes mappába
- [ ] fájlfa, frontmatter platformonként, feloldott hivatkozások, kibontatlan helyőrző nincs
- [ ] referencia hash-jegyzékként (`tests/golden/manifest.txt`), eltérésnél tartalmi diff a `<base>` újratelepítéséből; `--accept` az elfogadáshoz, a kör módosításával nem magyarázott változás a naplóban megnevezve (`D4`)
- [ ] az `acceptance-check.sh` törlése, a hivatkozásai átírva (`D10`)
- [ ] teljesség-ellenőrzés halmazként: skill → T2+T3 eset, subagent → T2 eset, kapcsoló és `error`-üzenet → T1 eset (`D5`)

## P3. T1 – a telepítők ágai

- [ ] `bats`: minden kapcsoló jó és hibás értékkel, minden hibaág (`exit 2` + üzenet)
- [ ] interaktív menük stdin-ről; `--force`; `history`; `centralized` → `.ci/`; régi Antigravity-kapcsoló
- [ ] Pester az `install.ps1`-re azonos eset-azonosítókkal, mindig `podman`-konténerben (rögzített image-címke); `podman` vagy image nélkül `fail` teendővel, nem `skip` (`D6`)
- [ ] egyezésvizsgálat: `.sh` és `.ps1` ugyanazt a fát hozza létre

## P4. Fixture

- [ ] `tests/fixture/` — minimális, függőség nélküli projekt (`D3`)
- [ ] kiinduló állapot-pillanatképek skillenként

## P5. T2 – betöltési próba

- [ ] felsorolás: ahol a CLI gépileg kiírja (`claude` `init`), egy hívás platformonként és nyelvenként, halmaz-egyezés; máshol skillenkénti hívás; az `agy agents` üres kimenetének okát megmérni
- [ ] indítás: minden subagent minden platformon elindul egy egyszavas feladattal
- [ ] hiányzó hitelesítés → indokolt `skip`

## P6. T3 – viselkedési próba

- [ ] skillenként egy eset a fixture-ön, a keret kapuival mint orákulummal
- [ ] kérdező skillekhez válaszlap; GitHub-függőkhöz `gh`-csonk és helyi csupasz távoli; a fixture `conventions.md`-je helyi telepítési paranccsal és `Sonar mode: none`-nal
- [ ] egy újrapróbálás bukásnál, mindkét futás az eredményben
- [ ] az érintett skillek a `D9` szerint (közvetlen módosítás, beemelt blokk, subagent, script), minden platformon és mindkét prompt-nyelven (`D11`)

## P7. Dokumentáció

- [ ] `Framework-development.md` a gyökérben: improve-listák és a `-tasks.md`, a kör „Tesztelés” szakasza (`D12`), a tesztek rétegei és típusai (`D11`), futtatás — a kör zárása és a kézi futtatás példákkal — és a hatókör-szabály (`D9`), a `podman`-követelmény, eredmények helye és formátuma, új teszteset írása (`D7`)
- [ ] meta-prompt: az elv (a projektben előjövő hiba drágább, mint a keret hosszú tesztelése; kétség esetén többet tesztelünk); minden lista kötelező „Tesztelés” szakasza; a kör végén `tests/run-framework-test.py` a kör tervével, eredmény-azonosító, számolt és futott hatókör a naplóba, piros futással nincs lezárás; hivatkozás a `Framework-development.md`-re (`D8`, `D12`)

## Tesztelés (ennek a körnek a saját terve, `D12`)

- [ ] a kör végén `full` (a kör maga a tesztkészlet; a referencia-kimenet első felvétele)

## P8. Próba

- [ ] szándékosan elrontott skill → T0 vagy T3 jelez
- [ ] szándékosan elrontott subagent-frontmatter (ismeretlen eszköznév) → T0/T2 jelez
- [ ] szándékosan elrontott telepítő-ág → T1 jelez
- [ ] a teljes készlet zöld futása, az azonosító a naplóban
