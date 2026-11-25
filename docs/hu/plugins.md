# Pluginok

← [Vissza a főoldalra](../../README-HU.md) · [Oldalindex](README.md)

A keret egy-egy pontját egy **plugin** töltheti ki: egy mappa, amely leírja magát (`plugin.json`), és a keret meghatározott pillanataiban futó kis programokat (hookokat) ad. Így cserélhető például a validálás kódelemzője: a keret maga a Sonart hozza beépített pluginként, de a projekt a saját eszközét is bekötheti, ugyanazon a szerződésen át. Ez az oldal a plugin-modellt írja le — a fajtákat, a helyeket, a `plugin.json`-t, a hookokat és a `result.json`-t, a bekötést a `conventions.md`-ben —, és a végén egy teljes, kicsi példát ad egy saját pluginra.

## Mi a plugin

Egy plugin egy mappa: `plugins/<fajta>/<név>/`, benne a `plugin.json`, a hookok (szokás szerint a `hooks/` alatt) és — ha a plugin a felhasználóhoz vagy egy ágenshez szól — a nyelvi szövegei (`lang/<nyelv>/`). A név kisbetű, szám és kötőjel (`[a-z0-9-]`), és egyezik a mappa nevével.

A séma négy fajtát ismer; **ebben a keret-verzióban csak a `command` működik**:

| fajta | mire való | ma |
|---|---|---|
| `command` | egy külső eszköz egy ponton, életciklussal: előellenőrzés, előkészítés, a parancs futtatása, az ítélet, a lebontás — például egy kódelemző a validálás statikus lépésében | **működik** |
| `agent` | egy ágens | még nem támogatott |
| `skill` | egy skill | még nem támogatott |
| `tool` | egy eszköz | még nem támogatott |

A többi fajta mappája nem hiba, amíg semmi nem hivatkozik rá; ha egy ilyen plugint bekötsz, a betöltés `exit 2`-vel megáll („ebben a keret-verzióban még nem támogatott: …”).

## Hol élnek a pluginok

Két hely van, és **a név a kettő között egyedi**:

| hely | mi van ott | ki tartja |
|---|---|---|
| a keret beépített pluginjai | a telepítő a scriptek mellé teszi: `<platform-scripts-mappa>/plugins/<fajta>/<név>/` (például `.claude/scripts/plugins/command/sonar/`) | a keret — keretfájlok, az újratelepítés frissíti őket ([Installáció](installation.md)) |
| a projekt saját pluginjai | `.alespec-plugins/<fajta>/<név>/` a repó gyökerében | a projekt — **követett**, kézzel másolod be (`plugin add` parancs nincs) |

Ha ugyanaz a név mindkét helyen (vagy két fajta-mappában) áll, a keret nem választ közülük, és nem is írja felül az egyiket a másikkal: a betöltés `exit 2`-vel megáll, és mindkét utat kiírja — nevezd át a projekt pluginját (a mappát és a `plugin.json` `name` mezőjét).

A `.alespec-plugins/` **a projekt kódja**: a kódreview látja, a ciklus kódjának ujjlenyomatába számít, a validálás javító köre viszont nem írhatja (egy javító nem változtathatja meg az ítéletet adó hookot). A telepítő a mappát nem hozza létre, de ha létezik, egy generált `README.md`-t ír bele; az eltávolítás meghagyja.

A látható pluginokat a betöltő mutatja meg:

```bash
python3 .claude/scripts/plugin_loader.py list          # név, fajta, hely; a kódelemzők `analyzer` jelöléssel, a hibás plugin sorában a hiba
python3 .claude/scripts/plugin_loader.py show <név>    # egy plugin ellenőrzött leírása (hibánál exit 2)
python3 .claude/scripts/plugin_loader.py text <név> setup_interview   # a plugin egy nyelvi szövegének útja, a projekt nyelvén
```

## A `plugin.json`

| mező | kötelező | jelentése |
|---|---|---|
| `name` | igen | a plugin neve — a mappa neve |
| `kind` | igen | a fajta — a szülőmappa neve (`command`) |
| `version` | igen | a plugin verziója (szabad szöveg, például `0.1.0`) |
| `description` | igen | egy mondat, nyelvenként: `{"hu": "…", "en": "…"}`, legalább egy nyelvvel |
| `phases` | nem | melyik fázisban állhat a sora: `implement`, `validate` (alap: `["validate"]`) |
| `analyzer` | nem | `true`: a plugin kódelemző — a `Kódelemző` mező csak ilyen plugin sorát nevezheti meg |
| `hooks` | nem | hook → a fájl útja a plugin mappájához képest (`check`, `setup`, `command`, `verdict`, `teardown`, `forget-cycle`); a `verdict` értéke lehet `builtin:exit-code` vagy `builtin:sarif` is; a hiányzó `verdict` = `builtin:exit-code` |
| `sarif` | a `builtin:sarif`-hez | `{"file": "{round}/<fájl>.sarif", "threshold": "high"}` — a SARIF-fájl (helyőrzők: `{round}`, `{out}`, `{cycle}`) és a küszöb (`info` · `low` · `medium` · `high` · `critical`) |
| `items` | nem | a tételek alapértéke: `fixer` (`as-implement-fixer` — az alap —, `as-review-fixer` vagy `none`) és `blocking` (alap: `true`) |
| `settings` | nem | a plugin saját beállításai (a keret nem értelmezi; a Sonaré például a beállításfájl és a CI-változók neve) |
| `texts` | nem | a nyelvi szövegek útja, `{lang}` helyőrzővel: `setup_interview` (a beállító interjú), `conventions_section` (a `conventions.md` szakasz-sablonja), `fix_guide` (a javító ágens útmutatója) |

A betöltő minden mezőt ellenőriz (a kötelező mezőket, a név és a fajta egyezését a mappával, a hookok fájljának létét, a fázisokat, a javító nevét), és az első hibánál `exit 2`-vel áll meg, a hellyel.

## A hookok

A hookokat a `static-checks.py` futtatja, külön folyamatban, **a repó gyökeréből**: a `.py` hookot ugyanazzal a Pythonnal, minden mást futtatható fájlként. A keret scriptjeinek mappája a `PYTHONPATH` elején áll, így egy Python-hook a keret moduljait is importálhatja. Egy hook futási ideje legfeljebb a `static-checks.py` `--timeout`-ja (alap: 1800 s).

| hook | mikor fut | mit kap, mit ad |
|---|---|---|
| `check` | minden sor futtatása előtt, és a `static-checks.py --check` módban (az `/as-project-setup` lezáró kapuja és a központi CI előellenőrzése) | az argumentuma `--ci` vagy `--local`; ellenőrzi, hogy a plugin futtatható-e (beállítás, eszköz, elérhetőség) — futtatás nélkül |
| `command` | a sor parancsa előtt | a stdin-en a tábla `Parancs` cellája (a `{round}` és a `{cycle}` kitöltve), a stdout-on a futtatandó parancs (üres kimenet: a cella marad) |
| `setup` | a parancs előtt | a stdin-en a futtatandó parancs; előkészít (például elindít egy szervert) |
| *(a parancs)* | — | a keret futtatja; a kimenete a kör mappájába kerül (`static-<sor>.log`) |
| `verdict` | a parancs után | `AS_EXIT` (a parancs kilépő kódja) és `AS_LOG` (a napló útja); a `result.json`-t írja |
| `teardown` | a validálás végén — a PASS és a megállás ágán is (`static-checks.py --teardown`) | lebont (például leállítja, amit a `setup` indított) |
| `forget-cycle` | a ciklus lezárásakor és átszámozásakor (`static-checks.py --forget-cycle <ciklus>`) | elfelejti a ciklus nyomát (a Sonar például a ciklus kulcsát törli); hibatűrő: a hibája egy figyelmeztető sor |

Egy sor menete tehát: `check` → `command` → `setup` → a parancs → `verdict`. Minden hook választható; a hiányzó hook lépése kimarad.

**A hookok környezete:**

| változó | jelentése |
|---|---|
| `AS_PLUGIN_DIR` | a plugin mappája |
| `AS_PLUGIN_NAME` | a plugin neve |
| `AS_ROUND_DIR` | a validálási kör mappája (üres, ha a mód nem futtat sort, például `--check`) |
| `AS_OUT_DIR` | a sor kimeneti mappája a kör mappáján belül: `<kör-mappa>/plugins/<sor>/` — ide kerül a `result.json` és a plugin riportja |
| `AS_CYCLE` | a ciklus (`cycle-NN`) |
| `AS_PHASE` | a fázis (`implement` vagy `validate`) |
| `AS_RUN` | `local` (a fejlesztő gépén, a CI `--local` köre is) vagy `ci` (a központi CI) |
| `AS_CONVENTIONS` | a `conventions.md` útja |
| `AS_ROW` | a statikus tábla sorának neve (egy plugin több sorba is köthető) |
| `AS_LANG` | a projekt nyelve (`hu` / `en`) |
| `AS_SCRIPTS_DIR` | a keret scriptjeinek mappája |
| `AS_EXIT`, `AS_LOG` | csak a `verdict`-nek: a parancs kilépő kódja és a naplója |

**A kilépő kód minden hooknál:**

| kód | jelentése | a sor ítélete |
|---|---|---|
| `0` | rendben | a futás megy tovább (a `verdict`-nél: a `result.json` dönt) |
| `2` | konfigurációs hiba — a projekt beállítása hiányos vagy hibás | `STOP`: a futás megáll, ember kell |
| `4` | környezeti hiba — az eszköz, a szerver vagy a hálózat nem érhető el | `ENV`: nem javítható a kódban |
| `10` | a plugin ebben a futásban nem fut (például a beállítása kimondta) | `SKIPPED`: nem bukás és nem tétel; a riport sora „nem fut — <ok>” |

Más kód (például egy elszállt script `1`-e) környezeti hibának számít. A `2`, `4` és `10` okát a hook kimenetének utolsó sora adja — írj oda egy érthető mondatot.

## A `result.json`

Minden statikus sor ítélete egy `result.json` a kör mappájában: `<kör-mappa>/plugins/<sor>/result.json` (a **sor** nevével). A plugin `verdict` hookja írja (az `AS_OUT_DIR`-be); a beépített ítéletek — a kilépő kód és a `sarif:` — ugyanilyet írnak.

| mező | jelentése |
|---|---|
| `plugin` | a plugin neve |
| `verdict` | `PASS` · `FAIL` · `ENV` · `STOP` · `SKIPPED` |
| `reason` | egy mondat — a nem-`PASS` ítéletnél kötelező |
| `items[]` | a tételek; tételenként: `id` (**stabil** azonosító — a leállási számláló erre egyezik, ugyanaz a hiba két körben ugyanazt kapja), `title`, `blocking` és `fixer` (hiányzáskor a `plugin.json` `items` alapértéke), választhatóan `severity` (`info` … `critical`), `location` (`fájl:sor`), `evidence` (bizonyíték-fájl, **a kör mappáján belül**) és `threshold` (`true`: a tétel egy küszöb, nem egy konkrét találat) |
| `artifacts[]` | a plugin további kimenetei (például a riportja) |

**A blokkoló tételek a kör bukott elemei:** a validálás munkalistájába kerülnek, tételenként a `fixer` mező javítójával (`as-implement-fixer` vagy `as-review-fixer`; egy `none` javítójú tétel nem javítható — a hurok megáll). A javító a tétel `evidence`-ét és — ha a plugin ad ilyet — a plugin javítási útmutatóját (`fix_guide`) kapja. A nem blokkoló tétel csak a riportba kerül.

**Érvénytelen `result.json`:** a hiányzó fájl, a hibás JSON, az ismeretlen ítélet, az indok nélküli nem-`PASS` ítélet, az `id` vagy `title` nélküli tétel, a kör mappáján kívüli bizonyíték és a blokkoló tétel nélküli `FAIL` (a javító hurok nem kapna munkát) a sort `STOP`-ra állítja (`exit 2`), az okot megnevezve.

## A bekötés a `conventions.md`-ben

Egy plugin akkor fut, ha a `conventions.md` `## Statikus és biztonsági ellenőrzések` táblájának egy sora köti be: a `Bukás` cella értéke `plugin: <név>`.

```markdown
## Statikus és biztonsági ellenőrzések

| Ellenőrzés | Parancs | Bukás | Fázis |
|---|---|---|---|
| sonar | `sonar-scanner -Dsonar.projectKey={sonar_key} -Dsonar.host.url={sonar_url}` | `plugin: sonar` | validate |
| lint | `npm run lint` | kilépő kód ≠ 0 | implement, validate |
```

A sor `Fázis`-a csak a plugin `phases`-ában felsorolt fázis lehet (más érték `exit 2`). A `Parancs` cella a plugin `command` hookjához megy; ha nincs ilyen hook, a keret szó szerint futtatja.

**A kódelemző.** A `conventions.md` kötelező `## Kódelemzés` szakaszának egyetlen mezője mondja meg, melyik sor a projekt kódelemzője:

```markdown
## Kódelemzés

- **Kódelemző:** `sonar`
```

Az érték a statikus tábla egy (vagy vesszővel több) sorának neve — a sor ítélete `plugin: <név>` egy `"analyzer": true` pluginnal, vagy `sarif: …`, a `Fázis`-a `validate` —, vagy kimondva `none — <ki, mikor, miért>`; `undecided` nem lehet. A `conventions-check.py values` méri, és ehhez mér a validálás DoD-ja is: „minden teszt, a kódelemző (ha nem `none`) és a kódreview is átment”. A részletek: [Minőségi kapuk — Kódelemzés](quality-gates.md#kódelemzés).

**Az előellenőrzés.** A bekötött pluginok `check` hookját futtatás nélkül is meghívhatod — ugyanezt teszi az `/as-project-setup` lezáró kapuja és a központi CI előellenőrzése:

```bash
python3 .claude/scripts/static-checks.py --check
```

A központi CI ugyanezt `--ci`-vel hívja (a plugin ilyenkor a CI beállításait nézi — a Sonar például a `Sonar mode in CI` mezőt és a CI-változókat); a kilépő kód a hookoké (`0` · `2` · `4`), a `10` itt „nem fut” sor, nem hiba.

Az `/as-project-setup` a kódelemző kérdésénél a `plugin_loader.py list`-ből ajánl; ha egy plugint választasz, a plugin beállító interjúját (`setup_interview`) kérdezi végig, és ha a plugin ad szakasz-sablont (`conventions_section`), a szakaszt is ebből írja a `conventions.md`-be.

## A beépített Sonar-plugin

A Sonar (SonarQube / SonarCloud) a keret beépített `command` pluginja, kódelemző jelöléssel (`plugins/command/sonar/`). Minden hookot használ: a `check` a beállítást és a szerver elérhetőségét nézi (`local` módban a keret saját konténerét is elindítja), a `command` a scanner parancsába a futás szerinti címet és kulcsot írja, a `setup` `local` módban a ciklus első elemzése előtt az alap-scant futtatja, a `verdict` a Quality Gate-et az API-ból kérdezi, a `teardown` leállítja a konténert, a `forget-cycle` a ciklus kulcsát törli. A beállításai a `conventions.md` `## Sonar minőségellenőrzés` szakaszában (a két mód-mező), a `.alespec-env/sonar.env`-ben és a `.alespec-secrets/`-ben élnek — ezt a szakaszt a plugin beállító interjúja tölti ki, és csak akkor áll, ha a Sonar be van kötve. A riportja: `<kör-mappa>/plugins/sonar/sonar-report.md`. A kézi parancssora (`mode`, `check`, `effective-mode`, `reachable`, `ensure-local`, `stop-local`, `init-local`, `delete-key`) a plugin `hooks/sonar_common.py`-jában van. A beállítása — a módok, a cím, a kulcs és a token helye, a scanner nyelvenkénti beállítása, a lefedettség: [A Sonar-plugin beállítása](sonar-plugin.md); az ítélet részletei: [Minőségi kapuk — A Sonar mint beépített plugin](quality-gates.md#a-sonar-mint-beépített-plugin).

## Példa: egy saját kódelemző

Egy Python-projekt a `ruff` lintert akarja kódelemzőként bekötni úgy, hogy minden találat külön tétel legyen, saját azonosítóval. A plugin két fájl:

```text
.alespec-plugins/
└── command/
    └── ruff/
        ├── plugin.json
        └── hooks/
            └── verdict.py
```

`.alespec-plugins/command/ruff/plugin.json`:

```json
{
  "name": "ruff",
  "kind": "command",
  "version": "0.1.0",
  "description": {
    "hu": "A ruff linter mint kódelemző: minden találat egy tétel.",
    "en": "The ruff linter as a code analyzer: every finding is one item."
  },
  "phases": ["validate"],
  "analyzer": true,
  "hooks": {"verdict": "hooks/verdict.py"},
  "items": {"fixer": "as-implement-fixer", "blocking": true}
}
```

`.alespec-plugins/command/ruff/hooks/verdict.py` — a parancs JSON-kimenetét (a naplót) olvassa, és a `result.json`-t írja:

```python
#!/usr/bin/env python3
"""A ruff-plugin ítélete: a ruff JSON-kimenetéből tételenként egy blokkoló tétel."""
import json
import os
import sys
from pathlib import Path

out_dir = Path(os.environ["AS_OUT_DIR"])
log = Path(os.environ["AS_LOG"])
name = os.environ.get("AS_PLUGIN_NAME", "ruff")

if os.environ.get("AS_EXIT") != "0":
    # a parancs `--exit-zero`-val fut: a nem nulla kód azt jelenti, hogy a ruff el sem indult
    print(f"a ruff nem futott le (kilépő kód {os.environ.get('AS_EXIT')}) — lásd: {log}")
    sys.exit(4)
try:
    findings = json.loads(log.read_text(encoding="utf-8") or "[]")
except ValueError:
    print(f"a ruff kimenete nem JSON: {log}")
    sys.exit(4)

items = []
for f in findings:
    path = os.path.relpath(f["filename"])
    line = f["location"]["row"]
    items.append({
        "id": f"ruff: {f['code']} {path}:{line}",   # stabil: a számláló erre egyezik
        "title": f"{f['code']} {f['message']}",
        "location": f"{path}:{line}",
        "evidence": str(log),                         # a napló a kör mappájában áll
    })

result = {"plugin": name, "verdict": "FAIL" if items else "PASS", "items": items, "artifacts": []}
if items:
    result["reason"] = f"{len(items)} ruff-találat"
out_dir.mkdir(parents=True, exist_ok=True)
(out_dir / "result.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
sys.exit(0)
```

A bekötés a `conventions.md`-ben — egy sor a statikus táblában és a kódelemző mező:

```markdown
| ruff | `ruff check --output-format=json --exit-zero .` | `plugin: ruff` | validate |

## Kódelemzés

- **Kódelemző:** `ruff`
```

A próba:

```bash
python3 .claude/scripts/plugin_loader.py show ruff                 # a plugin.json ellenőrzése
python3 .claude/scripts/static-checks.py --check                   # a bekötött pluginok előellenőrzése
python3 .claude/scripts/conventions-check.py values                # a Kódelemző mező is
python3 .claude/scripts/static-checks.py --round-dir /tmp/ruff-proba --only ruff   # egy futás; az ítélet: /tmp/ruff-proba/plugins/ruff/result.json
```

A plugin mappáját commitold: a `.alespec-plugins/` a projekt kódja, a csapat és a központi CI is ebből futtat. (A `.claude/scripts/` a Claude Code útja; más platformon a platform scripts-mappája.)

## Lásd még

- [Minőségi kapuk, döntési napló és review](quality-gates.md) — a kódelemzés a validálásban és a Sonar-plugin részletei;
- [conventions.md — Projekt konvenciók](conventions.md) — a statikus tábla és a `## Kódelemzés` szakasz;
- [Az önjavító hurkok](self-healing-loops.md) — hogyan lesz a blokkoló tételből javítási munka;
- [Installáció](installation.md) — a telepített `plugins/` fa és a `.alespec-plugins/` mappa;
- [Hibaelhárítás](troubleshooting.md) — ha egy plugin betöltése vagy ítélete megáll.
