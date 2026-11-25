> Generált fájl — a telepítő minden futáskor felülírja; a saját jegyzetet tedd másik fájlba.

# `.alespec-plugins/` — a projekt saját pluginjai

Ez a mappa a **projekté**, és **követett**: ide kerülnek a projekt saját pluginjai, kézzel bemásolva (`plugin add` parancs ebben a keret-verzióban nincs). Egy plugin egy mappa: `.alespec-plugins/<fajta>/<név>/`. Ma a `command` fajta működik — egy külső eszköz (például egy kódelemző) egy ponton, a validálás statikus lépésében.

## Hogyan kötődik be

A `conventions.md` `## Statikus és biztonsági ellenőrzések` táblájában egy sor, amelynek `Bukás` cellája `plugin: <név>`; ha a plugin a kódelemző, a `## Kódelemzés` szakasz `Kódelemző` mezője ezt a sort nevezi meg. A sort a `static-checks.py` futtatja: a plugin hookjai (`check` → `command` → `setup` → a parancs → `verdict`) a sor ítéletét a kör mappájába írják (`plugins/<sor>/result.json`).

## A `plugin.json` minimuma

```json
{
  "name": "<név>",
  "kind": "command",
  "version": "0.1.0",
  "description": {"hu": "<egy mondat>", "en": "<one sentence>"},
  "analyzer": true,
  "hooks": {"verdict": "hooks/verdict.py"}
}
```

A `name` a mappa neve, a `kind` a szülőmappa. A név a keret beépített pluginjai között is egyedi (ütközésnél a futás megáll). A teljes leírás (a hookok, a kilépő kódok, a `result.json` mezői, egy példa): a keret dokumentációjának „Pluginok” oldala (`.alespec-docs/plugins.md`), vagy kérdezd az `/as-help`-et.

## A kód része

A mappa a projekt kódja: a kódreview látja, a ciklus kódjának ujjlenyomatába számít, és a validálás javító köre nem írhatja át (egy javító nem változtathatja meg az ítéletet adó hookot).
