# Modellek és effort-szintek automatikus választása

← [Vissza a főoldalra](../../README-HU.md) · [Oldalindex](README.md)

> **Elv: maximális token-megtakarítás.** Minden lépés a hozzá **elégséges legolcsóbb ágensen** fut; a drága modellt és a mély reasoningot csak ott költjük, ahol nélkülözhetetlen. A minőséget nem a modell ereje adja, hanem a **szigorú kontraktusok** (kötelező ellenőrzőlisták, „csak összefoglaló", determinisztikus scriptek).

A hangolás **két független tengelyen** történik:
- **Modell** — *melyik* modell fut (tier: `deep_reasoning_agent` / `default` / `research_agent`).
- **Effort** — *mennyi* reasoning/thinking-tokent éget (`high` / `medium` / `low`).

A kettő **nem esik egybe**: pl. a fixerek a `default` **modellen** futnak, de **`low` efforton**, mert pontos, előre azonosított hibalistát kapnak — nem nekik kell felfedezni a problémát.

**Modell-tier — ki mit kap:**

| Tier (`models.json` kulcs) | Ki kapja | Claude / Antigravity / Copilot / Cursor / Codex | Miért ez a tier |
|---|---|---|---|
| `deep_reasoning_agent` (legdrágább) | `as-analyzer` (05) és a plugin-alágensek közül az `as-plugin-agent-high` — iterációnként **három párhuzamos elemzés**, elemzésenként szeletelt bemenettel | `claude-opus-4-8` / `pro` (tier) / `Claude Sonnet 5.5` / `claude-opus-5-5-high` / `gpt-5.6-sol` | Kereszt-fázisos konzisztencia-**diagnózis** (spec/plan/tasks/conventions) — a legmélyebb reasoning; egy itt vétett hiba a legdrágább downstream (rossz diagnózisra rossz kód épül). |
| `default` | **minden más:** orchestrátor-skillek (05, 07…), a 4 fixer (`spec`/`plan`/`tasks`/`implement`-fixer), `as-reviewer`, `as-test-reviewer`, `as-review-fixer`, `as-doc-sync-planner`, `as-test-runner`, `as-plugin-agent-medium` | `claude-sonnet-5` / `flash` (tier) / `Claude Haiku 5.5` / `claude-sonnet-5` / `gpt-5.6-luna` | A fixerek **kész, pontos hibalistát** kapnak (megoldás/eszkaláció, nem felfedezés); az orchestrátorok bookkeeping-et végeznek (marker, számláló, routing) a subagent **kész** jelentése alapján — nem diagnózis. |
| `research_agent` (legolcsóbb) | `as-researcher` (00/01/02/03/06 + `as-brainstorm`, `as-report-bug`, `as-report-alespec-issue`), `cycle-status` skill, `as-plugin-agent-low` | `claude-haiku-4-5-20251001` / `flash` (tier) / `Claude Haiku 5.5` / `claude-sonnet-5` (low) / `gpt-5.6-luna` (low) | Tiszta grep/glob/read fan-out, ill. determinisztikus script-futtatás — **nulla tervezési ítélet**; a „csak összefoglaló, soha nyers fájltartalom" kontraktus véd. Antigravityn nincs olcsóbb tier a `flash`-nél, ezért ott a `default` tierrel esik egybe; Cursorban nincs Haiku, ott a `default` Sonnet 5 fut `low` efforton. Codexen minden bejelentkezéssel elérhető legolcsóbb modell a `gpt-5.6-luna` (a `gpt-5.4-mini` ChatGPT-fiókkal nem fut — mérve 2026-10-11-én), ezért ott a tier a `default`-tal esik egybe, `low` efforton. |

**Effort-leosztás — mennyi reasoning:**

| Effort | Ki kapja | Miért |
|---|---|---|
| `high` (default effort) | `as-analyzer`, `as-plugin-agent-high`, és minden nem-felülírt agent | Nyílt végű felfedezés/diagnózis, ahol a mély reasoning fizet. Ez a **biztonságos alapértelmezés** (a `models.json` `default` effortja). |
| `medium` | `as-reviewer`, `as-test-reviewer`, `as-doc-sync-planner`, `as-plugin-agent-medium` | Ítéletet igényel, de **kötött szempontlista** mentén (nem nyílt felfedezés): az `as-reviewer` a kód-review listáját, az `as-test-reviewer` a `test-conventions.md` elvárásait, a spec-et és a tervet veti össze a tesztekkel. |
| `low` | a 4 fixer + `as-review-fixer`, `as-test-runner`, `as-researcher`, `cycle-status`, `as-plugin-agent-low` | Pontos hibalistát célzottan javító, ill. tisztán mechanikus munka — a reasoning-mélység itt nem fizet, csak tokent éget. |

**Egy szándékos kivétel:** az `as-test-runner` mechanikus (csak teszteket futtat — unit, komponens, E2E; a validálás ellenőrzéseit, köztük a kódelemzést, a pont-futtató, a `plugin-run.py` futtatja a `validate_scan` pont plugin-példányaival, nem ő), mégis `default` **modellen** (nem a legolcsóbbon) fut — a több lépéses Bash-orchesztráció (portütközés, config-visszaállítás) és a projektenként eltérő teszt-kimenet megbízható, **konzisztens tesztnevű** összegzése kritikus: egy elgépelt név csendben elronthatná a 07-hurok bukás-számlálóját: a javítási kísérletek számolása és a „két javítás után is visszajövő elem” felismerése a tételek nevén áll. (Az effortja viszont `low` — a pontosság formakövetés, nem reasoning-mélység kérdése.)

**A három plugin-alágens.** Az `agent` gyári plugin példányai ([Pluginok — `agent`](plugins.md#agent)) három előre telepített alágens egyikét hívják: `as-plugin-agent-low`, `as-plugin-agent-medium`, `as-plugin-agent-high`. A három ugyanaz a vékony, csak olvasó futtató, csak a modell-tierjük és az effortjuk más (a fenti táblák szerint: `research_agent` / `default` / `deep_reasoning_agent`, `low` / `medium` / `high`); az effortot a `models.json` platformonkénti saját soruk adja. A példány a configjában csak a szintet választja (`plugin_settings.subagent`: `low` · `medium` · `high`, kötelező, alapérték nélkül), modellnevet nem — a config a platformok közt közös, a modellnév platformonként más; így egy példány átállítása egy config-mező, és példányonként nem keletkezik alágens-fájl.

**Konfiguráció és telepítés:**
- **Forrás:** [`prompts/models.json`](../../prompts/models.json) — platformonként (`claude` / `antigravity` / `copilot` / `cursor` / `codex`) a 3 tier `{model, effort}` objektumként, plusz a defaulttól eltérő agentek **saját nevű sorként** (csak az `effort` mezővel; a modelljük a `default` tierből jön). Az `install-helper.py` `AGENT_MODEL_KEYS` szótára rendeli az `as-analyzer`/`as-researcher`/`cycle-status` stemeket a tierekhez (az `as-analyzer-exec` szándékosan nincs benne: a kapu leltára készen adja neki a jelölteket, tehát `default` tieren fut); ami nincs sem itt, sem saját sorként a `models.json`-ban, `default` modellt és `default` (=`high`) effortot kap.
- **Beírás telepítéskor** (`./install.sh`): Antigravity → az `agent.md` frontmatter `model` mezője (a deprecated régi sorban az `agent.json` `"model"` kulcsa), **tier-értékkel** (`pro` / `flash` / `inherit`); Claude Code → az agent-fájl YAML frontmatter `model` + `effort` mezője; Copilot → `model` + `reasoning-effort` (a Copilot az egyéni ágens effortját ebből a kulcsból olvassa, az `effort`-ot nem); Cursor → az agent-fájl YAML frontmatter `model` mezője, **modell-azonosítóval és zárójeles paraméterrel**: `model: claude-opus-5[effort=high]` (a Cursor nem ismer külön `effort:` mezőt); Codex → a `.codex/agents/<név>.toml` `model` + `model_reasoning_effort` kulcsa (+ read-only agenteknél `sandbox_mode = "read-only"`).
- **A skillek** (orchestrátor fő ágensek, nem subagentek) **sem `model`-t, sem `effort`-ot nem kapnak** — egyetlen platformon sem. A skill-szintű `model` ugyanis **nem része az Agent Skills alap-szabványnak** (az csak `name`/`description`/`license`/`compatibility`/`metadata`/`allowed-tools`), hanem Claude Code-kiterjesztés, amit a célplatformokon a modellváltás **nem, vagy nem megbízhatóan** követ:
  - **Codex:** a SKILL.md csak `name` + `description`-t ismer → egy `model` inert.
  - **Copilot:** a `SKILL.md` `model` mezőjét nem veszi figyelembe (mérve: a skill a munkamenet modelljén fut) → inert. Az `.agent.md` `model` mezője viszont hat: a `models.json` `copilot` blokkja a subagentekre érvényes, a skillekre nem.
  - **Antigravity:** a `model` az *agent* frontmatter mezője, a skillé nem → inert.
  - **Cursor:** a `model`-kiterjesztést legfeljebb részlegesen ismeri → nem garantált.
  - **Claude Code:** a dokumentáció ígéri a skill-`model` váltást, de a valóságban **runtime-ban nem hat** ([anthropics/claude-code #45191](https://github.com/anthropics/claude-code/issues/45191), „not planned"-ként lezárva).
  Mivel egy beírt skill-`model` a legjobb esetben inert, a legrosszabban félrevezető (nem létező képességet sugall), **sehová nem injektáljuk**. A modell-hangolás **kizárólag az agentek/subagentek** szintjén hat megbízhatóan (Claude subagent `model`/`effort`, Codex `.codex/agents/*.toml` `model`/`model_reasoning_effort`) — ott marad meg.
- **Effort natív támogatása:** Claude Code-ban a subagent `effort:` frontmatter-mező, Codexben a `.codex/agents/*.toml` `model_reasoning_effort` mezője **natívan hat** (a fájl értéke elsőbbséget élvez). A Copilot a `reasoning-effort:` frontmatter-kulcsot olvassa — a telepítő ezt írja. Az Antigravity sémájában nincs `effort` mező, ott az érték **látható ajánlás** („Recommended Effort" alert). A Cursor `model` mezője viszont natív — ott az effort is natívan hat a `[effort=...]` paraméterben. Fontos: a Cursor a **modell-azonosítót** várja (`claude-opus-5`), nem megjelenített nevet („Opus 4.8"); érvénytelen azonosítónál csendben a szülő ágens modelljére esik vissza. Cursornál a read-only agentek (`as-analyzer`, `as-analyzer-exec`, `as-researcher`, `as-doc-sync-planner`) `readonly: true`-t, Codexnél `sandbox_mode = "read-only"`-t kapnak.
- **Manuális váltás:** ha nem a telepített ágensekre támaszkodsz, kövesd a fenti leosztást a CLI/IDE modell- és effort-választójában.

**GitHub Copilot — a költség, a munkamenet modellje és a fázisonkénti effort.** A Copilot kreditben számol, és a fő munkamenet a költség döntő része (a subagentek elenyészőek) — a hossza és a modellje dönt. Ezért Copilot alatt:

- **A subagentek:** a `default` tier `Claude Haiku 5.5` (medium), az `as-analyzer` `Claude Sonnet 5.5` (high), az `as-researcher` `Claude Haiku 5.5` (low); az ágensenkénti effortok maradnak. Az `.agent.md`-be `model:` és `reasoning-effort:` kerül.
- **A fő munkamenet:** a skillek nem kérhetnek modellt, ezért a telepítő a tároló `.github/copilot/settings.json`-jába írja a munkamenet alapját — `model: claude-haiku-5.5`, `effortLevel: medium` —, a fájl többi kulcsához nem nyúl. Ha ott már más érték áll, a telepítő figyelmeztet és megkérdezi, megtartod-e (részletek: [Telepítés](installation.md)). A Copilot ezt csak megbízható (trusted) tárolóban olvassa: interaktív indításkor a CLI rákérdez (a „Yes” után érvényes), egy `copilot -p` futásban a `--trust-folder` kapcsolóval — enélkül a munkamenet a CLI saját alapmodelljén fut.
- **A fázisonkénti effort:** a spec- és a terv-írás (`/as-write-spec`, `/as-write-code-plan`, `/as-write-test-plan`) `high`, minden más `medium`. A skill ezt nem tudja kérni, és a `/clear` sem állítja át — ezért ha a következő fázis szintje más, a záró üzenet a `/clear` helyett az újraindítás sorát adja: `copilot --model claude-haiku-5.5 --reasoning-effort high`, utána a parancs.
- **Kredit-korlát:** a munkamenet `/limits set max-ai-credits <n>` paranccsal, indításkor `--max-ai-credits <n>` kapcsolóval korlátozható.

**Antigravity-specifikum — a `model` mező TIER, nem modellnév** ([Antigravity: Subagents](https://antigravity.google/docs/subagents))

Az Antigravity custom agent sémájában a `model` mező **modell-tiert** vesz fel, nem konkrét modell nevét:

```
model: pro       # a legerősebb tier
model: flash     # gyors/olcsó tier
model: inherit   # a szülő ágens modellje (alapértelmezés)
```

- **A modellnév érvénytelen.** A korábban beírt `"model": "Claude Opus 4.6"` nem tier → a subagent az `inherit` alapértelmezésre esik vissza, azaz **a szülő ágens modelljén fut** (jellemzően Flash-en). Ez néma: a fájlban ott a „helyes" modellnév, a futás mégis a szülőé — pontosan ezért futott az `as-analyzer` Flash-en akkor is, amikor a definíciójában Opus szerepelt.
- **`effort` mező nincs a sémában.** A tier maga hordozza a képesség-szintet; az `effort` értéket ezért csak **látható ajánlásként** (alert) írjuk ki, a frontmatterbe nem. Ennek egy következménye van a leosztásban: mivel a `flash`-nél nincs olcsóbb tier, a `research_agent` és a `default` **ugyanazt kapja** — az effort-alapú megkülönböztetés itt nem érvényesíthető gépiesen.
- **Tier-leképezés:** `deep_reasoning_agent` → `pro`, `default` és `research_agent` → `flash`.
- **Mire old fel a tier `-p` módban** (mérve 2026-10-06, OAuth-tal, a beszélgetés-adatbázisból): a `flash` → `gemini-3.8-flash-tiered`, a **`pro` → `gemini-3.1-pro-low`** — a Pro **alacsony** gondolkodási szintje, bár a `models.json` a `deep_reasoning_agent`-nek `effort: high`-ot ad (a sémában nincs `effort`, a tier nem hordozza).
- **A CI fő ágensének modellje** a `models.json` `antigravity.ci_agent` bejegyzéséből jön — nem tier, hanem az `agy` CLI-azonosítója (alap: `gemini-4-hydrogen-medium`); lásd lent: *A CI fő ágensének modellje — `<platform>.ci_agent`*.

> A telepítő az ágenst `.agents/agents/<név>/agent.md` alakban írja (YAML frontmatter + a prompt). A régi `.agents/agents/<név>/agent.json` formátumot az `agy` mérve **nem** tölti be (2026-10-06, `agy` 1.3.0): az ágens nem jelenik meg a hívhatók közt, és a hívó a promptját maga írja újra, rövidítve. A régi formátum csak a deprecated `antigravity-legacy` telepítő-sorban él, az `agy` 1.2.11 előtti CLI-knek — részletek: [Ágens-specifikus integráció](platform-integration.md).

**A CI fő ágensének modellje — `<platform>.ci_agent`.** A központosított út fő ágense (a `.ci/ci-run-skill.sh` által indított CLI) a modellt és az effortot a `models.json` `<platform>.ci_agent` bejegyzéséből (`model`, `effort`) kapja; a telepítő a bedrótozott CI-ágens szakaszából olvassa, és beégeti a `.ci/ci-run-skill.sh`-ba (változtatás után újratelepítés kell). Az érték itt **nem tier**, hanem a CLI saját azonosítója; `@inherit` = nincs `--model` (a CLI alapértelmezése fut), `null` effort = nincs effort-kapcsoló. Érvénytelen effortnál a telepítés a mező nevével megáll. A futás naplójának „· modell: …” sora és a `--selftest` kiírja a beégetett értéket. A subagentek ettől függetlenül a fenti tierrel futnak.

**Ugyanez a `./alespec` modellje is.** A `./alespec` nem interaktív modellhívásai (`./alespec plugin setup`: az `instructions.md`, az eszközlista, a szabad szöveges kérés) a projekt alapértelmezett ágensével futnak, és a modellt ugyanebből a `ci_agent` párból veszik: a telepítő minden platform nyilvántartásába (`<platform-mappa>/alespec-install.json`) beírja a `ci_agent` kulcsot. A Codexnek nincs CI-ága, a `codex.ci_agent` csak ezt szolgálja (`codex exec -m <m> -c model_reasoning_effort="<e>"`). Az alapértelmezett ágens: `./alespec agent show` — lásd: [Telepítés](installation.md).

| CI-ág | szakasz | alapérték | a CLI kapcsolója | a hiteles lista |
|---|---|---|---|---|
| `claude-code` | `claude.ci_agent` | `claude-sonnet-5-5`, `medium` | `--model`, `--effort` (`low` · `medium` · `high` · `xhigh` · `max`) | `claude --help`; a `claude` szakasz `_model_values` listája |
| `copilot` | `copilot.ci_agent` | `claude-haiku-5.5`, `high` | `--model`, `--reasoning-effort` (`none` · `minimal` · `low` · `medium` · `high` · `xhigh` · `max`) | a Copilot CLI-azonosítója (a `session.model` alakja), nem a megjelenített név (`Claude Haiku 5.5`) |
| `cursor` | `cursor.ci_agent` | `@inherit` (nincs kapcsoló) | `--model '<m>[effort=<e>]'`, ha meg van adva; `auto` mellett effort nem állhat | `cursor-agent --list-models` |
| `codex` (csak a `./alespec`) | `codex.ci_agent` | `gpt-5.6-luna`, `medium` | `-m`, `-c model_reasoning_effort="<e>"` (`none` · `minimal` · `low` · `medium` · `high` · `xhigh`) | `codex exec --help` |
| `antigravity` | `antigravity.ci_agent` | `gemini-4-hydrogen-medium` | `--model` (a gondolkodási szint az azonosító része: `-high` · `-medium` · `-low`; az effort `null`) | `agy models` |

**Miért a leggyorsabb modell a CI-ben:** a PR körének validálása sok rövid modell-körből áll, és a futásidő a körök száma × a válaszidő — egy Pro-modelles kör egy-egy válasza percekig is tartott (egy mért PR-kör 50 perc, ebből ~34 perc 9 lassú válasz). Ezért az alap a leggyorsabb mért modell: 2026-12-07-én (`agy` 1.5.22) egy 300 szavas válasz a közepes szinteken Hydrogennel 23 s, Neonnal 42 s, Carbonnal 48 s volt (a korábbi `gemini-3.8-flash-medium` már nincs az `agy models` listájában). Erősebb modell (pl. `gemini-4-neon-high`) választható, ha a minőség kell; kulccsal (`GEMINI_API_KEY`) csak Gemini-modellek érhetők el, és ingyenes kulccsal a Pro nem fut.

**Cursor-specifikum — a subagent `model` mező** ([Cursor: Subagents](https://cursor.com/docs/subagents))

A Cursor subagent-frontmatter mezői: `name`, `description`, `model`, `readonly`, `is_background`. **Külön `effort:` mező nincs** — a paraméterek a modell azonosítójához tapadnak szögletes zárójellel, vesszővel elválasztva:

```yaml
model: claude-opus-5[effort=high]        # effort= / context= / fast=
model: claude-sonnet-5[effort=low]
model: inherit                            # a szülő ágens modellje (alapértelmezés)
```

Három dolog, ami könnyen félrevisz:

1. **Azonosítót vár, nem megjelenített nevet.** A `model: Opus 4.8` alak nem érvényes; `claude-opus-5` / `claude-sonnet-5` kell.
2. **A modellválasztó UI címkéi nem a frontmatter-forma.** A Cursor felületén látható `claude-opus-5-thinking-high` / `gpt-5.6-sol-medium` stílusú slugok a *picker* nevei; a dokumentált frontmatter-alak az azonosító + `[effort=…]`. Claude-ból a slug-listán csak `-thinking-high` létezik, tehát a `-thinking-low` / `-thinking-medium` alakok érvénytelenek — pont az alacsony effortú agenteknél (fixerek, `as-test-runner`, `as-researcher`) hibáznának.
3. **Az érvénytelen érték NÉMA.** Ha az azonosítót a Cursor nem ismeri fel — vagy felismeri, de nincs hozzá jogosultság (admin letiltotta, a csomag nem tartalmazza, illetve legacy request-alapú csomagnál Max Mode kellene) —, akkor **hibaüzenet nélkül a szülő ágens modelljére esik vissza**. A tünet csak a viselkedésen látszik: pl. az `as-analyzer` látszólag fut, de nem Opus 5-ön.

Emiatt a `models.json` **`cursor` szekciójába mindig modell-azonosítót írj**; az effortot a telepítő fűzi hozzá (`install-helper.py` → `inject_cursor_agent`). Ugyanitt egy tier-eltérés: **Cursorban nincs Haiku**, ezért a `research_agent` a `default` Sonnet 5-öt kapja `low` efforton — ugyanaz a megoldás, mint Antigravityn a Flash-sel.

**A mai Cursor-beállítás: `auto` mindenhol, egy kivétellel.** Cursor Team-en a harmadik feles modellek (`claude-*`, `gpt-*`) külön, kisebb API-keretből mennek, mint a Cursor saját modelljei (Auto keret) — ha minden subagent nevesített modellt kap, a teljes subagent-terhelés az API-keretre esik, és egy validálási ciklus kimerítheti. Ezért a `models.json` `cursor` blokkjában a szintek `auto`-n állnak. **Kivétel az `as-analyzer` szintje** (`deep_reasoning_agent`): rögzített erős modell, **mért** azonosítóval — `claude-opus-5-5-high` („Claude Opus 5.5 1M High”, a `cursor-agent --list-models` listájából). A szintre csak az `as-analyzer` tartozik, és csak az `05` hívja (iterációnként három hatókör, legfeljebb három iteráció): ciklusonként legfeljebb kilenc hívás, a teljes terhelés kis része. Az effort itt az azonosító része (`…-high`), ezért a `models.json`-ban az `effort` `null`. **A telepítő ellenőrzi az azonosítót:** ha a `cursor-agent` elérhető, a telepítés után a `--list-models` listájával veti össze, és hangosan figyelmeztet, ha nincs benne (a Cursor különben csendben mást választana); ha a CLI hiányzik vagy nincs bejelentkezve, egy sorban jelzi, hogy az ellenőrzés elmaradt. Ha az API-keret elfogy, a Cursor a subagentet nem indítja el — ez az ismeretlen subagent ága: a skill megáll, nem pótolja csendben.
