# `list-speckit-01` — A telepítő: élő hibák, rendrakás, védett frissítés és eltávolítás

> **Állapot:** `Specifikáció alatt` (2026-10-12) — a spec-kit elemzés roadmapjának A köre; a menetet a `../prompt.md` írja le
> **Branch:** `speckit-adoption`
>
> **A cél** (a Felhasználó, 2026-10-11): a spec-kit elemzés alapján négy körben átvenni, ami az ale-spec **használatát** olcsóbbá teszi, a szigor feladása nélkül (`../roadmap.md`). Ez az első kör: a telepítő ma macOS-en és Windows PowerShell 5.1 alatt valószínűleg elhasal, a frissítés szó nélkül felülírja a helyben módosított fájlokat, és a megszűnt fájlokat nem takarítja el.
>
> **Kiindulás:** a `speckit-adoption` ág `d8f7a3b` commitja (a `main` `027bae3`-ról, plusz az elemzés és a `P0`). A 2. szakasz 2026-10-12-én újramérve; a 3. szakasz döntései a Felhasználóval egyenként lezárva (4. szakasz).

## 1. A kör hatóköre

**Benne van.**
- A két élő telepítő-hiba: bash 3.2 és Windows PowerShell 5.1 (`3.1`, `3.2`).
- Rendrakás: a README státuszsora, a repóba nem illő anyag átmenetileg a `demo/to-be-reviewed/`-be, a „symlink” szövegek, a zip-ből telepített verzió (`3.6`, `3.14`, `3.16`, `Q4`).
- A Codex hívási alakjának mérése, és ha kell, a javítása (`3.13`).
- **Védett frissítés:** fájllista hash-sel a telepítési nyilvántartásban, módosítás-felismerés, a megszűnt fájlok törlése, eltávolítás, névütközés-ellenőrzés, `/as-version --verify/--check` (`1.3`, `2.3`, `3.3`, `3.8`).
- A subagentek `as-` előtagja (`as-reviewer` …) (`Q2`).
- `argument-hint` a Claude- és a Copilot-skillekben (`1.14`).
- A felhasználói `upgrade.md` mindkét nyelven, csak a mai viselkedéssel; a migrációs dobozok törlődnek az `installation.md`-ből (a doksi nem visszafelé kompatibilis).

**Nincs benne:**
- a projekt-szintű felülírás (`.alespec-overrides/`) — a roadmap „igény szerint” része, erre a körre épül;
- a platform-logika átköltöztetése Pythonba (a két shell-telepítő összevonása) — a keret belső karbantartása, nem a felhasználói út;
- távoli CI;
- a régi (fájllista nélküli) telepítések átvezetése, és a doksiban a régi verziókról érkezők teendői (`Q5`, `LSK1-D11`).

## 2. A mért állapot (2026-10-12, `speckit-adoption` `d8f7a3b`)

Újramérve; ahol a vázlat sorszáma elcsúszott vagy a tény megváltozott, az itt jelölve van.

- **bash 3.2:** `install.sh:299, 551, 630, 830` — `${confirm,,}`, `${answer,,}`, `${answer,,}`, `${codex_rm,,}` (változatlan). A `set -euo pipefail` (`install.sh:2`) mellett a bash 3.2 ezt `bad substitution` hibával dobja, tehát macOS gyári bash-ében a telepítő az első interaktív megerősítésnél megáll. A doksi macOS-t ígér (`docs/{hu,en}/installation.md:16`). **Új lelet:** egy ötödik bash 4-es elem, `read -e -i "${last_path}"` (`install.sh:184`) — a `-i` a bash 4.0-ban jelent meg; újratelepítéskor, ha a `history` fájlban van korábbi célmappa, ezen áll meg. **Konténerben mérve** (`docker.io/library/bash:3.2`, `3.2.57(1)-release`, ugyanaz, mint a macOS gyári bash-e): `${a,,}` → `bad substitution`, `read -i` → `invalid option`. Más bash 4-es vagy GNU-függő elem (`mapfile`, `declare -A`, `readlink -f`, `sed -i`, `grep -P`) nincs az `install.sh`-ban. A tesztkészletben nincs őr erre (`grep ',,}' tests/` üres); a T1 a gép bash-ét (5.x) futtatja.
- **PowerShell 5.1:** az `install.ps1` BOM nélküli, 7557 nem-ASCII bájtot tartalmaz; 24 sorában van `—`/`–` (pl. `:12`, `:219`, `:299`, `:340`, `:1093`), idézőjeles stringben is. `#Requires` nincs. A 5.1 a BOM nélküli fájlt ANSI-kódlapon olvassa, ezért a stringek elcsúsznak. A T1′ `pwsh` 7-et futtat konténerben (`tests/Containerfile:2–10`), a 5.1-et semmi nem méri, és Linux-konténerben nem is lehet (a 5.1 csak Windowson fut). PowerShell 7-specifikus szintaxis (`??`, `&&`/`||` lánc, `-AsHashtable`, `-Parallel`) nincs az `install.ps1`-ben (grep), tehát a kódolás az egyetlen ismert akadály.
- **Minden fájlírás egy helyen:** a két shell-telepítő csak a kérdéseket és az ütközés-vizsgálatot végzi, a fájlokat platformonként az `install-helper.py` írja (`install.sh:678, 720, 764, 806, 869`). A fájllista tehát egyetlen Python-helyen vezethető, és mindkét shell-ág megkapja.
- **Nincs fájllista:** az `alespec-install.json` csak a forrás állapotát és a beállításokat írja (`install-helper.py:1631–1650`, `write_install_info`); `sha256`/`manifest` nincs a telepítőben. A `copy_helper_scripts` vakon másol, kivétel-listával (`install-helper.py:228–250`); a `process_claude` ugyanígy írja az ágenseket és a skilleket (`:1342–1375`).
- **Felülírás:** az ütközés-vizsgálat a shellben van, és csak azt nézi, üres-e a célmappa (`install.sh:569` `has_existing_content`, `:581` `ask_conflict`, hívás `:657`, `:699`; `install.ps1:432` `Handle-Conflict`, `:654` `Ask-Conflict`). Nem interaktívan `--force` nélkül megáll (LG20), de egyetlen kérdés dönt az egész mappáról; a `--force` és az „igen” mindent újraír, a helyben módosított fájlt is.
- **Takarítás:** csak kézi listák — `DEPRECATED_SKILL_STEMS` (`install-helper.py:1000`, négy elem), `remove_copilot_instruction_skills` (`:1424`), `_remove_stale_agent_file` (`:1240`). A megszűnt subagent és script bent marad. Az `_is_framework_skill` (`:1008`) az `alespec` szót keresi a fájl első 2000 karakterében.
- **Névütközés:** a 12 subagent (`prompts/agents-{hu,en}/`) általános néven (`reviewer`, `researcher`, `analyzer` …) települ a `.claude/agents/<név>.md` alá (`install-helper.py:1348–1361`), a Codexnél a `.codex/agents/<név>.toml` alá (`:1119–1141`); egy azonos nevű projekt-saját ágenst a telepítő szó nélkül felülír, ha a felhasználó a mappára „igen”-t mondott. A scriptek a közös `.claude/scripts/`-be kerülnek (`:1373`).
- **A subagentek neve (a `Q2` méréséhez):** a 12 forrásfájl `prompts/agents-{hu,en}/<név>.md`, a frontmatter `name:` mezőjével (pl. `prompts/agents-hu/reviewer.md:2`). A skillek az `as-` előtagot telepítéskor kapják (a `descriptions.json` kulcsai `as-write-spec` …), a subagentek nem (ugyanott `reviewer`, `researcher` …). A név szavas előfordulása (a 12 név, `grep -rnow`, a `tests/results` nélkül) összesen 1788 sor; ebből `prompts/skills-hu` 167, `prompts/shared-hu` 117, `prompts/agents-hu` 47, `prompts/scripts` 56, `docs/hu` 265 (az `en` fa hasonló). Név szerint hivatkozik rájuk: `prompts/models.json` (platformonként 9 kulcs, pl. `reviewer`, `test-runner`), `install-helper.py:52` (`AGENT_MODEL_KEYS`), `prompts/lang/{hu,en}/descriptions.json`, a scriptek közül `round_report.py`, `ds22-gate-check.py`, `analyze-gate-check.py`, `write-scope-check.py`, `run-tests.py`, `validate-gate-check.py`, `prompts/ci/ci-status.sh`, a tesztekből `tests/lib/t2.py`, `tests/bats/install.bats`, `tests/pester/install.Tests.ps1`, `tests/script-calls/baseline-*.txt`, és a referencia-jegyzék (`tests/golden/manifest.txt`, 904 `agents/` sor). A találatok egy része nem ágens-név, hanem köznév vagy riport-név (pl. „reviewer” a prózában); a cserét ezért nem lehet vakon, szövegcserével elvégezni.
- **Eltávolítás nincs** (`grep -i uninstall install.sh install.ps1 prompts/scripts/install-helper.py` üres).
- **Verzió-ellenőrzés:** az `alespec-version.py` kapcsolói `--json`, `--stamp`, `--phase` (`alespec-version.py:157–161`); `--verify` és `--check` nincs.
- **Codex:** az ale-spec minden platformon `/as-…`-t ír a következő lépés parancsába (`phase-close.py:190–217`), és a doksi is ezt mondja (`docs/{hu,en}/platform-integration.md:101`). A Codex CLI a skilleket `$<név>` hivatkozással hívja; a spec-kit ezt Codexre így is kezeli (`_invocation_style.py:12`). **Új tény:** ezen a gépen van hitelesített Codex CLI (`codex-cli 0.147.0`, a T2 is ezt használja), tehát a mérés elvégezhető.
- **Rendetlenség:**
  - `README.md:24` / `README-HU.md:24` „alpha, nincs stabil kiadás”, holott a `v1.0.0` címke (2026-10-09) üzenete „első stabil kiadás”, és a README 72. sora is `v1.0.0`-t említ;
  - a gyökérben `as-mine/SKILL.md` = „x” (a vázlat a helyét nem mondta; a repó gyökerében van, nem a `prompts/` alatt);
  - `demo/README.md` és `demo/src` 0 bájtos fájl; mellette `demo/presentations/` van;
  - a `docs/talks/` belső előadás-anyag és egyeztetési jegyzet (`.md`, `.pdf`, `.odp`, `.png`) a felhasználói doksi fájában;
  - „symlink” szöveg: `install.sh:6, 151`, `install.ps1:196`, `docs/hu/installation.md:139`, `docs/en/installation.md:138`; függvénynév `create_symlinks` (`install.sh:879`, hívás `:1194`) és `Create-Symlinks` (`install.ps1:975`, hívás `:1250`). A vázlat `docs/hu/installation.md:95, 98, 102` hivatkozásai már nincsenek;
  - verzió `null`: csak git nélküli forrásnál (zip), `install-helper.py:1609–1611`; git-forrásnál a `source_version` mindig ad verziót.
- **A migrációs dobozok:** a `docs/{hu,en}/installation.md` 7–11. sora három „⚠ …” blokk (hu ~555, en ~692 szó), mielőtt az első telepítési lépés jönne (`:13`).
- **`argument-hint`:** sehol nincs (`grep -rn argument-hint prompts prompts/scripts/install-helper.py` üres); a skill-leírások egyszerű szövegként a `prompts/lang/{hu,en}/descriptions.json`-ban vannak. **Platform-támogatás (a telepített CLI-k kódjában mérve, 2026-10-12):** Claude Code 2.1.296 — olvassa; GitHub Copilot CLI 1.0.68 — olvassa (`changelog.json`: „Add argument-hint frontmatter support for skills”; `schemas/api.schema.json` `argumentHint`); Cursor Agent 2026.10.01 — a skill-betöltő (`Nc`) nem olvassa, csak a plugin-parancsoké (`qc`); Codex CLI 0.147.0 — nem (egyetlen előfordulás, egy beépített promptszövegben); Antigravity `agy` — nem (0 előfordulás).
- **Teszt-hatókör:** a `run-framework-test.py --auto --dry-run --plan` erre a listára a **teljes mátrixot** számolja (az `install-helper.py` a telepítő magja), 953 eset, ~54 perc (6.1).

## 3. Döntések

- **`LSK1-D1` — a két élő hiba javítása.** `install.sh`: kisbetűsítés egy `lower()` segédfüggvénnyel (`tr '[:upper:]' '[:lower:]'`), a négy helyen ezt hívja; a `read -e -i` helyett bash 3.2-n is futó előtöltés (a korábbi mappa kiírva, üres Enter = elfogadás, mint a Windows-ágon). `install.ps1`: UTF-8 BOM (5.1 és 7.x is jól olvassa). Gépi őrök: (1) a T1 interaktív esetei a `bash:3.2` konténerben is futnak; (2) T0-statikus: `.ps1` = ASCII vagy BOM, és nincs PS 7-specifikus szintaxis; (3) a 5.1 olvasási útjának szimulációja. *(`3.1`, `3.2`, `Q1`)* — **Elfogadva 2026-10-12.**
- **`LSK1-D2` — fájllista a nyilvántartásban.** Egy fájl marad: `alespec-install.json`, `"schema": 2`, `files: {relatív út: sha256}`; a régi olvasók (`alespec-version.py`) az új kulcsokat figyelmen kívül hagyják. Minden telepítő-írás egy `write_tracked()`-en át (az `install-helper.py`-ban, mert minden írás ott történik). Három fájlfajta: (1) **a keret saját fájlja** (skill, subagent, script) — nyilvántartva, frissíthető, törölhető; (2) **a projekté** (`.alespec-hooks/sandbox.sh`, ma is csak létrehozza, ha nincs: `install-helper.py:1750–1765`) — nem kerül a hash-listába; (3) **közös fájl** (`.claude/settings.json`, ma összefésüli: `:1698`) — csak a saját kulcsait írja, nem hash-eli. *(`1.3`)* — **Elfogadva 2026-10-12.**
- **`LSK1-D3` — módosítás-felismerés.** Újratelepítéskor a régi lista hash-ei alapján. A vizsgálat a helperben van (pl. `install-helper.py … --plan`, JSON-kimenettel: módosított, törlendő, ütköző fájlok), a két shell csak kérdez a kimenet alapján — így a `.sh` és a `.ps1` nem térhet el. **Interaktívan:** a módosított fájlok listája és **egyetlen** kérdés: felülír mindet / megtart mindet (a többi frissül) / megszakít. **Nem interaktívan:** `--force` nélkül megállás a listával (`exit 1`); `--force`-szal felülírás, naplóban felsorolva. **Lista nélküli (régi) telepítés:** nincs átmenet (`Q5`) — a telepítő felismeri (a nyilvántartásban nincs `schema: 2`), és megáll: „régi telepítés: töröld a keret mappáit, és telepíts újra”, a törlendő mappák listájával; a projekt fájljai (`specs/`, `.alespec-*`) érintetlenek. Ez váltja ki az „üres-e a mappa” vizsgálatot (`install.sh:569`, `install.ps1:432`). — **Elfogadva 2026-10-12.**
- **`LSK1-D4` — takarítás.** Ami a régi listában szerepel, az újban nem: ha a hash-e változatlan, törlődik naplósorral (az üresen maradt keret-mappával, pl. `as-<régi>/`, együtt); ha helyben módosították, megmarad, és a `D3` listájában „elárvult, módosított” jelöléssel figyelmeztet. Nincs külön jóváhagyás: a hash-egyezés bizonyítja, hogy érintetlen keretfájl. A kézi listák (`DEPRECATED_SKILL_STEMS`, `remove_deprecated_skills`, `_remove_stale_agent_file`, `remove_copilot_instruction_skills`) **most kivezetődnek** (`Q5`): a lista nélküli telepítést a `D3` megállítja, így rájuk nincs szükség. — **Elfogadva 2026-10-12.**
- **`LSK1-D5` — eltávolítás.** `install.sh --uninstall --platform X` / `install.ps1 -Uninstall -Platform X`. **Törlődik:** a lista szerinti változatlan keretfájl, az üresen maradt keret-mappák, végül az `alespec-install.json`. **Marad, listázva:** a módosított keretfájl, a projekt fájljai (`.alespec-hooks/`, `.alespec-secrets/`, `.alespec-env/`, `.alespec-issues/`), a `specs/`, a `docs-generated/`. **Közös fájl** (`settings.json`): a keret saját kulcsai kikerülnek, a többi marad. Interaktívan egy kérdés a lista után (törlés / mégse); nem interaktívan külön megerősítés nélkül fut (csak újratelepítéssel visszahozható fájlt töröl). A platformváltás nem külön parancs: a doksi írja le (`--uninstall` a régire, telepítés az újra). *(`2.3`)* — **Elfogadva 2026-10-12.**
- **`LSK1-D6` — névütközés.** A `D3` `--plan` kimenetének harmadik csoportja: „ütköző, nem a kereté” (a célfájl létezik, de nincs a régi listában, lista nélkül pedig nem hordozza a keret jelölését). Interaktívan egy kérdés a lista után: kihagyja ezeket (a keret többi része települ, a kihagyott fájlokat a záró üzenet megnevezi) / megszakít — felülírást nem kínál. Nem interaktívan megállás a listával; **a `--force` sem írja felül** a projekt fájlját. Az előtag (`LSK1-D12`) mellett is kell: a skill- és script-mappákban és a `.codex/agents/`-ben is lehet projekt-saját fájl. *(`3.8`)* — **Elfogadva 2026-10-12.**
- **`LSK1-D7` — `/as-version --verify` és `--check`.** A `--verify` a lista alapján kiírja a hiányzó és a módosított keretfájlokat (exit 0 = ép, 1 = eltér); lista nélküli telepítésnél jelzi, hogy nincs mihez mérni, és újratelepítést javasol. A `--check` a nyilvántartás új `source_url` mezőjéből (`git remote get-url origin` telepítéskor) `git ls-remote --tags`-szel nézi meg, van-e újabb `v*` címke; hálózat vagy cím nélkül csak jelez, exit 0 (tájékoztatás, nem kapu). GitHub API nem kell. — **Elfogadva 2026-10-12.**
- **`LSK1-D8` — Codex-hívás.** Először mérés a `P8`-ban: egy interaktív Codex-munkamenetben a `/as-version` és a `$as-version` alak, az eredmény a naplóba. **Ha a `$` kell:** a telepítő a Codex-ágon a skillek szövegében telepítéskor `/as-` → `$as-` cserét végez (a markerek kibontásával azonos lépésben; ma 247 hely a `prompts/skills-hu`, `shared-hu`, `agents-hu`, `lang/hu` fában), a `phase-close.py` a nyilvántartás `platform` mezőjéből választ előtagot (a scriptekben 58 `/as-` hely), és javul a `platform-integration.md` Codex-szakasza. **Ha a `/` is működik:** csak a doksi mondja ki, hogy mérve. A forrásbeli token (`<cmd:…>`) elvetve: nehezen olvasható forrás, nagy átírás. **Figyelendő:** a Codex és az Antigravity közös `.agents/skills/` mappát használ; ha egy projektbe mindkettő települ, a csere ütközik — a `P8` ezt is méri, és a doksi kimondja. *(`3.13`, `Q3`)* — **Elfogadva 2026-10-12.**
- **`LSK1-D9` — rendrakás.** (1) **Státuszsor** (`README.md:24`, `README-HU.md:24`): „Stabil, `v1.0.0` óta; tagelt verzióról telepíts.” (a törő változások történetét a doksi nem vezeti, `LSK1-D11`) (2) Az `as-mine/` és a `docs/talks/` (`git mv`) a `demo/to-be-reviewed/` alá; a `demo/` meglévő tartalmához (`README.md`, `src`, `presentations/`) a kör nem nyúl; az `ale-spec-directory-structure.md` `docs/` sora a `talks/` nélkül, és egy sor a `demo/`-nak. (3) Symlink-szövegek és `create_symlinks` / `Create-Symlinks` → `install_platforms` / `Install-Platforms`. (4) **Zip-verzió:** új `VERSION` fájl `$Format:%(describe)$` tartalommal és `.gitattributes`-ban `VERSION export-subst`; a `git archive` és a GitHub zip-letöltése kitölti, nincs külön kiadási lépés. Git nélküli forrásnál a `source_version` ezt olvassa; kitöltetlen helyőrzőnél `unknown`, nem `null`. *(`3.6`, `3.14`, `3.16`, `Q4`)* — **Elfogadva 2026-10-12.**
- **`LSK1-D10` — `argument-hint`.** Új `prompts/lang/{hu,en}/argument-hints.json`, skillenként egy rövid minta (nyelvenként, mert a paraméter szava nyelvfüggő; a `lang-parity-check.py` őrzi). A frontmatterbe **a Claude- és a Copilot-ágon** kerül (a 2. szakasz mérése szerint csak ezek olvassák); a platformok listája egy helyen kapcsolható. A T2 frontmatter-ellenőrzése lefedi. *(`1.14`)* — **Elfogadva 2026-10-12.**
- **`LSK1-D11` — `upgrade.md`.** **A doksi nem visszafelé kompatibilis:** csak a mai viselkedést írja le, a régi verziókról érkező felhasználóval nem foglalkozik (a Felhasználó, 2026-10-12). Új `docs/{hu,en}/upgrade.md` két résszel: (1) gyors-tábla — mit szeretnél → parancs → mikor (frissítés, `--verify`, `--check`, `--uninstall`, platformváltás); (2) hibaelhárítás — tünet → ok → teendő (pl. „megállt: módosított fájlok”, „ütköző, nem a kereté”). Verziónkénti törő-változás szakasz **nincs**. Az `installation.md` 7–11. sorának három ⚠ doboza **törlődik** (nem költözik), a helyén egy mondat a linkkel. Az oldal bekerül a `docs/{hu,en}/README.md` oldal-indexbe és a nyitólapokra; a `docs-tree-check.py` őrzi. — **Elfogadva módosítással 2026-10-12.**
- **`LSK1-D12` — a subagentek `as-` előtagja.** A forrásban átnevezve: `prompts/agents-{hu,en}/as-<név>.md`, `name: as-<név>`; ugyanígy a `models.json` és az `AGENT_MODEL_KEYS` kulcsai, a `descriptions.json` kulcsai, és minden hivatkozás a skillekben, a közös blokkokban, a scriptekben, a tesztekben és a doksiban. A forrás így azt mutatja, ami települ (nem telepítéskori átnevezés, mert a skillek szövege név szerint hívja a subagentet). A csere **kézzel ellenőrzött**: csak az ágens-azonosító változik, a köznév és a riport-név nem (2. szakasz). A régi, előtag nélküli nevekre nincs átmeneti kód (`Q5`): egy régi telepítést a `D3` megállít; egy már `schema: 2`-es telepítésben előtag nélküli ágens nem létezhet. Törő változás; a doksi csak az új neveket írja le (`LSK1-D11`). *(`Q2`)*

## 4. Kérdések

- **`Q1` (lezárva, 2026-10-12) — van-e valódi macOS- és Windows-gép a méréshez?** *Válasz:* nincs; konténerben mérünk. *Hová került:* a bash 3.2 valódi futással mérhető (`bash:3.2` image, a macOS-ével azonos verzió) → új T1-változat (`LSK1-D1`, `E1`). A PowerShell 5.1 Linux-konténerben nem futtatható → gépi őr (BOM vagy ASCII, nincs PS 7-specifikus szintaxis) és a 5.1 olvasási útjának szimulációja (a fájl cp1252-ként dekódolva, a `pwsh` 7 parserével); az `E1` Windows-ága így „gépi őrrel bizonyított”, és a doksi nem állítja, hogy valódi 5.1-en mérve van. A macOS BSD-eszközeit (`sed`, `readlink` …) a konténer sem méri; az `install.sh` ilyet ma nem használ (2. szakasz).
- **`Q2` (lezárva, 2026-10-12) — kapjanak-e a subagentek `as-` előtagot?** *Miről szól:* a `reviewer`, `researcher` stb. ütközhet a projekt saját ágenseivel; az előtag véglegesen megoldja, de törő változás. *Javaslat volt:* nem, csak ütközés-ellenőrzés. *Válasz:* **igen, ebben a körben** (a Felhasználó). *Hová került:* `LSK1-D12`, `P11`, `E11`; az ütközés-ellenőrzés (`LSK1-D6`) is marad, mert az előtag nélküli projektfájlokat és más ütközést is véd.
- **`Q3` (lezárva méréssel, 2026-10-12) — van-e Codex-fiók a méréshez?** *Válasz:* van; ezen a gépen hitelesített `codex-cli 0.147.0` fut (a T2 is ezt használja). *Hová került:* a `LSK1-D8` mérése a `P8`-ban egy valódi, interaktív Codex-munkamenetben történik (a `codex exec` nem bizonyít, mert a perjeles parancsot a felület értelmezi, nem a modell).
- **`Q4` (lezárva, 2026-10-12) — mi legyen a repóba nem illő anyaggal és a `demo/` mappával?** *Miről szól:* az `as-mine/` („x”), a `docs/talks/` (előadás-anyag és belső egyeztetési jegyzet a felhasználói doksi fájában) és a `demo/` (két üres fájl és `presentations/`) egy commitban (`29bf04d`) került be. *Javaslat volt:* szétválogatás, a belső jegyzetek ki a repóból. *Válasz:* a `demo/` marad, a tartalmával a kör nem foglalkozik; ami most nem való a repóba, az a `demo/to-be-reviewed/` alá kerül (a Felhasználó). *Hová került:* `LSK1-D9`, `P2`, `E9`, 9. szakasz.
- **`Q5` (lezárva, 2026-10-12) — kell-e a telepítőnek a régi telepítésekkel foglalkoznia?** *Miről szól:* a `D11` válaszából („a doksi nem visszafelé kompatibilis, a régi felhasználók nem érdekesek”) következik; a `D3` (lista nélküli első frissítés), a `D4` (kézi listák még egy körig) és a `D12` (régi ágensnevek egyszeri listája) csak a régi telepítések miatt hordozott átmeneti kódot. *Javaslat volt:* a kód se legyen visszafelé kompatibilis. *Válasz:* nem kell a régiekkel foglalkozni (a Felhasználó). *Hová került:* `LSK1-D3`, `LSK1-D4`, `LSK1-D12`, `E12`, `E11`.

## 5. Végrehajtási csomagok

| Csomag | Mit | Döntés |
|---|---|---|
| `P1` | bash 3.2 és `install.ps1` BOM + a két gépi őr | `LSK1-D1` |
| `P2` | rendrakás: státuszsor, `as-mine/` és `docs/talks/` → `demo/to-be-reviewed/`, symlink-szöveg, zip-verzió | `LSK1-D9` |
| `P3` | a nyilvántartás fájllistája (`write_tracked`, `schema: 2`, a három fájlfajta, `source_url`) | `LSK1-D2`, `LSK1-D7` |
| `P4` | `--plan` a helperben; módosítás-felismerés, takarítás, a lista nélküli telepítés megállítása; a kézi takarító listák kivezetése | `LSK1-D3`, `LSK1-D4` |
| `P5` | `--uninstall` mindkét telepítőben | `LSK1-D5` |
| `P6` | névütközés-ellenőrzés | `LSK1-D6` |
| `P7` | `/as-version --verify` és `--check` | `LSK1-D7` |
| `P8` | Codex-hívás mérése és javítása | `LSK1-D8` |
| `P9` | `argument-hint` | `LSK1-D10` |
| `P11` | a subagentek `as-` előtagja: átnevezés, hivatkozások, a régi nevek eltakarítása, referencia-jegyzék | `LSK1-D12` |
| `P10` | `upgrade.md`, az `installation.md` átrendezése, a doksi a 9. szakasz szerint | `LSK1-D11` |

## 6. Elfogadási próbák

- **`E1`** A T1 interaktív esetei (az újratelepítés előtöltött mappájával együtt) a `bash:3.2` konténerben zöldek; az `install.ps1` BOM-os, a cp1252-szimuláció után is hibátlanul parse-olható; mindhárom gépi őr egy szándékosan rossz mintán bukik (`Q1`).
- **`E2`** Telepítés után az `alespec-install.json` minden telepített keretfájlt felsorol helyes sha256-tal; a `sandbox.sh` és a `settings.json` nincs „teljesen a kereté” jelöléssel.
- **`E3`** Egy helyben módosított skill újratelepítéskor nem interaktívan `--force` nélkül megállást okoz, a fájl nevével; `--force`-szal felülíródik, és ezt a napló kiírja.
- **`E4`** Egy forrásból törölt script és subagent az újratelepítés után eltűnik a célprojektből; ha helyben módosították, megmarad, figyelmeztetéssel.
- **`E5`** `--uninstall` után csak a módosított és a projekt-tulajdonú fájlok maradnak, listázva.
- **`E6`** Egy projekt-saját, nem a keret által telepített fájl a keret egyik célhelyén (pl. `.claude/agents/as-reviewer.md` vagy `.claude/skills/as-write-spec/SKILL.md`) mellett a telepítés interaktívan csak a kihagyást vagy a megszakítást kínálja, nem interaktívan megáll, és `--force`-szal sem írja felül.
- **`E7`** `/as-version --verify` jelzi a törölt és a módosított fájlt; `--check` megmondja, van-e újabb címke.
- **`E8`** A Codex-hívási alak mérve és dokumentálva; ha `$` kell, a `phase-close.py` Codexen azt írja ki.
- **`E9`** A README státuszsora a legutolsó `v*` címkével összhangban van; az `as-mine/` és a `docs/talks/` a `demo/to-be-reviewed/` alatt van (a gyökérben és a `docs/` alatt nincs), a `demo/` többi tartalma változatlan (`git diff --stat`); a `docs-tree-check.py` zöld; „symlink” szöveg nincs a telepítőkben és a doksiban (grep).
- **`E10`** Az `upgrade.md` mindkét nyelven megvan, verziónkénti szakasz nélkül; a `docs-tree-check.py` zöld; az `installation.md`-ben nincs ⚠ migrációs doboz (grep), és az első telepítési lépés a 2. bekezdésen belül van.
- **`E11`** Friss telepítés után minden platformon csak `as-` előtagú subagent van, és a skillek ezen a néven hívják őket (T2 zöld); egy projekt-saját `reviewer.md` mellett a telepítés nem nyúl hozzá; `grep` a régi ágens-azonosítókra a `prompts/` és a `docs/` fában csak köznévi vagy riport-név találatot ad.
- **`E12`** Egy lista nélküli (mai, `schema` nélküli `alespec-install.json`-ú) telepítésre a telepítő nem interaktívan és interaktívan is megáll, a teendővel és a törlendő keret-mappák listájával, és semmit nem ír; a kézi takarító listák és függvények nincsenek a kódban (grep).

### 6.1 Tesztelés

A kör a telepítőt, a telepített fát és minden skill szövegét (az `as-` előtag miatt) változtatja, ezért a **teljes mátrix** fut: a `--auto --dry-run` is ezt számolja (az `install-helper.py` a telepítő magja; 20 skill érintett a 24-ből). **Számolt hatókör:** 953 eset, becsült idő ~54 perc (2026-10-12, a 60 perces kereten belül). A `type: regression` itt szűkebb a számoltnál, ezért a bővebb fut.

- **Új T1/T1′-esetek:** módosítás-felismerés (`E3`), takarítás (`E4`), `--uninstall` (`E5`), névütközés (`E6`), lista nélküli telepítés megállítása (`E12`), a zip-verzió (`VERSION`, `E9`); a T1 interaktív esetei a `bash:3.2` konténerben is (`E1`).
- **Új T0-esetek:** `.ps1` = ASCII vagy BOM, nincs PS 7-specifikus szintaxis, és a 5.1 olvasási útjának szimulációja (`E1`); a nyilvántartás fájllistája (`E2`); régi ágensnév nincs a telepített fában (`E11`).
- **T2:** a platformonkénti betöltés az `as-` előtagú subagentekkel és az `argument-hint` frontmatterrel (Claude, Copilot).
- **A referencia-jegyzék** (`tests/golden/manifest.txt`) frissül: az ágens-fájlok neve és minden skill hash-e változik — ez a kör része, nem eltérés.
- **Kiinduló állapotok:** nem kell frissíteni (`refresh_states: []`). Mérve: a `tests/states/*` csak a célprojekt fáját tartalmazza, telepített keretet nem (`after-05/hu.bundle`: 0 `agents/` fájl); a régi ágensnév egyetlen prózai említés (`plan.md:434`, `test-runner`), kapu nem olvassa.
- **Skip-felmentés:** nincs.

```framework-test
type: regression
paths:
  - install.sh
  - install.ps1
  - prompts/scripts/install-helper.py
  - prompts/scripts/alespec-version.py
  - prompts/scripts/phase-close.py
  - prompts/scripts
  - tests/golden/manifest.txt
  - tests/lib
  - tests/bats
  - tests/pester
  - tests/script-calls
  - prompts/agents-hu
  - prompts/agents-en
  - prompts/skills-hu
  - prompts/skills-en
  - prompts/shared-hu
  - prompts/shared-en
  - prompts/models.json
  - prompts/ci/ci-status.sh
  - prompts/lang/hu/descriptions.json
  - prompts/lang/hu/argument-hints.json
  - prompts/lang/en/argument-hints.json
  - prompts/lang/en/descriptions.json
  - README.md
  - VERSION
  - .gitattributes
  - ale-spec-directory-structure.md
  - docs/talks
  - as-mine
  - demo/to-be-reviewed
  - README-HU.md
  - docs/hu/installation.md
  - docs/en/installation.md
  - docs/hu/upgrade.md
  - docs/en/upgrade.md
  - docs/hu
  - docs/en
  - improvements/framework-development.md
  - improvements/meta-improve-prompts.md
extra: []
skip_exemptions: []
refresh_states: []
```

## 7. Napló

- 2026-10-11 — vázlat a spec-kit elemzés roadmapjából (A kör).
- 2026-10-12 — `Vázlat` → `Specifikáció alatt`; a 2. szakasz újramérve a `speckit-adoption` `d8f7a3b`-n; új lelet: `install.sh:184` `read -i` (bash 4).
- 2026-10-12 — `Q1` lezárva: nincs valódi gép, konténeres mérés (bash 3.2) és gépi őr (PS 5.1).
- 2026-10-12 — `Q2` lezárva: a subagentek `as-` előtagot kapnak ebben a körben (`LSK1-D12`, `P11`).
- 2026-10-12 — `Q3` lezárva méréssel: van hitelesített Codex CLI, a mérés a `P8`-ban.
- 2026-10-12 — `Q4` lezárva: a `demo/` marad; az `as-mine/` és a `docs/talks/` a `demo/to-be-reviewed/` alá.
- 2026-10-12 — `LSK1-D1`–`D10` egyenként elfogadva (a `D10` platform-méréssel: Claude + Copilot); `LSK1-D11` módosítással: a doksi nem visszafelé kompatibilis.
- 2026-10-12 — `Q5` lezárva: a telepítő sem foglalkozik a régi telepítésekkel; lista nélkül megáll, a kézi takarító listák kivezetve.

## 8. Végrehajtási utasítás

Sorrend: `P1` → `P2` → `P3` → `P4` → `P5` → `P6` → `P11` → `P7` → `P9` → `P8` → `P10`. A `P11` a `P4` után jön, hogy az átnevezés már a fájllistával és a takarítással együtt kerüljön a telepítőbe. Csomagonként commit. A `P1` az első, mert a két élő hiba miatt a telepítő ma el sem indul macOS-en és Windows PowerShell 5.1 alatt. A `P4`–`P7` a `P3`-ra épül. A `P8` egy interaktív Codex-munkamenetet kér; ezt a végrehajtó a Felhasználóval együtt futtatja, és az eredményt a napló rögzíti. A `P10` az utolsó, mert az összes új kapcsolót leírja.

## 9. Dokumentáció

Mérve 2026-10-12, `grep` a megváltozó fogalmakra (`symlink`, `alespec-install.json`, `uninstall`/`eltávolít`, `as-version`, `--force`/`-Force`, `alpha`, `talks`, `as-mine`, `argument-hint`, `Codex`, a 12 subagent-név) a `docs/hu`, `docs/en`, `README.md`, `README-HU.md`, `ale-spec-directory-structure.md`, `improvements/framework-development.md` és `improvements/meta-improve-prompts.md` fájlokban.

| Oldal | Szakasz | Változás | Döntés |
|---|---|---|---|
| `README.md`, `README-HU.md` | státuszsor (`:24`); telepítés (`README-HU.md:45`); oldal-tábla (`README-HU.md:290`); `/as-version` sor (`:72`); a subagent-név (1–1 találat) | „Stabil, `v1.0.0` óta”; az `upgrade.md` linkje és sora; `--verify`, `--check`; `as-` előtag | `LSK1-D7`, `LSK1-D9`, `LSK1-D11`, `LSK1-D12` |
| `docs/{hu,en}/installation.md` | eleje (7–11. sor, a három ⚠ doboz); a telepítő leírása; `:70` „A telepített verzió: `alespec-install.json`”; `:103` a régi Copilot-utasításfájlok eltávolítása; `:139`/`:138` „symlinkelt” | a dobozok törlése, egy mondat az `upgrade.md` linkjével; módosítás-felismerés, ütközés, `--uninstall`; a nyilvántartás `schema: 2` fájllistája és `source_url`-je; a `:103` régi-telepítési mondat törlése; „symlink” → „másolt” | `LSK1-D2`, `LSK1-D3`, `LSK1-D4`, `LSK1-D5`, `LSK1-D6`, `LSK1-D9`, `LSK1-D11` |
| `docs/{hu,en}/upgrade.md` | új | gyors-tábla, hibaelhárítás (verziónkénti rész nincs) | `LSK1-D11` |
| `docs/{hu,en}/README.md` | oldal-index (`:12` körül) | új sor: `upgrade.md` | `LSK1-D11` |
| `docs/{hu,en}/platform-integration.md` | `:14` a Codex-sor; `:101` a Codex hívási alakja; `:116` ⚠ „Régi telepítés frissítése” (Copilot); a subagent-nevek (8–8) | a mért hívási alak (és a Codex–Antigravity közös mappa); a `:116` doboz törlése; `as-` nevek; az `argument-hint` platformonként | `LSK1-D4`, `LSK1-D8`, `LSK1-D10`, `LSK1-D11`, `LSK1-D12` |
| `docs/{hu,en}/skills-and-agents.md` | `:32` `/as-version`; a subagentek (21–21) | `--verify`, `--check`; `as-` nevek | `LSK1-D7`, `LSK1-D12` |
| `docs/{hu,en}/` többi oldala, ahol subagent-név áll: `self-healing-loops.md` (40), `quality-gates.md` (16), `model-selection.md` (13), `full-flow.md` (12), `cycle-artifacts.md` (12), `lightweight-flow.md` (9), `process-diagram.md` (7), `centralized-ci.md` (7), `living-docs.md` (4), `alespec-sdlc.md` (4), `routes.md` (2), `conventions.md` (2), `quick-start.md` (2) | ahol az ágens-azonosító áll | `as-` nevek (csak az azonosító; a köznév marad) | `LSK1-D12` |
| `docs/{hu,en}/cycle-artifacts.md`, `centralized-ci.md`, `quick-start.md` | `alespec-install.json` / `as-version` említése | nem változik (a verzió-mezők megmaradnak) — mérve | — |
| `ale-spec-directory-structure.md` | 1.1 (`:29` `docs/` sor, „14 pages” és `talks/`; a `demo/`-nak nincs sora); 1.3 (`:63`, a subagentek, 26 találat); 1.6 (`:167` `alespec-version.py`); 2.1 (`:205`–`:220`, a telepített fájlok és az `alespec-install.json`) | `talks/` ki, 15 oldal (`upgrade.md`), új `demo/` sor a `to-be-reviewed/`-del; `as-` nevek; `--verify`/`--check`; a fájllista, a `VERSION`, a három fájlfajta | `LSK1-D2`, `LSK1-D7`, `LSK1-D9`, `LSK1-D11`, `LSK1-D12` |
| `improvements/framework-development.md` | `:86` a telepítő verzió-írása | a fájllista és a `VERSION` (zip) egy mondatban | `LSK1-D2`, `LSK1-D9` |
| `improvements/meta-improve-prompts.md` | `:24`, `:101`, `:163` (`as-version`, `alespec-version.py`); a scriptek táblája (`install-helper.py`); a subagent-nevek (48 találat); „A promptok aktuális állapota” | `--verify`/`--check`; a `--plan`, a fájllista, az `--uninstall`; `as-` nevek; a kör bejegyzése | `LSK1-D2`–`LSK1-D7`, `LSK1-D12` |
| `docs/{hu,en}/living-docs.md` | `:132` (`symlink` találat) | nem érintett: a `test-runs/` saját témája, nem a telepítőé — mérve | — |
| `argument-hint`, `as-mine` | — | a doksiban nincs találat — mérve | — |
