> Generált fájl — a telepítő minden futáskor felülírja; a saját jegyzetet tedd másik fájlba.

# `.alespec-plugins/` — a projekt pluginjai: kód és példányok

Ez a mappa a **projekté**, és **követett**: a projekt plugin-**kódja** (`src/`) és **példányai** (`instance/`) állnak benne, minden telepített ágensé közösen. Az `instance/` egy mappája egy példány: `.alespec-plugins/instance/<NN>-<név>/config.json` (például `01-sonar-local/config.json`); az `mcp` és az `agent` példány mellett az `instructions.md` is itt áll. A céges tudásbázis olvasását (a forrás-pontokon) és a standard szerinti review-t (`validate_scan`) a `knowledge-base` példány végzi: a feladata a kódjában van, ezért `instructions.md` csak a projekt saját fókuszához kell. A `jira` példány a ciklus jegyeit a `cycle-sources.md`-ből is veheti (`issues_from: cycle-sources`), és a `transition_map`-pel a ciklus pontjain lépteti őket; a nem léptethető jegyek `⚠` sorként jelennek meg. A `knowledge-base` példány, a `jira` olvasó és a `confluence-docbridge` `design-input` példánya az `/as-brainstorm` kérdéseire is válaszol (a `brainstorm_sources` pont; a beállításuk köti ide őket): a válaszaik a git elől rejtett `.as-brainstorm/plugins/`-ba kerülnek. A `confluence-docbridge` kódból szerepenként egy példány áll, közös Confluence-fiókkal és tokennel: a `design-input` példány a `conventions.md` LLD- (és HLD-) sorában álló Confluence-oldalt minden tervező fázisban élőben olvassa (a ciklus forrás-pontjain és a `before_doc_sync`-en; a szövege a repóba nem kerül be); a `doc-sync` példány az `/as-doc-sync` zöld kapuja után (`after_doc_sync`) a `docs-generated/` dokumentumait a `conventions.md`-ben megadott projekt-mappa alatti saját Confluence-mappáiba teszi fel; ha nem sikerül, `⚠` sor jelzi, és `--only <példány>`-nyal pótolható.

## Kód és példány

- **A plugin kódja** a `src/<kód>/` mappában van — keretfájl, minden ágensé közös; ne szerkeszd. A keret gyári pluginjai közül az `install-plugin.sh <kód>` telepíti (Windowson `install-plugin.ps1 <kód>`), az ale-spec repóból futtatva; az `install-plugin.sh --list` felsorolja őket, a `--uninstall <kód>` eltávolít egy kódot (a rá épülő példányok maradnak). A keret telepítője mindig telepíti az alap-pluginokat: `agent`, `command`, `mcp` és `sonar-local` (ezek nem távolíthatók el). Saját plugin-kódja a projektnek nincs.
- **A példányt** a `./alespec plugin` parancsai hozzák létre (`setup <kód>`), állítják be (`update <példány>`), kapcsolják be és ki (`enable` / `disable`), és veszik le (`unset`) — kézzel ne írd. Egy kódból több példány is lehet (két MCP-szerver, két `command`-ellenőrzés). Az egy beállításban együtt létrejött példányok (pl. a jira olvasó, léptető és Done példánya) az `instance/groups.json`-ban egy **csoport**: az `update <példány> --group` a közös beállításukat egyben módosítja, az `unset <példány> --group` egyben leveszi őket; a fájlt a parancsok kezelik — kézzel ne írd.

## A `config.json`

```json
{
  "plugin": "<kód>",
  "enabled": true,
  "run": [{"point": "validate_scan", "priority": 10}],
  "teardown": [],
  "timeout": 1800,
  "plugin_settings": {}
}
```

A `plugin` a telepített kódot nevezi meg; a `run` és a `teardown` köti a példányt a fázisok pontjaihoz; a választható `on_fatal` (`stop` | `ask`, csak a `validate_scan`-en) mondja meg, hogy a példány `FAIL_FATAL`-ja megállítsa-e a validálást, vagy a fázis kérdezzen; a `plugin_settings` a pluginé. Titok sosem kerül ide — csak a változó neve, az érték a `.alespec-secrets/`-ben él. A teljes leírás (a pontok, a plugin válasza, a gyári pluginok): a keret dokumentációjának „Pluginok” oldala (`.alespec-docs/plugins.md`), vagy kérdezd az `/as-help`-et.

## A kód része

A példányok (`instance/`) a projekt kódja: a kódreview látja őket, a ciklus kódjának ujjlenyomatába számítanak, és a validálás javító köre nem írhatja át őket. A kód (`src/`) keretfájl: egyikbe sem számít bele.
