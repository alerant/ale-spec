---
name: as-version
description: "(descriptions.json)"
output: []
---
# A telepített ale-spec verziója
<!-- INCLUDE:lang/output-language.md#output-language -->

---

Ez a parancs megmondja, melyik ale-spec állapot van telepítve **ezen a platformon**: a forrás-repó ága és commitja, és a verzió: kiadás-címkén álló, tiszta forrásnál a címke (`v1.0.0`), minden más telepítésnél snapshot, a legközelebbi kiadáshoz mérve (`v1.0.0+27 (snapshot, …)` — a `v1.0.0` után 27 committal). Az adat a telepítő által írt `alespec-install.json`-ból jön (a platform mappájában, a scriptek mappája mellett). A többi platform telepítését nem nézi: ugyanabban a projektben a különböző ágensek más-más verzióból lehetnek telepítve.

## Feladatod

1. **Futtasd a scriptet**, a projekt gyökeréből:

   > **Python-parancs (platformfüggő):** a példákban `python3` szerepel (Linux/macOS). **Windowson** a `python3` gyakran nem létezik — vagy a Microsoft Store stubja, ami megnyitja a Store-t —, ezért ott `python` vagy `py -3` a helyes hívás. Ha a `python3` „command not found" / „not recognized" hibát ad, **próbáld újra `python`-nal, majd `py -3`-mal**, ugyanazokkal a paraméterekkel. Ez nem a szkript hibája, és nem kell miatta megállni.

   ```bash
   python3 <platform-scripts-mappa>/alespec-version.py
   ```

   Ha a felhasználó a nyers adatot kéri (`--json`), a kapcsolóval futtasd.

2. **A kimenetet szó szerint add vissza.** Ne értelmezd, ne egészítsd ki, és ne keress a fájlrendszerben más verzió-adatot — a script az egyetlen forrás.

3. **`exit 2`** → a telepítés verziója nem ismert (a fájl hiányzik: a keretet egy ennél régebbi telepítő telepítette). Add vissza a script üzenetét: a megoldás az újratelepítés.
