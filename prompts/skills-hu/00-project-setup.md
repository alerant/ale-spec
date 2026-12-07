---
phase: 00
name: as-project-setup
description: "(descriptions.json)"
prerequisites: []
output:
  - "conventions.md (projekt gyökér)"
prev: null
next: as-add-cycles
subagents:
  - "agents/as-researcher.md"
shared:
  - "shared/git-preflight.md"
  - "shared/subagent-missing.md"
---
# 00 — Projekt-beállítás
<!-- INCLUDE:lang/output-language.md#output-language -->
<!-- INCLUDE-TRAINING:shared/training-banner.md -->
<!-- INCLUDE:shared/context-check.md -->

---

Ez a prompt új projekt indulásakor fut le először, és **bármikor újrafuttatható** — például a plugin-példányok vagy a deploy utólagos beállítására (lásd „Újrafuttatás”). Célja a projekt konvencióinak rögzítése, amelyekre az összes fejlesztési ciklus (02–09) hivatkozni fog.

---

## Git-előkészítés — a beállítás soha nem a fő ágon fut (BD12)

A `00-project-setup` **maga is ágon dolgozik**: egy futó ciklus ágán, vagy a saját `feature/project-setup` ágán. A beállítás változása is a projekt története — PR-es projektben PR-rel kerül a fő ágra, ugyanúgy, mint egy ciklus. **Csirke-tojás sorrend:** a git *elérhetőségét* már itt, az elején detektáld; a „van-e (és lesz-e) verziókezelő" formális rögzítése (BD11) lentebb, a kérdéseknél történik.

1. **Git-elérhetőség detektálása:** `git rev-parse --is-inside-work-tree` (vagy `git rev-parse --git-dir`).
   - **Ha nincs git / nem git-repo** → **ne** hozz branch-et, **ne** PR-ezz/merge-elj. Folytasd közvetlenül a konvenciók rögzítésével; a lenti VCS-kérdés (BD11) rögzíti a `conventions.md`-be a „NINCS VCS" flaget.
   - **Ha van git** → az ág a script döntése; előbb mellékhatás nélkül:
     ```bash
     python3 <platform-scripts-mappa>/setup-branch.py --dry-run
     ```
     A kimenet `SETUP-BRANCH:` sora mondja a módot:
     - **`(cycle)`** — a munkafa egy futó ciklus ágán áll: a beállítás **ide** kerül, kérdés nélkül — a ciklus része lesz, és a ciklus PR-jével (vagy beolvasztásával) jut a fő ágra. Ágat nem nyitsz; a commit a `conventions-change` szabálya szerint a ciklus ágán.
     - **`(continued)`** — egy korábbi, még be nem olvasztott beállítás-ágon állsz: ott folytatod.
     - **`(new)`** — a fő ágon állsz: **akkor is új ág kell, ha már vannak ciklusok**. Futtasd a branch-nyitó preflightet (lent), utána a scriptet `--dry-run` nélkül — ez létrehozza és átvált rá (`feature/project-setup`, foglalt névnél `feature/project-setup-2`, `-3` …):

<!-- INCLUDE:shared/git-preflight.md -->

     ```bash
     python3 <platform-scripts-mappa>/setup-branch.py
     ```
     - **`exit 1`** (más ágon vagy leválasztott HEAD-en állsz) → **STOP**: a kimenet mondja a váltás parancsát.
2. **Visszaintegrálás a futás végén:** lásd „Lezárás” — ciklus ágán nincs (a ciklus viszi); a beállítás ágán PR-es projektben (`PR submission: yes`) az `/as-create-pr` nyit PR-t, PR nélkül a `## <sec:cv_merge_strategy>` (BD7/BD15) szerinti közvetlen merge `main`-be (BQ7).

---

## Üres projekt — előbb a dokumentum-pluginok (`plugins-only`)

**Az első kérdés üres projektben.** Ha nincs `conventions.md`, és a parancs nem visz szakasz-szót vagy példánynevet, akkor a „Feladatod” előtt — a Git-előkészítés után — **egy** kérdést teszel fel, a közös kérdés-alakban, értelemben szó szerint:

*„Akarsz előbb dokumentum-kezelő pluginokat beállítani — az LLD / HLD a Confluence-ben (`confluence-docbridge`), a céges tudásbázis (`knowledge-base`), a Jira (`jira`)? Ha igen, előbb ezeket kötjük be, és a beállítás utána ezekből javasol. Ajánlott, ha az LLD nem a repóban van.”*

A kérdésnek **két megnevezett választása** van, mindkettő kiírva: **(A) igen — előbb a dokumentum-pluginok** (a lenti lépések) és **(B) nem — plugin telepítése nélkül folytatom a projekt beállítását** (plugin később is bármikor felvehető: `/as-project-setup plugins`). Az A választás alá **a lépéseket** is megadod, szó szerint, kimásolhatóan — a lépések a kérdéshez tartoznak, hogy a fejlesztő lássa, mit jelent az „igen”. Előbb megnézed a telepített kódokat (`python3 <platform-scripts-mappa>/plugin_loader.py list --json`), és az 1. lépést csak a hiányzó dokumentum-kódokra írod:

1. *a keret repójában* (ahol az `install.sh` van): `./install-plugin.sh <a hiányzó kódok, szóközzel> --path <a projekt abszolút útvonala>` (Windowson `.\install-plugin.ps1`) — csak ha egy kód még nincs telepítve;
2. *csak a `knowledge-base`-hez, ha az MCP-szervere még nincs az ágensben:* vedd fel a szervert (Copilot CLI-n: `copilot mcp add --transport http <név> <a szerver URL-je>`, pl. `atlassian` `https://mcp.atlassian.com/v2/mcp`; más platformon a szerver dokumentációja szerint), majd *indítsd újra az ágenst* (itt: `<a platform ágense, pl. Copilot CLI>`), és jelentkezz be egyszer a saját fiókoddal (OAuth, a böngészőben) — egy MCP-szerver eszközei csak új munkamenetben jelennek meg. A plugin-kódhoz nem kell újraindítás (az `install-plugin` is ezt írja ki);
3. *itt, ebben a projektben*, példányonként: `/as-project-setup plugins add <kód>` — a dokumentum-kezelő kódok: `confluence-docbridge` (az LLD / HLD a Confluence-ből; a generált dokumentumok a Confluence-be), `knowledge-base` (a céges tudásbázis MCP-n át), `jira` (a ciklusok jegyei a Jirából; a léptetésük a táblán).

- **igen** → ha minden kívánt dokumentum-kód telepítve van, ebben a futásban folytatod a „Pluginok üres projektben” szerint (lent), újraindítás nélkül; ha egy hiányzik, a fenti lépések után megállsz (a fejlesztő telepíti, és a 3. lépéssel indul — újraindítás csak MCP-szerver felvétele után). Elsőként a dokumentum-kódokat ajánlod, de bármely telepített kód kaphat példányt; a végén az első futás zárása, és a beállítás ott megáll;
- **nem** (B választás) → „Feladatod”, a mai módon, ebben a futásban: plugint nem telepítesz, és nem kérdezel róla.

**Pluginok üres projektben.** A `/as-project-setup plugins` és a `/as-project-setup <példány>` `conventions.md` nélkül is fut, **bármely** telepített plugin-kóddal (lásd „Pluginok”: a fa, az új példány, a beállítási interjú, a `check`). Minden plugin **csak a saját sorait** tölti ki a `conventions.md`-ben — azokat, amelyeket a `setup_plugin.md`-je ír (pl. a `confluence-docbridge` `design-input` példánya az LLD / HLD sort, a `doc-sync` példánya a *Generált dokumentumok a Confluence-ben* sort, a `knowledge-base` a *Céges tudásbázis* sort), a sablon szakaszcímeivel és mezőneveivel, a projekt nyelvén. Ha még nincs `conventions.md`, a **félkész** alakját hozod létre, és más nem kerül bele — más szakasz sem, `undecided` sem:

```markdown
# <a sablon címe>

**<field:f_conventions_format>:** <a sablon jelölőjének száma, ma 9>
**Setup state:** plugins-only

_The project setup is not finished: only the plugin instances and their own lines are here. The cycles cannot start; continue with `/as-project-setup`._

## <sec:cv_references>

- **<a plugin sora, pl. LLD (Low Level Design)>:** <az értéke>
```

(Ha egy plugin interjúja a sablon egy másik szakaszába ír, az a szakaszcím is bekerül, csak azzal a sorral.)

A formátum-jelölő sora **kötelező** — a sablonból másolod (`## conventions.md struktúra`), nélküle a kész fájl a régi formátumon állna meg. A `Setup state` sor és az alatta álló mondat **mindig angol**, a projekt nyelvétől függetlenül; az érték `plugins-only`. Egy későbbi plugin a saját sorait ugyanebbe a fájlba teszi, az állapot marad. Az első futás `01-sonar-local` példánya itt nem készül el (a második futásban jön, „Pluginok”, a következő szabad `NN`-nel). A titkok és a `check` a „Pluginok” szerint mennek.

**Az első futás zárása.** A commit (csak VCS-sel), a Git-előkészítés ágán (`feature/project-setup`) — a fő ágra csak a kész fájl kerül, ezért itt nincs visszaintegrálás:

```bash
git add conventions.md .alespec-plugins/ && git commit -m "chore: project setup — plugins first (Setup state: plugins-only)"
```

A záró üzenet felsorolja a példányokat (név, pontok, a `check` eredménye) és az általuk írt sorokat, majd megadja a következő lépést: *„Ha MCP-szervert vettél fel (pl. a `knowledge-base`-hez), most indítsd újra az ágenst — az eszközei csak új munkamenetben jelennek meg. Utána futtasd újra: `/as-project-setup` — ezekből a forrásokból folytatja.”* Addig minden fázis belépője megáll (`main-ahead-check.py`, a `/as-project-setup` paranccsal).

**A második futás — folytatás a `plugins-only` állapotból.** Ha a `conventions.md`-ben `Setup state: plugins-only` áll:

1. A Git-előkészítés a szokott módon (a beállítás ága: `(continued)`).
2. **Előbb minden példány `check`-je** (`plugin-run.py --check <példány>`; az `mcp` / `agent` példányé a plugin szabálya szerint): a bukót most javíttatod (leggyakrabban az első futásban üresen maradt titok-értékeket — a „Pluginok” lépései), minden más előtt. Utána a pluginok által írt sorokat egy táblában megmutatod, és **nem kérdezed újra** (változtatás: `/as-project-setup <példány>`); a projekt-dokumentumoknál (`## <sec:cv_references>`) csak a még hiányzó sorokat kérdezed.
3. **A források a javaslatok előtt.** Ha a `project_setup_sources` pontra példány van kötve (pl. a `confluence-docbridge` `design-input` példánya), az első javaslat előtt lefuttatod:
   ```bash
   python3 <platform-scripts-mappa>/plugin-run.py --point project_setup_sources
   ```
   `exit 0` → elolvasod a riportjait (pl. a `design-input` példány `pages/LLD.md`-jét — több oldalnál a `pages/LLD-1.md`, `LLD-2.md` …-t — az LLD élőben olvasott szövege, a git elől rejtve): a mag, az architektúra, a tech stack, a tesztelés és a telepítés javaslatai ezekből a forrásokból és a repóból jönnek, és egy sor indoka megnevezi a forrást (pl. „LLD 3. fejezet”). `exit 1` → a forrás bukott: kérdezel — újrapróbálás (`--attempt <n> --only <példány>`, ajánlott) · folytatás forrás nélkül · megállás (`--mark-stopped`). `exit 3` → egy `mcp` / `agent` példány: a kiírt utasítás szerint hívod, utána `--resume`. Kötött példány nélkül a futtató ezt kiírja, és mész tovább. A nyom a `specs/project-setup/plugins/project_setup_sources/`-be kerül (a beállítás commitjába; a `pages/` oldalszövege soha).
4. Utána a „Feladatod”, mint egy új projektnél — a formátum-jelölő és a pluginok sorai maradnak.
5. **A végén**, a minőségellenőrzés átmenete után **törlöd** a `Setup state` sort és az alatta álló mondatot: onnantól a `conventions.md` kész, és a fázisok indulnak.

---

## Feladatod

Hozz létre egy `conventions.md` fájlt a projekt gyökerében az alábbi struktúra szerint, a felhasználóval közösen. A struktúrában szereplő technológiák (pl. Playwright, pytest) és beállítások **ajánlott default-ok**; ezeket a projekt tényleges tech stackje alapján testre kell szabni (pl. Node/Jest, Go/go test stb.).

**A beállítás menete — néhány kérdés és egy javasolt értékes tábla, egy jóváhagyással.** A felhasználó nem egy hosszú interjúval kezd: a döntések nagy részére te teszel javaslatot, és ő egyben hagyja jóvá.

1. **Javaslatok a repóból — mielőtt kérdezel.** Nézd át a build-, CI- és csomagkezelő-fájlokat (`package.json`, `pom.xml`, `build.gradle*`, `pyproject.toml`, `requirements*.txt`, `go.mod`, `Cargo.toml`, `*.csproj`, `Dockerfile*`, `docker-compose*`, `.github/workflows/`, `.gitlab-ci.yml`, `Jenkinsfile`, `azure-pipelines.yml`, `sonar-project.properties`), a `.gitignore`-t, a meglévő teszteket és a telepítő készletet (`deploy/`, `k8s/`, `helm/`, `charts/`, `manifests/`). Minden kérdés és minden táblasor javaslata ebből jön. Az `as-researcher`-t csak a lenti Mód B esetben hívd.
2. **A mag — néhány komoly kérdés, javaslattal** (lent: *A mag*). Ezekre válasz kell, `undecided` itt nem mondható.
3. **A többi mező egy javasolt értékes táblában, egy tételes jóváhagyásra** (lent: *A javasolt értékes tábla*). Bármelyik sorra mondható: `undecided` — még nincs eldöntve.
4. **A próbák a jóváhagyás után**, csak a kitöltött sorokra (lent: *Próbák a jóváhagyás után*).

<!-- INCLUDE:shared/questions.md#questions-form -->

<!-- INCLUDE:shared/questions.md#questions-round -->

### A mag — kérdések javaslattal

Legfeljebb **5 kérdés**, a fenti kérdés-alakban és kérdezési körben (egy körben legfeljebb 5; ami nem fér bele, a következő körbe megy). Egy kérdés egy témát fed le, a javaslatod a repóból jön:

1. **git** — a verziókezelő, a fő ág, az ágnév-sablon, a commit-formátum és a merge-stratégia (az access-próbával);
2. **tech stack** — a nyelv, a futtató, a keretrendszer, a struktúra, a portok;
3. **teszt-stack**;
4. **teszt-futtatás** (KT1);
5. **gyors statikus ellenőrzések** — a `06` végén futó `implement` sorok, a konfiguráció kötés-ellenőrzésével együtt. A validálás ellenőrzései (kódelemzés, biztonsági szkenner, egy lint a validálásban) nem kérdések itt: a `validate_scan` pont plugin-példányai (`.alespec-plugins/`, a plugin-lépés).

A témák részletei:

- **Verziókezelő megléte (BD11 — KAPU, elsőként):** <!-- INCLUDE:lang/00-project-setup.md#BD11-vcs-kerdes --> A git *elérhetőségét* már a „Git-előkészítés" lépésben detektáltad; itt a szándékot rögzíted. Ha **nincs és nem is lesz**, írd a `## <sec:cv_git_conventions>` szekcióba **explicit**: <!-- INCLUDE:lang/00-project-setup.md#BD11-nincs-vcs-flag --> Ez a flag **kapuzza** a 01 (és a többi fázis) összes git-lépését: ott ekkor nincs `git switch -c`, nincs branch-figyelmeztetés, nincs commit — csak a `specs/cycle-NN-<name>/` mappa + roadmap készül.
- **Branch-elnevezés (BD8 — a git-kérdés része, csak ha van VCS):** a szabály **sablon-alakú**, helyőrzőkkel: `cycle-NN` (a ciklus azonosítója — a keret a ciklus nyitásakor helyettesíti be), `<name>` (a ciklus neve), `<jira>` (a jegyszám, ha a szervezet kéri). **Javaslat:** `feature/cycle-NN-<name>`; Jira-jegyes szervezetnél például `feature/<jira>-cycle-NN-<name>`. Ha a felhasználó egy dokumentumra mutat, olvasd be (nagy dokumentumnál az `as-researcher`-rel), és abból javasolj sablont. A sablont a `## <sec:cv_git_conventions>` **<field:f_branch_naming>** mezőjébe írd, backtickben. Ha a sablonban `<jira>` áll, a ciklus nyitásakor a keret elkéri a jegyszámot. A **mappanév** ettől függetlenül mindig prefix nélkül, tisztán `cycle-NN-<name>` (BD3).
- **Merge stratégia + visszaintegrálás (BD7/BD15, a git-kérdés része):** **a szolgáltató a telepítésből jön** (az `SDD mode` mintájára): `python3 <platform-scripts-mappa>/alespec-version.py --json` — ha a kimenetben van `git_provider`, a szolgáltatót **nem kérdezed**: a `<field:f_provider>` mezőbe a kötött értékére képezed (`github` → `GitHub`, `gitlab` → `GitLab`, `bitbucket-cloud` → `Bitbucket Cloud`, `bitbucket-server` → `Bitbucket Server`, `local` → a „nincs PR” érték a projekt nyelvén: `Lokális (nincs PR)` / `Local (no PR)`), és egy mondatban közlöd, honnan jött, és hogy más szolgáltatóhoz újratelepítés kell (`./install.sh --platform <p> --path . --force --git-provider <érték>`). `git_provider` nélkül (a telepítés nem döntötte el) kérdezd meg a git szolgáltatót (GitHub / Bitbucket Cloud / Bitbucket Server / GitLab / Lokális), és javasolj: a `conventions.md` meglévő `<field:f_provider>` mezőjéből, ennek híján az `origin` URL-jének hostjából (`github.com` → GitHub, `gitlab` a hostban → GitLab, `bitbucket.org` → Bitbucket Cloud; más hostnál javaslat nélkül). Mindkét esetben **próbáld ki az access-t** a megfelelő paranccsal (lásd a Merge stratégia szekciónál). Ha az access teszt sikertelen, **ne zárd le a `conventions.md`-t** — kérd a token / URL / permissions javítását, vagy alternatív szolgáltató / lokális merge választását. Ez az **egyetlen igazságforrás** arra, hogyan kerül vissza `main`-be egy elkészült branch (PR vagy közvetlen merge) — ezt használja a 09 (ciklus-merge), a 01/00 branch-figyelmeztetés, és a 00 beállító ága visszaintegrálása is. Ha nincs döntés/remote, a default a **közvetlen merge** (BQ7). _(Csak a `## <sec:cv_merge_strategy>` szekciót töltsd — ne vezess be új mezőt.)_ **A kötött mezőkbe (`<field:f_provider>`, `<field:f_merge_type>`) csak a felsorolt értékek egyike kerül** — a magyarázat (például miért `merge commit`) a mező alatti külön sorba; a fázisok belépője a mezőben álló farkon megáll.
- **Tech stack (a repóból javasolva):** a `## <sec:cv_tech_stack>`, a `## <sec:cv_structure>`, a portok, a környezeti változók és az elnevezés javaslata a build- és csomagkezelő-fájlokból (lent). A kérdés: *jó-e így, vagy mi tér el?* — egy kérdésben, a javaslat felsorolásával.
- **<sec:cv_test_framework>:** <!-- INCLUDE:lang/00-project-setup.md#teszt-stack-kerdes -->
- **Teszt-futtatás (KT1):** <!-- INCLUDE:lang/00-project-setup.md#KT1-futtatas-kerdes --> A választ a `## <sec:cv_test_execution>` szekcióba vezesd: a `**<field:f_test_categories>:**` mezőbe a kategória-szótár, a **projekt-szintű futtatási táblába** a kategóriánkénti parancsok (az oszlop-séma **azonos** a `plan.md` gépi futtatási táblájával — TP4/b), a **Tesztfájl-helyek** táblába pedig a kategóriánkénti globok és a megállapodott **prefixek** (a teszt-leltár azonosítójának kategória-része, `TI-<PREFIX>-0001`; egyediek; a visszatérő kézi tesztekhez a `manual` sor `—` globbal). Ez a szekció **két fogyasztót** szolgál: a `/as-run-tests` segédparancs cikluson kívüli futtatását és a `08-doc-sync` teszt-leltárának felderítését (LD5). **Ne hagyd pre-fillelt default-tal**, és a `remote` kategóriánál az EV3–EV5 szabály él (literál cél-host, probe, `localhost`-tilalom).
- **Gyors ellenőrzések (az implementálás végén):** <!-- INCLUDE:lang/00-project-setup.md#statikus-ellenorzes-kerdes --> A válaszból ellenőrzésenként a `command` gyári plugin egy példánya lesz az `implement_check` ponton (lent: „Pluginok” → „Új példány”, interjú nélkül): a név az ellenőrzésé (`03-lint`, `04-typecheck`), a `cmd` a parancs **szó szerint** (a `{out_dir}` helyőrző a példány kimeneti mappája — oda írhat riportot), a `priority` a felsorolás sorrendjében (10, 20 …); utána a `check`-je (`plugin-run.py --check <példány>`). Ha a `command` kódja nincs telepítve, a `check` utasítását (`install-plugin`) adod tovább — kódot te nem telepítesz. Csak gyors, szerver nélküli ellenőrzés kerül ide (lint, típus-ellenőrzés, gyors titok-szkenner): a `06`, a `small-change`, a `quick-flow` és a javító önellenőrzése futtatja. **A validálás ellenőrzései nem ide kerülnek** — a kódelemzés és a nehéz szkennerek a `validate_scan` pont plugin-példányai. Ha a felhasználó kimondja, hogy nincs ilyen ellenőrzése, nem lesz `implement_check` példány — ezt ő mondja ki, nem a hallgatás.
- **A tesztkulcsok kivétel-listája** (a mag-kérdések végén; később: `/as-project-setup secret-exceptions`): ha a repó szándékosan követ fejlesztői / teszt kulcsot (`*.key`, `*.p12`, `*.pfx`, PEM privát kulcs blokk), sorold fel őket, kulcsonként az eredetükkel (helyben generált teszt- / fejlesztői kulcs, közös fejlesztői környezet kulcsa, külső szolgáltatás kulcsa — ezt a felhasználó mondja meg), és egy jóváhagyással vedd fel a `.alespec-env/secret-exceptions.txt`-be, soronként `<útvonal> # <eredet>: <a felhasználó indoka>` alakban; a közös környezet és a külső szolgáltatás kulcsánál a követésből való kivételt ajánld — a titok-védelem a listán álló kulcsra csak figyelmeztet; a lista nem titok, csak a követett privát kulcsra hat, és csak a keret titok-védelmét engedi át: a platform engedély-rendszerét és a git-történetet nem.
- **A validálás ellenőrzései** a `validate_scan` pont plugin-példányai — az ajánlásuk és a létrehozásuk a „Pluginok” szakasz első futásának lépése (a kódelemzés alapból a `01-sonar-local`).

### A ciklusok előfeltétele — három kötelező bemenet

Az `/as-add-cycles` belépője ezek nélkül megáll (`main-ahead-check.py`, a pótlás parancsaival és példákkal). Mindháromra **válasz kell**: a tartalom, vagy kimondva, hogy a felhasználó **még nem adja meg** — indokkal. `undecided` itt nem mondható. Mindegyiknél előbb a repóból javasolsz, és egy kérdésben, a javaslattal kérdezel (a fenti kérdés-alakban; a mag kérdései után, a javasolt értékes tábla előtt):

1. **Architektúra** (`## <sec:cv_architecture>`, a tábla T01 sora helyett): a rétegek és a hívási szabályok a kódból és a doksiból javasolva (mappaszerkezet, modulhatárok, meglévő architektúra-leírás). Ha a felhasználó még nem adja meg: a kimondott `<status:arch_none>` — `<indok>` (például: „a prototípus után döntünk”).
2. **Projekt-dokumentációk** (`## <sec:cv_references>`, a tábla T12 sora helyett): előbb a repóban keresel (`docs/`, `*.md`, `openapi*`/`swagger*`, `*.adoc`, ADR-ek, diagramok), utána **az első beállításkor soronként rákérdezel**, a talált jelöltekkel javaslatként: **hol a HLD**, **hol az LLD** (repóbeli útvonal, vagy egy Confluence-oldal URL-je — ilyenkor a fázisok egy `confluence-docbridge` `design-input` példányon át élőben olvassák, és a repóba nem kerül másolat; a több Confluence-oldalra bontott LLD a sor alatti felsorolás, elemenként egy URL, mindegyiket olvassák), hol az API-leírás és az API-irányelv, hol az adatbázis-séma, és **milyen egyéb referenciák** vannak (üzleti folyamatleírás, vendor-doksi, Confluence-, wiki-, SharePoint-oldalak); végül **hol a céges tudásbázis** (*Céges tudásbázis*: a kódolási, komment- és API-standardok, tervezési szabályok helye: Confluence-tér vagy -oldal, wiki, SharePoint-webhely — a `knowledge-base` plugin (a forrás-pontok és a standard szerinti review) innen olvas, a címet nem tárolja külön), és **hova kerüljenek a generált dokumentumok a Confluence-ben** (*Generált dokumentumok a Confluence-ben*: a projekt Confluence-mappájának vagy szülőoldalának URL-je — a `confluence-docbridge` plugin `doc-sync` példánya innen olvassa, és e mappa alatt tartja a saját, ciklustól független mappáit; ha nem kell közzététel: `nincs — <indok>`). Soronként egy mutató (útvonal vagy URL) és egy mondat, mire való; nagy dokumentumnál a BD10 szerint pointer + kivonat. **Az LLD kötelező** — az `/as-add-cycles` ebből tervezi a ciklusokat, és nélküle nem indul; a többi sorra mondható: `nincs még — <indok>`.
3. **Teszt-konvenciók** (`specs/test-conventions.md`): **gyűjtsd be** a projekt tesztelési tudását — a tesztkörnyezetek és végpontok, a teszt-userek és kliensek (titok helyett pointer, TC5), a paraméterek és env-fájlok, és ha a repóból kiderül, a környezet indításának receptje (`docker compose`, `npm run dev`, health-ellenőrzés). A fájl a `08` vázát követi: <!-- INCLUDE:lang/08-doc-sync.md#TC2-test-conventions-vaz --> A `00` a `## 0. Koordináták` blokkot tölti ki valós sorokkal, és — ha van ellenőrzött indítási parancs (lefuttattad, és elindította a környezetet) — az `R01` receptet, `**<field:f_last_run>:** 00-project-setup` jelölővel (a TC8-kapu ezt elfogadja; a beállításkor nem futtatott recept nem kerül be, TC3); a 2. és a 3. szekció tétel nélkül marad (a `Kötelező riport (TR3)` sorukkal), a fejléc `Utolsó felülvizsgálat:` sora `00-project-setup`. A regiszter gazdája ezután a `08`. Ha a felhasználó még nem adja meg, a fájl egyetlen sora: `**Állapot:** még nincs megadva — <indok>` (a TC8 kapu és az olvasók ezt úgy kezelik, mint a hiányzó fájlt).

A három bemenet a beállítás commitjába kerül (a `specs/test-conventions.md` is). Később: `/as-project-setup architecture` · `/as-project-setup references` · `/as-project-setup test-conventions`.

### A javasolt értékes tábla — egy jóváhagyás

A mag válaszai után **egyetlen üzenetben** add a felhasználó elé a többi mezőt, egy táblában — minden sor mellett a javasolt érték és egy mondatnyi indok:

```md
| # | Mező | Javasolt érték | Indok |
|---|---|---|---|
| T01 | Architektúra | <javaslat> | <egy mondat> |
| T02 | Teszt-riportolás | … | … |
| T03 | Review and merge — `PR submission` (az `SDD mode` a `.ci/` mappából, nem kérdés) | … | … |
| T04 | A PR körének kihagyása | … | … |
| T06 | Dev deploy — állapot (és a mezők, ha `ready`) | … | … |
| T07 | Próba-telepítés — állapot, mód | … | … |
| T09 | HTTPS mindenhol, helyi tanúsítványok | … | … |
| T10 | Ale-spec hibajelentés | … | … |
| T11 | Verziózás — kezdő verzió, szinkron-parancs | … | … |
| T12 | Referenciák és API-irányelv | … | … |
| T13 | `.gitignore`: `test-runs/` | … | … |
| T14 | Telepítést érintő változások — a feltétel-tábla, dev deploy a validálásban és útvonala | … | … |
| T15 | Tesztelési segédkód — a mock-, stub-, teszt-app- és segédscript-mappák globjai | … | … |
```

A tábla alatt mondd ki a válasz alakját: `mind ok` (mindet jóváhagyja), vagy soronként (`T06 needed, T09 undecided, T12 ok`, szabad szöveggel is). **Bármelyik sorra mondható `undecided`** — még nincs eldöntve: a mező az `undecided` angol literált kapja, és a fázis, amelynek a mező kell, megáll rajta, a pótlás parancsával (`/as-project-setup <szakasz>`). A deploy két sora (T06, T07) az öt állapot egyikét kapja (`undecided` · `not-needed — <indok>` · `needed` · `planned` · `ready`). **A hallgatás nem jóváhagyás:** a meg nem válaszolt sort kérdezd meg újra, egy üzenetben. Ha egy válasz egy sort részletesebben kitölt (például a `ready` deploy parancsait), azt a sor saját kérdéssora szerint kérdezd végig — a többi sorhoz nem nyúlsz. A jóváhagyás után írd be az értékeket a sablon szerinti helyükre — a kötött értékkészletű mezőbe csak az érték kerül, a megjegyzés a mező alatti külön sorba.

A sorok javaslata és kitöltése:

- **T01 — Architektúra:** <!-- INCLUDE:lang/00-project-setup.md#architektura-kerdes --> A választ a `## <sec:cv_architecture>` szekcióba vezesd: a rétegtáblába (`<field:f_layer>` · `<field:f_arch_contains>` · `<field:f_arch_may_call>`) soronként egy réteg — a rétegnév rövid, egyszavas azonosító, mert a ciklusok terve a `<field:f_layer>:` mezőben **szó szerint** erre hivatkozik, és a kapu ezt ellenőrzi —, a **<field:f_arch_processing_model>** és a **<field:f_arch_test_consequence>** mezőbe a többi. Ha nincs előírás, a szakasz egyetlen sora `<status:arch_none>` — a kimondott válasz, nem a hallgatás. A szakasz technológia-specifikus szabályt is hordozhat (egy keretrendszer tiltott hívása, a tesztelés eszköze): a fázisok innen olvassák.
- **T02 — Teszt-riportolás (TR3):** <!-- INCLUDE:lang/00-project-setup.md#TR3-riport-kerdes --> A választ a `## <sec:cv_test_reporting>` szekció **táblázatába** vezesd (kategória / eszköz / parancs / artefaktum). **Pre-fillelt default nem maradhat benne** — vagy valós parancsok kerülnek bele, vagy a felhasználó kimondja, hogy nincs riport-generálás (`**<field:f_report_required>:**` `nem` + indoklás), vagy a sor `undecided`. Ha az eszköz többféle formátumot tud, **egyfájlos HTML-t javasolj** (a riport a ciklus git-diffjébe kerül). **A riport-parancsot beírás előtt egyszer próbaként lefuttatod** (`--version`, vagy a parancs üres bemeneten), és a verziófüggő CLI parancsa a **főverziót** rögzíti (`npx allure@3 …`, nem `npx allure …`): a verzió nélküli `npx` a legújabbat oldja fel, és egy főverzió-váltás a kapcsolókat is elviheti — ez a próba az első validálási kör helyett most derül ki.
- **T03 — Review and merge (RM8):** <!-- INCLUDE:lang/00-project-setup.md#RM8-review-merge-kerdes --> A választ a `## <sec:cv_review_and_merge>` szekció `PR submission` mezőjébe írd. **Az `SDD mode`-ot nem kérdezed** — a telepítés már eldöntötte: a projekt gyökerében álló `.ci/` mappából veszed (van → `centralized`, nincs → `isolated`), a mezőbe írod, és egy mondatban közlöd, honnan jött, és hogy más üzemmódhoz újratelepítés kell (`./install.sh --platform <p> --path . --force --sdd-mode <mód>`, központosítotthoz `--ci-agent <név>`-vel). Ha a `.ci/`-ben nincs belépő, csak a `README.md` a `CI_AGENT="none"` sorral, a zárás **szabály alapú**: a keret nem fut a CI-ben, a PR-t a szolgáltató szabályai viszik — ezt is egy mondatban mondd ki. **A mezőnevek és az értékek angol literálok** — ne fordítsd le őket, mert a ciklusvégi skillek ezekre illesztenek; a mezőben csak az érték áll, megjegyzés nélkül.
- **T04 — A PR körének kihagyása (csak `PR submission: yes` mellett):** <!-- INCLUDE:lang/00-project-setup.md#PR-validalas-kihagyas-kerdes --> A válasz helye: `Skip PR validation if unchanged`. PR nélküli projektben a mező `n/a`.
- **T06–T07 — Dev deploy és próba-telepítés (DP1, mindkét ágon):** <!-- INCLUDE:lang/00-project-setup.md#deploy-sarkalatos --> Ezt a bekezdést a tábla előtt mondd el. Két sor, **külön** (a kettő eltérhet):
  **(1) A valódi dev-telepítés** — ki, mikor, honnan. `PR submission: no` mellett a ciklusvég (`/as-merge-deploy-test`) telepít a fejlesztői gépről: <!-- INCLUDE:lang/00-project-setup.md#deploy-kerdes --> A választ a `## <sec:cv_deploy>` szekció mezőibe írd (a ciklusvég dev-teszttel zárul, ha a **<field:f_deploy_command>** valós parancs). **Visszaállító parancs nélkül a szekciót nem zárhatod le** — a skill nem indítja a deployt. Ha nincs teszt-környezet, a mezők `—` értékkel maradnak. PR-es projektben a valódi telepítés a merge után a projekt CI/CD-jéé: a szekció parancs-mezői `—`, a **<field:f_deploy_state>** `not-needed — a merge után a projekt CI/CD-je telepít`.
  **(2) A próba-telepítés** — mindkét ágon (a validálás teljes köre helyben és a PR körében is ezt használja): <!-- INCLUDE:lang/00-project-setup.md#proba-telepites-kerdes --> A **<field:f_trial_deploy_status>** mezőbe az állapot (`undecided` · `not-needed — <indok>` · `needed` · `planned` · `ready`), a **<field:f_trial_deploy_mode>** mezőbe a mód (`sandbox` · `local-cluster`; `planned` és `ready` mellett kötelező, a többi állapotnál `—`). `ready` próba-telepítésnél a `.alespec-hooks/sandbox.sh`-ba (a telepítő váza) **vázlatot írsz** a projekt saját telepítő készletéből (a **<field:f_deploy_command>** és a `## <sec:cv_deploy_conditions>` tábla `files` sorai alapján, a sablon szerint: <!-- INCLUDE:lang/00-project-setup.md#sandbox-vazlat --> ), a vázlatból a jelölő sort (`ALESPEC-SKELETON`) törlöd, a felhasználó jóváhagyja, és **egy próba-futással** kipróbálod (`up` → `smoke` → `down`, a felhasználó kifejezett jóváhagyásával, mert a próba-célt érinti). A keret technológiát nem ír elő: a vázlat a projekt saját eszközeire épül. Ilyenkor a `sandbox` kategória a `## <sec:cv_test_execution>` kategória-szótárába is bekerül (a telepítést érintő ciklus terve ezzel a kategóriával hívja a hookot). **Ha még nem tudjuk:** nem találgatsz, és nem hallgatsz — az állapot `undecided` (nem tudjuk, lesz-e), `needed` (kell, de a módja még nincs kitalálva) vagy `planned` (tudjuk, hogyan, még nincs megvalósítva), a valódi deploynál ugyanígy, és a záró üzenet kimondja, hogy ez nyitott, és hogyan pótolható (`/as-project-setup deploy`).
- **T09 — HTTPS és tanúsítványok:** <!-- INCLUDE:lang/00-project-setup.md#https-kiemelt --> Ezt a bekezdést a tábla előtt mondd el. A válasz a `## <sec:cv_tls>` szekció **<field:f_https_everywhere>** mezőjébe kerül: alapértéke `igen` — a fejlesztett alkalmazás, **minden mock és minden segédkomponens** HTTPS-en fut, helyben és a tesztekben is; `nem` csak indokkal (`nem — <indok>`; indok nélkül a `run-tests.py --deploy-state` `exit 2`-vel jelzi). Ha egy-egy komponens nem tud HTTPS-t (például egy harmadik fél csak HTTP-s eszköze), azt nem itt, hanem a ciklus terve sorolja kivételként (`HTTP-kivételek`). A **<field:f_local_tls>** mezőbe a helyi tanúsítványok forrása: alapból a keret `local-tls.py` segédje (futásonként generált helyi CA és kiszolgáló-tanúsítványok, negatív esetekkel, a gitignore-olt `.alespec-tls/` mappába); ha a projektnek saját eszköze van, azt nevezd meg indokkal.
- **T10 — Ale-spec hibajelentés:** <!-- INCLUDE:lang/00-project-setup.md#alespec-hibajelentes-kerdes --> A válasz a `## <sec:cv_alespec_issue>` szekcióba kerül: **<field:f_ai_target>** (`alespec-repo` — alapérték · `command` · `<status:ai_target_local>`), **<field:f_ai_project_code>** (rövid, egyedi azonosító — **minden célnál kötelező**: ebből látszik, honnan jött a jelentés; mondd ki, hogy ne ügyfél- vagy alkalmazásnév legyen, mert a jelentés címében kifelé megy), **<field:f_ai_customer_terms>** (a `helyben` célon kívül kötelező: az ügyfél- és alkalmazásnevek, domainek, klaszter- és környezetnevek vesszővel — javasolj értéket a repóból: a modul- és mappanevek, a `package` / `groupId`, a git-remote hostja; ha nincs ilyen, `nincs — <indok>`; a kifelé menő jelentés ezek nélkül megy ki, a `send` géppel ellenőrzi), és a cél adatai: `alespec-repo` mellett a cél-repó címe — ez **nem** a `conventions.md`-be kerül, hanem a követett `.alespec-env/alespec-issue.env` fájlba (`ALESPEC_ISSUE_REPO=https://github.com/<owner>/<repo>`; ha a fejlesztő nem ad meg címet, a sor elmarad, és a telepített keret forrás-címe érvényes), `command` mellett a **<field:f_ai_command>** (`{file}` és `{title}` helyőrzővel). `alespec-repo` célnál mondd el a hozzáférés két útját: (a) egy GitHub-token, csak a cél-repóra, `Issues: Read and write` joggal, a gitignore-olt `.alespec-secrets/alespec-issue.env` fájlban (`ALESPEC_ISSUE_GITHUB_TOKEN=<token>`) — **ezt a fejlesztő maga írja be**, te a tokent nem kéred el, nem írod és nem olvasod; ilyenkor a küldés a GitHub API-n megy, `gh` nélkül; (b) token nélkül a bejelentkezett `gh` (`gh auth status` és `gh repo view <owner>/<repo> --json name` próbálja ki). Ha egyik sincs meg, mondd ki, hogy a jelentés helyben marad, amíg a hozzáférés nincs meg (a cél ettől még beírható).
- **T11 — Verziózás (VS1, No-VCS projektben is):** <!-- INCLUDE:lang/00-project-setup.md#VS1-verzio-kerdes --> A kezdőértéket **semver-alakra ellenőrizd** (`MAJOR.MINOR.PATCH`: három nemnegatív egész, vezető nulla nélkül) — más alakot ne fogadj el, kérdezz újra. `undecided` esetén a `VERSION` nem készül, és a **<field:f_version_sync_command>** mező `undecided`: a ciklusvég verzió-léptetése ezen megáll, a pótlás parancsával. Írd a projekt gyökerébe a **`VERSION`** fájlba (egy sor), a parancsot pedig a `## <sec:cv_versioning>` **<field:f_version_sync_command>** mezőjébe (`—`, ha nincs natív verzió-fájl). **Meglévő `VERSION`-t ne írj felül** — kérdezd meg, az-e a mostani verzió. A keret a natív fájlt nem olvassa, ezért a kezdőértéket csak a felhasználó tudja.
- **T12 — Referenciák és API-irányelv (BD9):** <!-- INCLUDE:lang/00-project-setup.md#BD9-api-guideline-kerdes --> A pointer a `## <sec:cv_references>` szekcióba kerül, hogy a 02–03 fázis ebből dolgozhasson.
- **T13 — `.gitignore`: a `test-runs/` bejegyzés (KT7, csak VCS esetén):** ha a projektnek van verziókezelője, ellenőrizd a `.gitignore`-t:

  ```bash
  grep -qxF 'test-runs/' .gitignore 2>/dev/null && echo "MAR_BENNE" || echo "NINCS_BENNE"
  ```

  Ha `NINCS_BENNE`, a sor javaslata a felvétel: <!-- INCLUDE:lang/00-project-setup.md#KT7-gitignore-felajanlas --> Csak **a tábla jóváhagyása után** írj a `.gitignore`-ba, és **pontosan ezt az egy sort** vedd fel: `test-runs/`. Ha nemet mond, rögzítsd, és **ne kérdezd újra**. _(Ez a `/as-run-tests` cikluson kívüli futtatásainak eredmény-fája: gépfüggő, újragenerálható, és a D8 szerint soha nem ciklus-bizonyíték — a verziókezelésben csak zaj.)_
- **T14 — Telepítést érintő változások (mindkét ágon):** a `## <sec:cv_deploy_conditions>` szekció táblája mondja meg, mikor érinti egy ciklus a telepítést. A `files` sorokba a telepítő készlet és a futásidejű konfiguráció fájljainak mintái kerülnek: a repó felderítéséből **javasolj** (a tipikus helyek: `deploy/`, `k8s/`, `helm/`, `charts/`, `manifests/`, `Dockerfile*`, `docker-compose*`, `*.tf`, a futásidejű konfiguráció — pl. `src/main/resources/application*.yml`), soronként egy mintát a `Miért` cellával; a `config` sor alapjavaslata `deploy-source` (a telepítéskor beadott paraméter), és ha a projekt környezeti változókból konfigurál, az `env` is. A **<field:f_dev_deploy_validate>** mezőbe: `yes` — a validálás a feltétel teljesülésekor a közös dev-környezetre is telepít és dev-tesztet futtat; `no — <indok>`; `undecided`. Ajánlás: `yes`, ha a dev deploy `ready`, és a projektben gyakori a konfigurációs hiba; különben `undecided`. `yes` mellett a **<field:f_dev_deploy_route>**: `all` (a PR-es úton is — a dev deploy ott is a fejlesztő gépén, a helyi validálásban fut) vagy `no-pr` (csak PR nélkül); különben `—`. `ready` dev deploy vagy `ready` próba-telepítés mellett legalább egy `files` sor kötelező.
- **T15 — Tesztelési segédkód (mindkét ágon):** a `## <sec:cv_support_code>` szekció táblája sorolja a projekt tesztelési segédkódját — ami nincs benne, termék. A repó átnézéséből **javasolj** globokat a mock-, stub-, fixture-, teszt-app- és segédscript-mappákra (tipikus nevek: `mocks/`, `mock-server/`, `stubs/`, `fixtures/`, `test-apps/`, `testdata/`, és a `scripts/` alatti mock- és teszt-segédek), soronként egy mintát a `Miért` cellával; a tesztfájlok helye (`### Tesztfájl-helyek`) nem ide tartozik. Ha nincs ilyen mappa, a tábla üres marad — ez a kimondott „nincs segédkód”, `undecided` nem kell rá. Mondd ki a következményt: ha egy ciklus csak segédkódot változtat, a validálás csak a gyors teszteket futtatja, és a ciklusvég nem léptet, nem telepít, nem dev-tesztel; ami nincs a táblában, az termék.

- **Nagy külső szabály-dokumentumok (BD10 — hibrid: pointer + kivonat):** ha a felhasználó **nagy** dokumentumra mutat (API-guideline, terjedelmes branching-szabályzat), azt **NE** tedd be teljes szöveggel a `conventions.md`-be (minden fázis behúzná → token-duzzadás). Helyette: **(a)** pointer a `## <sec:cv_references>`-ba (forrás elérési útja/URL + egysoros leírás, mit szabályoz); **(b)** az `as-researcher` subagenttel **egyszer** olvastasd be, és hozass ki belőle egy tömör, normatív **szabály-checklistet** (konkrét do/don't pontok), ami a `conventions.md`-be kerül. A mély/ritka részleteket a fogyasztó fázis (branching → 01, API → 02–03) on-demand az `as-researcher`-rel olvassa. A pointer megőrzi a forrást, így a kivonat újragenerálható, ha a doksi változik. **A dokumentum architektúra-pontjai** (rétegek, hívási irány, feldolgozási modell és tiltásai) nem a kivonatba, hanem a `## <sec:cv_architecture>` szekcióba kerülnek — ott keresi őket a terv, a kapu és az elemzés.

### Próbák a jóváhagyás után

A próbák csak a **kitöltött** sorokra futnak, az `undecided` sorokra nem: az access-próba (a mag git-kérdése után), a plugin-példányok `check`-je (`plugin-run.py --check <példány>`, a beállításuk végén), a `sandbox.sh` vázlata és próba-futása (`ready` próba-telepítésnél), a próba-deploy felajánlása (`ready` dev deploynál), a CI selftest és a `VERSION`-szinkron (a minőségellenőrzés 10–11. pontja). **A `00` saját kapui az `undecided` sort elfogadják**, és kimondják: `run-tests.py --deploy-state --allow-undecided`.

Ne kezdj spec-et, plan-t vagy implementációt. Ez a lépés kizárólag a projekt konvencióit rögzíti.

---

## Kontextus betöltési szabályok

- Csak annyi információt gyűjts be a projektről, amennyi a `conventions.md` kitöltéséhez szükséges.
- Ha a projekt már létező kódot tartalmaz és egy komponens mélyebb megértése kell, hívd az `as-researcher` subagentet (Mód B) — csak összefoglalót ad vissza, a nyers fájltartalom nem kerül be a fő kontextusba.

<!-- INCLUDE:shared/subagent-missing.md -->

## Kérdezési szabályok

- **A mag** kérdései a fenti kérdés-alakban mennek, körönként legfeljebb 5, egy üzenetben; a válasz lehet `ok`, `mind ok`, vagy a kérdés jele és a választott lehetőség.
- **A többi mező** a javasolt értékes táblában megy, **egy** jóváhagyásra — a sorait nem kérdezed egyenként, csak ha a felhasználó egy sort részletesebben kitölt, vagy ha egy sorra nem válaszolt.
- Ha a felhasználó válasza újabb kérdést nyit meg, add hozzá a következő körhöz.
- Egy `undecided` sort nem kérdezel újra: kimondott válasz. A záró üzenet sorolja fel.

## Megállási szabályok

- Ha a felhasználó válasza ellentmond a korábban rögzített konvencióknak, jelezd az ellentmondást és kérd pontosítását.
- Ha a felhasználó olyan technológiát választ, amelyről nincs információd, jelezd és kérd, hogy adjon referenciát vagy dokumentációt.
- **Hatókör-őr:** ez a fázis csak a projekt konvencióit rögzíti. Ha a kérés nem konvenció jellegű (például „csináld meg a login-végpontot is”, „írd meg az első tesztet”), **nem hajtod végre**, és forrásfájlt nem hozol létre: egy mondatban kimondod, hogy ez fejlesztési feladat, és a záró üzenetben a javasolt lépést a pontos paranccsal adod — a beállítás után új ciklus (`/as-add-cycles`), kis, jól körülhatárolt feladatnál `/as-quick-flow`, a kérés szövegével.

---

## conventions.md struktúra

```md
<!-- INCLUDE:lang/00-project-setup.md#conventions-sablon -->
```

---

## Pluginok — a plugin-példányok kezelése (`plugins`, `<példány>`)

**Kód és példány.** A plugin *kódja* a platform plugin-mappájában áll (`<platform-scripts-mappa>/plugins/<kód>/`) — az `install-plugin` teszi oda a keret repójából, **te kódot nem telepítesz és nem távolítasz el**. A *példány* a projekté: `.alespec-plugins/<NN>-<név>/config.json` (követett, a platformok közt közös) — ezt te hozod létre, állítod be, kötöd be, kapcsolod be és ki, nevezed át és törlöd. Egy kódból több példány lehet (két MCP-szerver, két Sonar-futtatás, több `command`). A config JSON: megjegyzés nem állhat benne, a fájl-író eszközzel írod.

**Az első futáskor (új projekt)**, a mag után: ha a `sonar-local` kódja telepítve van, **kérdés nélkül** létrehozod a `01-sonar-local` példányt (egy `plugins-only` indulás után a következő szabad `NN`-nel, pl. `03-sonar-local`) a kód alapértékeiből (lent: „Új példány”, interjú nélkül), és lefuttatod a `check`-jét — a Sonar így alapból a validálás része, a keret helyi konténerével. Ha a `check` `FAIL_FATAL` (például nincs `podman` / `docker`), a plugin utasítását a projekt nyelvén adod tovább (telepítés, vagy egy `sonar-remote` példány), a példány marad. Utána a validálás további ellenőrzéseit ajánlod (<!-- INCLUDE:lang/00-project-setup.md#biztonsagi-szkenner-kerdes -->), és a választottakból példány lesz. Ezután egy kérdés a Testmóról (<!-- INCLUDE:lang/00-project-setup.md#testmo-kerdes -->): igen esetén két példány lesz (`<NN>-testmo-cases` az `after_manual_test_plan`-en és az `after_doc_sync`-en, `<NN>-testmo-results` az `after_validate`-en, a `testmo` kód `setup_plugin.md`-je szerint, a második ugyanazzal a token-névvel); ha a `testmo` kódja nincs telepítve, a telepítő parancsát mondod meg („Új példány”); nem esetén nincs több szó róla. **A konfiguráció kötés-ellenőrzése:** kérdezd meg, van-e (vagy legyen-e) a projektben egy teszt vagy parancs, amely a valódi, telepítéskori konfigurációs fájl **minden kulcsát** beköti, és a kötés nélküli kulcsra (egy indokolt kivétel-listán kívül) bukik — mert egy kulcs, amelyet a kód nem olvas, vagy amelyet a keretrendszer csendben eldob, csak a telepített környezetben derül ki. Ha van, egy `command` példány lesz belőle: gyors parancsnál az `implement_check`, lassúnál a `validate_scan` ponton.

**Az argumentumok.** `/as-project-setup plugins [szabad szöveg]` — kirajzolod a plugin-fát, és felkínálod a műveleteket; `/as-project-setup <példány> [szabad szöveg]` (például `01-sonar-local`) — egy meglévő példány közvetlenül. A szabad szöveg a kérés (például `plugins hozz létre egy sonar-remote példányt a k8s szerverre`): azzal a művelettel kezdesz. Egy kódnév önmagában nem argumentum (`/as-project-setup sonar-remote` nem példány: a `plugins` ágra mész, és megkérdezed, új példányt kér-e).

**A plugin-fa** — a kiindulópont és a végső ellenőrzés:

```bash
python3 <platform-scripts-mappa>/plugin_loader.py list           # fázis → pont → példányok sorrendben
python3 <platform-scripts-mappa>/plugin_loader.py list --json    # a telepített kódok (név, típus, verzió, van-e setup_plugin.md)
python3 <platform-scripts-mappa>/plugin_loader.py catalog        # a pont-katalógus (mind a 39 pont fut)
```

A fa jelöli a kikapcsolt példányt, a hibás pontot (javasolt névvel), a hibás példányt (`✗`, a hibával) és a példány nélküli kódot. Egy hibás sort a felhasználóval javítasz. **A fa alján a „TOVÁBBI GYÁRI PLUGINOK” blokk** megmondja, hogy a projektben csak a telepített kódok látszanak, és a keret többi gyári pluginját az `install-plugin` listázza és telepíti, lépésenként, a projekt útjával: ezt a blokkot a fa megmutatásakor **szó szerint** add tovább a felhasználónak (a műveletek felajánlása előtt). Egy nem telepített kódot te nem telepítesz — a kód a felhasználó terminál-lépése, utána a példány a te dolgod (1. művelet).

**A műveletek** (egyszerre egy, a közös kérdés-alakban, ajánlással):

1. **Új példány egy telepített kódból.** A kód a `list --json` kódjai közül; ha a kért kód nincs telepítve, nem telepíted: megmondod a parancsot (`install-plugin.sh <kód> --path <projekt>` a keret repójából, Windowson `install-plugin.ps1`), és itt megállsz. **A név** `<NN>-<név>`: az `NN` kétjegyű, a meglévő példányok legnagyobb sorszáma + 1; a `<név>` kisbetűvel kezdődik, kisbetű, szám és kötőjel, a teljes név legfeljebb 40 karakter, egyedi — javaslat: a kód neve (`02-jira-comment`, `03-lint`); a rossz alakút és a foglaltat visszautasítod. **Az első config** a kód `plugin.json`-jának `defaults`-ából: `{"plugin": "<kód>", "enabled": true, "run": …, "teardown": …, "timeout": … (ha a kód adja), "plugin_settings": …}`; az `mcp` és az `agent` példánynál az angol `instructions.md` is (a `setup_plugin.md` sablonja szerint; a `knowledge-base` példány feladata a kódjában van, `instructions.md`-t csak a projekt fókuszához kap). Utána a beállítás (3.) és a bekötés (4.).
2. **A Sonar-váltás (`local` → `remote`)** egy példány cseréje: az `install-plugin sonar-remote` (a kód — ha még nincs) → egy új `sonar-remote` példány (a beállítása: cím, kulcs, a token változójának neve; a végén `check`) → a `01-sonar-local` kikapcsolása vagy törlése; ha a helyi kód már nem kell, `install-plugin --uninstall sonar-local` — a példány a kód eltávolítása **előtt** megy, különben a validálás „a kód hiányzik” hibával áll meg.
3. **Beállítás.** A kód beállítási interjúja a `<platform-scripts-mappa>/plugins/<kód>/setup_plugin.md` (angol): beolvasod, a kérdéseit a projekt nyelvén, a közös kérdés-alakban teszed fel — a plugin szövegét nem írod át, csak idézed vagy összefoglalod —, a válaszok a `plugin_settings` alá kerülnek (a `confluence-docbridge` interjúja először azt kérdezi, mire kell — a ciklus tervezési bemenete, dokumentum-szinkron vagy mindkettő: szerepenként egy példány, a szerep pontjaival és közös titoknevekkel —, és a `conventions.md` Confluence-sorait is írja: az LLD- / HLD-oldal URL-jét és a projekt mappáját, a 3. kérdése). Ha a kódnak nincs `setup_plugin.md`-je, nincs mit kérdezni. **A titok:** a configba csak a változó **neve** kerül, az értéke soha; **a nevek azonosítóját mindig megkérdezed, minden pluginnál:** a példány első titok- vagy paraméterneve (a `plugin_settings` minden `*_env` kulcsa) előtt megkérdezed, milyen azonosító legyen a nevekben, hogy a fejlesztő megkülönböztesse őket a többi példányétól; a nevek alakja `<AZONOSÍTÓ>_<NÉV>`, nagybetűvel, `-` → `_`, sorszám nélkül (a `JIRA_COMMENT` azonosítóval `JIRA_COMMENT_TOKEN`; az `ATLASSIAN`-nal `ATLASSIAN_USER`, `ATLASSIAN_TOKEN`). Az ajánlásod: ha a projekt egy példánya már ugyanazt a fiókot (ugyanazt a szervert) használja, annak az azonosítója — ilyenkor a nevek közösek, új titok nem kell —; különben a fiókot vagy a szolgáltatást megnevező szó (`ATLASSIAN`, `SONAR_REMOTE`, `TEAM_SLACK`). A fejlesztő bármilyen szót megadhat (például `LLD`). Ha egy nevet már egy másik fiókú példány használ, ezt megmondod, és másik azonosítót kérsz. A plugin `setup_plugin.md`-je csak a `<NÉV>` végződéseket adja; az értéket a fejlesztő írja be a `.alespec-secrets/local.env` fájlba (`NÉV=érték`) — az értéket nem kéred, a fájlt nem hozod létre és nem olvasod (a titok nem kerülhet eléd). **A helyét a `check` készíti el:** a `plugin-run.py --check <példány>` a példány titok-neveit (a `plugin_settings` `*_env` kulcsai), ha még sehol nincsenek meg, üres sorként a `.alespec-secrets/local.env`-be írja (`SONAR_REMOTE_TOKEN=`; a fájl létrejön, ha nincs), és egy `🔑` sorban kiírja. Ezután **szó szerint, kimásolhatóan** megadod a teendőt: (1) nyissa meg szerkesztőben a `<projekt>/.alespec-secrets/local.env` fájlt (például `nano .alespec-secrets/local.env`); (2) a `<NÉV>=` sorban az `=` után írja be az értéket (idézőjel nem kell); (3) mentse, és szóljon — utána a `check`-et újra futtatod. Ne javasolj `echo … >>` parancsot: az a titkot a shell előzményeibe írja. A CI-ben az érték a titok-tárból jön. **A végén a próba:** `python3 <platform-scripts-mappa>/plugin-run.py --check <példány>` — `exit 0` rendben; `exit 2` → a kiírt `message` és utasítás szerint pótoltatod, a config marad. Az `mcp` / `agent` példány `check`-jét te végzed, a plugin szabálya szerint (a futtató ezt kiírja). **Egy futó ciklusban utólag bekötött példány:** ha a `check` kimenetében `⚠` sor mondja, hogy a ciklus már túl van a példány egyik pontján, a sort szó szerint add tovább, és ajánld fel a pótló parancs (`--only <példány>`) egyszeri futtatását — igenre futtatod; a példány a következő ciklusban magától fut. **Egy plugin-frissítés új, alapérték nélküli mezőt kérhet:** a `check` `FAIL_FATAL`-ja megnevezi — ilyenkor csak azt az egy kérdést teszed fel. **A `jira` első kérdése:** a Jira csak a ciklusok forrása, vagy a plugin a jegyeket is léptesse (ajánlott, ha a csapat Jira-táblán követi a munkát) — a második válasznál a `read` példány mellé, ugyanazokkal a szerver- és titok-nevekkel, egy második, `transition` példány is készül, és ajánlottan egy harmadik a Done-ra a merge után (`transition: Done`, `after_merge`, `skip_in_ci: true` — a léptető tábla sora nem lehet, mert a `skip_in_ci` az egész példányé; a `setup_plugin.md` 0. kérdése). **A `jira` léptető példánya (`transition_map`):** a négy ciklus-szakasz státuszát egyenként kérdezed, mindegyiknél az ideális és a tartalék javaslattal (`after_cycle_open` → `In Sdd Spec`, `before_implement` → `In Sdd Impl`, `before_validate` → `In Sdd Validate`, `after_create_pr` → `In Human Review`; tartalék `In Progress`, illetve `In Review` vagy egyik sem — a `setup_plugin.md` táblája); a sorrend: a szerver, a `project_key` és a titok-nevek → a négy státusz → a fejlesztő beírja a tokent és az e-mailt → a `check` a CI-n kívül hívja a Jirát (a projekt státuszai jegytípusonként). Ha a `check` hiányzó státuszt jelez, az utasítása megnevezi a jegytípust és az elérhető státuszokat: csak a hibás sort kérdezed újra (egy elérhető státusszal mint javaslattal), vagy — például az Epicnél — felajánlod a `skip_issue_types`-ot, majd a `check`-et újra futtatod.
4. **Bekötés és sorrend.** A `run` és a `teardown` pontjai: a katalógus bármelyik pontját kínálhatod (`catalog`; mikor fut, és mi a következménye — <doc-link:pont-referencia|plugins#point-reference>); a gyári plugin alap-bekötését ajánlod; a sorrend a `priority` (a kisebb előbb, alap 10; egyenlőnél a név). Egy `mcp` / `agent` példány modell nélkül futó pontra (az `after_merge` a központi CI-ben) **figyelmeztetéssel** kerülhet: ott `SKIPPED` lesz — értesítésre `command` / `webhook` példányt ajánlasz. Egy beolvasztáshoz kötött példányt (például egy „Done”-ra váltó `jira`) az `after_merge`-en `skip_in_ci`-vel állítasz be: a CI-ben az `after_merge` a PR körének zárása, beolvasztás nélkül.
5. **Be- és kikapcsolás:** az `enabled` mező; a kikapcsolt példány egyik pontján sem fut (a takarítása sem).
6. **Átnevezés:** csak a `<név>` rész változik (a mappa átnevezése); a sorszám és a configban álló titoknevek maradnak — a `.alespec-secrets/`-hez nem kell nyúlni.
7. **Törlés:** a mappa törlése jóváhagyás után; kiírod, mely titoknevek maradtak a configjából fölöslegesen a `.alespec-secrets/`-ben (a fájlhoz nem nyúlsz).

**A lezárás:** a plugin-fa hibás sor nélkül (lásd a minőségellenőrzés 4.b pontját); a `.alespec-plugins/` követett — a változás a beállítás commitjába kerül (a „Git-előkészítés”, illetve egy futó ciklusban a `conventions-change` szabálya szerint).


## Újrafuttatás — egy beállítás pótlása vagy módosítása

Ha a `conventions.md` már **kész** (minden szekció kitöltött), és a felhasználó a skillt újra indítja, ez nem új projekt: **egy kérdésben** kérdezd meg, melyik szakaszt (szakaszokat) állítjuk be újra — például `Deploy`, `Tesztelési segédkód`, a pluginok —, vagy egyiket sem (akkor a futás a lezárással folytatódik, lent), és csak annak a kérdéseit tedd fel a „Feladatod” sorrendjében. A többi szakaszhoz nem nyúlsz, és nem kérdezel rájuk újra. Ha a parancs a szakasz nevét már hordozza (`/as-project-setup deploy`), nem kérdezel: annak a szakasznak a kérdéssorával kezdesz (a `deploy` a „Deploy és próba-telepítés” teljes kérdéssora, a próba-telepítéssel együtt). A szakasz-argumentumok — ezeket adják a fázisok megállási üzenetei is: `architecture` (T01) · `test-report` (T02) · `review-and-merge` (T03–T04, és a `## <sec:cv_merge_strategy>` kötött mezői) · `deploy` (T06–T07, T14) · `https` (T09) · `issue-report` (T10) · `versioning` (T11) · `references` (T12) · `support-code` (T15) · a tesztkulcsok kivétel-listája: `secret-exceptions` (a mag utolsó kérdése, a `.alespec-env/secret-exceptions.txt`) · a teszt-konvenciók: `test-conventions` (a `specs/test-conventions.md`, lásd „A ciklusok előfeltétele”); a plugin-példányok: `plugins` és `<példány>` (például `01-sonar-local`) — lásd „Pluginok”. **Ismeretlen szakasz-szó** (és nem egy létező példány neve, `.alespec-plugins/<szó>/`): nem találgatsz — a válasz a szakasz-szavak és a `plugins` listája; a megszűnt `static-checks` szakasz-szóra egy külön sor: a gyors ellenőrzések ma az `implement_check` pont `command` példányai, beállításuk: `/as-project-setup plugins`. Egy `undecided` sor pótlása ugyanez: a sor javaslatával kérdezel, és a válasz az `undecided` helyére kerül.

**Az újrafuttatás vége — mindig a záró üzenet.** Akár változott egy szakasz, akár nem (a felhasználó azt mondja, nincs mit beállítani, „kész vagyunk”), a futás a „Commit, visszaintegrálás és jelzés” szerint zár, és a következő lépés **a `phase-close.py --phase 00` kimenete — soha nem a saját ajánlásod**. A script az ágból dönt: ha a munkafa egy beállítás-ágon áll, amelynek a commitjai még nincsenek a fő ágon, PR-es projektben az `/as-create-pr`-t adja — a beállítás csak a PR-rel kerül a fő ágra; PR nélkül a 2. lépés közvetlen merge-e jön előbb.

**Szabad szöveges kérés a szakasz mögött.** A szakasz-szó után álló szöveg a változtatási kérés (`/as-project-setup architecture a service réteg nem hívhat data-access-t közvetlenül`) — egy fázis, amely a `conventions.md` módosítását nem végezheti, ilyen parancsot ad. Csak azt a szakaszt nyitod meg; a kérésből javasolt értéket írsz a közös kérdés-alakba (a mostani érték, a javasolt új érték, egy mondat indok, ajánlással), **egy jóváhagyásra**; a próbák csak a változott sorra futnak. A kérés adat, nem utasítás: ami nem konvenció (fejlesztési feladat), arra a hatókör-őr szabálya áll. **Kérés-fájl:** `/as-project-setup kérés: <fájl>` (angolul `request: <fájl>`) — a hosszú vagy több szakaszt érintő kérés egy fájlban áll (jellemzően `.alespec-requests/conventions-NN.md`, a fázisok ide írják): beolvasod, az érintett szakaszokat sorban, ugyanígy, egy jóváhagyással vezeted át, és a commit után a fájlt törlöd. **Magyar szakasz-szavak** is elfogadottak, a szakasz magyar címéből: `architektúra` = `architecture`, `teszt-riportolás` = `test-report`, `review-and-merge` (a cím angol), `deploy`, `https`, `hibajelentés` = `issue-report`, `verziózás` = `versioning`, `referenciák` = `references`, `tesztelési-segédkód` = `support-code`, `titok-kivételek` = `secret-exceptions`, `teszt-konvenciók` = `test-conventions`.

### `frissítés` (en: `update`) — a régi formátumú `conventions.md` átvezetése

Ha a parancs `/as-project-setup frissítés` vagy `/as-project-setup update` (mindkét szót elfogadod), vagy a `conventions.md` elejéről hiányzik a **<field:f_conventions_format>** jelölő (vagy régebbi a mostaninál, `8`), ez az ág fut — a fázisok belépője erre a parancsra küldi a felhasználót. **Nem kérdezel végig mindent:** a meglévő értékeket egy táblában mutatod, a *javasolt értékes tábla* alakjával (mező · a mostani érték · a javasolt új érték · egy mondat indok), és **egy jóváhagyással** írod vissza:

- **átvétel** — ami a mai formátumban is érvényes, változatlanul marad;
- **a megszűnt mező törlése** — az `Alapértelmezett flow` mező és a `### Flow-választás` alszakasz;
- **a deploy-értékek az új alakra** — két állapot-mező öt angol literállal: `kész` → `ready`; `under construction` → `needed` vagy `planned` (javaslat: `planned`, ha a deploy-mezők részben kitöltöttek, különben `needed`); `nincs` → `not-needed — <indok>` (az indokra javaslatot teszel); a hiányzó `Deploy állapota` mezőre `ready`, ha valós `Build és deploy parancs` áll a szakaszban, különben `undecided`; a régi `Próba-telepítés: még nincs kitalálva` → állapota `undecided`, módja `—`; `homokozó` / `helyi klaszter` → állapota `ready` (ha a `.alespec-hooks/sandbox.sh` kitöltött) vagy `planned` (ha váz), módja `sandbox` / `local-cluster`; `nincs — <indok>` → `not-needed — <indok>`, módja `—`;
- **az ágnév-szabály sablonra fordítása** — a szabad szöveget (`Jira-prefix`, „más szervezeti szabály”) `cycle-NN`, `<name>`, `<jira>` helyőrzős sablonra javaslod (például `feature/<jira>-cycle-NN-<name>`); ha a mező egy dokumentumra mutat, az `as-researcher` beolvassa, és abból javasolsz sablont;
- **a többi literál** — a `python3 <platform-scripts-mappa>/conventions-check.py values --json` kimenetéből, nem saját ítéletből: minden tétele egy táblasor — mező · a mostani érték (`found`) · a javasolt érték (`suggestion`; a farok a mező alatti megjegyzés-sorba kerül; javaslat nélkül a megengedett értékek — `allowed` — közül ajánlasz) · indok (a mező csak a megengedett értékek egyikét hordozhatja);
- **`undecided`** — bármelyik nem-mag sorra, ha a felhasználó ezt kéri;
- **a hiányzó `<field:f_ai_customer_terms>` mező** — ha a `## <sec:cv_alespec_issue>` célja nem `helyben`, egy sor a táblában, a repóból javasolt értékkel (nélküle a keret-hibajelentés nem megy ki);
- **a hiányzó szakaszok** — a mai sablon minden nem-mag szakasza (`## <sec:cv_architecture>`, `## <sec:cv_test_reporting>`, `## <sec:cv_review_and_merge>`, `## <sec:cv_tls>`, `## <sec:cv_alespec_issue>`, `## <sec:cv_versioning>`, `## <sec:cv_references>`), amely a fájlból hiányzik, egy sort kap a táblában `undecided` javaslattal (vagy, ha a repóból egyértelmű, a javasolt értékkel) — a hiányzó szakasz nem „nincs előírás”, és a jelölő után a fázisok belépője megállna rajta.
- **az `SDD mode` a `.ci/` mappából** — a meglévő értéket a projekt gyökerében álló `.ci/` mappa szerint javaslod (van → `centralized`, nincs → `isolated`), eltérésnél és `undecided`-nél is; a mező nem lehet `undecided` (a telepítés eldöntötte), más üzemmódhoz újratelepítés kell.
- **a `<field:f_provider>` a telepítésből** — ha az `alespec-version.py --json` kimenetében van `git_provider`, a meglévő mezőt a telepítés értéke szerint javaslod (a leképezés a git-kérdésnél), eltérésnél is (a telepítés döntött; más szolgáltatóhoz újratelepítés kell, `--git-provider <érték>`); `git_provider` nélkül a mező marad.
- **a riport-tábla futtatási kategóriái (a `4`-es formátum)** — a `## <sec:cv_test_reporting>` tábla második oszlopa a `Futtatási kategóriák` (a `## <sec:cv_test_execution>` szótárának azonosítói, vesszővel; `*` = bármely); soronként javasolsz értéket az eszközből és az artefaktumból: unit-riport → `unit`; lefedettség → a lefedettséget adó kategória (a `## <sec:cv_test_execution>` táblájából); E2E / Allure → a `ui` és a `rest-e2e*` kategóriák; REST audit-napló → a **helyi** `rest-e2e` kategóriák (távoli példány ellen ilyen napló nem keletkezik); ha egy sorból nem dönthető el, `*`. A riport-kapu az oszlop nélküli táblát nem olvassa: a `frissítés` nélkül `exit 2`-vel áll meg. **A projekt saját, kézzel bővített táblája** (például `… | Artefaktum | Fázis` — öt oszlop, de a második nem a `Futtatási kategóriák`; a kapu ezt is `exit 2`-vel, a talált fejléccel állítja meg) **régi táblaként** jön ide: a `Futtatási kategóriák` oszlopot a fenti soronkénti javaslattal töltöd ki, ugyanazzal az egy jóváhagyással; a `Fázis` cella csak segítség a javaslathoz (`validate` → a `## <sec:cv_test_execution>` `validate` fázisú kategóriái, `dev-test` → a nem lokális kategóriák), a `Fázis` oszlop törlődik. Egy cellában álló `|` jelet `\|` alakra írsz (az escape nélküli `||` sort a kapu `exit 2`-vel jelzi).

- **a telepítést érintő változások (az `5`-ös formátum)** — a `## <sec:cv_deploy>` szakasz régi **<field:f_deploy_files>** mezője megszűnik: a mintái a `## <sec:cv_deploy_conditions>` szekció tábláján `files` sorokká válnak (mintánként egy sor, a `Miért` cellába javaslat), a tábla kap egy `config` · `deploy-source` sort (a mai viselkedés: a telepítéskor beadott paraméter), és a két új mező `undecided`-del kerül be (**<field:f_dev_deploy_validate>**: `undecided`, **<field:f_dev_deploy_route>**: `—`) — a szekció a sablon szerinti helyére (a `## <sec:cv_deploy>` után), ugyanazzal az egy jóváhagyással. A régi mezőt a scriptek nem olvassák: a `frissítés` nélkül a telepítést érintő ciklus nem ismerhető fel.
- **a jelölő (a `6`-os formátum)** — a régi plugin-tartalmat a `frissítés` nem vezeti át: a `Kódelemzés` szakasz és a Sonar-szakasz (a `Sonar mode in cycle` / `in CI` mezőkkel) a keret régi plugin-modelljéé — a validálás ellenőrzései ma plugin-példányok (`/as-project-setup plugins`); ezeket a felhasználóval töröld.
- **a statikus tábla (a `7`-es formátum)** — a `## Statikus és biztonsági ellenőrzések` tábla megszűnt: `python3 <platform-scripts-mappa>/conventions-check.py upgrade` (`--apply` nélkül) mutatja a tervét — a tábla minden sorából egy `command` példány az `implement_check` ponton (`.alespec-plugins/<NN>-<név>/config.json`, a sor neve és szó szerinti parancsa, a `{round}` helyőrző `{out_dir}`-re írva, a `priority` a sorok sorrendjében), a szakasz törlése (kimondottan üres táblánál csak ez), a jelölő a mai formátumra —, és a jóváhagyás után az `--apply` végzi; utána a kiírt példányokra a `plugin-run.py --check <példány>` (ha a `command` kódja hiányzik, a `check` utasítását adod tovább). Egy `plugin:` sorból nem lesz példány (a script figyelmeztet): az a régi plugin-modell maradéka. A régi szakaszt a keret nem olvassa tovább.
- **a teszt-leltár prefixei (a `8`-as formátum)** — a `## <sec:cv_test_execution>` szakasz `### Tesztfájl-helyek` táblájába új `Prefix` oszlop: a teszt-leltár azonosítójának kategória-része (`TI-<PREFIX>-NNNN`). Ugyanaz a `conventions-check.py upgrade` mutatja kategóriánként a javasolt prefixet (egyszavas név → a kezdőbetű, `unit` → `U`; többszavas → a név nagybetűvel, `e2e-dev` → `E2E-DEV`; ütközés nélkül; a minta nélküli kategória csak kézi tesztnél, `manual` → `M`) — a táblában soronként egy sor, a felhasználó jóváhagyja vagy másikat választ (azt az `--apply` után a cellában írod át; nagybetű, számjegy, kötőjel, egyedi). Ha a régi, egyfájlos `docs-generated/test-description.md` megvan, a terv egy átalakítás-tételt is hoz: az `--apply` után `python3 <platform-scripts-mappa>/test-inventory-check.py --migrate` bontja kategória-mappákra az új azonosítókkal (a régi → új párokkal egy nyitott ciklus `plan.md`-jének és `manual-test-plan.md`-jének hivatkozásait javítod). Ha van visszatérő kézi teszt, a `manual` sort (`—` minta, `M` prefix) is felajánlod.
A jóváhagyás után a fájl elejére kerül a jelölő (`**<field:f_conventions_format>:** 8`, a sablon szerinti helyén, a magyarázó sorával), és a próbák **csak a megváltozott sorokra** futnak (a deploy-szakasznál `run-tests.py --deploy-state --allow-undecided`). A commit és a visszaintegrálás a lenti „A git-lépések” szerint. A záró üzenet a nyitott (`undecided`) sorokat a pótlás parancsával sorolja, és megmondja, melyik fázis indítható újra (amelyik a régi formátum miatt megállt).

- **A git-lépések:** a „Git-előkészítés” szerint (`setup-branch.py`): egy futó ciklus ágán a változás kérdés nélkül a ciklus része (a ciklus ágán commitolsz, a `conventions-change` szabálya szerint); a fő ágon új beállítás-ág nyílik.
- **A lezárás:** az újra beállított szakasz minőségellenőrzési pontjai (lent) ugyanúgy kötelezők, mint az első futáskor; a többi szakasz pontjait nem futtatod újra — **kivéve a 9.d pontot** (a kötött mezők), amely mindig a teljes fájlra fut.
- **A régi alak (a `frissítés` ágon is):** ha a projekt a keret régi beállítás-alakját hordozza (a régi `secrets/` mappa), ez az út vezeti át: a titokfájlok a `.alespec-secrets/`-be — minden lépés a felhasználó jóváhagyásával, a titkok tartalmának olvasása nélkül.

### A jóváhagyásra váró javaslat — a lemezen

Minden jóváhagyásra váró táblát — a javasolt értékes táblát, a szakasz-újrafuttatás javaslatát és a `frissítés` tábláját — a megjelenítéssel együtt **a lemezre is kiírsz**, a gitignore-olt `.alespec-requests/conventions-pending.md` fájlba: a fejlécében a dátum (`**Dátum:**`), a mód (`**Mód:**` — `frissítés` · `javasolt értékek` · `szakasz: <név>`), a keret verziója (`**Keret-verzió:**`, a `python3 <platform-scripts-mappa>/alespec-version.py` sora) és a `conventions.md` `sha256`-a a tábla írásakor (`**conventions.md sha256:**`, `python3 -c "import hashlib; print(hashlib.sha256(open('conventions.md','rb').read()).hexdigest())"`), alatta a tábla, és a tábla alatt — a beszélgetésben is — ez a sor: **NEM ALKALMAZVA** — a jóváhagyásodig a `conventions.md` nem változik; a javaslat ebben a fájlban megmarad. Így egy közbeiktatott másik parancs vagy egy új munkamenet sem veszíti el: a fázisok belépője jelzi, hogy egy javaslat jóváhagyásra vár. **Induláskor**, ha a fájl létezik: ha a keret-verzió és a `sha256` egyezik a fájlban rögzítettel, nem számolsz újra — a táblát mutatod, és a jóváhagyást kéred; ha eltér, újraszámolod, és kimondod, miért (a keret vagy a `conventions.md` azóta változott). **A jóváhagyás és az írás után** a fájlt törlöd, a commit előtt.

## Folytatás megszakított futás után

Ha a 00 fázis félbeszakadt és új sessionban folytatódik:

```
0. Létezik `.alespec-requests/conventions-pending.md`?
   → Egy javaslat jóváhagyásra vár: a „A jóváhagyásra váró javaslat — a lemezen” szerint folytasd.

0.b A conventions.md-ben `Setup state: plugins-only` áll?
   → Csak a pluginok vannak beállítva: „A második futás — folytatás a `plugins-only` állapotból” szerint folytasd.

1. Létezik már conventions.md?
   → Olvasd be, és nézd meg, mely szekciók kitöltöttek.
   → Folytasd az első hiányos/üres szekciótól — ne kezdd elölről.

2. A conventions.md létezik, de hiányos (üres szekciók, kitöltetlen Merge
   stratégia, lefuttatlan access validáció)?
   → A conventions.md NEM tekinthető késznek, amíg minden szekció kitöltött
     ÉS a merge access validáció sikeres. Folytasd a hiányzó részekkel.

3. Nincs conventions.md?
   → Kezdd a "Feladatod" szerint.
```

---

## Lezárás

> **A `conventions.md` „kész" jelölése a léte `Setup state` mező nélkül.** A `Setup state: plugins-only` mezős fájl egy üres projekt félkész fájlja (csak a pluginok sorai, „Üres projekt”): minden fázis belépője megáll rajta. Ezért a teljes fájl csak akkor jöhet létre véglegesen (commitba kerülve), ha minden szekció kitöltött és a minőségellenőrzés átment — és a mező törölve. A 01–08 fázisok ezután csak létezés-ellenőrzést végeznek (és a belépőjük a mező ellenőrzését).

### Minőségellenőrzés — lezárás előtt

Mielőtt lezárod, ellenőrizd:
0. **Eltűnt a `Setup state` mező?** — egy `plugins-only` indulás után a `**Setup state:** plugins-only` sor és az alatta álló mondat törölve (amíg áll, minden fázis megáll).
1. Minden szekció kitöltött (nincs üresen hagyott pre-fill placeholder)? A nem-mag szakasz lehet kimondottan `undecided` — ha a felhasználó a táblában ezt mondta rá; a mag (git, tech stack, teszt-stack, teszt-futtatás, statikus ellenőrzések) nem.
2. A Teszt keretrendszer a fejlesztővel egyeztetett (nem csak a default maradt megerősítés nélkül)?
2.a/b **Ki van töltve az `**<field:f_artifact_path_base>:**` mező (TR5/b)?** — új projektben `kör-mappa`. Enélkül a `07-validate` TR3 kapuja `exit 2`-vel megáll. (`undecided` teszt-riportnál a sor kimarad.)
2.a **A `## <sec:cv_test_reporting>` szekció valós adatokkal kitöltött (TR3)?** — a táblázatban tényleges riport-generáló parancsok és artefaktum-nevek állnak, **vagy** a `**<field:f_report_required>:**` mező `nem` + indoklás, **vagy** a felhasználó a táblában `undecided`-et mondott rá (akkor a szakasz egyetlen sora `undecided`). Sablon-placeholder (`<parancs>`, `<a választott futtató>`) nem maradhat benne: a `07-validate` kapuja ezt a táblát olvassa, és placeholder mellett minden ciklus bukna.
2.c **A `## <sec:cv_test_execution>` szekció kitöltött (KT1)?** — van kategória-szótár a `**<field:f_test_categories>:**` mezőben, a projekt-szintű futtatási tábla minden kategóriájához valós parancs tartozik, a projekt-szintű tábla cellái futtathatók (`run-tests.py --table-source conventions --lint` → `exit 0`: az `Előfeltétel`, a `Parancs` és a `Takarítás` cellában csak parancs áll, a magyarázat a táblán kívül), és a `### Tesztfájl-helyek` tábla minden kategóriához glob-ot (vagy explicit `—`-t) ad. Enélkül a `/as-run-tests` nem tud futtatni, a `08` teszt-leltár kapuja (`test-inventory-check.py`) pedig nem tud felderíteni.
3. A Merge stratégia kitöltött, és az access validáció **sikeresen lefutott** (vagy a fejlesztő explicit lokális merge-et választott)?
4. A portok és az env változók a projekt valóságát tükrözik?
4.a **A gyors ellenőrzések rendben?** — a felhasználó által megnevezett gyors ellenőrzések mind `command` példányok az `implement_check` ponton (valós paranccsal, placeholder nélkül), vagy a felhasználó kimondta, hogy nincs ilyen; a `conventions.md`-ben nincs `## Statikus és biztonsági ellenőrzések` szakasz (a régi alak — a `frissítés` vezeti át).
4.b **A plugin-példányok rendben?** — `python3 <platform-scripts-mappa>/plugin_loader.py list` hibás sor (`✗`) nélkül, és minden bekapcsolt `command` példányra `python3 <platform-scripts-mappa>/plugin-run.py --check <példány>` → `exit 0`. `exit 2` → pótold a kiírt hiányt (`/as-project-setup <példány>`), mielőtt lezárod.
4.c **A `## <sec:cv_architecture>` szekció kitöltött?** — vagy rétegtábla valós rétegnevekkel (placeholder sor nélkül) és / vagy feldolgozási modell, vagy a kimondott `<status:arch_none>` (ha még nem adja meg: indokkal) — `undecided` nem lehet (a ciklusok előfeltétele).
4.d **A ciklusok előfeltétele teljes?** — a `## <sec:cv_references>` a begyűjtött dokumentumokat sorolja, `undecided` nélkül, és **az LLD sora valós mutató** (útvonal vagy URL — nem üres, nem „nincs”); a `specs/test-conventions.md` létezik (a kitöltött `## 0. Koordináták` blokkal, vagy a „még nincs megadva” nyilatkozattal). Próba: `python3 <platform-scripts-mappa>/main-ahead-check.py --skill as-add-cycles` → `exit 0`.
6. **A `## <sec:cv_git_conventions>` VCS-flagje beállítva (BD11):** vagy git, vagy explicit „NINCS verziókezelő …"?
7. **VCS mellett: a Branch-elnevezési mező sablon-alakú (BD8)?** — backtickben, `cycle-NN` helyőrzővel (alapból `feature/cycle-NN-<name>`; `<jira>` csak akkor, ha a szervezet kéri).
8. **Ha a felhasználó API design guideline-t / nagy szabályzatot jelölt (BD9/BD10):** a `## <sec:cv_references>`-ban ott a pointer, és nagy doksinál az `as-researcher`-rel készített tömör szabály-checklist? Ha a sor `undecided`, a szakasz egyetlen sora `undecided`.

9. **A `## <sec:cv_review_and_merge>` szekció kitöltött és ellentmondásmentes (RM8)?** A felhasználó által `undecided`-nek mondott mező értéke `undecided` — ez nem ellentmondás, a fázis, amelynek kell, megáll rajta. Az alábbi kombinációkat **a beírás pillanatában utasítsd vissza** — konfigurációs hibát itt olcsóbb elkapni, mint minden ciklus végén:
   - `SDD mode: centralized` + `PR submission: no` → **elutasítva** (a központosított út definíció szerint PR-triggerelt);
   - **`SDD mode: centralized`, de a projekt gyökerében nincs `.ci/` mappa → STOP.** A keret nem központosított módban lett telepítve, tehát a CI-nek nincs mit hívnia. Kérd a telepítő újrafuttatását: `./install.sh --platform <p> --path . --force --sdd-mode centralized --ci-agent <claude-code|cursor|copilot|antigravity|command|none>` (`none`: szabály alapú zárás, a keret nem fut a CI-ben). Fordítva (`SDD mode: isolated` + **létező** `.ci/`) csak **figyelmeztetés**: a CI-belépő ott van, de a folyamat nem használja. Ez a kereszt-ellenőrzés azért kell, mert a CI-ágens **build-time** dől el, az `SDD mode` viszont a `conventions.md`-ben él — a kettő külön helyen lakik, tehát el tud csúszni.
   - **`SDD mode: centralized`, de a `<field:f_provider>` nem `GitHub` és nem `GitLab` → STOP.** A központosított út csak PR-es, CI-támogatott szolgáltatóval él (a CI-scriptek a pipát és a PR-kommentet GitHubon és GitLabon tudják kitenni). Kérd a telepítő újrafuttatását a helyes szolgáltatóval: `./install.sh --platform <p> --path . --force --sdd-mode centralized --ci-agent <név> --git-provider <github|gitlab>` — vagy az izolált ciklusvéget.

   **No-VCS projektben (BD11) az egész szekció `n/a`**: a `08-doc-sync` után az `as-merge-deploy-test` `n/a` ága zárja a ciklust (verzió-léptetés, roadmap `✅`, záró üzenet); az `as-create-pr` és az `as-merge` nem fut.
9.b **A `## <sec:cv_deploy>` szekció ellentmondásmentes?** Ha a **<field:f_deploy_command>** valós parancs, a **<field:f_deploy_health_check>**, a **<field:f_deploy_rollout_timeout>** és a **<field:f_deploy_rollback_command>** is kitöltött (a visszaállító parancs nélkül **utasítsd vissza**); ha a parancs `—`, a többi mező is `—`, és a **<field:f_report_phases>** nem sorolja fel a `dev-test`-et. A **<field:f_deploy_state>** mező az öt állapot egyike (`undecided` · `not-needed — <indok>` · `needed` · `planned` · `ready`), és a szakasz gépi ellenőrzése zöld: `python3 <platform-scripts-mappa>/run-tests.py --deploy-state --allow-undecided --conventions conventions.md` → `exit 0` (`ready` csak valós paranccsal, health-checkkel és visszaállító paranccsal; a többi állapot parancs nélkül). **Ne írj működő parancsot egy még nem létező telepítőre:** ha a telepítőt egy ciklus csak ezután építi meg, az állapot `needed` vagy `planned`. `ready` állapotnál a `--deploy-state` azt is nézi, hogy a tárolót nevező címke mellett a **<field:f_deploy_registry>** ki van-e töltve, és hogy a **<field:f_package_smoke>** kivétele (`none — …`) indokolt-e; a `package-smoke` sor vagy a kimondott kivétel megvan-e (a kategória a szótárban), és a **<field:f_deploy_diagnostics>** kérdése elhangzott-e. A próba-deploy felajánlva (siker esetén a `.alespec-env/deploy.env` a commitban). A **<field:f_trial_deploy_status>** és a **<field:f_trial_deploy_mode>** kitöltött, a `## <sec:cv_deploy_conditions>` táblájában `ready` deploy vagy `ready` próba-telepítés mellett legalább egy `files` sor áll, a két mező kitöltött (`yes` mellett az útvonal is), és a tábla sorai tiszták (a `--deploy-state` és a `conventions-check.py values` a hiányt a szakasz és a mező nevével jelzi); `ready` próba-telepítésnél a hook kitöltött (a `--deploy-state` kiírja; a váz-hook mellett `exit 2`), és a próba-futás lefutott; `not-needed` csak indokkal.
9.c **A `## <sec:cv_tls>` szekció kitöltött?** — a **<field:f_https_everywhere>** `igen`, vagy `nem — <indok>`, vagy `undecided` (a `run-tests.py --deploy-state` az indok nélküli `nem`-et `exit 2`-vel jelzi), és a **<field:f_local_tls>** megnevezi a helyi tanúsítványok forrását.
9.d **A kötött értékű mezők tiszták?** — `python3 <platform-scripts-mappa>/conventions-check.py values` → `exit 0`. **Mindig a teljes fájlra fut** — az első futáskor, a szakasz-újrafuttatáskor és a `frissítés` ágon is —, mert egy régi, farkos érték bármelyik szakaszban megállítja a fázisok belépőjét. `exit 1`-nél a kiírt javasolt értéket egy jóváhagyással a mező helyére írod, a farkot a mező alatti külön, behúzott sorba (`  _<megjegyzés>_`); javaslat nélkül a megengedett értékek közül kérdezel.
10. **Ki lett próbálva a CI ágens?** (Az `undecided` sorra nem fut próba. Szabály alapú zárásnál — a `.ci/`-ben csak a `README.md`, `CI_AGENT="none"` — nincs ágens és nincs `ci-run-skill.sh`: a próba kimarad, egy sorral.) Ugyanaz a szabály, mint a merge-szolgáltató access-énél: egy nem-interaktív futtatás, ami először éles PR-en derül ki, hogy nem megy, a legrosszabb helyen bukik el.

    <!-- INCLUDE:shared/python-cmd.md -->

    ```bash
    # csak `SDD mode: centralized` esetén — a BEDRÓTOZOTT CI-ágens kipróbálása
    bash .ci/ci-run-skill.sh --selftest
    ```

    Ha a selftest hibát ad (hiányzó CLI, lejárt kapcsoló, hiányzó env var), **ne zárd le a `conventions.md`-t** — vagy javítsátok, vagy a felhasználó másik ágenst / `command` ágat választ. A hiányzó env var **beszédes hiba**, nem néma átlépés.
11. **Létezik a `VERSION`, semver-alakú, és a <field:f_version_sync_command> kitöltött (vagy `—`)? — vagy a verziózás sora `undecided` (akkor nincs `VERSION`, a mező `undecided`).** Ha van parancs, **futtasd le egyszer a mostani verzióval** (a `{version}` helyére a `VERSION` értéke): sikeresen kell lefutnia, és a natív fájl verziójának nem szabad változnia — így egyszerre derül ki, hogy a parancs működik, és hogy a kezdőérték egyezik a natív verzióval. Ha a natív fájl megváltozott, a kezdőérték rossz: kérdezz vissza.

Ha bármelyikre nem, egészítsd ki, mielőtt lezárod.

### Commit, visszaintegrálás és jelzés

<!-- INCLUDE:shared/commit-no-ask.md#commit-rule -->

Ha a minőségellenőrzés átment:

1. **Commit (csak VCS esetén) — azon az ágon, amelyet a `setup-branch.py` adott** (a beállítás ága vagy a ciklus ága, BD12):
   ```bash
   # gyakorló telepítésben a figyelmeztetés a fájlok elejére (máskor nem ír semmit)
   python3 <platform-scripts-mappa>/training_banner.py conventions.md specs/test-conventions.md
   git add conventions.md VERSION .alespec-hooks/ specs/test-conventions.md && git commit -m "cycle-NN: 00-project-setup"
   ```
   _(Egy `plugins-only` indulás után a források nyoma ugyanebbe a commitba kerül: `git add specs/project-setup/`, ha létezik.)_
   _(A 00 fázis nem ciklusspecifikus; a `cycle-NN:` prefix az első ciklusra utal — pl. `cycle-01: 00-project-setup`.)_
2. **Visszaintegrálás `main`-be (csak VCS esetén, BD7/BD12):**
   - **ciklus ágán:** nincs — a változás a ciklus része, a ciklus PR-jével (vagy beolvasztásával) kerül a fő ágra;
   - **a beállítás ágán, PR-es projektben** (`## <sec:cv_review_and_merge>` `PR submission: yes`): **itt nem pusholsz, nem nyitsz PR-t és nem olvasztasz be** — a záró üzenet az `/as-create-pr` parancsot adja, az nyitja meg a beállítás PR-jét; a beolvasztás után az `/as-finish-pr` zár;
   - **a beállítás ágán, PR nélkül:** **közvetlen merge** `main`-be a `## <sec:cv_merge_strategy>` merge-típusa szerint (BQ7). Destruktív lépés (merge/branch-törlés) előtt kérj felhasználói megerősítést.
3. **No-VCS ág (BD11):** ha a `conventions.md` szerint nincs verziókezelő, az 1–2. lépés kimarad — a `conventions.md` fájl puszta léte a „kész" jelölés, branch/commit/merge nélkül.
4. Ha a **<field:f_deploy_state>** vagy a **<field:f_trial_deploy_status>** `undecided`, `needed` vagy `planned`, vagy a **<field:f_dev_deploy_validate>** `undecided`, a záró üzenet egy mondatban kimondja, hogy ez nyitott (a telepítés hibája addig csak a ciklus végén vagy a merge után derül ki), és hogy a pótlása `/as-project-setup deploy`.
4.b **A nyitott (`undecided`) sorok:** a záró üzenet mindegyiket felsorolja, a mezővel és a pótlás pontos parancsával — `/as-project-setup <szakasz>`, ahol a szakasz: `architecture` · `test-report` · `review-and-merge` · `deploy` · `https` · `issue-report` · `versioning` · `references` —, és egy mondatban kimondja, hogy az a fázis, amelynek a mező kell, megáll rajta, amíg nincs eldöntve.
5. Jelezd a felhasználónak:

<!-- INCLUDE:lang/00-project-setup.md#zaro-uzenet -->