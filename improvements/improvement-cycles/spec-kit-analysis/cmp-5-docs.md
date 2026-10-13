# Dokumentáció és projekt-higiénia: spec-kit és ale-spec összevetése

> Terület: a felhasználói dokumentáció, a fogalmi magyarázat, a példák, a hibaelhárítás, a
> döntési napló, a kiadási jegyzet, a közreműködői és az ágenseknek szóló útmutató, az issue-sablonok
> és a kétnyelvűség. Csak olvasva, 2026-10-11-i állapot.
>
> - **spec-kit:** `/home/adam/tmp/flowx/spec-kit` (v1.1.3, 2026-10-09)
> - **ale-spec:** `/home/adam/repositories/Alerant/ale-spec`, `improve-list22` ág (az utolsó címke `v1.0.0`)
>
> Jelölés: **súly** = mennyit számít egy új felhasználónak vagy a karbantartásnak (nagy / közepes / kicsi);
> **költség** = becsült átvételi munka (S ≈ fél nap alatt, M ≈ 1–2 nap, L ≈ egy teljes kör vagy több).
> Minden „nincs” állítást fájlkereséssel ellenőriztem (`find`, `git ls-files`, `grep`).

---

## 0. Röviden

A spec-kit dokumentációja **termékként van megírva**: egy belépési pont, „melyik folyamat kell
neked” tábla, három soros quick start, külön frissítési útmutató hibaelhárítással, generált
CHANGELOG, dokumentációs weboldal, issue-űrlapok, AGENTS.md, CONTRIBUTING. Az ale-spec
dokumentációja **tartalomban mélyebb és fegyelmezettebb** (gépi paritás-kapu a két nyelv között, a
doksi-példák a scriptekhez mérve, minden kör kötelező Dokumentáció szakasza, részletes döntési
napló), de **egy új felhasználó számára nehezen járható**: nincs valódi quick start, a
telepítési oldal törő változásokkal kezdődik, a státusz-sor ellentmond a kiadásnak, a demó üres, és
a projekt-higiénia fájljai (CHANGELOG, AGENTS.md, CONTRIBUTING, issue-sablonok) hiányoznak.

---

## 1. Mi van jobban megcsinálva a spec-kitben, és hogyan vehetnénk át?

### 1.1 Belépési pont: „mit akarsz csinálni?” tábla a README elején — súly: nagy, költség: S

- **spec-kit:** `README.md` 21–34. sor: egy háromsoros tábla (*What you need → Process → Outcome*),
  utána rögtön a „Get started” három parancsa, majd folyamatonként egy-egy 5–6 soros, másolható
  parancssor. Ugyanez a `docs/index.md` tetején (`Choose your process`).
- **ale-spec:** `README.md` 26–75. sor: a telepítés után rögtön egy 24 soros parancstábla, amely
  minden skillt egyenrangúan sorol; a „melyik út kell” döntés csak a 6. szakaszban (260. sor) és a
  `docs/en/routes.md`-ben jön.
- **Átvétel:** a nyitólap 1. szakasza elé egy négysoros tábla: *„Új funkció → teljes ciklus
  (`/as-project-setup` → `/as-add-cycles`)”, „Kis módosítás → `/as-quick-flow`”, „Még nem tudom, mit
  akarok → `/as-brainstorm`”, „Hiba → `/as-report-bug`”*. A 24 soros parancstábla átköltözhet a
  `docs/*/skills-and-agents.md`-be, a nyitólapon a hét leggyakoribb parancs elég. Mindkét nyelven;
  a `docs-tree-check.py` a címsor-paritást őrzi.

### 1.2 Végigvitt mintapélda (running example) a quick startban — súly: nagy, költség: M

- **spec-kit:** `docs/quickstart.md` egyetlen példán (*Taskify*) viszi végig mind a kilenc lépést,
  lépésenként egy konkrét, bemásolható prompttal (pl. 84–100. sor); a `spec-driven.md` 105–150. sora
  egy chat-funkción mutatja meg, milyen fájlok keletkeznek.
- **ale-spec:** a `docs/en/quick-start.md` (41 sor) az indexben azt ígéri, hogy „the first cycle end
  to end, with the slash commands”, de valójában a parancstábla prózai másolata — egyetlen
  példa-prompt, egyetlen keletkező fájl sincs benne. A végigvitt példa a `docs/en/full-flow.md`
  4.7-es szakaszában (218. sortól) van eldugva, kommentként írt lépésekkel.
- **Átvétel:** a `quick-start.md`-t a `full-flow.md` 4.7-es példájára építeni (egy kitalált kis
  alkalmazás, pl. a meglévő `cycle-02-oidc-login`): telepítés → `/as-project-setup` → … →
  `/as-merge-deploy-test`, lépésenként a bemásolható prompt, a keletkező fájl és a várható
  záróüzenet. A 4.7 maradhat a részletes változat, a quick start linkeljen rá.

### 1.3 Külön frissítési útmutató gyors-referencia táblával és hibaelhárítással — súly: nagy, költség: M

- **spec-kit:** `docs/upgrade.md` (550 sor): az elején „Quick Reference” tábla (*mit frissítesz →
  parancs → mikor*), külön rész a CLI-re és a projektfájlokra, és egy `## Troubleshooting` szakasz
  tünet → ok → javítás alakban (362. sortól: „Slash commands not showing up after upgrade”,
  „Will init overwrite my constitution customizations?” stb.).
- **ale-spec:** a frissítés tudnivalói a `docs/en/installation.md` **legtetején** állnak, három
  egyenként 150–250 szavas „⚠ Updating …” blokkban (7., 9., 11. sor), mielőtt az olvasó egyáltalán
  a telepítés lépéseihez érne. A verziók közti teendőket ezen kívül csak a GitHub-release jegyzete
  tartalmazza (`improvements/meta-improve-prompts.md` 459. sor írja le a menetét), a repóban nem.
- **Átvétel:** új `docs/{en,hu}/upgrade.md`: (1) gyors-referencia tábla (*újratelepítés `--force`
  → `/as-project-setup` újrafuttatása → a futó ciklusok teendője*), (2) verziónként egy szakasz a
  törő változásokkal (a mostani három ⚠ blokk ide költözik, a legújabb felül), (3) tünet → ok →
  teendő tábla (pl. „`exit 2`: the old settings layout”, „a skill nem jelenik meg az újratelepítés
  után”). Az `installation.md` tetején egyetlen sor maradjon: „Meglévő projektet frissítesz? →
  upgrade.md”.

### 1.4 Generált CHANGELOG a repóban — súly: közepes, költség: S–M

- **spec-kit:** `CHANGELOG.md` (3152 sor), a `release-trigger.yml` generálja a commit-üzenetekből;
  a folyamat leírása `.github/workflows/RELEASE-PROCESS.md`. Minden verzió dátummal, PR-számmal.
- **ale-spec:** nincs `CHANGELOG.md` (ellenőrizve: `git ls-files | grep -i changelog` üres). A
  kiadási jegyzet csak a GitHub-release-ben él; a repót klónozó vagy offline olvasó nem látja,
  és a GitHub-hozzáférés nélküli (privát repó) olvasó sem. Paradox módon a keret a *célprojektben*
  kötelezően vezet `docs-generated/CHANGELOG.md`-t (`08-doc-sync`), magának viszont nem.
- **Átvétel:** a `/asdev-merge-and-release` amúgy is megírja a kiadási jegyzetet; ugyanazt a szöveget
  írja be egy `CHANGELOG.md` tetejére is (verzió, dátum, a benne lévő körök, törő változások,
  frissítési teendők), ugyanabban a `chore:` commitban. A commit-üzenetekből való generálás itt
  **nem** jó minta, mert az ale-spec commitjai belső azonosítókra hivatkoznak (`feat: improve-list22
  P4 — …`), ezek a felhasználónak semmit nem mondanak.

### 1.5 AGENTS.md mint router — súly: közepes, költség: S

- **spec-kit:** `AGENTS.md` (66 sor): nem ismétli a szabályokat, hanem feladattípusonként
  megmondja, melyik tervezési dokumentumot kell előbb elolvasni (CLI-parancs → `design/cli.md`,
  integráció → `design/integration.md`, tesztelés → `CONTRIBUTING.md#testing-deterministic-behavior`),
  plus egy „Common Pitfalls” lista.
- **ale-spec:** nincs `AGENTS.md` és nincs `CLAUDE.md` (ellenőrizve). Az ágens a keret szabályait
  csak a fejlesztői skilleken keresztül kapja meg (`/asdev-*` → `meta-improve-prompts.md`); egy
  skill nélkül indított munkamenet (vagy egy másik ágens, pl. Codex, Copilot) a repó
  megnyitásakor semmit nem lát a kötelező ellenőrzésekből (`framework-development.md` 1. szakasz
  táblája) és a „specifikáció közben nincs fájl-írás” szabályból.
- **Átvétel:** egy 30–50 soros `AGENTS.md` (és `CLAUDE.md` → `@AGENTS.md` hivatkozás):
  (1) „mielőtt bármit módosítasz: `framework-development.md` 1. szakasz, és a `/asdev-*` skillek”;
  (2) feladattípusonként a router (prompt → `meta-improve-prompts.md` megfelelő szakasza; doksi →
  `docs-tree-check.py`; telepítő → `tests/run-framework-test.py`); (3) a kötelező commit előtti
  parancsok; (4) a két tiltás (lezárt kör fájlja; specifikáció közben nincs írás). Ez nem
  duplikálja a meta-promptot, csak odavezet.

### 1.6 Hibaelhárítás tünet → ok → teendő alakban, nem csak a CI-ra — súly: közepes, költség: M

- **spec-kit:** `docs/installation.md` `## Troubleshooting` (176. sor), `docs/upgrade.md`
  `## Troubleshooting` (362. sor), a `concepts/complex-features.md` pedig egy tipikus hibajelenséget
  (az ágens a hosszú `implement` közepén elveszti a fonalat) ok és három javítási lehetőség mentén tárgyal.
- **ale-spec:** jó minőségű tünet → ok → hol nézd tábla van, de **csak** a
  `docs/en/centralized-ci.md` 9. szakaszában (747. sortól, 16 sor). A helyi használat leggyakoribb
  elakadásaira (a skill nem jelenik meg, `exit 2` egy kapu-scripttől, a hurok megáll
  `failed-validation-NN.md`-vel, nyelvi átszivárgás, Codex és Antigravity közös `.agents/skills/`
  mappája) nincs ilyen oldal; ezek szétszórtan, folyó szövegben állnak.
- **Átvétel:** egy `docs/{en,hu}/troubleshooting.md` a CI-tábla mintájára; a forrás a meglévő
  `exit 2` üzenetek listája (a `lang-keys.json` üzenetei) és az eddigi `/as-report-alespec-issue`
  jelentések. A CI-tábla maradhat a helyén, a közös oldal linkeljen rá.

### 1.7 Fogalmi oldal: „miért SDD” és a specifikáció életciklusa — súly: közepes, költség: M

- **spec-kit:** `spec-driven.md` (418 sor, a módszertan esszéje), `docs/concepts/sdd.md` (rövid
  változat), `docs/concepts/spec-persistence.md` (flow-forward / living / flow-back modellek, a
  Fowler-féle spec-first / spec-anchored / spec-as-source felosztásra hivatkozva),
  `docs/concepts/complex-features.md` és `spec-of-specs.md` (mit csinálj, ha a funkció nem fér bele
  egy futásba).
- **ale-spec:** a „miért” a nyitólap 3. szakaszába („What makes it different”) és a
  `docs/en/alespec-sdlc.md`-be van beleszőve; önálló fogalmi oldal nincs. A specifikáció
  életciklusa (a `spec.md` lezárt történeti rekord, a `docs-generated/system-overview.md` az élő
  igazság, a drift külön rögzítve) valójában **kifinomultabb** a spec-kitnél, de sehol nincs egy
  helyen, a spec-kit fogalmaival összevetve kimondva.
- **Átvétel:** egy `docs/{en,hu}/concepts.md`: (1) miért SDD, és mit **nem** állít az ale-spec
  (nem spec-as-source, nem generál újra kódot); (2) a spec életciklusa a Fowler-féle három szint
  szerint elhelyezve (az ale-spec: spec-anchored + élő as-built doksi + drift-napló); (3) a ciklus
  mint a „spec of specs” megfelelője (`roadmap.md`). Ez egyben a belső szabály-azonosítók (lásd 3.5)
  fogalmi magyarázata is lehetne.

### 1.8 Issue-űrlapok (`.github/ISSUE_TEMPLATE/*.yml`) — súly: kicsi–közepes, költség: S

- **spec-kit:** `.github/ISSUE_TEMPLATE/bug_report.yml` kötelező mezőkkel (verzió, ágens
  legördülő listából, OS, Python-verzió, naplók, AI-közlés), `feature_request.yml`, `config.yml`
  (`blank_issues_enabled: false`, linkek a Discussions, a doksi és a SECURITY felé).
- **ale-spec:** nincs `.github/` mappa a repóban (ellenőrizve). Az issue-k fő forrása a
  `/as-report-alespec-issue` skill, amely gépi fejlécet ír (verzió, ág, commit, címkék:
  `prompts/scripts/alespec-issue.py`) — ez jobb, mint egy űrlap. Kézzel, a webes felületen nyitott
  issue-nál viszont semmi nem kéri a telepített verziót, a platformot és a két nyelvet.
- **Átvétel:** egy `bug_report.yml` a `/as-report-alespec-issue` fejlécmezőivel (a `/as-version`
  kimenete, platform legördülő lista az öt platformmal, prompt- és projektnyelv, fázis), és egy
  `config.yml`, amely a skillre irányít („a legjobb hibajelentést a `/as-report-alespec-issue`
  készíti”). A `asdev-create-spec-from-issue` így a kézi issue-kat is egységes alakban kapja.

### 1.9 Markdown-lint a dokumentációra, kiterjesztve a glob-ellenőrzésre — súly: kicsi, költség: S

- **spec-kit:** `.markdownlint-cli2.jsonc` + `.github/workflows/lint.yml`; a lint előtt egy lépés
  ellenőrzi, hogy a `DOC_GLOBS` minden mintája talál-e fájlt („one stale entry … still leaves that
  part of the documentation unlinted”), és szándékosan **kihagyja** az ágenseknek szóló
  promptokat.
- **ale-spec:** a `prompts/scripts/docs-tree-check.py` tartalmilag sokkal többet mér (paritás,
  linkek, script-kapcsolók — lásd 5.), formai lintje viszont nincs.
- **Átvétel:** opcionális; a `docs-tree-check.py` mellé egy `markdownlint-cli2` hívás a `docs/`-ra
  és a két nyitólapra, a spec-kit konfigurációjával (`MD013: false`, `MD033: false`).

---

## 2. Milyen elem van a spec-kitben, ami az ale-spec-ben nincs?

| # | elem | spec-kit | ale-spec (ellenőrizve) | súly | költség |
|---|---|---|---|---|---|
| 2.1 | Frissítési útmutató | `docs/upgrade.md` | nincs; a tartalom az `installation.md` tetején, ⚠ blokkokban | nagy | M |
| 2.2 | CHANGELOG a repóban | `CHANGELOG.md`, `RELEASE-PROCESS.md` | nincs; csak a GitHub-release jegyzete | közepes | S |
| 2.3 | `AGENTS.md` / `CLAUDE.md` | `AGENTS.md` | nincs egyik sem | közepes | S |
| 2.4 | Előfeltételek listája | `README.md` „You need Python 3.11+, uv …”, `docs/installation.md` `## Prerequisites` | nincs: sem a Python 3 minimális verziója, sem a git, a bash / PowerShell, sem a platform CLI-je nincs felsorolva, pedig az `install.sh` a `python3 …/install-helper.py`-t hívja (678. sor) | nagy | S |
| 2.5 | Önálló fogalmi oldal | `spec-driven.md`, `docs/concepts/*` | nincs (a „miért” a nyitólapba szőve) | közepes | M |
| 2.6 | Meglévő projekt bevezetése (brownfield) | `docs/guides/existing-projects.md` („Start from a reviewable baseline”, „Choose a bounded first change”) | nincs külön útmutató; a `00-project-setup` kezeli, de a doksi nem mondja el, hogyan érdemes egy élő kódbázison az első ciklust megválasztani | közepes | M |
| 2.7 | Nagy funkció kezelése | `docs/concepts/complex-features.md`, `spec-of-specs.md` | a ciklusokra bontás (`01-add-cycles`) ugyanezt oldja meg, de nincs „mit tegyél, ha a ciklus túl nagy” útmutató | kicsi | S |
| 2.8 | Működő példák / walkthrough | `docs/community/walkthroughs.md` (7 nyilvános repó, greenfield és brownfield), `examples/bundles/` | a `demo/README.md` **0 bájt**, a `demo/src` egy **üres fájl** (nem mappa), a `demo/presentations/` csak magyar diák (11 MB pptx) | nagy | L |
| 2.9 | Dokumentációs weboldal | DocFX → GitHub Pages (`docs/docfx.json`, `docs/toc.yml`, `.github/workflows/docs.yml`) | nincs; a záróüzenetek GitHub-blob linkekre mutatnak (`--docs-base-url`), privát repónál csak jogosultsággal nyílnak | kicsi (belső használatnál) | M |
| 2.10 | Issue-sablonok, PR-sablon | `.github/ISSUE_TEMPLATE/*.yml`, `PULL_REQUEST_TEMPLATE.md` | nincs `.github/` | kicsi–közepes | S |
| 2.11 | `CONTRIBUTING.md` külső közreműködőnek | 495 sor: bizonyíték-kapu, review-rubrika, címkék, ágnevek, AI-közlés | a `improvements/framework-development.md` a belső fejlesztői folyamatot írja le (csak magyarul); külső közreműködőnek szóló belépő nincs | kicsi (egyszemélyes karbantartásnál) | S |
| 2.12 | `SECURITY.md`, `SUPPORT.md`, `CODE_OF_CONDUCT.md`, `CITATION.cff` | mind megvan | egyik sincs | kicsi (belső projekt) | S |
| 2.13 | Projekttörténet | `docs/history.md` (alapítás, gondnokváltás, irányváltások) | a körök állapot-táblája (`improvements/improvement-status.md`) és a meta-prompt „A promptok aktuális állapota” szakasza ezt belső szemmel részletesebben tudja, de felhasználói nézetű összefoglaló nincs | kicsi | S |
| 2.14 | Havi hírlevél | `newsletters/2026-*.md` (8 db) | nincs | kicsi — egy belső keretnél nem éri meg | — |
| 2.15 | A keret saját fejlesztése mint esettanulmány | `docs/guides/agentic-sdlc.md` (hogyan fejleszti a spec-kit saját magát ágensekkel) | megvan a tartalom (`framework-development.md`, a hat `asdev-*` skill, a független validátor-ágens), de csak belső, magyar nyelvű doksiként | kicsi–közepes | M |
| 2.16 | Repó-szintű ágens-skill a kódreview-ra | `.github/skills/code-review/SKILL.md` (a `design/` doksik alapján ellenőriz) | az `improvement-validator` ágens a köröket validálja, a commitolt diffet nem | kicsi | S |

---

## 3. Mi van az ale-spec-ben rosszul megcsinálva a spec-kithez képest?

### 3.1 A státusz-sor ellentmond a kiadásnak — súly: nagy, költség: S

- **ale-spec:** `README.md` 24. sor és `README-HU.md` 24. sor: *„Status: alpha — there is no stable
  release yet.”* A `v1.0.0` címke (2026-10-09) üzenete viszont: *„első stabil kiadás … visszafelé
  nem kompatibilis a 0.20.x-szel”* (`git tag -n5 v1.0.0`), és a `framework-development.md` 4.
  szakasza is `v1.0.0`-t hoz kiadásként. Az `installation.md` 9. sora közben azt írja: *„the
  framework is experimental”*.
- **spec-kit:** a README tetején a „Latest Release” jelvény a valós kiadást mutatja; a
  `SUPPORT.md` „Project Status” szakasza egyértelmű.
- **Javítás:** a státusz-sort a kiadáshoz igazítani (pl. „1.x — a prompt-kontraktusok MAJOR
  verzióváltásnál törhetnek; frissítés: upgrade.md”), és a `docs-tree-check.py` mérhetné, hogy a
  státusz-sor a legutolsó `v*` címkével összhangban van-e.

### 3.2 A telepítési oldal a törő változásokkal kezdődik — súly: nagy, költség: S

- **ale-spec:** `docs/en/installation.md` 7–11. sor: három „⚠ Updating …” blokk, összesen kb. 650
  szó migrációs részlet (`secrets/` → `.alespec-secrets/`, `Dev deployment test` mező törlése,
  `as-review-and-merge` eltűnése), **mielőtt** az első telepítési lépés jönne (13. sor). Egy új
  felhasználónak ezek közül egyik sem szól.
- **spec-kit:** a `docs/installation.md` előfeltételekkel és a két telepítési úttal kezd, a frissítés
  külön oldalon van (`docs/upgrade.md`).
- **Javítás:** lásd 1.3 — a blokkok egy `upgrade.md`-be költöznek.

### 3.3 Üres demó és szemét fájlok a repó gyökerében — súly: közepes, költség: S (takarítás) / L (valódi demó)

- **ale-spec:** követett fájlok, amelyek nem dokumentációk, vagy üresek:
  - `demo/README.md` — 0 bájt; `demo/src` — üres **fájl** (`git ls-files -s`: `e69de29…`, az üres blob);
  - `as-mine/SKILL.md` — egyetlen `x` karakter;
  - `docs/talks/` — belső előadások és megbeszélés-jegyzetek (`ai_ugyek-adam.md`,
    `AI_ugyek_egyeztetes_tisztitott.odp`, pdf), amelyek nem a keret dokumentációi, mégis a `docs/`
    fában állnak;
  - `demo/presentations/` — 11 MB bináris pptx, csak magyarul.
  A `ale-spec-directory-structure.md` 1.1-es táblája ezeket nem is említi.
- **spec-kit:** a gyökérben csak szabványos higiéniai fájlok vannak; a médiafájlok a `media/`-ban,
  a példák a `examples/`-ben, a hírlevelek a `newsletters/`-ben, mindegyik dokumentált.
- **Javítás:** az `as-mine/` és az üres `demo/src` törlése; a `demo/` vagy kapjon valódi tartalmat
  (lásd 4.3), vagy menjen ki a repóból; a `docs/talks/` költözzön egy `talks/` vagy belső helyre,
  és a `ale-spec-directory-structure.md` sorolja fel, ami marad.

### 3.4 A témaoldalak egy szétvágott monolit számozását viszik tovább — súly: közepes, költség: S

- **ale-spec:** az oldalak első címsorai: `cycle-artifacts.md` „## 10.”, `living-docs.md` „## 11.1”,
  `quality-gates.md` „## 14.”, `platform-integration.md` „## 18.0”, `full-flow.md` „## 4.1”,
  `self-healing-loops.md` „## 4.4” (a `full-flow.md`-nek is van 4.4-e), `skills-and-agents.md` „## 6.”
  — az `improve-list14` előtti, ~1700 soros README szakaszszámai. Önálló oldalon ezek értelmetlenek,
  és két oldalon ütköznek is. A `docs/en/quick-start.md` „§11.3”-ra hivatkozik, ami egy másik oldalon van.
- **spec-kit:** minden oldal saját, számozatlan vagy 1-től induló szerkezettel.
- **Javítás:** oldalanként újraszámozni (vagy számozást elhagyni), a kereszthivatkozásokat
  (`section 11.3`) linkre cserélni; a `docs-tree-check.py` mérhetné, hogy az oldal első `##` címsora
  nem visel idegen szakaszszámot.

### 3.5 Belső szabály-azonosítók magyarázat nélkül a felhasználói doksiban — súly: közepes, költség: M

- **ale-spec:** a `docs/en/` oldalakon kb. 190 zárójeles belső azonosító áll (`CE4` 17×, `CE8` 16×,
  `CK1`, `KF1`, `RP1`, `BR1`, `TS1`, `TD6`, `PW1/PW2, BD16`, `EX1`, `TC1–TC11`, `RD8`, `DG10`).
  Ezek a promptokban horgonyként hasznosak, a felhasználónak viszont nincs szójegyzék, ahol
  utánanézhetne (ellenőrizve: nincs „glossary” / „szójegyzék” a `docs/` alatt). A
  `product-text-check.py` a körök azonosítóit (`L<NN>-D<nn>`) kiszűri, ezeket nem.
- **spec-kit:** a felhasználói doksi nem használ belső szabálykódokat; a tervezési szabályok a
  `design/` mappában, a fejlesztőknek szólnak.
- **Javítás:** vagy egy generált szójegyzék (`docs/*/rules.md`: azonosító → egy mondat → melyik
  script őrzi), amelyre az első előfordulás linkel, vagy a felhasználói oldalakon az azonosítók
  helyett a szabály neve.

### 3.6 Elavult állítások a doksiban — súly: kicsi, költség: S

- `ale-spec-directory-structure.md` 1.1-es tábla, `docs/` sor: „14 pages per branch” — valójában 16
  témaoldal + index (`ls docs/en/*.md | wc -l` = 17).
- `improvements/meta-improve-prompts.md` 185. sor a tesztkészlet részleteit a
  „`framework-development.md` 6. szakaszába” küldi, de a fájlnak csak öt szakasza van (lehet, hogy
  a futó `improve-list22` pótolja, de ma törött hivatkozás).
- A nyitólap gyorstelepítése `git clone <the-url-of-the-alespec-repo>` helyőrzővel indul
  (`README.md` 29. sor), miközben a `--docs-base-url` alapértéke a valódi
  `https://github.com/berkiadamalerant`.
- **spec-kit** sem hibátlan itt (lásd 6.), de a `lint.yml` glob-ellenőrzése éppen ezt a hibaosztályt
  célozza.

### 3.7 A fejlesztői dokumentáció csak magyarul — súly: kicsi–közepes, költség: M

- **ale-spec:** a `improvements/README.md`, a `framework-development.md`, a `meta-improve-prompts.md`
  és mind a 40+ kör-fájl magyar (a `improvements/README.md` ki is mondja: „Csak magyarul van, és
  csak Claude Code-ra”). Ez a felhasználói doksi szigorú kétnyelvűségével szemben aszimmetria: egy
  nem magyar közreműködő a keret belső működéséhez nem fér hozzá.
- **spec-kit:** a fejlesztői doksi (`DEVELOPMENT.md`, `CONTRIBUTING.md`, `design/`) angol.
- **Javítás:** amíg a karbantartó csapat magyar, ez tudatos döntés lehet; minimum egy angol
  `DEVELOPMENT.md` (egy oldal: mi hol van, hogyan fut egy kör, kötelező ellenőrzések) megérné.

---

## 4. Miben sokkal jobb a spec-kit?

### 4.1 Az új felhasználó útja — súly: nagy

A spec-kitnél a README → „Choose your process” → három parancs → quickstart egy példával →
hibaelhárítás útvonal **öt percen belül** eljuttat az első futásig, és minden lépésnél megmondja,
mit kell látnod (`docs/quickstart.md`, `docs/installation.md` „Verification” szakasza). Az ale-spec
nyitólapja 303 sor, a telepítési oldal migrációval kezd, a quick start parancslista, előfeltételek
nincsenek (3.2, 1.2, 2.4). Ez a legnagyobb különbség, és a legolcsóbban javítható.

### 4.2 Kiadás- és verziókezelés átláthatósága — súly: közepes–nagy

`CHANGELOG.md` + `RELEASE-PROCESS.md` + „Latest Release” jelvény + `upgrade.md` + `specify self
check` (a doksi meg is mutatja). Az ale-spec technikailag erős (`alespec-install.json`, `/as-version`,
a záróüzenetek linkje a telepített verzió doksijára mutat — ez jobb a spec-kitnél), de a
felhasználó a repóban nem látja, mi változott két verzió között, és a státusz-sor félrevezet (3.1).

### 4.3 Példák és bizonyíték arra, hogy működik — súly: nagy

`docs/community/walkthroughs.md`: hét nyilvános, végigvitt projekt, köztük két nagy brownfield
(~307 ezer és ~420 ezer soros kódbázis). Az ale-spec-nél semmi ilyen nincs a repóban; a demó üres
(3.3). Pedig a meta-prompt szerint létezik valódi felhasználás (a flowx `cycle-02` tanulságai,
`improve-list20.5`). Egy anonimizált, végigvitt ciklus (a `specs/cycle-NN/` teljes mappája a
riportokkal, `docs-generated/` állapottal) erősebb érv lenne bármilyen leírásnál. Költség: L.

### 4.4 Közösségi és közreműködői infrastruktúra — súly: kicsi (az ale-spec mostani helyzetében)

Issue-űrlapok, PR-sablon AI-közléssel, CODEOWNERS, triázs-címkék, review-rubrika
(`CONTRIBUTING.md` 81–143. sor), hírlevelek, GitHub Pages. Egy nyílt, 270+ közreműködős projektnek
ez szükséges; egy belső, egy-két karbantartós keretnek nagyrészt nem. Ebből érdemes átvenni:
`AGENTS.md`, `bug_report.yml`, a „bizonyíték-kapu” gondolata (ami az ale-spec-ben a mérés-alapú
specifikációként már él).

---

## 5. Miben jobb az ale-spec? (röviden)

- **Gépileg őrzött kétnyelvűség.** A `docs/en` ↔ `docs/hu` 16+16 oldala azonos fájlnevekkel, a
  `prompts/scripts/docs-tree-check.py` (`DG1`–`DG10`) méri a fájlhalmaz-, címsor- és
  mermaid-paritást, a linkeket és a nyitólap 400 soros korlátját. A spec-kitnél csak a README van
  három nyelven, a fordítások mögött nincs paritás-ellenőrzés, és a `README.ja.md` még a
  markdownlint-globokból is kimaradt (`.github/workflows/lint.yml`, `DOC_GLOBS`).
- **A doksi-példák a kódhoz mérve.** A `DG10` a doksi kódblokkjaiban szereplő minden `--kapcsolót`
  és `AS_*` változót a valódi scriptekhez méri; a `DG7`/`DG8` a záróüzenetek doksi-linkjeit mindkét
  nyelven feloldja. A spec-kitnél ilyen nincs.
- **Kötelező Dokumentáció szakasz minden körben**, grep-méréssel összeállítva
  (`meta-improve-prompts.md` 448–455. sor), és a záró próba a megszűnt fogalmakat söpri.
- **Részletes, visszakereshető döntési napló.** Minden kör `L<NN>-D<nn>` döntésekkel, indoklással,
  validációval, állapot-táblával (`improvements/improvement-status.md`, generált, `--check`-kel
  őrzött). A spec-kitnél a döntések PR-okban és issue-kban szóródnak szét; a `docs/history.md`
  narratív.
- **A verzióhoz kötött doksi-link.** A telepített záróüzenet a telepített címke doksijára mutat,
  nem a `main`-re (`docs/en/installation.md`, „Documentation link in the closing messages”).
- **A beépített hibajelentő skill** (`/as-report-alespec-issue`) gépi verziófejléccel jobb
  hibajelentést ad, mint bármely issue-űrlap.
- **A keret saját magán alkalmazza a fegyelmet**: specifikáció → független validálás → végrehajtás
  → merge, kapukkal. A spec-kit ezt csak részben teszi (`CONTRIBUTING.md` „Does Spec Kit use Spec
  Kit?”: csak a feature-assessment automatizált).

---

## 6. Őszinte megjegyzés: a spec-kit gyengeségei ezen a területen

Hogy az összevetés ne legyen egyoldalú — ezeket **nem** érdemes átvenni:

- `CITATION.cff`: `version: "0.10.2"`, `date-released: "2026-06-11"`, miközben a CHANGELOG 1.1.3-nál
  tart — elavult.
- `SUPPORT.md` a README-be küld „troubleshooting tips”-ért, de a README-ben nincs hibaelhárítás.
- Vegyes parancsjelölés: a `README.md` és a `docs/quickstart.md` `/speckit-specify` alakot használ,
  a `spec-driven.md` és a `docs/concepts/complex-features.md` a régi `/speckit.specify`-t.
- A `docs/index.md` statisztikái kézzel írtak („157 community extensions”, „Last updated: September
  28, 2026”), a hírlevél szerint már 176 — gyorsan avuló számok.
- A `spec-driven.md` esszé erősen ígérő („SDD eliminates the gap”, „pivots become systematic
  regenerations”), és ezt a mai eszköz nem tudja; az ale-spec józanabb hangja (a döntés a
  determinisztikus kapuké) itt előny.
- A CHANGELOG nyers commit-lista (3152 sor), frissítési teendők nélkül — a frissítési tudnivaló
  az `upgrade.md`-ben van, a változáslista ehhez nem ad hozzá sokat.

---

## 7. Javasolt sorrend (egy dokumentációs kör)

| sorrend | tétel | súly | költség |
|---|---|---|---|
| 1 | Státusz-sor javítása (3.1) | nagy | S |
| 2 | `upgrade.md` + a ⚠ blokkok kiköltöztetése az `installation.md`-ből (1.3, 3.2) | nagy | M |
| 3 | Előfeltételek a nyitólapra és az `installation.md`-be (2.4) | nagy | S |
| 4 | „Mit akarsz csinálni?” tábla a nyitólap elején, rövidebb parancstábla (1.1) | nagy | S |
| 5 | Valódi quick start végigvitt példával (1.2) | nagy | M |
| 6 | Takarítás: `as-mine/`, `demo/src`, üres `demo/README.md`, `docs/talks/` (3.3) | közepes | S |
| 7 | `AGENTS.md` + `CLAUDE.md` (1.5) | közepes | S |
| 8 | `CHANGELOG.md` a kiadási jegyzetből (1.4) | közepes | S |
| 9 | Oldalankénti újraszámozás (3.4), elavult állítások (3.6) | közepes / kicsi | S |
| 10 | `troubleshooting.md` (1.6), `concepts.md` (1.7), szabály-szójegyzék (3.5) | közepes | M |
| 11 | Issue-űrlap + `config.yml` (1.8) | kicsi–közepes | S |
| 12 | Végigvitt, anonimizált példaciklus (4.3) | nagy | L |
