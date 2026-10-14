# `list23.2` — A régi telepítés üzenete megnevezi a projektet; a tesztek nem írnak a valódi repóba

> **Állapot:** `Specifikáció alatt` (2026-10-14) — felvéve; a három kérdés lezárva
> **Branch:** `improve-list23.2`
>
> A Felhasználó szavaival (2026-10-14): „Megint telepíteni akartam egy projektbe az ale-spec-et, de nem sikerül: […] Régi telepítés: a platformnak nincs nyilvántartása, de a keret mappáiban 43 keretfájl áll […] Projekt: `/home/adam/OneDrive/Project/Alerant/avhga/ale-spec-demo/`. Pedig nincs benne semmilyen mappa.” A kör a `list23.1` folytatása (annak régi-telepítés felismerését pontosítja). Kiinduló `main`: `481b282` (a `list23.1` beolvasztása után).

## 1. A kör hatóköre

**Benne van:**

1. **A régi telepítés üzenete megnevezi a projektet** — a telepítés és az `--uninstall` régi-telepítés kimenete a célprojekt teljes útjával kezdődik, és a törlendő keret-mappákat teljes úttal sorolja; a terv többi listája (módosított, ütköző, elárvult) előtt is ott a projekt sora (`L23.2-D1`).
2. **A `history` csak interaktív célmappa-megadásnál íródik** — `--path`-szel (tesztek, scriptek, CI) a telepítő nem írja felül a legutóbbi célmappát; `install.sh` és `install.ps1` egyformán (`L23.2-D2`, `L23.2-D3`).
3. **A T0 referencia-összevetése nem regisztrál worktree-t a valódi repóban** — a régi állapot `git archive`-ból (`L23.2-D4`).
4. A dokumentáció (9. szakasz) és a meta-prompt összefoglalója.

**Nincs benne:**

- a régi-telepítés felismerésének szabálya (a küszöb, a mappák, a közös `.agents/skills/`) — a `list23.1` óta változatlan, és a mérés szerint helyesen működött (2.1);
- a shell hibasorainak szövege (`install.sh:588`, `:683`; `install.ps1:679`, `:784`) — a T1-katalógus (`# @case … errors=`) ezekhez kötött; a projekt útja a helper kimenetébe kerül, amely közvetlenül fölöttük áll;
- a most beragadt 7 worktree-bejegyzés eltakarítása (`git worktree prune`) — egyszeri helyi teendő, nem a keret része (a Felhasználónak ajánlva, 7. Napló);
- a tesztek Python-rétegének forrásmásolatra állítása (a Q1 (b) útja) — a `L23.2-D2` után a `--path`-os hívás a `history`-t nem írja, más írás a forrásba a telepítőből nem megy (2.2).

## 2. A mért állapot (2026-10-14, `main` `481b282`)

### 2.1 A bejelentett hiba reprodukálása

A Felhasználó futása a `improve-list23.1` ág telepítőjével ment (`24a01e2`; az üzenet szövege csak ott állt, a `main`-en akkor még nem — `git grep "fájllista előtti" improve-list23.1`), a régi-telepítés logikája a `14573c1` (P1) óta változatlan (`git diff 14573c1 24a01e2 -- prompts/scripts/install-helper.py install.sh` üres).

- A megnevezett projektben (`/home/adam/OneDrive/Project/Alerant/avhga/ale-spec-demo`) **nincs** `.agents` mappa; a régi `.agents` és `.claude` a Kukában áll (`~/.local/share/Trash/info/.7.agents.trashinfo`: `DeletionDate=2026-10-13T22:35:47`), a projekt mappájának mtime-ja azóta változatlan (`2026-10-13 22:35:47`) — a futás idején (01:13 után) sem volt benne.
- A `24a01e2` telepítője ennek a projektnek a másolatain (scratchpad; `node_modules` nélkül és vele; `--path`-szel és interaktívan, a Felhasználó választásaival: antigravity, központosított, `antigravity` CI-ágens, `skip`) **minden esetben `Success`**.
- A „43 keretfájl” pontosan egy **másik** projektre illik: `/home/adam/repositories/Alerant/alespec-demo` (régi antigravity-telepítés 2026-10-01-ről, nyilvántartás nélkül, 60 fájl a három keret-mappában) — `install-helper.py antigravity … --plan` a másolatán: „a keret mappáiban **43** keretfájl áll”, `PLAN legacy=1`. A Kukából visszaállított régi `ale-spec-demo/.agents` 36-ot adna, más jelölt (`find /home /tmp -path '*/.agents/scripts'`) egyiket sem.

**Következtetés:** a felismerés helyesen működött, a telepítő egy másik célmappára futott. Két hiba tette ezt észrevehetetlenné és valószínűvé:

1. **A kimenet nem nevezi meg a projektet.** `prompts/scripts/install-helper.py:2006-2017` (`print_plan`) és `:2127-2135` (`uninstall`) csak a darabszámot és a mappák **relatív** útját írja ki (`print_legacy_removal`, `:1795-1802`: `    - .agents/agents`); a `install.sh:588` / `:683` hibasora sem. A célmappa egyetlen sora az 1. lépés `Célprojekt:` sora (`install.sh:225`, `install.ps1:282`), amely a hibaüzenet előtt képernyőkkel korábban áll — a Felhasználó idézete ezt már nem tartalmazza.
2. **Az Enter-alapértelmezés megbízhatatlan** (2.2): a „Legutóbbi telepítés helye” a keret tesztjeinek utolsó célmappája lehet.

Mellékmérés: az interaktív célmappa nem lesz abszolút (`install.sh:229` `PROJECT_PATH="${project_path}"`, a `--path` ága igen: `:1146` `cd … && pwd`) — egy relatív bevitel relatívan jutna a helperhez; a kiírásnál ezért a helper oldja fel (`L23.2-D1`).

### 2.2 A `history` fájl

- Író: `install.sh:107-121` (`save_history`), hívás `:1185` — **minden** sikeres telepítés után, `--path`-nél is; `install.ps1:118-133` (`Save-History`), hívás `:1235-1237` ugyanígy. Olvasó: csak az interaktív 1. lépés (`install.sh:179` `load_last_project_path`, `install.ps1` `Ask-ProjectPath`).
- A repó mai `history`-ja: `LAST_PROJECT_PATH=/tmp/alespec-ft-27roltu4/sh/copilot__en-en__command`, `LAST_INSTALL=2026-10-14 02:18:45` — a `list23.1` záró tesztjének (`20261014T001226Z-dev`, 02:12–02:18) egy T1′ esete.
- A forrás: a tesztek Python-rétege a **valódi repó** telepítőjét hívja — `tests/lib/layout.py:39-47` (`install()`, `src_root` nélkül `ROOT`), hívói: `tests/lib/t0.py` (4 hívás, köztük a 144 telepítés), `t1.py:115`, `t1p.py:150` (a `sh/<kombináció>` célmappa — ez írta a mai sort), `t3core.py:117`, `t0scripts.py:213`. A bats és a Pester forrásmásolatból telepít (`tests/bats/helpers.bash:1-11`: „a valódi repóba nem írhat teszt”; `tests/pester/install.Tests.ps1:28`) — a Python-réteg ezt a szabályt sérti.
- A `history`-ra épülő esetek: `T1-050` (interaktív út → `history` íródik, `tests/bats/install.bats:356-363`, Pester `:420-424`), `T1-053` (Enter = a legutóbbi hely; a megszűnt hely jelezve, bats `:380-391`, Pester `:442-448`) — mindkettő interaktív, `--path`-os `history`-írást egyik teszt sem vár (`grep -n history tests/bats/install.bats tests/pester/install.Tests.ps1`).
- A dokumentáció: `docs/{hu,en}/installation.md:32` („Újratelepítéskor a legutóbbi célmappa automatikusan fel van kínálva … `history`”), `ale-spec-directory-structure.md:29` (a `history` sora).

### 2.3 A T0 referencia-összevetése és a worktree-k

- `tests/lib/t0.py:416-437` (`golden_diff`, hívás `:469`): a `<base>` ref telepítéséhez `git worktree add --detach <workdir>/base-src <base>` **a valódi repóban**, a `finally` ágban `worktree remove --force`. Megszakadt futásnál (időkorlát, Ctrl+C) a `finally` nem fut, a `/tmp` munkamappa viszont eltűnik → a bejegyzés beragad.
- Ma: `git worktree list` 7 `prunable` bejegyzés, mind `/tmp/alespec-ft-*/base-src`, mind `0e1fad4`, a mappájuk nem létezik.
- `git archive` a `.gitattributes` szerint a `VERSION` helyőrzőjét kitölti (`VERSION export-subst`) — a régi állapot telepítése így a git nélküli (zip) úton kapja a verzióját; a `golden_diff` csak naplóba ír (a változott fájlok diffje), kapu nem épül rá.
- `tests/lib/t0scripts.py:282` is `worktree add`-ot hív, de egy eldobható tárolóban (`root`), nem a repóban — nem érintett.

### 2.4 A régi telepítés kimenetére épülő tesztek

`T1-085`, `T1-087`, `T1-094`, `T1-095` (bats `:719-735`, `:794-817`, `:930-946`, `:1045-1049`; Pester `:781-796`, `:848-874`, `:980-996`, `:1092-1096`) a shell hibasorát és a „Régi telepítés” szót várják — a `L23.2-D1` ezeket nem változtatja (a shell sorai maradnak, a helper sora bővül). A `T1-094` / `T1-095` a törlendő mappák listáját nem idézi szó szerint (`grep -n "    - \." tests/bats/install.bats` üres).

## 3. Döntések

**`L23.2-D1` — a projekt a kimenetben, teljes úttal.** (2.1) A helper minden olyan kimenete, amely a célprojekt fájljairól vagy mappáiról listát ad, egy sorral kezdődik: `  Projekt: <a célmappa abszolút útja>` (`Path(dest).resolve()`). Érintett: `print_plan` — a régi telepítés ága és a többi lista (módosított, ütköző, elárvult), ha legalább egy listát kiír; az `uninstall` — a régi telepítés két ága és a „Nincs mit eltávolítani” előtti sor („Ehhez a platformhoz nincs ale-spec telepítés **a `<út>` projektben**”). A `print_legacy_removal` a törlendő keret-mappákat **abszolút** úttal sorolja (`    - /…/projekt/.agents/agents`), így a sor másolható, és a felhasználó látja, hol keresse; a közös mappa sora is abszolút. A darabszámos mondat változatlan. A shell hibasorai (`install.sh:588`, `:683`, `install.ps1:679`, `:784`) változatlanok (1. hatókör). A helper kimenete mindkét telepítőn ugyanaz (a `.ps1` is a helpert hívja) — a `T1p/equal` bájtra azonos fát vár, a konzolkimenetet nem.

**`L23.2-D2` — a `history` csak interaktív célmappánál.** (Q1 (a)) Az `install.sh` a `history`-t csak akkor írja, ha a célmappát az 1. lépés kérdezte (`ask_project_path`); `--path` mellett nem — sem létrehozni, sem felülírni. Megvalósítás: egy jelző (`PATH_ASKED=1` az `ask_project_path` végén), a `main()` `save_history` hívása ehhez kötve (`install.sh:1185`); az `install.ps1` ugyanígy (`Ask-ProjectPath` → `$script:PATH_ASKED`, `:1235-1237`). Az `--uninstall` ma sem ír `history`-t — nem változik. Következmény: a tesztek Python-rétege (2.2) és minden scriptelt / CI-telepítés a felhasználó alapértelmezését többé nem írja felül; egy `--path`-os kézi telepítés sem frissíti — a felajánlott mappa a legutóbbi **interaktívan megadott** célmappa.

**`L23.2-D3` — új T1-eset: `T1-096`.** (`framework-development.md` 6.8) bats és Pester azonos azonosítóval, `# @case T1-096 switches=--path platforms=claude` sorral: (a) a forrásban nincs `history` → egy `--path`-os telepítés után sincs; (b) a forrásban egy ismert `history` áll → a `--path`-os telepítés után bájtra azonos. A `T1-050` (interaktív → íródik) és a `T1-053` változatlanul zöld — ez a D2 másik fele.

**`L23.2-D4` — a T0 régi állapota `git archive`-ból.** (Q2) A `golden_diff` (`tests/lib/t0.py:416-437`) a `<base>` refet `git archive --format=tar <base>` + kicsomagolás útján teszi a futás saját mappájába (`<workdir>/base-src`), worktree-regisztráció nélkül; a `finally` ág helyett a munkamappa a futással együtt törlődik. Hibánál (ismeretlen ref) a mai napló-sor marad („a `<base>` … nem jött létre: …”). A naplóba írt diff tartalma nem változik, kivéve a verzió-mezőket (a régi állapot a `VERSION` fájlból kapja a verzióját, 2.3) — a `golden_diff` csak tájékoztat, kapu nem épül rá.

**`L23.2-D5` — a záró teszt token nélkül.** (A Felhasználó állandó szabálya; a `list23.1` 6.1-gyel egyezően.) A kör T0 + T1 + T1′ futással zár (6.1); a T2/T3 csak kifejezett kérésre. A `can-merge` `--auto` feltételét a beolvasztáskor a Felhasználó oldja fel, a Naplóban rögzítve.

## 4. Kérdések

| # | kérdés | állapot | válasz | hová került |
|---|---|---|---|---|
| Q1 | Hogyan ne írják felül a tesztek a `history` alapértelmezését: (a) csak az interaktív célmappa írja; (b) a tesztek forrásmásolatból telepítenek; (c) mindkettő? | lezárva (2026-10-14) | (a) | `L23.2-D2`, `L23.2-D3`, `P2`, `E3`, `E4` |
| Q2 | A beragadt teszt-worktree-k (2.3) bekerüljenek-e a körbe? | lezárva (2026-10-14) | igen, `git archive`-szal | `L23.2-D4`, `P3`, `E6` |
| Q3 | Honnan induljon az ág: előbb a `list23.1` beolvasztása, vagy a `list23.1` ágáról? | lezárva (2026-10-14) | előbb a beolvasztás (`0866d31`), az ág a frissített `main`-ről | fejléc, 2. szakasz |

## 5. Végrehajtási csomagok

| csomag | mit | döntés | fájlok |
|---|---|---|---|
| `P1` | a projekt sora és az abszolút mappák a helper terv- és eltávolítás-kimenetében | `L23.2-D1` | `prompts/scripts/install-helper.py` |
| `P2` | a `history` csak interaktív célmappánál; `T1-096` bats + Pester | `L23.2-D2`, `L23.2-D3` | `install.sh`, `install.ps1`, `tests/bats/install.bats`, `tests/pester/install.Tests.ps1` |
| `P3` | a `golden_diff` `git archive`-ból | `L23.2-D4` | `tests/lib/t0.py` |
| `P4` | a dokumentáció (9. szakasz, hu + en) és a meta-prompt összefoglalója | 9. | lásd 9. |
| `P5` | a záró teszt (token nélkül) és a Napló | `L23.2-D5` | — |

## 6. Elfogadási próbák

- **E1** (`P1`) — a `/home/adam/repositories/Alerant/alespec-demo` scratchpad-másolatán `install-helper.py antigravity <forrás> <másolat> hu hu --plan`: a kimenet első sora `  Projekt: <a másolat abszolút útja>`, a törlendő mappák `    - <abszolút út>/.agents/agents` alakúak, `PLAN legacy=1`; ugyanez **relatív** célmappával (`cd <szülő> && … ./<másolat>`) is abszolút utat ír.
- **E2** (`P1`) — ugyanott `--uninstall` (`PLAN missing=0 legacy=1`): a projekt sora és az abszolút mappák; egy üres mappán a „Nincs mit eltávolítani” előtti sor a projekt útját nevezi meg.
- **E3** (`P2`) — scratchpad-forrásmásolaton: `install.sh --platform claude --path <p> …` után a forrás `history`-ja nem jön létre; egy előre beírt `history` `sha256`-a előtte és utána azonos; az interaktív út (`printf … | install.sh`) után a `history` a megadott mappát tartalmazza.
- **E4** (`P2`) — `T1-096` (a), (b) zöld a bats-ban és a Pesterben; `T1-050`, `T1-053` zöld; a `T0/completeness` az új esetet fedettnek látja.
- **E5** (`P2`, `P3`) — a repó `history` fájljának `sha256`-a és a `git worktree list` kimenete egy `python3 tests/run-framework-test.py --type smoke --level 0 --level 1 --level 1p` futás előtt és után azonos.
- **E6** (`P3`) — a `golden_diff` közvetlen hívása (egy `ctx` csonkkal: ideiglenes `workdir`, naplógyűjtő; `Combo("claude","hu","hu")`, `base="main"`, egy változott fájllal): a napló a diffet tartalmazza, a „nem jött létre” sor nem; `git worktree list` változatlan; ismeretlen refre (`base="nincs-ilyen"`) a „nem jött létre” sor, kivétel nélkül.
- **E7** — a kötelező ellenőrzések zöldek (`lang-parity-check.py` + `--strict`, `docs-tree-check.py`, `product-text-check.py --check`, `improvement-status.py --check`); a referencia-jegyzék a `P1`–`P3` után nem változik (a helper csak a konzolkimenetet, a telepítők csak a forrás `history`-ját érintik); a `P4` után szándékosan változik: a projekt-nyelv dokumentációja `.alespec-docs/`-ként települ, ezért a `P4` commitja a `--type smoke --level 0 --accept`-et is tartalmazza — kombinációnként pontosan a projekt-nyelv `installation.md`-je és `upgrade.md`-je (a `list23.1` P8-javításának tanulsága).
- **E8** (`P4`) — a söprés: `grep -n "history" docs/{hu,en}/installation.md ale-spec-directory-structure.md` minden találata az interaktív megkötést mondja; a `docs/{hu,en}/upgrade.md` régi-telepítés sora a projekt sorára utal.

### 6.1 Tesztelés

A `P1` a telepítő segédjét változtatja — a futtató ezért a **teljes mátrixot** számolja (1147 eset, ~38 perc, T2/T3-mal) („a telepítő magja”). A helper változása csak a konzolkimenetet érinti (a kiírt fájlokat nem): a T0 (a 144 telepítés referencia-jegyzéke, változatlan) és a T1/T1′ (a régi telepítés esetei: `T1-085`, `T1-087`, `T1-094`, `T1-095`) bizonyítja. A `P2` a két telepítőt és a T1-készletet változtatja — a T1/T1′ (`T1-050`, `T1-053`, az új `T1-096`) méri, a `T1p/equal` a két telepítő bájtra azonos fáját. A `P3` a T0 réteget változtatja — a tesztkészlet változásánál az érintett réteg teljes futása (T0), és az `E5`, `E6`. A skillek szövege nem változik: a T2/T3-nak nincs mit mérnie, ami ebben a körben más lenne.

**A záró teszt ezért token nélküli** (`L23.2-D5`): `python3 tests/run-framework-test.py --type full --level 0 --level 1 --level 1p --plan improvements/improvement-cycles/improve-list23.2.md` (T0 + T1 + T1′, ~6–7 perc, LLM-hívás nélkül). Ez `dev` futás; a `can-merge` zöld `--auto` futást kér — ezt a feltételt a beolvasztáskor a Felhasználó oldja fel, a Naplóban rögzítve. Kiinduló állapotot nem kell frissíteni (a kör egy keret-fájl szerkezetét sem változtatja). Felmentett `skip` nincs.

```framework-test
type: auto
paths:
  - prompts/scripts/install-helper.py
  - install.sh
  - install.ps1
  - tests/bats/install.bats
  - tests/pester/install.Tests.ps1
  - tests/lib/t0.py
  - docs/hu/installation.md
  - docs/en/installation.md
  - docs/hu/upgrade.md
  - docs/en/upgrade.md
  - ale-spec-directory-structure.md
  - improvements/framework-development.md
  - improvements/meta-improve-prompts.md
extra: []
skip_exemptions: []
refresh_states: []
```

A `python3 tests/run-framework-test.py --auto --dry-run --plan improvements/improvement-cycles/improve-list23.2.md` kimenete (2026-10-14, a felvételkor):

```
a futtató számolta hatókör: teljes mátrix (T0–T3 minden skillre, minden platformon, a négy nyelvpáron)
a terv hatóköre: T0; T1; T1′
a terv szűkebb a számoltnál → a bővebb fut
esetek: 1147; becsült idő: 37.8 perc
okok: prompts/scripts/install-helper.py: a telepítő magja → teljes mátrix;
      install.sh, install.ps1: a telepítő → T2 minden skillre és subagentre;
      tests/bats/install.bats, tests/pester/install.Tests.ps1, tests/lib/t0.py: T0/T1 (a „mindig” sor);
      a docs/…, ale-spec-directory-structure.md, improvements/…: dokumentáció → a „mindig” sor
```

A futtató a `docs/` oldalait „nem települ”-nek írja, pedig a projekt-nyelv fája `.alespec-docs/`-ként települ (`install_alespec_docs`) — a hatókört ez nem szűkíti (a T0 mindig fut, és a referencia-jegyzéken méri), csak a kiírt ok pontatlan; ebben a körben nem javítjuk.

## 7. Napló

- 2026-10-14 — **Felvétel.** A Felhasználó telepítési hibajelentéséből (a fejléc idézete). Mérve (2.1): a felismerés helyes volt, a telepítő egy másik projektre (`repositories/Alerant/alespec-demo`) futott; a kimenet nem nevezi meg a projektet, és az Enter-alapértelmezést a tesztek felülírják (2.2). Q3 alapján előbb a `list23.1` beolvasztása (`0866d31`, `481b282`, push), az ág a frissített `main`-ről. Q1 → `L23.2-D2`, Q2 → `L23.2-D4`. A Felhasználónak ajánlva, a körön kívül: a 7 beragadt bejegyzés `git worktree prune`-nal eltakarítható; a telepítéshez most az 1. lépésben a célmappát beírni (nem Enterrel elfogadni).

## 8. Végrehajtási utasítás

1. A `can-implement` kapu után a csomagok sorrendje: `P1` → `P2` → `P3` → `P4` → `P5`; csomagonként egy commit (`feat|fix|docs: improve-list23.2 Pk — …`), a `-tasks.md` pipájával és egy Napló-sorral (a próbák eredményével).
2. Minden commit előtt a kötelező ellenőrzések (`framework-development.md` 1.); a `P1`–`P3` után a csomag rétegei (`--type smoke --level 0`, `--level 1 --level 1p`).
3. A `P4` a 9. szakasz minden sorát mindkét nyelven, ugyanabban a commitban vezeti át, a referencia-jegyzék elfogadásával együtt (`E7`); a meta-prompt „A promptok aktuális állapota” szakasza a kör összefoglalójával bővül.
4. **Megállás:** ha a `T1p/equal` a `P2` után eltérést mutat (a két telepítő nem ugyanazt teszi), vagy ha a `golden_diff` `git archive`-os útja egy kombinációban más fájlkészletet ad, mint a worktree-s (az `export-ignore` vagy a `VERSION` miatt) — a Felhasználó dönt.
5. `P5`: a záró teszt (6.1); piros futással a kör nem zárható; a futás azonosítója és a hatókör a Naplóba; utána `Végrehajtás kész`.

## 9. Dokumentáció

Mérve (2026-10-14, `grep -n -i "history\|régi telepítés\|old install\|nyilvántartás nélkül"` a `docs/hu`, `docs/en`, `README.md`, `README-HU.md`, `ale-spec-directory-structure.md`, `improvements/framework-development.md`, `improvements/meta-improve-prompts.md` fölött):

| oldal | szakasz | változás | döntés |
|---|---|---|---|
| `docs/hu/installation.md`, `docs/en/installation.md` | „Telepítés lépései”, `:32` (a legutóbbi célmappa) | a `history`-t csak az interaktívan megadott célmappa írja; `--path`-szel (scriptek, CI) nem | `L23.2-D2` |
| `docs/hu/installation.md`, `docs/en/installation.md` | „Újratelepítés: …”, `:98` (a régi telepítés teendője) | a kimenet a projekt teljes útjával kezdődik, a törlendő mappákat teljes úttal sorolja — ellenőrizd, hogy a jó projektre mutat | `L23.2-D1` |
| `docs/hu/upgrade.md`, `docs/en/upgrade.md` | a hibaüzenetek táblája, `:31` („Régi telepítés (nincs fájllista) …”) | egy félmondat: a fölötte álló `Projekt:` sor mutatja, melyik mappát nézte a telepítő — ha nem azt vártad, az 1. lépésben add meg a célmappát | `L23.2-D1`, `L23.2-D2` |
| `ale-spec-directory-structure.md` | a gyökér táblája, `:29` (`history`) | „only an interactively given target folder is recorded; `--path` runs leave it untouched” | `L23.2-D2` |
| `improvements/framework-development.md` | 6. bevezető vagy 6.2 | egy mondat: a tesztek a valódi repóba nem írnak (a telepítő `--path`-szel nem ír `history`-t; a T0 régi állapota `git archive`-ból, worktree nélkül) | `L23.2-D2`, `L23.2-D4` |
| `improvements/meta-improve-prompts.md` | „A promptok aktuális állapota” | a kör összefoglalója egy bekezdésben | — |
| `docs/{hu,en}/centralized-ci.md` | `:372` (a `--force` és a régi telepítés) | nem érintett — a pipeline viselkedése nem változik, a kimenet bővülése nem igényel mondatot; mérve | — |
| `docs/{hu,en}/troubleshooting.md` | — | nem érintett — a régi telepítésnek nincs tünet-sora, szabály-azonosító nem keletkezik; mérve | — |
| `README.md`, `README-HU.md` | — | nem érintett — sem a `history`, sem a régi telepítés nem szerepel; mérve | — |
| a többi `docs/` oldal | — | nem érintett — a `history` találatai (`conventions.md:88`, `centralized-ci.md:123`, `:151`, `:614`, `quality-gates.md:111`) a git-történetet jelentik, nem a fájlt; mérve | — |
