# Installáció

← [Vissza a főoldalra](../../README-HU.md) · [Oldalindex](README.md)

Az AleSpec keretrendszer beállítása a célprojektben rendkívül egyszerű és automatizált a mellékelt telepítő script segítségével.

A frissítés, az eltávolítás és a megállások teendői: [Frissítés, eltávolítás, hibaelhárítás](upgrade.md).

## Előfeltételek

- **Python 3.9 vagy újabb** (a részletek a 2. lépésnél);
- **git** (verziókezelés nélküli projekt is lehet, de akkor nincs ág és commit);
- **bash 3.2+** (Linux, macOS) vagy **PowerShell 5.1+** (Windows) a telepítőhöz;
- a választott platform **hitelesített CLI-je vagy IDE-je**: Claude Code (`claude`), Codex CLI (`codex`), Google Antigravity CLI (`agy`), Cursor Agent CLI (`cursor-agent`) vagy GitHub Copilot (`copilot`).

## Telepítés lépései:
1. Nyiss meg egy terminált az `alespec` repository gyökerében.
2. Futtasd a telepítő scriptet:
   * **Linux/macOS:**
     ```bash
     ./install.sh
     ```
   * **Windows (PowerShell):**
     ```powershell
     .\install.ps1
     ```
   * **Előfeltétel: Python 3.9 vagy újabb.** A telepítő nem csak azt nézi, hogy van-e Python-parancs, hanem le is futtatja, és ellenőrzi a verzióját. Az `install.sh` a `python3`-at vizsgálja: ha nincs, „Python was not found on the system!”, ha nem futtatható vagy 3.9-nél régebbi, „Python is too old or cannot be run” hibával áll meg. Az `install.ps1` Windowson a `py -3`, `python`, `python3` sorrendben (más rendszeren `python3`, `python`, `py -3`) próbálja a parancsokat, és az első legalább 3.9-es verziót választja; ha egyik sem jó, a hibaüzenet megnevezi a minimális verziót és a kipróbált parancsokat. (Windowson a `python3` gyakran csak a Microsoft Store-ra mutató helykitöltő, ezért kerül a sor végére.)
   * **A kiválasztott parancs bekerül a telepített fájlokba.** A telepített skillekben és ágensekben a keret szkriptjeinek hívása (`python3 <szkript-mappa>/…`) a választott paranccsal települ, például `py -3 .claude/scripts/…`; a keret forrása nem változik. Ha a gépen később más Python lesz, a skillek közös megjegyzése szerint az ágens `python3`-mal, `python`-nal, majd `py -3`-mal próbálkozik — tartósan a telepítő újrafuttatása javítja.
   * **Régi Windows-kódlap.** A szkriptek UTF-8-ra állítják a kimenetüket, ha a konzol nem UTF-8-as, így egy régi kódlap (például cp1252) mellett sem állnak le `UnicodeEncodeError`-ral.
3. A script interaktív módon üdvözöl, és bekéri a célprojekted gyökérmappáját.
   * *Tipp:* Az útvonal beírása közben a **Tab** billentyűvel automatikusan kiegészítheted a mappaneveket, míg a **Tab kétszeri megnyomásával** kilistázhatod az aktuális könyvtár tartalmát.
   * **Újratelepítéskor a legutóbbi célmappa automatikusan fel van kínálva** — a script kiírja, és üres Enterre elfogadja (Linuxon, macOS-en és Windowson egyformán). A telepítő ehhez a repo gyökerében lévő **`history`** fájlt használja (`LAST_PROJECT_PATH`, `LAST_PLATFORM`, `LAST_INSTALL`). A fájlt csak az itt, interaktívan megadott célmappa írja; a `--path`-os futás (scriptek, CI) nem írja felül. A fájl gépfüggő, ezért a `.gitignore` kizárja; ha a benne tárolt mappa időközben megszűnt, a script jelzi és újat kér.
4. Válaszd ki az általad használt AI agent platformot (1–7). Ha a célmappában egy platform már telepítve van, a sora mellett narancssárgán `Already installed (<verzió>)` áll (a platform `alespec-install.json`-jából). Az Antigravitynek két sora van: `1) Google Antigravity CLI (agy 1.2.11 or newer)` és `2) Google Antigravity CLI — legacy, before agy 1.2.11 (deprecated)`. Ha az `agy` elérhető a `PATH`-on, a telepítő kiírja a verzióját, és a hozzá illő sort „(recommended)” jelöléssel látja el. A régi sor választásakor figyelmeztet (az `agent.json`-t az újabb CLI nem tölti be, a subagentek nem lesznek hívhatók), és megerősítést kér (`[y/N]`); nemre visszatér a menübe.
5. Válaszd ki a **két nyelvet** — lásd a *Nyelvi beállítások* szekciót lentebb. Mindkettőnél van alapértelmezés, Enterrel elfogadható:
   * **Promptok nyelve** (amit az ágens *olvas*): `1) English [default]` / `2) Hungarian`; alatta szürkén, sorszám nélkül a tervezett nyelvek (német, spanyol, lengyel — *coming soon*), ezek még nem választhatók
   * **Projekt nyelve** (amit az ágens *ír*): `1) English [default]` / `2) Hungarian`; alatta szürkén, sorszám nélkül a tervezett nyelvek (német, spanyol, lengyel — *coming soon*), ezek még nem választhatók
6. Válaszd ki, **hol áll a git-repó** (ide mennek a PR-ek, a CI-pipa és a PR-kommentek): `1) GitHub` · `2) GitLab` · `3) Bitbucket Cloud` · `4) Bitbucket Server` · `5) Local (no PR)` — ha a célmappa git-tároló, a telepítő az `origin` (ennek hiányában az első) remote URL-jéből felismeri a szolgáltatót, és a sor mellé narancssárgán `DETECTED`-et ír (remote nélküli tárolónál a `Local` sort jelöli); ilyenkor az Enter ezt választja (`Enter: [default: GitHub — detected]`, a korábbi telepítés értéke előtt), egy másik szám felülírja; a `6) Azure DevOps` szürke, még nem választható (a telepítő kiírja, hogy nincs kész, és újra kérdez — a korábbi válaszok megmaradnak). **Enterre** a szolgáltató most nem dől el, a `/as-project-setup` kérdezi meg; ha egy korábbi telepítés már rögzítette, az Enter azt tartja meg (a menü megnevezi: `[default: keep gitlab]`). Utána a ciklusvég üzemmódja következik (lent); Bitbucket és `Local` mellett a központosított sor szürke.
7. A záró összefoglaló végén narancssárga figyelmeztetés: **`RESTART EVERY AGENT in the target project.`** — a már futó ágens-munkamenetek (CLI és IDE-chat) a skilleket és az ágenseket csak induláskor töltik be: zárd be őket, és indítsd újra a célprojektben (újratelepítés után is).

**Nem interaktív (scriptelt) telepítés.** Ha **egyetlen** flaget sem adsz meg, a fenti interaktív út fut változatlanul. Flagekkel viszont automatizálható:

```bash
./install.sh --platform claude --prompt-lang en --project-lang hu --path ~/projekt
```

| Flag (`install.sh`) | PowerShell | Érték | Alapértelmezés |
|---|---|---|---|
| `--platform` | `-Platform` | `claude` \| `codex` \| `antigravity` \| `antigravity-legacy` (deprecated, csak `--force` mellett) \| `cursor` \| `copilot` | — (kérdezi) |
| `--prompt-lang` | `-PromptLang` | `hu` \| `en` | `en` |
| `--project-lang` | `-ProjectLang` | `en` \| `hu` | `en` |
| `--path` | `-Path` | a célprojekt könyvtára | — (kérdezi) |
| `--force` | `-Force` | ütközésnél felülír; az eltérő Copilot-modellt is (a korábban tudatosan megtartottat nem) | — |
| `--on-copilot-settings` | `-OnCopilotSettings` | a `.github/copilot/settings.json` eltérő `model` / `effortLevel` kulcsa: `overwrite` — a keret értéke (a korábban megtartottat is), `keep` — a projekt értéke marad, tartósan; erősebb a `--force`-nál | `overwrite` · `keep` |
| `--sdd-mode` | `-SddMode` | `isolated` \| `centralized` | `isolated` |
| `--ci-agent` | `-CiAgent` | `claude-code` \| `cursor` \| `copilot` \| `antigravity` \| `command` | — (kérdezi, ha `centralized`) |
| `--ci-agent-command` | `-CiAgentCommand` | a `command` ág sablonja, `{prompt}` helyőrzővel (egyetlen, shell-idézett szóként oldódik, ezért nem kell köré idézőjel) | — |
| `--git-provider` | `-GitProvider` | `github` \| `gitlab` \| `bitbucket-cloud` \| `bitbucket-server` \| `local` — hol áll a repó; `azure` még nincs kész (hiba, `exit 2`); `--sdd-mode centralized` mellett csak `github` vagy `gitlab` | — (interaktívan kérdezi; Enterre és nem interaktív futásban a korábbi telepítés értéke marad, ha nincs ilyen, nincs érték, és a `/as-project-setup` kérdez; a „nincs döntés” állapot csak az eltávolítással áll vissza) |
| `--ci-agent-permissions` | `-CiAgentPermissions` | `rules` \| `skip` — csak `--ci-agent antigravity` mellett: `rules` = a futtató `settings.json`-jába összefésült szabálylista (a projekt parancsai az `AS_CI_ALLOWED_COMMANDS` env varból), `skip` = `--dangerously-skip-permissions` (csak eldobható, izolált futtatón — ott ez az ajánlás, mert a `rules` mód egy listán kívüli parancson megáll; a telepítő figyelmeztet) | `rules` |
| `--docs-base-url` | `-DocsBaseUrl` | a záró üzenetek dokumentáció-linkjének alapja (környezeti változóval is: `ALESPEC_DOCS_BASE_URL`) | `https://github.com/berkiadamalerant` |
| `--docs-url-template` | `-DocsUrlTemplate` | a teljes link-sablon `{ref}`, `{lang}`, `{page}`, `{anchor}` helyőrzőkkel — felülírja az alapból képzett GitHub-alakot (más helyőrző telepítési hiba) | — |
| `--training-mode` | `-TrainingMode` | gyakorló mód, érték nélkül: a `05-analyze`, a `07-validate` és a `validate-quick-flow` rövid változata települ (lásd [Gyakorló mód](#gyakorló-mód---training-mode)); csak `--sdd-mode isolated` mellett | — (ki; kapcsoló nélküli újratelepítéskor a teljes változat jön vissza) |
| `--help` | `-Help` | súgó | — |

**Dokumentáció-link a záró üzenetekben.** Ahol egy fázis vagy segédparancs a következő lépést ajánlja (a záró üzenetek, a megállás folytató üzenetei), a kimásolható parancs **előtt** egy sor a felajánlott lépés leírására mutat (a záró üzenet sorrendje: a commit sora → a link → a `/clear` → a parancs; a farkat a `phase-close.py` írja, a linkeket a telepítő által generált `phase-close-links.json` táblából, amely ugyanezzel a feloldóval készül): `<alap>/ale-spec/blob/<ref>/docs/<projekt-nyelv>/<oldal>.md#<horgony>`. A `<ref>` a telepített verzió: a forrás címkéje, ha címkézett commitról telepítettél, különben a commit SHA-ja, git nélkül `main` — így a link ahhoz a dokumentációhoz vezet, amely a telepített skillekhez tartozik. A telepítő az összefoglalóban kiírja a feloldott alakot. GitLab (`/-/blob/`), Bitbucket (`/src/`) vagy céges tükör esetén a `--docs-url-template` adja a teljes alakot. Privát repónál a link csak annak nyílik meg, akinek hozzáférése van.

Részlegesen megadott flagek esetén a megadottakat használja, a többit interaktívan kérdezi. **Ütközésnél `--force` nélkül a nem interaktív mód MEGÁLL** — nem ír felül csendben. Az eltérő Copilot-modell kivétel: nem interaktívan `--force` nélkül a telepítő **nem áll meg**, hanem megtartja a projekt értékét, és figyelmeztet (jelöletlenül — a következő `--force` a keret értékére állítja).

### A ciklusvég üzemmódja és a CI-ágens

A `--sdd-mode` dönti el, hogyan zárul egy ciklus: **izoláltan** (minden a fejlesztő gépén fut) vagy **központosítottan** (a PR feladása után a kódreview és a validálás a CI/CD-n, a zöld pipáig — a PR-t az ember olvasztja be). Központosított válasz esetén a telepítő létrehozza a projekt gyökerében a **`.ci/` mappát** a CI-belépőkkel, és a `--ci-agent` értékét **bedrótozza** beléjük. A választás a `conventions.md` `SDD mode` mezőjét is adja: a `/as-project-setup` nem kérdezi, hanem a `.ci/` mappából írja (van → `centralized`, nincs → `isolated`). Más üzemmódhoz újratelepítés kell, a másik `--sdd-mode`-dal.

**A git-szolgáltató is a telepítéskor dől el** (`--git-provider`, interaktívan a menü 6. lépése): a telepítő a nyilvántartásba (`git_provider`, lent) és központosított úton a `.ci/` belépőkbe (`CI_PROVIDER`) írja, a `/as-project-setup` innen veszi át a `conventions.md` `Szolgáltató` mezőjébe, és nem kérdezi újra (más szolgáltatóhoz újratelepítés kell a másik `--git-provider`-rel). A központosított út csak PR-es, CI-támogatott szolgáltatóval él: `--sdd-mode centralized` mellett a szolgáltató csak `github` vagy `gitlab` lehet — `bitbucket-*` vagy `local` mellett a telepítő megáll („Centralized SDD needs GitHub or GitLab …”, `exit 2`), egy korábbi telepítésből örökölt értéknél is. Szolgáltató nélkül a központosított telepítés a megszokott módon működik: a CI-scriptek a futtatóból ismerik fel a szolgáltatót.

```bash
./install.sh --platform claude --path . --force \
             --sdd-mode centralized --ci-agent claude-code --git-provider gitlab
```

A `.ci/` **keret-tulajdon** (újratelepítéskor felülíródik), a mindkét üzemmódban létrejövő **`.alespec-hooks/`** viszont a **projekté** (a telepítő csak a hiányzó `sandbox.sh` vázat hozza létre, meglévőt soha nem ír felül — lásd lent), a CI-ágens pedig **build-time dől el**, mint a két nyelv — a `conventions.md`-ben nincs `CI agent` mező. A fő ágens modelljét és effortját minden CI-ágon a `models.json` `<platform>.ci_agent` bejegyzése adja (`claude`, `copilot`, `cursor`, `antigravity` — a `command` ágnak nincs), a telepítő a `.ci/ci-run-skill.sh`-ba égeti; változtatás után újratelepítés kell ([Modell-választás](model-selection.md)). Az `antigravity` CI-ágens az `agy` CLI (`agy -p`, 1.2.11+); az engedély-módját a `--ci-agent-permissions` adja — a részletek: [CICD](centralized-ci.md).

**A működés részletei — a lánc, a `.ci/` belépők, a szolgáltatói beállítások, a titkok és a hibakeresés:** [CICD](centralized-ci.md).

### Gyakorló mód (`--training-mode`)

Oktatáshoz, gyakorláshoz: a `--training-mode` (PowerShellben `-TrainingMode`) kapcsolóval a keret három leghosszabb lépése egy **rövid, percek alatt lefutó** változattal települ — ugyanazzal a skill-névvel és paranccsal, így a ciklus menete nem változik:

| Lépés | Teljes változat | Gyakorló változat |
|---|---|---|
| `/as-analyze` (`05`) | négy párhuzamos elemzés, javító hurok legfeljebb három iterációig, újraelemzéssel | **két** elemzés (az `as-analyzer` mind az öt kategóriára, mellette az `as-analyzer-exec`), egy döntés a javaslatokról, **célfázisonként egy** javító lépés, és ha volt javítás, egy rövid záró ellenőrzés a javított részekre; ami ezután is hibás, az `FAIL` |
| `/as-validate` (`07`) | teljes kör, javító hurok legfeljebb három javítási kísérletig, a tesztek átnézése (`as-test-reviewer`), próba-telepítés és dev deploy | **legfeljebb két kör, egy javítással, körülbelül tíz perc alatt**: egy kör gépi része a `training-round.py` egyetlen hívása (csak gyakorló telepítésben fut); az 1. teljes kör (a terv minden validálási tesztje — a nehezek minden körben, így az utolsó kör eredménye teljes a DoD-kapunak és a Testmo-feltöltésnek —, a `validate_scan` pont és egy rövid kódreview, a DoD-, a tasks- és a riport-kapu), utána egy javítás (csak a `Must fix` tételek, könnyű javítóval és a két kapuval) és egy gyors kör; a 2. kör után a nyitva maradt tételekkel **gyakorló elfogadás** (`training-accept.py`, a záró kapu figyelmeztetésként mutatja), és a ciklus továbbmegy; a tesztek átnézése, a próba-telepítés és a dev deploy kimarad (a riport lépés-táblájában „kihagyva — gyakorló mód”) |
| `/as-validate-quick-flow` | ugyanaz a hurok a quick-flow bemeneteivel | ugyanaz a rövid hurok, a gyakorló elfogadással |

A plugin-pontok ugyanúgy futnak; egy javítható plugin-tételt (például egy Sonar-tételt) az elemzés egyetlen javító lépése, illetve a validálás rövid hurka javít, a gyors körben csak a bukott példány fut újra. A ciklusvég dev-teszt utáni javító köre (`/as-merge` PR nélkül) is ezt a rövid hurkot futtatja.

**Csak gyakorlásra.** A gyakorló telepítés minden ciklus-fájl (`specs/cycle-*/**/*.md`), a `specs/roadmap.md` és a `conventions.md` elejére egy **piros figyelmeztetést** tesz — a GitHub, a GitLab és a VS Code előnézete a `> [!CAUTION]` blokkot pirosan mutatja:

```markdown
> [!CAUTION]
> ❗ **GYAKORLÓ MÓD — ÉLES (PRODUCTION) HASZNÁLATRA TILOS.** Ez a fájl egy `--training-mode`-dal telepített keretben készült: az elemzés és a validálás rövidített: a validálás legfeljebb két kört fut egy javítással, és nyitott tétellel is továbbléphet.
```

A blokkot a fázis-záró commit (`phase-commit.py`) és a ciklusvég commitjai teszik be, a projekt nyelvén, minden fájlba egyszer (egy kitörölt blokk a következő commitnál visszakerül); a generált dokumentáció (`docs-generated/`), a `specs/test-conventions.md`, a kód és a README nem kap jelzést. **A nyom:** az `alespec-install.json`-ban `"training_mode": true`, az `/as-version` sora végén `(training mode)`, a telepítő nyitóképernyőjén és összefoglalójában pirosan `TRAINING MODE — DO NOT USE IN PRODUCTION. …`.

**Csak izolált ciklusvéggel.** A `--training-mode` a `--sdd-mode centralized`-del nem adható meg (`--training-mode only works with --sdd-mode isolated.`, `exit 2`, írás nélkül). A kapcsoló önmagában nem teszi nem-interaktívvá a telepítőt: `./install.sh --training-mode` ugyanúgy bekéri a mappát, a platformot, a két nyelvet és a git-szolgáltatót, csak a ciklusvég kérdése marad el (izolált). A PR-es lezárás ettől még működik: izolált módban a `/as-project-setup` `PR submission: yes` válaszával a ciklusvég PR-t ad fel, amelyet a projekt saját CI-a dolgoz fel (lásd a [gyors kezdés](quick-start.md#telepítés) példáját).

**Vissza a teljes változatra:** telepíts újra a kapcsoló nélkül (`--force`) — a mód nem öröklődik. A telepítő ilyenkor kiírja: `Training mode: OFF — …`; a fájlok elején már álló figyelmeztetések maradnak (azok a fájlok gyakorló módban készültek).

```bash
./install.sh --platform claude --prompt-lang hu --project-lang hu --path ~/gyakorlo-projekt --training-mode
```

### A telepített verzió: `alespec-install.json`

A telepítő a platform saját mappájába (`.claude/`, `.cursor/`, `.codex/`, `.agents/`, `.github/`) egy `alespec-install.json`-t ír, minden telepítéskor újraírva — benne a keret telepített fájljainak listája is (lásd lent): a forrás-repó ága (`branch`, leválasztott HEAD-nél `null`), teljes commitja (`commit`), volt-e commitolatlan változás a forrásban (`dirty`), a verzió (`version`) és hogy kiadás-e (`snapshot`): ha a forrás HEAD-je pontosan egy `v*` kiadás-címkén áll, és nincs commitolatlan változás, a `version` maga a címke (`v1.0.0`), `snapshot: false`; minden más telepítés snapshot (`snapshot: true`), és a `version` a legközelebbi kiadáshoz mért `git describe` alak (`v1.0.0-27-g350e898` — a `v1.0.0` után 27 committal; mellette `base_version` és `commits_since`), elérhető címke nélkül `untagged-<commit>` — git-forrásnál a verzió tehát sosem `null`, a telepítés ideje, a platform és a két nyelv, valamint a dokumentáció-link alapja (`docs_base_url`, `docs_ref`). Git nélküli forrásnál (pl. letöltött zip) `source: "no-git"`, és a `version` a forrás gyökerében álló `VERSION` fájlból jön: a GitHub zip-letöltése és a `git archive` ezt kitölti a `git describe` alakjával (címkén `v1.0.0`, utána `v1.0.0-27-g350e898`); ha a fájl kitöltetlen (pl. kézzel másolt forrás), a `version` `unknown`, és a telepítő ezt kimondja — `null` sosem. A forrás helyi útvonala nem kerül bele. **Platformonként külön fájl**, mert ugyanabban a projektben a különböző ágensek más-más verzióból lehetnek telepítve. A telepítő az összefoglalójában ugyanazt a sort írja ki, amit a `/as-version` (kiadásnál pl. `ale-spec v1.0.0 (main @ d5346ad) — telepítve 2026-10-07, claude, prompt: hu, projekt: hu`; snapshotnál `ale-spec v1.0.0+27 (snapshot, feature-x @ 350e898) — …`). A fájl a platform-mappával együtt commitolódik, így a csapat minden tagja ugyanazt látja.

**A git-szolgáltató** (`git_provider`: `github` · `gitlab` · `bitbucket-cloud` · `bitbucket-server` · `local`, a `project_lang` után) csak akkor áll a fájlban, ha eldőlt — a hiánya azt jelenti, hogy még nincs eldöntve, és a `/as-project-setup` kérdez. Kapcsoló nélküli újratelepítéskor az érték **öröklődik**: a platform saját korábbi nyilvántartásából, ennek híján a projekt többi nyilvántartásából, ha azokban egyetlen érték áll (ellentmondó értékeknél nem örököl, és egy sorban figyelmeztet). Az összefoglaló ilyenkor „(kept from the previous installation)” jelöléssel írja ki. Más értékhez a `--git-provider`-t kell megadni.

**A gyakorló mód** (`training_mode`: `true`) csak gyakorló telepítésben áll a fájlban (lásd [Gyakorló mód](#gyakorló-mód---training-mode)); kapcsoló nélküli újratelepítéskor eltűnik.

### Újratelepítés: a fájllista, a módosított és az ütköző fájlok

**A fájllista.** Az `alespec-install.json` (`"schema": 2`) felsorolja a keret minden fájlját, amelyet a telepítő kiírt — a skilleket, a subagenteket, a scripteket, a telepített plugin-kódokat (`<platform-scripts-mappa>/plugins/<kód>/`), az igény szerint betöltött blokkokat (`<platform-mappa>/alespec-blocks/`), a `.alespec-*` mappák README-jét, centralizált módban a `.ci/` belépőit —, mindegyiket a sha256-jával (`files`), és a forrás címét (`source_url`, a `git remote get-url origin`, a felhasználónév és a jelszó nélkül). Nem kerül bele a projekt fájlja (a `.alespec-hooks/sandbox.sh`, a `.alespec-plugins/` plugin-példányai, a titok- és beállításfájlok) és a közös fájl (`.claude/settings.json`, `.gitignore` — ezekbe a telepítő csak a saját sorait fésüli bele). **Harmadik bánásmód — a `.github/copilot/settings.json`:** a projekt saját fájlja (a `.claude/settings.json`-hoz és a `.gitignore`-hoz hasonlóan a telepítő csak a saját kulcsaihoz nyúl), de a keret két kulcsa (`model`, `effortLevel`) a nyilvántartásban jelölve áll (`copilot_settings`: `framework` — a keret értéke; `project` — a projekt tudatosan megtartotta a sajátját, a beírt értékkel).

**Újratelepítéskor** a telepítő először összeveti a telepítendő fájlokat a projekttel és a projekt minden `alespec-install.json`-jával, és csak utána ír:

* **változatlan keretfájl** (a hash-e egyezik egy nyilvántartáséval): frissül, kérdés nélkül;
* **helyben módosított keretfájl**: a telepítő kiírja a listát, és egyszer kérdez — felülírod mindet, megtartod mindet (a többi fájl frissül), vagy megszakítod. Nem interaktívan `--force` nélkül megáll a listával (`exit 1`), `--force`-szal felülírja őket, és a kimenet felsorolja őket;
* **ütköző fájl** (a keret egyik helyén álló fájl, amelyet nem a keret telepített, pl. a projekt saját `as-reviewer.md`-je): a telepítő kiírja, és csak a kihagyást (a keret többi része települ, a kihagyott fájlokat a kimenet megnevezi) vagy a megszakítást kínálja; nem interaktívan megáll, és **a `--force` sem írja felül**. Ha a platformnak nincs nyilvántartása, de öt vagy több ilyen fájl áll a keret mappáiban, a telepítő nem ütközésnek, hanem régi telepítésnek veszi (lent);
* **a forrásból megszűnt keretfájl**: ha változatlan, törlődik (az üresen maradt mappájával), naplósorral; ha helyben módosítottad, megmarad, és a kimenet „elárvult” jelöléssel figyelmeztet — a keret ezután nem tartja nyilván.
* **eltérő Copilot-modell** (a `.github/copilot/settings.json` `model` / `effortLevel` kulcsa nem a keret értéke): a telepítő kiírja a mostani és a keret értékét, és megkérdezi — felülírás (ajánlott: a költség ezen múlik) vagy megtartás. A megtartás **tartós**: a nyilvántartás `project`-nek jelöli, és a későbbi `--force`-os újratelepítés sem írja felül, csak figyelmeztet; felülírni a kérdésre vagy az `--on-copilot-settings overwrite` kapcsolóval lehet. Nem interaktívan `--force` nélkül megtart, jelöletlenül; `--force`-szal felülír (a régi értéket kiírja), kivéve a `project` kulcsot.

**Régi, fájllista nélküli telepítésnél** a telepítő nem tudja, mit módosítottál, ezért megáll. Két alakja van:

* van nyilvántartás, de nincs benne `"schema": 2` fájllista;
* nincs nyilvántartás (a nyilvántartás előtti telepítés), de a platform keret-mappáiban (ágensek, skillek, scriptek) legalább öt keretfájl áll, amelyet egyik nyilvántartás sem ismer.

A telepítő kiírja a platform keret-mappáit, amelyeket törölnöd kell, és utána újra telepítened — a kimenet a projekt teljes útjával kezdődik (`Project: …`), a mappákat is teljes úttal sorolja; ellenőrizd, hogy a jó projektre mutat —, és figyelmeztet: ha ezekben a mappákban a projekt saját skilljei vagy ágensei is állnak, előbb mentsd ki őket. Copilotnál a régi skillek a `.github/instructions/as-*.instructions.md` fájlokban álltak — ezeket név szerint sorolja, a projekt saját instrukcióit nem. Ha egy keret-mappa egy másik, telepített platformé is (a Codex és az Antigravity közös `.agents/skills/` mappája), nem sorolja törlendőként, csak egy sorban megnevezi. A projekt fájljai (`specs/`, `.alespec-*`) érintetlenek, és a telepítő semmit nem ír. Az `--uninstall` ugyanígy ismeri fel a régi telepítést: nem azt mondja, hogy nincs mit eltávolítani, hanem kiírja ugyanezeket a mappákat.

**Több platform egy projektben.** Egy projektbe több platform is telepíthető (pl. Claude Code után Antigravity, utána Copilot): a második platform első telepítése nem jelez ütközést a közös keretfájlokon (`.alespec-*/README.md`, `.ci/*.sh`), mert ezeket a többi platform nyilvántartása keretfájlként ismeri. A közös keretfájlt mindig az utolsó telepítés írja, és a hash-ét a többi platform nyilvántartásában is frissíti; ha a tartalma ettől megváltozott (pl. más `--ci-agent`, más projekt-nyelv), a kimenet fájlonként egy sorral jelzi.

**Egy projektnek egy git-szolgáltatója van:** a választás a projekt minden platformjának nyilvántartásába beíródik (egy eltérő régi értékről a kimenet egy sorban szól: `<nyilvántartás>: git_provider <régi> → <új>`), a második platform kapcsoló nélkül örököl, és bármelyik platform `--git-provider`-es újratelepítése mindegyiknél átírja. Ha a `.ci/`-t egy másik platform központosított telepítése tartja, egy izolált telepítés írás nélkül megáll (`exit 2`), ha az értéke eltér a `.ci/` bedrótozott szolgáltatójától, vagy `bitbucket-*` / `local` (a központosított út ezeket nem ismeri). A kiút a központosított újratelepítés a `.ci/` mostani ágensével — a hibaüzenet kiírja a parancsot —, illetve a `.ci/`-t tartó platform(ok) izolált újratelepítése vagy eltávolítása (ez a `.ci/`-t megszünteti).

**Eltávolítás.** `./install.sh --uninstall --platform <név> --path <projekt>` (Windowson `.\install.ps1 -Uninstall -Platform <név> -Path <projekt>`): a fájllista szerinti változatlan keretfájlok törlődnek, az üresen maradt keret-mappáikkal együtt, végül az `alespec-install.json`. Marad, és a kimenet felsorolja: a helyben módosított keretfájl, az a keretfájl, amelyet egy másik platform is nyilvántart, és a projekt fájljai (`.alespec-hooks/`, `.alespec-plugins/`, `.alespec-secrets/`, `.alespec-env/`, `.alespec-issues/`, `specs/`, `docs-generated/`). A `.gitignore` és a `.claude/settings.json` keret-sorai (a titkok olvasási tilalma) is maradnak, mert a megmaradó `.alespec-secrets/`-et védik. Interaktívan (`--platform` és `--path` nélkül) a telepítő a lista után egyszer kérdez; nem interaktívan megerősítés nélkül fut. A `.github/copilot/settings.json`-ból csak a `framework` állapotú, a rögzített értéket hordozó kulcsot veszi ki (a megtartott és a kézzel átírt projekt-értéket nem); ha a fájl ettől kiürül, törli. A nyilvántartással a rögzített git-szolgáltató is törlődik: a „még nincs eldöntve” állapot csak a projekt **minden** platformjának eltávolításával áll vissza, mert egy megmaradt platform nyilvántartásából az újratelepítés örököl. Egy rossz érték a helyes `--git-provider`-rel mindig javítható.

### A `.alespec-secrets/` és a `.alespec-env/` mappa, az ágens olvasási tilalma

A telepítő a célprojekt gyökerében létrehoz egy **`.alespec-secrets/`** mappát egy `README.md`-vel (a README csak a változók **neveit** sorolja; érték soha), és a projekt `.gitignore`-jába beírja a `.alespec-secrets/*` és `!.alespec-secrets/README.md` sorokat. A mappa a helyi futtatás titkait tartalmazza (`NÉV=érték` sorok, pl. `local.env`); a keret scriptjei szövegként olvassák be. **Claude Code** esetén a telepítő a `.claude/settings.json` `permissions.deny` listájára felveszi a `Read(./.alespec-secrets/**)` és `Edit(./.alespec-secrets/**)` szabályt (a meglévő beállításokat megőrzi), így az ágens a mappát — a README-t is — nem olvashatja. **Más platformon** (Cursor, Copilot, Codex, Antigravity) ilyen szabályt a telepítő nem tud beírni: a README leírja, hogy a `.alespec-secrets/` útvonalat a platform saját beállításában kell az ágens számára olvashatatlanná tenni. Az újratelepítés a meglévő README-t és a titokfájlokat nem írja felül.

Mellette a telepítő létrehozza a **`.alespec-env/`** mappát is, egy `README.md`-vel. Ez **követett** (nincs gitignore alatt): a keret gép által olvasott, **nem titkos** beállításai állnak benne, `NÉV=érték` sorokban — az utolsó sikeres deploy nyoma (`deploy.env`: `DEPLOY_LAST_SUCCESS` — a ciklusvég zöld dev-tesztje írja, a validálás dev deployja nem) és a keret-hibajelentések cél-repója (`alespec-issue.env`: `ALESPEC_ISSUE_REPO`; a tokenje, `ALESPEC_ISSUE_GITHUB_TOKEN`, a `.alespec-secrets/alespec-issue.env`-be való); a `local/` almappája a plugin-példányok gépenkénti állapotáé (például a `sonar-local` portja és konténerneve), és a saját `.gitignore`-jával elrejti magát a git elől. A két mappát ugyanaz a betöltő olvassa; ha egy név több helyen is áll, a sorrend: **a környezeti változó nyer → `.alespec-secrets/` → `.alespec-env/`**. Hitelesítő adat (token, API-kulcs, jelszó) a `.alespec-env/`-be soha nem kerül: a scriptek figyelmeztetnek, ha ott `*_TOKEN`, `*_PASSWORD` vagy `*_KEY` (a `SONAR_PROJECT_KEY` kivételével) nevű sort látnak. Ugyanitt áll — ha a projekt szándékosan követ fejlesztői / teszt kulcsot — a `secret-exceptions.txt` kivétel-lista (soronként `<útvonal> # <indok>`): a titok-védelem a listán álló követett privát kulcsra csak figyelmeztet; a lista nem titok, a betöltő nem olvassa beállításként, és a `.alespec-secrets/` alatti fájlra nem hat.

**A `.alespec-hooks/` mappa — a projekt hookjai.** Mindkét üzemmódban létrejön, és **követett**. A telepítő egyetlen fájlt hoz benne létre, és csak akkor, ha nincs meg: a `sandbox.sh` **vázát** — a próba-telepítés hookját (`up` · `smoke` · `diag` · `down`), amelyet a validálás teljes köre hív, ha a ciklus a telepítést érinti. A váz minden alparancsra `exit 3`-at ad („nincs kitöltve”); a kitöltését a projekt-beállítás (`/as-project-setup deploy`) vázolja fel a projekt saját telepítő készletéből. Meglévő hookot a telepítő **soha nem ír felül és nem töröl** (a kimenetben: „megtartva”). Titok ide nem kerül: a hook a `.alespec-secrets/`-ből olvas. A részletek: [a próba-telepítés és a hook](conventions.md#a-próba-telepítés-és-a-alespec-hookssandboxsh).

**A pluginok: a kód és a példány.** A plugin *kódja* a keret repójából jön (`prompts/plugins/<kód>/`), és platformonként a scriptek mellé települ: `<platform-scripts-mappa>/plugins/<kód>/` (például `.claude/scripts/plugins/sonar-local/` — a `plugin.json`, a típus belépési pontja: `run.py`, `mcp.md` vagy `agent.md`, és ha van, a `setup_plugin.md`). **Az `install.sh` alapból három plugin kódját telepíti, példány nélkül:** a `sonar-local`-t (a Sonar a keret helyi konténerében), az `mcp`-t és az `agent`-et. Egy plugin kódja csak ellenőrzés (az adatlap, a belépési pont, a belső importok tilalma) és önteszt után kerül a helyére; az önteszt a kódot méri, nem a gépet — egy környezet miatti hiba (például nincs `podman`) csak figyelmeztető sor. **A nyilvántartás:** a fájljai a platform fájllistájában állnak, a neve és a verziója az `alespec-install.json` `plugins` mezőjében (`{név: verzió}`); az újratelepítés ezeket frissíti, egy eltávolított plugin nem jön vissza, és a gyári pluginok közül megszűnt kód törlődik.

**További plugin-kód: `install-plugin.sh` / `install-plugin.ps1`** (a keret repójának gyökerében). Csak kódot telepít, a projekt **minden** telepített platformjára; példányt nem hoz létre, configot nem ír. A projektben előbb a keretnek kell állnia (`install.sh`), különben megáll. Argumentum nélkül **interaktív**: felkínálja az utolsó célmappát (Enter = elfogadás), kiírja az összes gyári plugint az állapotával (`installed (1.0.0)`, `installed (1.0.0, 1.1.0 available)`, több platformnál platformonként), és a még nem telepítetteket a sorszámukkal pipálhatod ki (`a` = mind, Enter = tovább, `q` = kilépés). Nem interaktívan: `./install-plugin.sh semgrep webhook --path <projekt>`; a lista kiválasztás nélkül: `--list`; a kód eltávolítása: `--uninstall <kód>` (a rá épülő példányokat felsorolja, és meghagyja); súgó: `--help` (PowerShellen `-List`, `-Help`). Plugin csak a keret repójából jöhet, más forrás nincs. A 14 gyári plugin: `sonar-local`, `sonar-remote`, `command`, `semgrep`, `gitleaks`, `trivy-fs`, `zap`, `mcp`, `knowledge-base`, `agent`, `webhook`, `jira`, `testmo` és `confluence-docsync` ([Pluginok — a gyári pluginok](plugins.md#factory-plugins)); a példányuk a fázisok bármelyik pontjára köthető, a katalógus mind a 38 pontja fut ([a pontok referenciája](plugins.md#point-reference)). A telepítés után a következő lépés a példány: `/as-project-setup plugins`. A `jira` és a `confluence-docsync` Atlassian-tokenje és a fiók e-mail-címe helyben a `.alespec-secrets/local.env`-be kerül, soronként egy, a beállításkor kapott nevekkel (például `CONFLUENCE_DOCSYNC_06_USER=…`, `CONFLUENCE_DOCSYNC_06_TOKEN=…`; ugyanaz a fiók-token jó mindkettőhöz), a CI-ben a titok-tárba; az értéket a fejlesztő írja be, az ágens soha.

**A példány a projekté: `.alespec-plugins/<NN>-<név>/`.** A példány egy telepített kód beállított, bekötött futása (`config.json`, az `mcp` / `agent` példánynál mellette az `instructions.md`): követett, a platformok közt közös, és csak az `/as-project-setup` hozza létre, állítja be, kapcsolja be és ki, illetve törli — a `01-sonar-local` példányt a projekt beállítása kérdés nélkül. A telepítő a mappát egy generált README-vel hozza létre (így a beállítás első példánya vele együtt kerül az első commitba), de példányt soha nem ír és nem ír felül; az eltávolítás meghagyja. Újratelepítéskor — és az `install-plugin` frissítésekor — az a plugin-kód, amelynek már van példánya, nem ír önteszt-figyelmeztetést: az önteszt a gyári alapértékekkel fut, a mérce a példány saját `check`-je.

**A három plugin-alágens.** Az `agent` plugin példányait három előre telepített, csak olvasó alágens futtatja: `as-plugin-agent-low`, `as-plugin-agent-medium` és `as-plugin-agent-high`. A keret telepítője minden platformra a többi alágens mellé teszi őket; ugyanaz a feladatuk, csak a modelljük és az effortjuk más — ezt a `models.json` platformonként egy-egy saját sora adja, mint a többi alágensnél ([Modellválasztás](model-selection.md)). Egy `agent` példány a configjában csak a szintet választja (`"subagent": "low" | "medium" | "high"`). A részletek: [Pluginok](plugins.md#install).

**A `.alespec-requests/` mappa** a `conventions.md` módosítási kéréseié: ide írja egy fázis a projekt-konvenciót érintő, hosszabb kérést (`conventions-NN.md`), amikor maga a fájlhoz nem nyúlhat, és az `/as-project-setup kérés: <fájl>` dolgozza fel (a feldolgozott fájlt törli). Itt áll az `/as-project-setup` jóváhagyásra váró javaslata is (`conventions-pending.md`): a jóváhagyásig a `conventions.md` nem változik, a fázisok belépője jelzi, hogy egy javaslat vár, és a jóváhagyás után az `/as-project-setup` törli. A telepítő hozza létre, és a `.gitignore`-ba írja: `.alespec-requests/*`, `!.alespec-requests/README.md` — a kérések nem kerülnek a repóba, csak a README.

**A projekt dokumentációja: `.alespec-docs/`.** A telepítő a keret felhasználói dokumentációját (a `docs/<projekt-nyelv>/` fát) a projekt `.alespec-docs/` mappájába is kiírja, minden platform közös keretfájljaként: az induló fájl a `00-KEZDD-ITT.md` (en: `00-START-HERE.md`, a telepített verzióval), az oldalindex a `README.md`; a „vissza a főoldalra” link az induló fájlra mutat, a mappán kívülre mutató többi link a telepített verzió online címére, a kép a mappába kerül. Minden telepítés frissíti, az `--uninstall` törli; gitignore-olt — a telepítő a `.gitignore`-ba veszi (`.alespec-docs/*`), a fejlesztő és a `/as-help` a helyi, telepített mappából olvas; ne szerkeszd. Egy friss klónban (vagy egy párhuzamos ciklus worktree-jében, amelyet a `worktree-setup.py` pótol) a mappát az újratelepítés hozza létre; amíg hiányzik, a `/as-help` ezt jelzi, és az újratelepítés parancsát adja. A `.alespec-docs/README.md` az oldalindex, nem a mappát leíró, generált README: a mappát az induló fájl írja le.

**Minden `.alespec-*` mappa README-je a kereté.** A `.alespec-env/`, a `.alespec-secrets/`, a `.alespec-hooks/`, a `.alespec-tls/`, a `.alespec-requests/`, a `.alespec-plugins/` és — ha már létezik — a `.alespec-issues/` gyökerében egy rövid `README.md` mondja meg, mi van a mappában, ki írja, követett-e, és mi nem kerülhet bele. Ez a fájl **generált**, a keret fájllistájában áll: a telepítő minden futáskor frissíti (a kimenetben „frissítve”, ha a tartalma változott), az első sora ezt ki is mondja — a saját jegyzet másik fájlba való. Ha helyben módosítottad, a telepítő megáll, és megkérdezi, felülírja-e (nem interaktívan `--force` nélkül megáll). A mappák többi fájljához a telepítő nem nyúl.

**Az ágens-fájlok nem kerülnek a gitbe (izolált telepítésnél).** Izolált úton a telepített keret — a skillek, a subagentek, a scriptek, a beemelt blokkok, a platform beállítása (`.claude/settings.json`, `.github/copilot/settings.json`) és a nyilvántartás (`alespec-install.json`) — a fejlesztő gépéé: minden telepítés újraírja. A telepítő ezért egy saját blokkban a `.gitignore`-ba veszi őket (`# ale-spec: agent files …`), a ténylegesen kiírt utak szerint — például `.claude/skills/`, `.github/agents/`. A projekt pipeline-ja (`.github/workflows/`) és a mappák más, saját fájljai érintetlenek. Ha egy ágens-fájl már követett (korábban commitolták), a telepítő nem nyúl a git indexéhez, hanem kiírja a parancsot: `git rm -r --cached -- <utak>` (a fájlok a lemezen maradnak), majd a commit. **Központosított telepítésnél a blokk nincs** — ott a CI a repóból futtatja a keretet, ezért a fájlok követettek; egy korábbi izolált telepítés blokkját a telepítő kiveszi.

**A `.alespec-tls/` mappa — helyi tanúsítványok.** A telepítő létrehozza, és a `.gitignore`-ba veszi (`.alespec-tls/*` + `!.alespec-tls/README.md`): a `local-tls.py` ide generálja futásonként a helyi CA-t és a kiszolgáló-tanúsítványokat a HTTPS-en futó helyi tesztekhez. A tartalma nem kerül a repóba; csak a README követett.

## Támogatott platformok és ágensek:
A keretrendszer öt népszerű fejlesztő platformra képes beállítani a környezetet:

1. **Google Antigravity CLI:**
   * A projekt gyökerében létrehozza a `.agents/` konfigurációs mappát.
   * Az ágenseket a `.agents/agents/<név>/agent.md` mappaszerkezetbe (YAML frontmatter + a prompt), a skilleket pedig a `.agents/skills/as-<név>/SKILL.md` könyvtárba telepíti. A régi, `agy` 1.2.11 előtti CLI-khez a **deprecated** `antigravity-legacy` sor `agent.json`-t ír — az újabb CLI ezt nem tölti be, ezért csak megerősítéssel (nem-interaktívan `--platform antigravity-legacy --force`) választható. Részletek: [Ágens-specifikus integráció](platform-integration.md).
   * **CI-ágensként választható** (`--ci-agent antigravity`): a központosított SDD-ben a `.ci/ci-run-skill.sh` az `agy -p`-t hívja, a futtató `settings.json`-jába összefésült szabálylistával (vagy `--ci-agent-permissions skip`-pel). A hitelesítés (`GEMINI_API_KEY` vagy tokenfájl), a telepítés a futtatóra és a mért korlátok: [CICD](centralized-ci.md).
2. **Claude Code:**
   * A projekt gyökerében létrehozza a `.claude/` konfigurációs mappát.
   * Az ágenseket a `.claude/agents/<név>.md` (Markdown) formátumban másolja be, a skilleket pedig a `.claude/skills/as-<név>/SKILL.md` alá.
3. **Cursor (Agent CLI):**
   * A projekt gyökerében létrehozza a `.cursor/` konfigurációs mappát.
   * A subagenteket a `.cursor/agents/<név>.md` (Markdown) formátumban másolja be (a read-only agentek `readonly: true`-t kapnak), a skilleket pedig a `.cursor/skills/as-<név>/SKILL.md` alá.
   * A nevesített modell-azonosítókat (a `models.json` `cursor` blokkja, pl. az `as-analyzer` `claude-opus-5-5-high`-ja) összeveti a `cursor-agent --list-models` listájával: ha egy azonosító nincs benne, figyelmeztet — a Cursor ilyenkor csendben más modellt választana. Ha a CLI nem érhető el, vagy nincs bejelentkezve, csak megjegyzést ír, hogy az ellenőrzés elmaradt ([Modellválasztás](model-selection.md)).
4. **GitHub Copilot (CLI & IDE):**
   * A projekt gyökerében létrehozza a `.github/` konfigurációs mappát.
   * Az ágenseket a `.github/agents/<név>.agent.md` fájlként másolja be, a skilleket pedig a `.github/skills/as-<név>/SKILL.md` alá (a Copilot a skill törzsét csak a hívásakor tölti be).
   * A végén a `copilot instruction list` kimenetével ellenőrzi, hogy nincs-e statikusan betöltött keretfájl: ha van, hangosan figyelmeztet; ha a CLI nem érhető el, csak megjegyzést ír, hogy az ellenőrzés elmaradt ([Platform-integráció](platform-integration.md#github-copilot-cli-és-vs-code)).
   * A munkamenet alapját a tároló `.github/copilot/settings.json`-jába fésüli (`model: claude-haiku-5.5`, `effortLevel: medium`; a fájl többi kulcsa megmarad; eltérő meglévő értéknél kérdez, lásd fent), és a scriptek mellé `phase-effort.json`-t ír (a fázisonkénti effort és a munkamenet modellje — ebből adja a záró üzenet az újraindítás sorát). A Copilot a `settings.json`-t csak **megbízható** (trusted) tárolóban olvassa.
5. **Codex CLI:**
   * A subagenteket a `.codex/agents/<név>.toml` **TOML** fájlokként hozza létre (natív `model` + `model_reasoning_effort` mezőkkel; a read-only agentek `sandbox_mode = "read-only"`-t kapnak).
   * A skilleket a `.agents/skills/as-<név>/SKILL.md` alá helyezi — a Codex a projekt-szintű skilleket innen olvassa. A Codex a skillt `$as-<név>` alakban hívja (nem `/as-<név>`-vel); a telepített szövegek ezt az alakot mutatják.
   * ⚠️ **Figyelem:** a Codex és az Antigravity **közös** `.agents/skills/` mappát használ, ezért egy projektbe a kettő közül csak az egyik telepíthető. A telepítő figyelmeztet és rákérdez, ha a másik már jelen van. Ha mégis folytatod, a felülírt `.agents/skills/` utak kikerülnek a másik platform fájllistájából: annak eltávolítása nem törli őket, a `/as-version --verify`-ja hiányzónak mutatja őket, és a saját újratelepítése visszahozza a saját változatát. Egy régi, nyilvántartás nélküli telepítés üzenete a másik, telepített platform közös mappáját nem sorolja törlendőként, csak megnevezi.

## Nyelvi beállítások — két független tengely

A keretrendszer **két, egymástól független** nyelvi beállítást ismer. Nem ugyanaz a kettő, és **nem is kell egyezniük**:

| Beállítás | Mit határoz meg | Alapértelmezés |
|---|---|---|
| **Prompt nyelve** | Milyen nyelven vannak az **instrukciók, amiket az ágens olvas** (a `skills-*` / `agents-*` / `shared-*` fa nyelve). A te dokumentumaidat nem érinti. | **English** |
| **Projekt nyelve** | Milyen nyelven **ír az ágens**: `spec.md`, `plan.md`, `tasks.md`, `conventions.md`, riportok, `docs-generated/` — és amit **neked válaszol** a chatben. | **Magyar** |

**A négy kombináció:**

| Prompt | Projekt | Mikor ez a jó |
|---|---|---|
| **EN** | **HU** | *Az alapértelmezés.* Magyar csapat, magyar leadandó dokumentáció — de az ágens angol instrukciót kap, ami olcsóbb tokenben és amit a gyengébb/olcsóbb modellek pontosabban követnek. |
| HU | HU | Ha a prompt-szöveget is magyarul akarod olvasni/karbantartani. |
| EN | EN | Nemzetközi projekt. |
| HU | EN | Ritka, de érvényes: magyar karbantartó, angol leadandó. |

**Mindkettő telepítéskor dől el, és BEDRÓTOZÓDIK a telepített promptokba.** A projektbe **semmilyen nyelvi mező nem kerül** — sem a `conventions.md`-be, sem máshova —, ezért:

- utólag **csak újratelepítéssel** változtatható;
- meglévő projektnél **nincs migrációs teendő**: amíg nem telepítesz újra, minden a régiben marad;
- a telepítő **záró összefoglalója kiírja mindkét nyelvet** — ez az egyetlen hely, ahol szembesülsz a választásoddal.

> **A fő kockázat: nyelvi átszivárgás.** Angol instrukció + magyar projekt esetén a modell (különösen a gyengébb) hajlamos angol szavakat szivárogtatni a magyar dokumentumba, vagy az egész artefaktumot angolul megírni. Az ez elleni fő fegyver az **`output-language` blokk**: minden skill és minden agent legelejére — közvetlenül a H1 után — bekerül egy blokk, amely **a projekt nyelvén** mondja ki, hogy mit kell azon a nyelven írni (artefaktumok, a felhasználónak szóló mondatok), mi marad angol (azonosítók, fájlnevek, parancsok, szabály-ID-k), és hogy **a keverés javítandó hiba**. A célnyelven megfogalmazott szabály egyszerre utasítás és nyelvi horgony — mérhetően jobban tart, mint egy angolul megfogalmazott „write in Hungarian".

> **A kapu-scriptek is követik a projekt nyelvét.** A determinisztikus kapuk (riport-kapu, DoD-ellenőrzés, kör-napló, analyze-kapu, a teszt-regiszter kapuja) nem hardcode-olt magyar szövegre illesztenek: a telepítő a választott projekt-nyelv szótárát a scriptek mellé írja (`lang-keys.json`; a pluginok egészében angolok — a felhasználónak a modell adja tovább a projekt nyelvén), és a scriptek abból veszik a szekciócímeket, mezőneveket és státusz-értékeket. Amit *keresnek* és amit az artefaktumba *írnak*, tehát a projekt nyelvén van — és ugyanígy a **konzol-üzeneteik** (hiba, figyelmeztetés, összesítő, a `--help` és a CI-napló sorai) is: a szótár az üzeneteket is tartja. A bemenetük ugyanakkor **nyelvfüggetlen**: mindkét nyelv alakját elfogadják, így egy magyarul indult projekt angol újratelepítés után sem esik ki.

## Hogyan lehet használni?
A telepítés után az adott platform automatikusan beolvassa a projektbe másolt definíciókat:
* **Google Antigravity CLI / Claude Code / Cursor Agent CLI / Codex CLI:** Indítsd el a CLI-t a célprojekt mappájában (Cursornál az `agent` paranccsal). A chat felületen a `/` (per) karakter leütésével előhívhatod a skillek listáját. Mindegyik skill egységesen az `alespec - <fázis>: <leírás>` névvel fog megjelenni, így azonnal láthatod az SDD lépések sorrendjét és célját. Kezdéshez hívd meg az `as-project-setup` skillt! (Codexnél a subagenteket a `/agent` paranccsal listázhatod/válthatsz köztük.)
* **GitHub Copilot:** A Copilot Chat ablakában vagy a Copilot CLI-ben a `/` karakterrel (pl. `/as-project-setup`) tudod közvetlenül meghívni a kívánt fázis skilljét.

---
