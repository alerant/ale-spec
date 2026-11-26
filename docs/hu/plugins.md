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

A régi, hookos plugin-modell megszűnt: a plugin egy fekete doboz, egy belépési ponttal. A bemenete az `input.json` (a keret írja; a `command` plugin az útját az `AS_INPUT` környezeti változóban kapja), a válasza az `<out_dir>/result.json` (`contract`, `status` — `PASS` · `SKIPPED` · `FAIL_FIXABLE` · `FAIL_FATAL` —, `message`, `items[{id, text}]`, `reports`, `instructions`). A séma a scriptek mellett áll: `plugin-input.schema.json`, `plugin-result.schema.json`; a plugin a keretből csak az `alespec_plugin.py` segédmodult importálhatja.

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
python3 .claude/scripts/plugin-run.py --preflight
```

A központi CI ugyanezt `--ci`-vel hívja (a plugin ilyenkor a CI beállításait nézi — a Sonar például a `Sonar mode in CI` mezőt és a CI-változókat); a kilépő kód a hookoké (`0` · `2` · `4`), a `10` itt „nem fut” sor, nem hiba.

Az `/as-project-setup` a kódelemző kérdésénél a `plugin_loader.py list`-ből ajánl; ha egy plugint választasz, a plugin beállító interjúját (`setup_interview`) kérdezi végig, és ha a plugin ad szakasz-sablont (`conventions_section`), a szakaszt is ebből írja a `conventions.md`-be.

## A beépített Sonar-plugin

A Sonar (SonarQube / SonarCloud) a keret beépített `command` pluginja, kódelemző jelöléssel (`plugins/command/sonar/`). Minden hookot használ: a `check` a beállítást és a szerver elérhetőségét nézi (`local` módban a keret saját konténerét is elindítja), a `command` a scanner parancsába a futás szerinti címet és kulcsot írja, a `setup` `local` módban a ciklus első elemzése előtt az alap-scant futtatja, a `verdict` a Quality Gate-et az API-ból kérdezi, a `teardown` leállítja a konténert, a `forget-cycle` a ciklus kulcsát törli. A beállításai a `conventions.md` `## Sonar minőségellenőrzés` szakaszában (a két mód-mező), a `.alespec-env/sonar.env`-ben és a `.alespec-secrets/`-ben élnek — ezt a szakaszt a plugin beállító interjúja tölti ki, és csak akkor áll, ha a Sonar be van kötve. A riportja: `<kör-mappa>/plugins/sonar/sonar-report.md`. A kézi parancssora (`mode`, `check`, `effective-mode`, `reachable`, `ensure-local`, `stop-local`, `init-local`, `delete-key`) a plugin `hooks/sonar_common.py`-jában van. A beállítása — a módok, a cím, a kulcs és a token helye, a scanner nyelvenkénti beállítása, a lefedettség: [A Sonar-plugin beállítása](sonar-plugin.md); az ítélet részletei: [Minőségi kapuk — A Sonar mint beépített plugin](quality-gates.md#a-sonar-mint-beépített-plugin).

## Lásd még

- [Minőségi kapuk, döntési napló és review](quality-gates.md) — a kódelemzés a validálásban és a Sonar-plugin részletei;
- [conventions.md — Projekt konvenciók](conventions.md) — a statikus tábla és a `## Kódelemzés` szakasz;
- [Az önjavító hurkok](self-healing-loops.md) — hogyan lesz a blokkoló tételből javítási munka;
- [Installáció](installation.md) — a telepített `plugins/` fa és a `.alespec-plugins/` mappa;
- [Hibaelhárítás](troubleshooting.md) — ha egy plugin betöltése vagy ítélete megáll.
