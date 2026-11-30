---
name: asdev-create-plugin
description: Új gyári plugin felvétele a keretbe — egy kör felvétele plugin-szabásra (a main frissítése, sorszám, ág, a lista és a -tasks.md a plugin kérdéseivel és a szokásos csomagokkal). Státusz → Specifikáció alatt.
model: claude-opus-5-5
disable-model-invocation: true
argument-hint: "[a plugin neve és célja]"
---

# asdev-create-plugin — új gyári plugin: egy kör felvétele

A keret minden pluginja **gyári**: a kódja az ale-spec repó `prompts/plugins/<név>/` mappájában él,
a projekt az `install-plugin`-nel telepíti, és az `/as-project-setup` példányosítja. Új plugin
ezért **egy fejlesztési kör** — ez a skill a kör felvétele, plugin-szabásra. Kimenet: a lista és a
`-tasks.md`, az ág, a felvételi commit. A plugin fájljait **nem** te írod: a kör végrehajtása
(`/asdev-impl-improvement-from-spec`) készíti, a `templates/` mintájából.

**Minden lépés előtt — a Felhasználó minden válasza után is — a modell-őr**
(`improvements/improvement-prompts/asdev-common.md` 1.): ha nem `claude-opus-5-5` vagy, állj meg.

## 1. Beolvasás és a kör váza

Ugyanúgy, mint az `/asdev-create-improvement-spec` (`../asdev-create-improvement-spec/SKILL.md`
1–4. lépése): a közös szabályok, a meta-prompt, a `framework-development.md`; a `main`
frissítése; a sorszám (`improvement-gate.py next-number`); az ág; a lista és a `-tasks.md` a közös
sablon szerint. Olvasd be a plugin-szerződést is: a `docs/hu/plugins.md`-t, a
`prompts/scripts/alespec_plugin.py`-t, a két sémát (`prompts/scripts/plugin-*.schema.json`) és egy
hasonló gyári plugint (`prompts/plugins/<név>/`). **A pontokat** a katalógusból és a pont-referenciából
ismered — a listájukat nem másolod, mindig onnan olvasod: `python3 prompts/scripts/plugin_loader.py
catalog` (a pontok a futás sorrendjében), és a `docs/hu/plugins.md` pont-ábrája (`#anchor-map`), a
pont-referencia (mikor fut, a mappa, a CI) és a pont-következmények (mit jelent ott a `FAIL_*`).

## 2. A típus — mielőtt bármit kérdezel

Új gyári plugin **csak `command` típusú** lehet (saját `run.py`). Ha a Felhasználó igénye egy
MCP-szerver eszközének hívása vagy egy alágenses ellenőrzés, az **nem új plugin**: a gyári `mcp`,
illetve `agent` egy új **példánya** a projektben (`/as-project-setup plugins`, egy saját
`instructions.md`-vel). Ilyenkor ezt mondd meg, ajánld a példányt **a javasolt ponttal együtt**
(a katalógusból, a szerepe szerint — például egy Confluence-forrás a `spec_sources` / `plan_code_sources` /
`plan_test_sources` forrás-pontra, egy kódelemzés a `validate_scan`-re, egy értesítés egy 09-es `after_`
pontra), és kör nélkül állj meg. Ha a
Felhasználó igénye egy egyszerű parancssor (lint, egy script), az a gyári `command` egy példánya —
szintén nem új plugin.

## 3. A plugin kérdései — a lista 4. szakaszába

A közös kérdés-alakban (kontextussal, ajánlással, egyszerre egy) — a válaszok a döntések közé:

1. **a név** (kisbetű, szám, kötőjel; egyedi a `prompts/plugins/` alatt) és egy mondatos angol leírás;
2. **mit vizsgál, mit csinál** — a fekete doboz belseje (eszköz, konténer, API);
3. **az alap-bekötés:** a pont és a `priority`; kell-e `teardown` (és melyik ponton). A
   Felhasználónak a **választható pontokat fázisonként** mutatod (a katalógusból és a pont-referenciából:
   a név, mikor fut, mi ott a `FAIL_*` következménye; a forrás-pontoknál, hogy a plugin kimenete a
   spec / terv forrása lesz), és egyet ajánlasz, egy mondatos indokkal;
4. **a négy státusz szabálya:** mikor `PASS`, `SKIPPED`, `FAIL_FIXABLE`, `FAIL_FATAL` — és mi a
   pont következménye (`docs/hu/plugins.md`, a pont-következmények);
5. **a stabil `id`:** ugyanaz a hiba minden körben ugyanazt kapja (a javító hurok ismétlés-számlálója
   erre épül) — miből áll (szabály, fájl, sorfüggetlen ujjlenyomat);
6. **a `check`:** mit néz a beállítás végén és az öntesztben (eszköz, elérhetőség, titok) — a gép
   hiánya `FAIL_FATAL` `instructions`-szel, nem a telepítés bukása;
7. **a `plugin_settings`** és az alapértékeik (`defaults.plugin_settings`), a `setup_plugin.md`
   interjújának kérdései, a titkok **nevei** (`<PÉLDÁNY>_<NN>_<NÉV>`);
8. **a futás feltételei:** konténer, hálózat, CI (`skip_in_ci` / `only_in_ci`), időkorlát (`timeout`).

## 4. A szokásos csomagok — a lista 5. szakaszába

- **a plugin fájljai:** `prompts/plugins/<név>/plugin.json`, `run.py`, `setup_plugin.md` — angolul,
  `lang/` nélkül; a keretből csak az `alespec_plugin` importálható; a minta a `templates/`;
- **a T0-esetek:** egy `tests/lib/t0plugins_<név>.py` modul (a minta: `templates/t0_cases.py`), a
  `tests/lib/t0scripts.py` `CASES`-ébe kötve; a valós eszközt hamis szerver / hamis CLI helyettesíti;
  `plugin_loader.py validate` és `selftest` is;
- **a dokumentáció:** a `docs/{hu,en}/plugins.md` gyári-plugin szakaszába egy alfejezet (mire való,
  melyik ponton, a `plugin_settings`, a titkok, egy példány-config, a jellemző hibák);
- **9. Dokumentáció** a szokásos grep-méréssel, **6.1 Tesztelés** `type: auto`-val.

## 5. A felvételi commit és a záró üzenet

Mint az `/asdev-create-improvement-spec` 5–6. lépése (`docs: improve-listNN — felvétel`), push
nélkül. A következő lépés: `/asdev-validate-improvement improve-listNN`. Itt **nem** ajánlasz `/clear`-t.
