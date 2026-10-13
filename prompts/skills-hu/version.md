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

   Ha a felhasználó a nyers adatot kéri (`--json`), a kapcsolóval futtasd. Két további kapcsoló:

   - **`--verify`** — ha a felhasználó azt kérdezi, ép-e a telepítés, hiányzik-e vagy módosult-e valami a keret fájljai közül (pl. egy furcsa viselkedés után, vagy újratelepítés előtt). A script a telepített keretfájlokat a telepítő fájllistájához méri, és fájlonként kiírja a hiányzót és a helyben módosítottat.
   - **`--check`** — ha a felhasználó azt kérdezi, van-e újabb ale-spec kiadás. A script a forrás repójában (a telepítéskor rögzített címen) megnézi, van-e a telepítettnél újabb `v*` kiadás-címke. Hálózatot kér; ha a repó nem érhető el, ezt mondja, és nem hiba.

2. **A kimenetet szó szerint add vissza.** Ne értelmezd, ne egészítsd ki, és ne keress a fájlrendszerben más verzió-adatot — a script az egyetlen forrás.

3. **`exit 2`** → a telepítés verziója nem ismert (a fájl hiányzik: a keretet egy ennél régebbi telepítő telepítette), vagy `--verify` mellett a telepítésnek nincs fájllistája. Add vissza a script üzenetét: a megoldás az újratelepítés.

4. **`--verify` `exit 1`** → eltérés van. Add vissza a listát, és mondd meg a teendőt: a hiányzó fájlt az újratelepítés visszahozza; a helyben módosított fájlról a telepítő megkérdezi, megtartja-e vagy felülírja (ha a módosítás szándékos, megtarthatod). A fájlokat **te ne állítsd vissza, és ne írd át**.

5. **`--check`** → mindig `exit 0` (csak tájékoztat). Ha újabb kiadás van, add vissza a címkéjét és a repó címét; a frissítés az újratelepítés az új címkéről.
