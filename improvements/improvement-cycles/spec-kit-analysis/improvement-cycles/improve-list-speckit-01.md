# `list-speckit-01` — A telepítő: élő hibák, rendrakás, védett frissítés és eltávolítás

> **Állapot:** `Vázlat` (2026-10-11) — a spec-kit elemzés roadmapjának A köre; még nem kör; a menetet a `../prompt.md` írja le
> **Branch:** `speckit-adoption` (közös ág a négy körnek, a `main`-ről; lásd `../prompt.md`)
>
> **A cél** (a Felhasználó, 2026-10-11): a spec-kit elemzés alapján négy körben átvenni, ami az ale-spec **használatát** olcsóbbá teszi, a szigor feladása nélkül (`../roadmap.md`). Ez az első kör: a telepítő ma macOS-en és Windows PowerShell 5.1 alatt valószínűleg elhasal, a frissítés szó nélkül felülírja a helyben módosított fájlokat, és a megszűnt fájlokat nem takarítja el.
>
> **Ez vázlat.** A 2. szakasz mérései az elemzés pillanatképei (`../00-osszesito.md`, `../cmp-4-cli-install.md`, `../cmp-6-tests-ci.md`); a kör indításakor a mai `main`-en újra kell mérni őket. A 3. szakasz döntései **javaslatok**, a 4. szakasz kérdései nyitottak.

## 1. A kör hatóköre

**Benne van.**
- A két élő telepítő-hiba: bash 3.2 és Windows PowerShell 5.1 (`3.1`, `3.2`).
- Rendrakás: a README státuszsora, az üres és oda nem illő fájlok, a „symlink” szövegek, a zip-ből telepített verzió (`3.6`, `3.14`, `3.16`).
- A Codex hívási alakjának mérése, és ha kell, a javítása (`3.13`).
- **Védett frissítés:** fájllista hash-sel a telepítési nyilvántartásban, módosítás-felismerés, a megszűnt fájlok törlése, eltávolítás, névütközés-ellenőrzés, `/as-version --verify/--check` (`1.3`, `2.3`, `3.3`, `3.8`).
- `argument-hint` a Claude-skillekben (`1.14`).
- A felhasználói `upgrade.md` mindkét nyelven; a migrációs dobozok kiköltöznek az `installation.md`-ből.

**Nincs benne:**
- a subagentek `as-` előtagja (törő változás, `Q2`);
- a projekt-szintű felülírás (`.alespec-overrides/`) — a roadmap „igény szerint” része, erre a körre épül;
- a platform-logika átköltöztetése Pythonba (a két shell-telepítő összevonása) — a keret belső karbantartása, nem a felhasználói út;
- távoli CI.

## 2. A mért állapot (2026-10-11, az elemzés pillanatképe — újramérendő)

- **bash 3.2:** `install.sh:299, 551, 630, 830` — `${confirm,,}`, `${answer,,}`, `${codex_rm,,}`. A `set -euo pipefail` (`install.sh:2`) miatt macOS gyári bash-ében a telepítő az interaktív megerősítéseknél megáll. A doksi macOS-t ígér (`docs/*/installation.md:16`).
- **PowerShell 5.1:** az `install.ps1` 7557 nem-ASCII bájtot tartalmaz BOM nélkül; 24 sorában `—`/`–` van, idézőjeles stringben is (pl. `:219`, `:299`, `:340`). A 5.1 a BOM nélküli fájlt ANSI-kódlapon olvassa, és a `—` utolsó bájtja cp1252-ben `”`. Valódi Windowson nem mérve.
- **Nincs fájllista:** az `alespec-install.json` csak verziót ír (`install-helper.py:1631`); `sha256`/`manifest` nincs a telepítőben. A `copy_helper_scripts` vakon másol (`install-helper.py:228–247`).
- **Felülírás:** az ütközés-vizsgálat csak azt nézi, üres-e a mappa (`install.sh:569` `has_existing_content`, `:581` `ask_conflict`); a `--force` mindent újraír.
- **Takarítás:** csak kézi listák — `DEPRECATED_SKILL_STEMS` (`install-helper.py:1000`), `remove_copilot_instruction_skills` (`:1424`), `_remove_stale_agent_file` (`:1240`). A megszűnt subagent és script bent marad. Az `_is_framework_skill` (`:1008`) az `alespec` szót keresi a fájl első 2000 karakterében.
- **Névütközés:** a 12 subagent névtér nélkül települ `.claude/agents/<név>.md` alá (`install-helper.py:1361`), a scriptek a közös `.claude/scripts/`-be (`:228`).
- **Eltávolítás nincs** (`grep -i uninstall install.sh install.ps1 install-helper.py`).
- **Codex:** az ale-spec minden platformon `/as-…`-t ír (`phase-close.py:190–197`, `platform-integration.md:101`); a spec-kit szerint a Codex skill-módban `$<skill>`-t vár (`_invocation_style.py:12`).
- **Rendetlenség:** `README.md:24` / `README-HU.md:24` „alpha, nincs stabil kiadás” ↔ `v1.0.0` „első stabil kiadás”; a `demo/README.md` 0 bájt, a `demo/src` üres fájl, az `as-mine/SKILL.md` = „x”, a `docs/talks/` belső jegyzetek; „symlink” szöveg: `install.sh:6, 151`, `install.ps1:196`, `create_symlinks` (`install.sh:879`), `docs/hu/installation.md:95, 98, 102, 139`; zip-forrásnál `version: null` (`install-helper.py:1599`).
- **A migrációs dobozok:** a `docs/en/installation.md` 7–11. sora három „⚠ Updating” blokkal, kb. 650 szóval kezd, mielőtt az első telepítési lépés jönne.

## 3. Döntések (javaslatok)

- **`LSK1-D1` — a két élő hiba javítása.** `install.sh`: kisbetűsítés `tr '[:upper:]' '[:lower:]'`-rel vagy kétbetűs `case`-mintával. `install.ps1`: UTF-8 BOM (5.1 és 7.x is jól olvassa). Mellé két olcsó gépi őr a meglévő tesztkészletben: bash 4-es kifejtés tiltása, `.ps1` = ASCII vagy BOM. *(`3.1`, `3.2`)*
- **`LSK1-D2` — fájllista a nyilvántartásban.** `alespec-install.json`: `"schema": 2`, `files: {relpath: sha256}`. Minden telepítő-írás egy `write_tracked()`-en át. A projekt-tulajdonú fájl (`.alespec-hooks/sandbox.sh`) és a közös fájl (`settings.json`) nem kerül a „teljesen a kereté” csoportba. *(`1.3`)*
- **`LSK1-D3` — módosítás-felismerés.** Újratelepítéskor a régi lista hash-ei alapján: módosított keretfájl → interaktívan kérdés (felülír / megtart / megszakít), nem interaktívan `--force` nélkül megállás, listával. Ez váltja ki az „üres-e a mappa” vizsgálatot. Az első, lista nélküli frissítésnél a mai viselkedés marad, figyelmeztetéssel.
- **`LSK1-D4` — takarítás.** Ami a régi listában szerepel, az újban nem, és a hash-e változatlan, az törlődik, naplósorral. A kézi listák egy körig maradnak.
- **`LSK1-D5` — eltávolítás.** `install.sh --uninstall --platform X` / `-Uninstall`: a változatlan keretfájlokat törli, a módosítottakat és a projekt-tulajdonúakat megtartja és listázza. *(`2.3`)*
- **`LSK1-D6` — névütközés.** Ha a célfájl létezik, de nincs a régi listában, kérdés vagy megállás. Az előtag nem ebben a körben (`Q2`). *(`3.8`)*
- **`LSK1-D7` — `/as-version --verify` és `--check`.** A `--verify` a lista alapján kilistázza a hiányzó és a módosított fájlokat (exit 0/1). A `--check` a forrás `git ls-remote --tags`-éből megnézi, van-e újabb kiadás.
- **`LSK1-D8` — Codex-hívás.** Mérés egy valódi Codex-munkamenetben. Ha a `$` kell, a `phase-close.py` platformonkénti előtag-táblát kap (a platform az `alespec-install.json`-ból), és javul a doksi. *(`3.13`, `Q3`)*
- **`LSK1-D9` — rendrakás.** Státuszsor a valós kiadáshoz; `as-mine/`, `demo/src`, üres `demo/README.md` törlése vagy feltöltése; `docs/talks/` ki a `docs/` fából; symlink-szövegek és `create_symlinks` → `install_platforms`; zip-forrásnál a verzió egy kiadási fájlból. *(`3.6`, `3.14`, `3.16`, `Q4`)*
- **`LSK1-D10` — `argument-hint`.** Skillenkénti tipp a `descriptions.json` mellé, a Claude-ágon a frontmatterbe. *(`1.14`)*
- **`LSK1-D11` — `upgrade.md`.** Új `docs/{hu,en}/upgrade.md`: gyors-tábla (mit frissítesz → parancs → mikor), verziónként a törő változások (ide költöznek a ⚠ dobozok), tünet → ok → teendő. Az `installation.md` tetején egy sor marad.

## 4. Kérdések

- **`Q1` (nyitott) — van-e valódi macOS- és Windows-gép a méréshez?** *Miről szól:* a két hibát Linuxon nem lehet bizonyítani (a teszt-konténer bash 5-öt és pwsh 7.4-et futtat). Javítani lehet nélküle is, de a „kész” csak a gépi őrökkel bizonyított, valódi futással nem. *Javaslat:* legalább egy kézi futás mindkét rendszeren a kör végén.
- **`Q2` (nyitott) — kapjanak-e a subagentek `as-` előtagot?** *Miről szól:* a `reviewer`, `researcher` stb. ütközhet a projekt saját ágenseivel. Az előtag véglegesen megoldja, de törő változás: a skillek névvel hívják a subagenteket, és a `models.json` kulcsai is változnak. *Javaslat:* nem; ebben a körben csak az ütközés-ellenőrzés (`LSK1-D6`).
- **`Q3` (nyitott) — van-e Codex-fiók a méréshez?** *Javaslat:* ha nincs, a `LSK1-D8` a következő körre csúszik, és a doksi a mérésig óvatosan fogalmaz.
- **`Q4` (nyitott) — mi legyen a `demo/` mappával?** *Miről szól:* ma üres. A D kör quick startja egy végigvitt példát hoz, annak lehet itt a helye. *Javaslat:* most a szemét törlése, a `demo/` maradjon a D körnek.

## 5. Végrehajtási csomagok

| Csomag | Mit | Döntés |
|---|---|---|
| `P1` | bash 3.2 és `install.ps1` BOM + a két gépi őr | `LSK1-D1` |
| `P2` | rendrakás: státuszsor, takarítás, symlink-szöveg, zip-verzió | `LSK1-D9` |
| `P3` | a nyilvántartás fájllistája (`write_tracked`, séma 2) | `LSK1-D2` |
| `P4` | módosítás-felismerés és takarítás újratelepítéskor | `LSK1-D3`, `LSK1-D4` |
| `P5` | `--uninstall` mindkét telepítőben | `LSK1-D5` |
| `P6` | névütközés-ellenőrzés | `LSK1-D6` |
| `P7` | `/as-version --verify` és `--check` | `LSK1-D7` |
| `P8` | Codex-hívás mérése és javítása | `LSK1-D8` |
| `P9` | `argument-hint` | `LSK1-D10` |
| `P10` | `upgrade.md`, az `installation.md` átrendezése, a doksi a 9. szakasz szerint | `LSK1-D11` |

## 6. Elfogadási próbák

- **`E1`** A telepítő macOS gyári bash-ével (3.2) és Windows PowerShell 5.1-gyel lefut az interaktív megerősítésekkel együtt (`Q1` szerint mérve); a két gépi őr egy szándékosan rossz mintán bukik.
- **`E2`** Telepítés után az `alespec-install.json` minden telepített keretfájlt felsorol helyes sha256-tal; a `sandbox.sh` és a `settings.json` nincs „teljesen a kereté” jelöléssel.
- **`E3`** Egy helyben módosított skill újratelepítéskor nem interaktívan `--force` nélkül megállást okoz, a fájl nevével; `--force`-szal felülíródik, és ezt a napló kiírja.
- **`E4`** Egy forrásból törölt script és subagent az újratelepítés után eltűnik a célprojektből; ha helyben módosították, megmarad, figyelmeztetéssel.
- **`E5`** `--uninstall` után csak a módosított és a projekt-tulajdonú fájlok maradnak, listázva.
- **`E6`** Egy projekt-saját `reviewer.md` mellett a telepítés megáll vagy kérdez, és nem írja felül.
- **`E7`** `/as-version --verify` jelzi a törölt és a módosított fájlt; `--check` megmondja, van-e újabb címke.
- **`E8`** A Codex-hívási alak mérve és dokumentálva; ha `$` kell, a `phase-close.py` Codexen azt írja ki.
- **`E9`** A README státuszsora a legutolsó `v*` címkével összhangban van; a `as-mine/`, a `demo/src` és a „symlink” szöveg eltűnt (grep).
- **`E10`** Az `upgrade.md` mindkét nyelven megvan, a `docs-tree-check.py` zöld, az `installation.md` első telepítési lépése a 2. bekezdésen belül van.

### 6.1 Tesztelés

A kör a telepítőt és a telepített fát változtatja, ezért a T0 (telepítési mátrix, referencia-jegyzék) és a T1/T1′ (a két telepítő minden ága) teljes egészében fut. A T2-ből a platformonkénti betöltés kell (a skill-frontmatter változik az `argument-hint` miatt). Új T1-esetek: módosítás-felismerés, takarítás, `--uninstall`, névütközés; új T0-esetek: bash 4-tiltás, `.ps1`-kódolás. A referencia-jegyzék a fájllista miatt frissül.

```framework-test
type: regression
paths:
  - install.sh
  - install.ps1
  - prompts/scripts/install-helper.py
  - prompts/scripts/alespec-version.py
  - prompts/scripts/phase-close.py
  - prompts/lang/hu/descriptions.json
  - prompts/lang/en/descriptions.json
  - README.md
  - README-HU.md
  - docs/hu/installation.md
  - docs/en/installation.md
  - docs/hu/upgrade.md
  - docs/en/upgrade.md
extra: []
skip_exemptions: []
refresh_states: []
```

## 7. Napló

- 2026-10-11 — vázlat a spec-kit elemzés roadmapjából (A kör).

## 8. Végrehajtási utasítás

Sorrend: `P1` → `P2` → `P3` → `P4` → `P5` → `P6` → `P7` → `P9` → `P8` → `P10`. Csomagonként commit. A `P1` önállóan kiadható; ha a kör nem azonnal indul, menjen előre bugfixként. A `P4`–`P7` a `P3`-ra épül. A `P8` a `Q3`-tól függ; ha nincs Codex-fiók, kimarad, és a napló rögzíti. A `P10` az utolsó, mert az összes új kapcsolót leírja.

## 9. Dokumentáció

| Oldal | Szakasz | Változás | Döntés |
|---|---|---|---|
| `README.md`, `README-HU.md` | státuszsor, gyorstelepítés | a valós kiadás; az `upgrade.md` linkje | `LSK1-D9`, `LSK1-D11` |
| `docs/{hu,en}/installation.md` | eleje, a telepítő leírása | a ⚠ dobozok ki; „symlink” → másolás; `--uninstall`; módosítás-felismerés | `LSK1-D3`, `LSK1-D5`, `LSK1-D9`, `LSK1-D11` |
| `docs/{hu,en}/upgrade.md` | új | gyors-tábla, verziónkénti teendők, hibaelhárítás | `LSK1-D11` |
| `docs/{hu,en}/platform-integration.md` | Codex | a mért hívási alak | `LSK1-D8` |
| `ale-spec-directory-structure.md` | 1.1 tábla, telepített fájlok | a nyilvántartás fájllistája; a kikerült mappák | `LSK1-D2`, `LSK1-D9` |
| `docs/{hu,en}/skills-and-agents.md` | `as-version` | `--verify`, `--check` | `LSK1-D7` |
