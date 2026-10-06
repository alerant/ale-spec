# Az Antigravity subagentjei: a telepített definíció nem töltődik be, az orchestrátor újragépeli — és rövidíti

> **Állapot: SPECIFIKÁCIÓ ALATT (2026-10-06), az első mérések lefutottak.** Végrehajtás nem indult; prompt, script, telepítő, doksi és meta-prompt érintetlen. **Nyitott kérdés nincs:** a `Q1`–`Q4` lezárva (5. szakasz; a CI-ágens a `list21`-be került). A lista a végrehajtás jelére vár; a pipálólista a döntések szerint átnézve (2026-10-06).
>
> | téma | állapot | döntések | kérdés |
> |---|---|---|---|
> | 1. **a telepítés formátuma: `agent.md` az `agent.json` helyett** — a fő ok | specifikálva | `L20-D1`, `L20-D2` | `Q1` lezárva |
> | 2. az eszköznevek: csak a platform regiszterében létező név | specifikálva | `L20-D3` | — |
> | 3. a skillek viselkedése, ha a platform nem ismeri a subagentet | specifikálva | `L20-D4` | `Q2` lezárva |
> | 4. a `list19` következtetéseinek felülvizsgálata és a közös újrajátszás | specifikálva | `L20-D5`, `L20-D6` | `Q3` lezárva |
> | 5. a headless mód: a „nincs headless Antigravity” állítás elavult | mérve; itt csak a téves állítás javítása, a CI-ágens a `list21`-ben | — | `Q4` lezárva |
> | 6. **a telepítő két Antigravity-sora: az új (`agent.md`) és a régi (`agent.json`, deprecated), a régire figyelmeztetéssel** | specifikálva (a Felhasználó kérése) | `L20-D7` | — |
> | 7. **az új Antigravity skillek és subagentek tesztje az implementáció után** (headless `agy`, az ágens futtatja) | specifikálva (a Felhasználó kérése) | `L20-D8` | — |
>
> *(Források: az Antigravity CLI (`agy` 1.3.0) futási naplói a `~/.gemini/antigravity-cli/brain/` alatt — a tegnapi orchestrátor `0b78d3a5…`, a mai `0aec0deb…`, és a `define_subagent` által írt `agent.md` fájlok ugyanott, a `<beszélgetés>/.agents/agents/` alatt; az `agy changelog` kimenete; a scratchpadben futtatott headless próbák (2.4). A tételes pipálólista: `prompts/improve-list20-tasks.md`; branch: `improve-list20`.)*

---

## 0. Hogyan használd ezt a dokumentumot

- **0.1** a kör hatóköre, **1.** az indíték, **2.** a mért állapot, **3.** a döntések (melyik a Felhasználóé, melyik ágens-javaslat — a 3. szakasz eleje mondja meg), **4.** az elvetett alternatívák, **5.** a lezárt kérdések és a hátterük, **6.** a végrehajtás sorrendje és az ellenőrzés, **7.** a napló.
- A specifikálás alatt csak ez a fájl és a `-tasks.md` párja íródik; a végrehajtás a Felhasználó jelére indul.

## 0.1 A kör hatóköre

Az Antigravity telepítés subagentjei (mind a 12: `analyzer`, `analyzer-exec`, a három dokumentum-fixer, `implement-fixer`, `review-fixer`, `test-runner`, `reviewer`, `test-reviewer`, `doc-sync-planner`, `researcher`) a projektben `.agents/agents/<név>/agent.json` alakban települnek. **A CLI ezt a formátumot nem tölti be** (2.2), ezért a hívó skill orchestrátora minden futásban maga definiálja az ágenst, és a promptját **saját kimenetként újragépeli** — a nagy promptokat erősen rövidítve (2.3). A kör célja, hogy a telepített definíció **változatlanul** jusson el a subagenthez, és hogy ha mégsem, a skill ne gépelje újra, hanem szóljon.

**Nem tartozik ide:** a többi platform (Claude, Copilot, Cursor, Codex) ágens-formátuma — azokon a definíció betöltődik; a fixerek tartalma (a `list19` maradéka, kivéve a felülvizsgálatot, 4. téma); a központosított CI Antigravity-ágense (a `Q4` szerint a `prompts/improve-list21.md` tárgya; itt csak a téves headless-állítás javítása marad).

## 1. Az indíték

2026-10-06-án a Felhasználó a flowx-projekt `05-analyze` futásának naplójában ezt látta: *„The current `invoke_subagent` function doesn't recognize the `analyzer` and `analyzer-exec` agent types, despite their definitions existing in the file system.”* A futás nem állt meg: az orchestrátor megkereste és beolvasta az `agent.json` fájlokat, és `define_subagent`-tel maga definiálta a két ágenst. A tegnapi (2026-10-05) futás ugyanígy tett mind az öt subagenttel — és a `plan-fixer` így **a telepített 76 594 bájtos prompt helyett egy 7 973 bájtos, az orchestrátor által írt kivonatot** kapott (2.3).

## 2. A mért állapot (2026-10-06)

### 2.1 A telepítő és a doksi feltevése

- `install-helper.py` `process_antigravity`: a `prompts/agents-<lang>/gemini-agent/<név>/agent.json` tükröt másolja a `.agents/agents/<név>/agent.json`-ba, a `model` mezőbe a `models.json` tierjét írja.
- `docs/{hu,en}/platform-integration.md:11`: az Antigravity ágens-útvonala `.agents/agents/{agent_name}/agent.json`.
- A skillek a subagent indításának platform-módjáról nem szólnak (`define_subagent` / `invoke_subagent` egyetlen promptban sem szerepel); az orchestrátor rögtönöz.

### 2.2 A CLI nem tölti be az `agent.json`-t (mérve)

- **A napló:** a tegnapi orchestrátor `manage_subagents list` hívására a válasz *„You have 0 active subagent(s)”* (20. lépés), és a modell csak a beépített `self` és `research` subagentet említi (21. lépés). A mai futás 57. lépése ugyanezt mondja ki.
- **Headless próba** (`agy -p`, 1.3.0, scratchpad git-repó, két próba-ágens): a `.agents/agents/probe-md/agent.md` (YAML frontmatter + Markdown törzs) **megjelenik** a hívható egyedi subagentek közt, a `.agents/agents/probe-json/agent.json` (a mi sémánk) **nem**.
- **A changelog** (`agy changelog`): `1.0.16` — *„transitioning definitions from JSON to Markdown format, fixing an issue where dynamically created subagents failed to invoke”*; `1.1.0` — az `/agents` nézet `agent.md`-t mutat; `1.1.6` — *„Custom Agents (Markdown Format) … `agent.md` with YAML frontmatter and H1-delimited system prompts”*, mezők: `mainAgent`, `subagent`, `hidden`, `inheritMcp`, `commandExecutionPolicy`; később `model` (tier, alap `inherit`), `tools`, `agents`, `rules`, `inheritCustomizations`, `excludeDefaultComponents`; `1.2.11` — javítva, hogy a projekt `.agents/agents/` egyedi ágensei nem látszottak (headless futásban és `--agent` alatt is).

### 2.3 Az újragépelt prompt — a `plan-fixer` a tizedét kapta (mérve)

A `define_subagent` a definíciót `agent.md`-ként a beszélgetés könyvtárába írja (`brain/<id>/.agents/agents/<név>/agent.md`). Az orchestrátor által írt és a telepített prompt mérete:

| ágens | telepített (`agent.json` tartalom) | az orchestrátor által definiált `agent.md` |
|---|---|---|
| `analyzer` (tegnap / ma) | 23 636 B | 22 665 B / 23 538 B |
| `analyzer-exec` (tegnap / ma) | 17 420 B | 15 814 B / 14 064 B |
| `spec-fixer` | 29 871 B | 28 444 B |
| `tasks-fixer` | 35 500 B | **5 112 B** |
| `plan-fixer` | 73 905 B (a fájl 76 594 B) | **7 973 B** |

- **A tegnapi `plan-fixer` promptjában** a wrapper, a WB1, és a fix-mód néhány alszakasza maradt; **nincs benne** egyik kapu-blokk sem (`quality-check-plan-code`/`-test`, így a TP4/b oszlop-séma sem: a `TP4`, `Eredményfájl`, `Result file` szóra 0 találat), sem a `dereferencing`, a `spec-artifact-transfer` és a `test-scenario-design`. Ezzel egyezik, hogy a fixer első hívásának bemenete 12 124 token volt (`list19` 2.1/b f) — a teljes 77 KB ennél jóval több lenne.
- **Az eszközlista** sem a telepített: a definiált `analyzer`-nek csak `view_file` jutott (a telepített `grep_search`, `list_dir` nem), a `plan-fixer`-nek a platform alapértéke (szerkesztők, `run_command`, plusz `search_web`, `generate_image`, `schedule` …).
- **A `model`:** a definiált `agent.md`-ben nincs; az orchestrátor az `invoke_subagent` hívásban adta meg (`pro` / `flash`), a telepített tiert a promptba írt „Recommended Model” sorból olvasta ki.
- **A költség a hívó oldalon:** egy ágensre 2–5 felfedező hívás (`find`, `ls`, `view_file` — a `plan-fixer` `agent.json`-jából a fájl-olvasó egy hívásra csak 46 080 bájtot mutat), és a definíció teljes szövege a hívó kimeneti tokenje (a tegnapi `spec-fixer` definiálása 7 552 kimeneti token).

### 2.4 Az `agent.md` működik, nagy prompttal is — de az eszköznévre érzékeny (mérve, headless próbák)

- **Teljes prompt:** egy 83 839 bájtos `agent.md` legvégére írt kódszót a subagent visszaadta; a fő ágens a fájlt nem olvasta (csak `invoke_subagent`), a subagent első hívásának bemenete 26 147 token — a definíció egészben megérkezett.
- **Több H1:** a három H1 alá írt három kódszó mind megérkezett — a mi promptjaink H1-es címsorai nem vágják el a törzset.
- **Ismeretlen eszköznév = az ágens el sem indul:** a `tools` listában álló `Edit` és `Glob` után a hívás hibával zárult: *„failed to construct executor: failed to resolve components: unknown component: tool "Edit" not found in registry”*. A mai `toolNames` listákban (HU, és a `list19` óta az EN is) mindkét név szerepel — `agent.md`-be változatlanul átvíve **minden író ágenst elrontana**.
- **A régi nevek élnek:** `view_file`, `grep_search`, `list_dir`, `find_by_name`, `run_command`, `write_to_file`, `replace_file_content` mind feloldódott (a changelog `1.2.6` szerint a `grep_search`/`list_dir`/`find_by_name` az alap-eszközkészletből kikerült, de kifejezetten listázva elérhető). A `multi_replace_file_content` a próba-ágens saját eszközlistájában nem jelent meg — nyitott mérés (`D3`).

### 2.5 A headless mód (mérve)

A telepített `agy` CLI (1.3.0) **tud** nem-interaktívan futni: `-p/--print`, `--output-format json|stream-json`, `--print-timeout`, hiba esetén `exit 3` és `AGY_ERROR` sor. A keret 2026-09-22-i mérése (`platform-integration.md`, `install-helper.py` `SUPPORTED_CI_AGENTS` kommentje: *„nincs headless módja”*) az **`antigravity` IDE-bináris** (`/usr/bin/antigravity`, 1.107.0) `chat` alparancsára szólt, nem az `agy` CLI-re. A 2.4 próbái mind headless futások voltak. **Kijelző nélkül is mérve (2026-10-06):** `env -u DISPLAY -u WAYLAND_DISPLAY -u DBUS_SESSION_BUS_ADDRESS agy -p … --output-format json --dangerously-skip-permissions`, TTY és standard bemenet nélkül — a futás shell-parancsot hajtott végre (fájlt írt), `{"status":"SUCCESS","response":"DONE",…,"usage":{…}}` JSON-t adott, `exit 0`. A hibaágak:
- **érvénytelen modell** (`--model no-such-model-xyz`) → `exit 1`, `"status":"ERROR"` és `error:` sor a stderr-en (a changelog szerint a futás közbeni modell- vagy ágens-hiba `exit 3` + `AGY_ERROR` sor; ezt nem mértem);
- **engedély nélküli eszköz** (`--dangerously-skip-permissions` és `permissions.allow` szabály nélkül) → **`exit 0`**, a művelet elmarad, a kimenet csak egy figyelmeztetés: *„no output produced — a tool required the "command" permission that headless mode cannot prompt for, so it was auto-denied”*. CI-ben tehát az ágens kilépési kódja **nem verdikt** — a keret erre már épít: a `ci-run-skill.sh` verdiktje a determinisztikus kapuké, nem az ágensé.
- **Nem mértem:** a hitelesítést CI-futtatón — ezen a gépen a felhasználó OAuth-tokenje él (`~/.gemini/antigravity-cli/antigravity-oauth-token`); a changelog `GEMINI_API_KEY`-es headless sessiont említ.

### 2.6 Mit jelent ez a `list19`-re

- A `list19` 2.2 (a `plan-fixer` 77 KB-os összetétele) és 2.9 (az ellentmondó `🔴` pontok) **a telepített promptról** szól — ez a Claude-, Copilot-, Cursor- és Codex-telepítésben igaz, **az Antigravity-futásban nem**: ott a fixer egyiket sem látta. A `D5` (horgonyos részhalmaz) és a `D7` (a TP4/b hangja) ettől még helyes javítás, de **a vizsgált esetet nem ezek okozták**.
- A `list19` fő következtetése (az orchestrátor ellentmondó többlet-konkrétuma indította a script-olvasást, `L19-D3`) **erősebb lett**: a fixernek nem volt TP4/b-je, így a gépi tábla sémáját valóban csak a scriptből vagy a kapu kimenetéből tudhatta meg.
- A `list19` `P7` újrajátszása Antigravity-n a mai telepítéssel **nem mérné** a fegyelmi blokkot (FD1–FD6) és a részhalmazt: az orchestrátor újragépelése dönti el, mi jut el belőlük.

## 3. Döntések

> **Állapot (2026-10-06):** a Felhasználó döntése a `Q1` (a tükrök megszűnnek → `D2`), a `Q2` (megállás és újratelepítés → `D4`), a `Q3` (közös újrajátszás → `D6`), a `Q4` (a CI-ágens a `list21`-ben), a `D7` (két telepítő-sor) és a `D8` (az implementáció utáni teszt) — az utóbbi kettő a Felhasználó kérése. Ágens-javaslat, amelyet a Felhasználó a végrehajtás jelével hagy jóvá: a `D1`, a `D3`, a `D5`, a `D7` kiegészítései (`agy --version` jelölés, `--force`, a régi előzmény értelmezése) és a `D8` tesztjeinek részletei. **Ezeket ne döntsd el újra másképp.**

- **`L20-D1` — Antigravity-n a telepítő `agent.md`-t ír.** A `.agents/agents/<név>/agent.md`: YAML frontmatter (`name`, `description` a projekt nyelvén, `model` a `models.json` tierje — `@inherit` esetén a mező elmarad —, `tools` a `D3` szerint, `inheritCustomizations: false`, `inheritMcp: false`, `hidden: true`), utána a prompt törzse a többi platformmal azonos előkészítéssel (`prepare_agent_content`: INCLUDE-feloldás, nyelvi tokenek, a scripts-mappa). A „Recommended Model/Effort” figyelmeztető blokk marad (a `model` mező az effortot nem hordozza). Az `inheritCustomizations: false` azért, mert a fixerek **nem olvashatnak fázis-skillt** (a wrapper ezt tiltja), és egy örökölt skill-katalógus erre csábítana; a frontmatter-mezők pontos hatását a végrehajtás méri (a `hidden: true` a dinamikusan definiált ágensek alapértéke, 2.3). A régi `agent.json` ebből a telepítésből kimarad, és az újratelepítés eltávolítja a projektben maradt példányt; az `agent.json` formátum **csak a külön választható régi sorban** él tovább (`L20-D7`).
- **`L20-D2` — a forrás egy helyen él** (`Q1`, lezárva: a tükrök megszűnnek). A telepítő az `agents-<lang>/<név>.md`-ből **közvetlenül** állítja elő az `agent.md`-t, ahogy a Claude-ágenst — és a régi sor (`L20-D7`) `agent.json`-ját is, a mai séma szerint (`name`, `displayName`, `description`, `hidden`, `model`, `customAgentSpec.customAgent.systemPromptSections[Instructions]`, `toolNames` — a régi sor a mai eszköznév-készletet kapja, `Edit`/`Glob`-bal együtt, mert a régi formátumú platform regiszterét nem mértük); a kimenet tartalmilag egyezik a mai Antigravity-telepítéssel (azonos mezők, azonos `Instructions`-tartalom, azonos `toolNames`-halmaz — a lista sorrendje a mai tükrökben ágensenként eltér, a generálás ezt nem őrzi meg, ezért bájt-egyezés nem várható); a `gemini-agent/<név>/agent.json` tükrök megszűnnek, a `sync-gemini-agents.py` kivezetődik (a tükör-szinkronnal és a `list19`-ben épített `toolNames`-kapuval együtt — a kapu szerepét a telepítő hibával álló eszköz-leképezése veszi át, `D3`), a `lang-parity-check`, a `docs`, a meta-prompt és az `ale-spec-directory-structure.md` hivatkozásai ennek megfelelően frissülnek.
- **`L20-D3` — az eszköznevek a platform regiszteréből** (2.4). A frontmatter `tools:` → Antigravity leképezés a telepítőben, egy helyen: `Read` → `view_file`, `list_dir`; `Grep` → `grep_search`; `Glob` → `find_by_name`; `Bash` → `run_command`; `Edit` → `replace_file_content`, `multi_replace_file_content`; `Write` → `write_to_file`. Kimeneti név csak a mért regiszterből kerülhet be; ismeretlen frontmatter-eszköznél a telepítés **hibával áll meg** (egy csendben elrontott ágens drágább, mint egy megállt telepítés). Végrehajtáskor mérendő: a `multi_replace_file_content` elérhető-e (ha nem, kimarad), és a `find_by_name` a `Glob` megfelelője-e.
- **`L20-D4` — ha a platform nem ismeri a subagentet, a skill megáll, és újratelepítést kér** (`Q2`, lezárva). A `05` ma is kimondja, hogy a subagent rendszerpromptja a platform telepített definíciója, és a nevén kell hívni, nem fájlként keresni (`05-analyze.md:208`) — de arra az esetre, ha a név ismeretlen, nincs szabálya, és a meglévő hibaágak (egyszeri újrapróba, utána megállás és kérdés, a fő ágens átvételének felajánlásával — `05`, `07`, `08`, `validate-steps`) **futási** hibára szólnak. Új, külön ág, **egy helyen** (közös blokk vagy horgony, a végrehajtás dönti el, melyik illik a meglévő szerkezethez), minden subagentet hívó skillbe beemelve (`05`, `07`, `08`, `quick-flow`, `validate-quick-flow`, és a `researcher` hívói: `00`, `01`, `02`, `03a`, `03b`, `06`, `brainstorm`):
  - ha a platform a subagent nevét nem ismeri, a promptját **nem írod meg, nem foglalod össze, és nem definiálod magad** — a telepített definíció helyett egy kivonat futna, és ez sehol nem látszana;
  - megállsz, és a felhasználónak egy mondatban megmondod, melyik ágens hiányzik, és hogy a keret újratelepítése kell (a mondat a `lang/` blokkban, mindkét nyelven);
  - a fő ágens átvételét **ennél az ágnál nem ajánlod fel** (a hiba a telepítésé, nem a futásé; az átvétel a meglévő futási hibaágon marad);
  - a `05:222` „Task tool subagent” szóhasználata platformfüggetlenre javul.

- **`L20-D5` — a `list19` következtetései itt rögzülnek, a `list19` fájlja nem íródik át** (lezárt kör). A 2.6 megállapításai a meta-prompt `list19`-bekezdésébe egy mondattal kerülnek át, és a `7/r` elv esettörténete pontosodik (a fixer a kapu-blokkot nem kapta meg).
- **`L20-D6` — egy újrajátszás a két körre** (`Q3`, lezárva). A `list19` `P7` elfogadási feltételei és a `list20` feltételei (a subagent a telepített promptot kapja, nincs `define_subagent`, nincs felfedező hívás) egyetlen flowx-újrajátszásban mérődnek, a `list20` végrehajtása után.

- **`L20-D7` — a telepítő két Antigravity-sort kínál, a régi deprecated** (a Felhasználó kérése, 2026-10-06). A verzióhatár az `agy` **1.2.11**: ettől tölti be a CLI megbízhatóan a projekt `.agents/agents/` Markdown-ágenseit (a changelog szerint a formátum az `1.1.6`-ban jelent meg, a projekt-ágensek betöltése az `1.2.11`-ben javult; a 2.4 próbái az `1.3.0`-n futottak).
  - **A menü** (`install.sh` és `install.ps1`, a „2. lépés: Agent platform kiválasztása”): két egymás alatti sor, a többi platform sorszáma eggyel lejjebb csúszik:
    ```text
      1) ● Google Antigravity CLI (agy 1.2.11 vagy újabb)
      2) ● Google Antigravity CLI — régi, agy 1.2.11 előtti (deprecated)
      3) ○ Google Gemini CLI
      …
    ```
    Platform-kulcsok: `antigravity` (az új, `agent.md`) és `antigravity-legacy` (a régi, `agent.json` — a mai viselkedés, a kimenet tartalmilag egyezik a mai Antigravity-telepítéssel (azonos mezők, azonos `Instructions`-tartalom, azonos `toolNames`-halmaz — a lista sorrendje a mai tükrökben ágensenként eltér, a generálás ezt nem őrzi meg, ezért bájt-egyezés nem várható)); a `--platform` kapcsoló és az `install-helper.py` mindkettőt elfogadja, a súgó (`--help`) a régit `(deprecated)` jelöléssel sorolja fel.
  - **A régi választásakor figyelmeztetés és megerősítés**, alapértéke a nem:
    ```text
      ⚠ A régi Antigravity-formátum (agent.json) az agy 1.2.11-től nem kompatibilis:
        a CLI nem tölti be, a subagentek nem lesznek hívhatók, és az ágens a promptjukat
        maga írja újra — rövidítve, a szabályok egy részével.
      Biztosan a régi változat kell? [i/N]
    ```
    Nemre a menü újra kérdez. Nem-interaktív futásban (`--platform antigravity-legacy`) a figyelmeztetés a standard hibakimenetre kerül, és a telepítés csak `--force` mellett folytatódik — egy szkriptelt telepítés se kapjon csendben nem működő ágenseket.
  - **A felhasználó Antigravity-verziója:** ha az `agy` elérhető a `PATH`-on, a telepítő a menü fölé kiírja a verzióját (`agy --version`), és a hozzá illő sort „(ajánlott)” jelöléssel látja el; ha nem érhető el, nem jelöl. A választást nem veszi át: a felhasználó dönt.
  - **Ami még érintett:** az előzmény-fájl (`LAST_PLATFORM`) mindkét kulcsot elmenti, és a régi előzményben álló `antigravity` a következő futásnál az **új** sort jelenti (a régi formátumot így senki nem kapja meg véletlenül); a Codex ↔ Antigravity kölcsönös kizárás és minden `PLATFORM_CHOICE == antigravity` ág mindkét kulcsra érvényes; a `platform-integration.md` táblázata két sort kap (útvonal, formátum, verzió).
  - **Kivezetés:** a régi sor deprecated; hogy mikor szűnik meg, az egy későbbi kör döntése (a kör nem ígér dátumot).

- **`L20-D8` — az implementáció után az ágens maga teszteli az új Antigravity-telepítést, headless `agy`-vel** (a Felhasználó kérése, 2026-10-06). A teszt a `P6` (a Felhasználó újrajátszása) **előtt** fut, és nem helyettesíti: a `P6` a valódi projektben, a Felhasználó gépén mér, ez a telepített kimenetet igazolja. Próba-terep: a flowx-projekt **scratchpad-másolata** (a `cycle-01` mappa, a `conventions.md`, a `roadmap.md` és egy git-repó; az eredeti projekthez a teszt nem nyúl), friss telepítéssel (`antigravity`, `en` prompt / `hu` projekt, és egy `hu`/`hu` kör). A tesztek:
  1. **Skillek:** mind a 22 telepített `as-*` skill látszik az `agy` számára (a `/skills` listából vagy a print módú lekérdezésből — a mérési út a `P1`-ben dől el); az `/as-cycle-status` (csak olvas, scriptet futtat) headless lefut, és a skill szövege szerint viselkedik. A második, valódi munkát végző skill a `/as-analyze` (5. pont); teszteket futtató vagy fájlt író skill (`/as-run-tests`, `/as-manual-test-plan`) a másolaton sem fut, mert a projekt build- és teszt-parancsait indítaná.
  2. **Subagentek, egyenként:** mind a 12 ágens megjelenik a hívhatók közt, és hiba nélkül elindul (nincs „unknown component”); mindegyik visszaadja a **telepített promptja utolsó címsorát** és az eszközei listáját — a címsor egyezik a telepített `agent.md` utolsó címsorával (a teljes prompt megérkezett), az eszközlista a `D3` leképezésével. A `plan-fixer`-nél külön: a kapu-blokk egy jellemző sora (a TP4/b oszlop-sorrendje) szó szerint visszakérdezhető.
  3. **A modell és az örökítés:** a subagentek naplójában a modell-tier a `models.json` szerinti (ha a napló a modellt mutatja; ha nem, ezt a jegyzőkönyv kimondja); a fixer nem lát skill-katalógust (`inheritCustomizations: false`).
  4. **Írás és olvasás:** egy író ágens (`plan-fixer`) a scratchpad-terven egy kijelölt, ártalmatlan szerkesztést el tud végezni a szerkesztő eszközzel; egy csak olvasó ágens (`analyzer`) írni nem tud.
  5. **Füstpróba egy valódi hurokkal:** `/as-analyze` headless a másolaton, `--print-timeout`-tal, az első fixer-hívásig (vagy a felhasználói kérdésig, amit a print mód maga dönt el). Elfogadás a naplóból: nincs `define_subagent`, nincs felfedező hívás a `.agents/agents/` alatt, az `analyzer`/`analyzer-exec` a nevén (`TypeName`) indul, és a subagentek első bemenete a telepített prompt méretének felel meg.
  6. **Az ismeretlen subagent ága (`D4`):** egy ágens `agent.md`-jét a másolatból eltávolítva a `/as-analyze` megáll, megnevezi a hiányzó ágenst, újratelepítést kér, és nem definiálja magát.
  7. **A régi sor:** az `antigravity-legacy` telepítés kimenete tartalmilag egyezik a mai Antigravity-telepítéssel (azonos mezők, azonos `Instructions`-tartalom, azonos `toolNames`-halmaz — a lista sorrendje a mai tükrökben ágensenként eltér, a generálás ezt nem őrzi meg, ezért bájt-egyezés nem várható); az `agy` 1.3.0 ezeket — a mérés szerint — nem tölti be (a figyelmeztetés igaz).
  A kvóta-költség miatt a 2–5. pont egy-egy futás, nem ismételt sorozat; az eredmény (parancs, kilépési kód, a naplóból kiolvasott tények) a 7. szakasz naplójába kerül. Ha egy teszt bukik, a javítás után az adott pont újrafut.

## 4. Elvetett alternatívák (indok nélkül ne javasold újra)

- **A skill írja elő az `agent.json` beolvasását és a teljes, változatlan átmásolást `define_subagent`-be.** Elvetve: a másolás a hívó kimeneti tokenje (egy 77 KB-os prompt ~20 ezer token), a fájl-olvasó 46 KB-nál vág (2.3), és a mért viselkedés épp az volt, hogy a modell a hosszú szöveget nem másolja, hanem összefoglalja.
- **Rövid `define_subagent` prompt, amely a subagenttel a teljes promptot fájlból olvastatja be.** Elvetve elsődleges útként: a subagent az első lépéseiben egy 46 KB-os vágású olvasóval rakná össze a saját szabályait (több hívás, kontextus, és a vágás miatt hiányos könnyen); a platform a fájl-alapú definíciót natívan tudja (2.4). Vészmegoldásnak sem ajánlott (`Q2`).
- **Az `agent.json` és az `agent.md` együttes telepítése.** Elvetve: a régi formátumot a CLI nem olvassa, két forrás pedig elcsúszik.

## 5. Nyitott kérdések

**Nincs nyitott kérdés.** A Felhasználó 2026-10-06-án mind a négynél az ajánlott választ jelölte meg: `Q1` → (A) a tükrök megszűnnek; `Q2` → (A) megállás és újratelepítés; `Q3` → (A) közös újrajátszás a `list20` után; `Q4` → (A) itt csak a téves állítás javítása, a CI-ágens a `list21`-ben. A kérdések háttere, ahogy a döntéskor álltak:

**`Q1` — Megszűnjenek-e a `gemini-agent/*.json` tükrök?**
*Háttér:* ma minden ágens háromszor él: a `agents-<lang>/<név>.md` (forrás), és a két nyelvi `gemini-agent/<név>/agent.json` tükör, amelyet a `sync-gemini-agents.py` tart szinkronban (a `list19` óta a `toolNames`-et is ellenőrzi). Az `agent.md` formátuma lényegében a mi `.md` forrásunk (frontmatter + Markdown törzs), tehát a telepítő a Claude-ágenshez hasonlóan közvetlenül előállíthatja; a tükör ezzel funkció nélkül marad, a karbantartása viszont költség és hibaforrás (a 2.6-ban mért EN eltérés pont ilyen volt).
*Javaslat:* (A) megszűnnek; a telepítő a `.md`-ből ír `agent.md`-t (és a deprecated régi sorhoz `agent.json`-t, `D7`), az eszköz-leképezés (`D3`) és a modell-tier a telepítőben él; a `sync-gemini-agents.py` kivezetve.
*Lehetséges válasz:* (A) a javaslat; (B) a tükör marad forrásként `agent.json` sémában, és a telepítő alakítja `agent.md`-vé (kevesebb változás most, de megmarad a hármas forrás); (C) a tükör `agent.md` alakra vált a repóban, és a telepítő csak másol (látható a repóban, mit kap az Antigravity, de ez is generált másolat, szinkron-kapuval).

**`Q2` — Mit tegyen a skill, ha a platform nem ismeri a subagentet?**
*Háttér:* helyes telepítés mellett ez nem fordul elő (2.4); előfordul viszont régi telepítésnél, régebbi CLI-nél (a projekt-ágensek betöltése az `1.2.11`-ben javult), vagy ha a telepítés más platformra szól. Ma ilyenkor az orchestrátor rögtönöz, és egy rövidített ágenst futtat, amiről senki nem tud (2.3).
*Javaslat:* (A) megáll, és újratelepítést kér — a futás egy percet veszít, de nem fut csendben más ágens.
*Lehetséges válasz:* (A) a javaslat; (B) figyelmeztet, és a subagent feladatát a fő ágens maga végzi el, a telepített prompt beolvasásával (a hurok nem áll meg, de a kontextus elszáll, és a „read-only orchestrátor” elv sérül); (C) a rövid, fájlból olvastató `define_subagent` vészmegoldás (4. szakasz: nem ajánlott).

**`Q3` — Egy közös újrajátszás legyen-e a `list19` és a `list20` végén?**
*Háttér:* a `list19` `P7`-je a mai telepítéssel Antigravity-n nem mérné a saját javításait (2.6); a `list20` után viszont mindkét kör hatása egy futásban látszik.
*Javaslat:* (A) igen, a `list20` végrehajtása után egy újrajátszás, a két kör elfogadási feltételeivel (`D6`).
*Lehetséges válasz:* (A) a javaslat; (B) a `list19` `P7`-je most, a `list20` nélkül, Claude Code-dal (ott a prompt betöltődik), és a `list20` külön próbával.

**`Q4` — A headless `agy` (2.5) ennek a körnek a része legyen-e?** — **lezárva (2026-10-06, a Felhasználó döntése): (A)** — ebben a körben csak a téves állítás javítása (doksi, a telepítő kommentje és hibaüzenete, mérve, dátummal, a `command` ágas út nem tesztelt lehetőségként); a CI-ágens felvétele a `prompts/improve-list21.md`.
*Háttér:* a keret szerint az Antigravity nem lehet a központosított SDD CI-ágense, mert nincs headless módja; ez az IDE-binárisra mért állítás volt, az `agy` CLI ma tud `-p`-vel, JSON-kimenettel és hiba-kóddal futni. A CI-ágensként való felvétel (`install.sh --ci-agent`, `ci-run-skill.sh` parancs-sablon, `--selftest`, a doksi két helye) önálló munka, a subagent-hibához nem kell.
*Javaslat:* (A) ebben a körben csak a téves állítás javítása a doksiban és a telepítő kommentjében (mérve, dátummal), a CI-ágens felvétele egy következő kör.
*Lehetséges válasz:* (A) a javaslat; (B) a CI-ágens felvétele is ebben a körben; (C) egyik sem, külön kör.

## 6. Végrehajtás (a Felhasználó jelére) és ellenőrzés

- **P1 — mérések — KÉSZ (2026-10-06):** 2.2–2.5. Maradék mérés a végrehajtás része: hogyan kérdezhető le headless a skillek listája (`D8`/1); a `multi_replace_file_content` és a `find_by_name` (`D3`); a `hidden`/`inheritCustomizations`/`inheritMcp`/`model` hatása egy próba-fixeren (`D1`); a 2.4 próbái egy 1.2.11-hez közeli `agy`-verzión, ha elérhető (`D7`).
- **P2 — a telepítő** (`D1`, `D3`, `D7`): `process_antigravity` → `agent.md`; eszköz-leképezés hibával álló ismeretlen névvel; a régi `agent.json` eltávolítása újratelepítéskor; az `antigravity-legacy` kulcs a mai `agent.json` kimenettel; az `install.sh` és az `install.ps1` menüje (két sor, a régi `(deprecated)`, figyelmeztetés + `[i/N]` megerősítés, nem-interaktívan `--force`), az `agy --version` alapú „(ajánlott)” jelölés, a `--help`, a `LAST_PLATFORM` és a kölcsönös kizárás.
- **P3 — a tükrök kivezetése** (`D2`, `Q1`): a `gemini-agent/` fák és a `sync-gemini-agents.py` törlése; az `install-helper.py`, a `lang-parity-check.py` és az `acceptance-check.sh` 16.4 igazítása. A `P2` után: a tükör csak akkor törölhető, ha a telepítő már a `.md`-ből dolgozik.
- **P4 — a skillek** (`D4`, `Q2`): az ismeretlen subagent ága egy helyen, beemelve minden subagentet hívó skillbe, HU+EN, a `lang/` blokk; a `05:222` szóhasználata; a quick-flow 445 soros korlátja.
- **P5 — dokumentáció:** `platform-integration.md` (útvonal, formátum, két sor, eszköznevek; a `Q4` szerint a headless-állítás javítása), `skills-and-agents.md`, `installation.md`, `ale-spec-directory-structure.md`; HU+EN; és a telepítő CI-elutasításának szövege, kommentje (a mérés tárgya pontosítva, a tiltás marad).
- **P5b — az új Antigravity-telepítés tesztje** (`D8`, az ágens futtatja, a `P5` után, a `P6` előtt): skillek, a 12 subagent egyenként, modell és örökítés, írás/olvasás, `/as-analyze` füstpróba, az ismeretlen subagent ága, a régi sor.
- **P6 — újrajátszás** (`D6`, a Felhasználó indítja): a flowx-projekt újratelepítése; elfogadás: a napló `define_subagent` és felfedező (`find`/`ls`/`view_file` a `.agents/agents/` alatt) hívás nélkül indítja a subagenteket; a subagentek első hívásának bemenete a telepített prompt méretével egyezik; plusz a `list19` `P7` feltételei.
- **P7 — lezárás:** a fejléc, a napló, a meta-prompt (`D5`; a „kézi kapuk” blokkból és a subagent-bekezdésből a `sync-gemini-agents.py` és a gemini-tükör ki).

Ellenőrzés, csomagonként és a végén együtt:
1. `lang-parity-check.py` default + `--strict`, `product-text-check.py`, `docs-tree-check.py`, és a `P3`-ig a `sync-gemini-agents.py --check`.
2. Build a scratchpadbe (Antigravity új + régi, HU+EN; Claude HU+EN): az Antigravity `agent.md`-k törzse bájtra egyezik a Claude-ágens törzsével, a frontmatter és a platformonként eltérő „Recommended Model/Effort” blokk kivételével; a Claude-telepítés bájtra változatlan.
3. A telepítő menüje mindkét szkriptben: a régi sor választása figyelmeztet és megerősítést kér (nemre vissza a menübe); `--platform antigravity-legacy` `--force` nélkül megáll; a régi előzmény `antigravity` értéke az új sort jelenti; a régi sor kimenete tartalmilag egyezik a mai Antigravity-telepítéssel (azonos mezők, azonos `Instructions`-tartalom, azonos `toolNames`-halmaz — a lista sorrendje a mai tükrökben ágensenként eltér, a generálás ezt nem őrzi meg, ezért bájt-egyezés nem várható).
4. A `P5b` tesztjei (`D8`) zöldek.
5. Quick-flow: az `as-quick-flow` telepített mérete ≤ 445 sor; a quick-flow három ágense (`researcher`, `analyzer`, `reviewer`) a `P5b` 2. pontja szerint elindul a telepített definícióból.
6. Az agent-szerződés: a `called_by` listák változatlanok.

## 7. Napló

- **2026-10-06** — a lista megkezdve a Felhasználó kérésére, a flowx `05-analyze` futásának naplórészlete nyomán (*„invoke_subagent … doesn't recognize the analyzer and analyzer-exec agent types”*). Mérve: a CLI az `agent.json`-t nem tölti be, az orchestrátor `define_subagent`-tel újragépel, a tegnapi `plan-fixer` 7 973 B-ot kapott a 76 594 B helyett, kapu-blokk nélkül (2.2–2.3); headless próbákkal: az `agent.md` betöltődik, 84 KB-os prompt egészben megérkezik, több H1 rendben, ismeretlen eszköznévvel az ágens el sem indul (2.4); az `agy` CLI-nek van headless módja (2.5). A `list19` fájljához nem nyúltam; a rá vonatkozó következtetések a 2.6-ban. Fájlt a 20-as listán kívül nem írtam; a scratchpadben a próba-repó (`agyprobe/`) és a changelog maradt.
- **2026-10-06** — a Felhasználó kérésére (*„a telepítőben legyen két sor az antigravity a kérdéses verzió előtt és után … a régi választása esetén figyelmeztetés … a régi mellett zárójelben deprecated”*) a 6. téma felvéve: `L20-D7` (két menüsor, `antigravity` / `antigravity-legacy` kulcs, a régi `(deprecated)`, figyelmeztetés és `[i/N]` megerősítés, nem-interaktívan `--force`; a határ az `agy` 1.2.11). Ágens-javaslat a kéréshez: az `agy --version` alapú „(ajánlott)” jelölés, és hogy a régi előzményben álló `antigravity` az új sort jelentse. Módosult: `D1` (az `agent.json` csak a régi sorban), `D2`/`Q1` (a telepítő a régi sor `agent.json`-ját is a `.md`-ből állítja elő), `P2`, az ellenőrzés 3. pontja.
- **2026-10-06** — a Felhasználó kérdésére (*„tényleg van headless mód?”*) a 2.5 kiegészítve: kijelző, TTY és stdin nélkül is lefut (shell-parancs, JSON, `exit 0`); érvénytelen modell → `exit 1`; engedély nélküli eszköz → `exit 0` csak figyelmeztetéssel (a kilépési kód CI-ben nem verdikt); a CI-hitelesítés nem mért.
- **2026-10-06** — `Q4` lezárva a Felhasználó döntésével (*„ezeket vedd fel a 21-es listába”*): a CI-ágens felvétele és a hozzá tartozó mérések (hitelesítés, telepítés, engedélyek, `ci-run-skill.sh`-ág, valódi CI-futás) a `prompts/improve-list21.md`-be kerültek; itt a téves headless-állítás javítása marad (`P5`).
- **2026-10-06** — `Q1`–`Q3` lezárva (a Felhasználó döntése, mind az ajánlott válasz). Mérve a `Q2`-höz: a `05:208` már kimondja, hogy a subagentet a telepített definíció nevén kell hívni, de az ismeretlen névre nincs ága; a meglévő hibaágak futási hibára szólnak, és a fő ágens átvételét kínálják — ezért a `D4` külön ágat ír elő, átvétel nélkül. A pipálólista a döntések szerint átírva (a tükrök és a `sync-gemini-agents.py` kivezetése tételesen, a skill-hívók listája, a `list19` `P7` beolvasztása a `P6`-ba).
- **2026-10-06** — a Felhasználó kérésére (*„legyen a feladat része az is, hogy teszteled az új gemini skilleket és subagenteket implementáció után”*) a 7. téma felvéve: `L20-D8` és a `P5b` csomag — headless `agy`-teszt a flowx scratchpad-másolatán: a 22 skill látszik és kettő lefut; a 12 subagent egyenként elindul, a telepített prompt utolsó címsorát és az eszközeit visszaadja; modell és örökítés; író/olvasó ágens; `/as-analyze` füstpróba a naplóbeli elfogadással; az ismeretlen subagent ága; a régi sor. A `P6` (a Felhasználó újrajátszása) ettől nem marad el.
- **2026-10-06** — konzisztencia-ellenőrzés a két fájlon (a Felhasználó kérésére). Javítva: a 0. szakasz és a 0.1 elavult mondatai (a döntések állapota, a CI-ágens helye); a `D2` mondatkezdése; a 3. szakasz állapot-bekezdéséből hiányzó `D8`; **a régi sor „bájtra egyezik” elvárása teljesíthetetlen** volt (a mai tükrök `toolNames`-sorrendje ágensenként eltér) → tartalmi egyezés; **az új `agent.md`-törzs „bájtra a Claude-törzs”** elvárása a platformonként eltérő modell-ajánló blokk miatt nem állt meg → a blokk kivételével; a `D8`/1 második skillje (`/as-run-tests`) a projekt teszt-parancsait indítaná → az `/as-cycle-status` marad, a második valódi skill az `/as-analyze` füstpróba; a 6. szakasz `P1`/`P3`/`P4`/`P5`/`P7` sorai és az ellenőrzés 1., 4., 5. pontja a lezárt döntésekhez és a `P5b`-hez igazítva; a pipálólista ugyanígy. Ellenőrizve és rendben: a `researcher` hívói (`00`, `01`, `02`, `03a`, `03b`, `06`, `brainstorm`, `quick-flow`), a 22 telepített skill, a `05:208`/`:212`–`:222`, `07:275`, `08:168`, `install-helper.py:215`, `lang-parity-check.py:285`–`:296` hivatkozások, a changelog-verziók.
