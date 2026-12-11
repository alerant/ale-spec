---
name: as-cycle-status
description: "(descriptions.json)"
output: []
---
# Ciklus státusz ellenőrző
<!-- INCLUDE:lang/output-language.md#output-language -->
<!-- INCLUDE:shared/context-check.md -->

---

Ez a parancs lehetővé teszi a projektben lévő összes ciklus státuszának gyors és interaktív ellenőrzését. Képes felismerni a Teljes (00-09) flow-t és a rövidített Egyszerűsített (Lightweight) flow-t is, és fázisonként megjeleníti az előrehaladást.

## Használati Útmutató

A parancs kétféleképpen használható:

1. **Interaktív (paraméter nélkül)**:
   Ha a felhasználó nem ad meg paramétert a parancs hívásakor, akkor az ágens elindítja az interaktív TUI (Terminal User Interface) alkalmazást, ahol a FEL/LE nyilakkal lehet navigálni a nem befejezett ciklusok között, és a jobb oldalon dinamikusan frissül az adott ciklus fázisainak listája. Az ENTER megnyomására kilép a TUI-ból és részletesen kiírja a kiválasztott ciklus státuszát.

2. **Közvetlen (konkrét ciklus megadásával)**:
   Megadható egy konkrét ciklus mappa neve (pl. `cycle-01-oidc-login` vagy a teljes elérési útja: `specs/cycle-01-oidc-login`). Ebben az esetben a TUI nem indul el, hanem az ágens azonnal kiírja a megadott ciklus státuszait.

---

## Feladatod az ágensként való futtatáskor

1. **Paraméter beolvasása**:
   - Vizsgáld meg, hogy a felhasználó megadott-e konkrét ciklust vagy útvonalat inputként a parancs indításakor (pl. `specs/cycle-01-...` vagy csak `cycle-01-...`).
   
2. **Script futtatása**:
   - Határozd meg a platform-specifikus futtató script helyét a projekt gyökeréhez képest:
     - **Google Antigravity CLI** esetén: `.agents/scripts/cycle-status.py`
     - **Claude Code** esetén: `.claude/scripts/cycle-status.py`
     - **Cursor** esetén: `.cursor/scripts/cycle-status.py`
     - **GitHub Copilot** esetén: `.github/scripts/cycle-status.py`
     - **Codex CLI** esetén: `.codex/scripts/cycle-status.py`
   
   - **Ha a felhasználó megadott egy ciklust (pl. `specs/cycle-01-oidc-login`)**:
     Futtasd a scriptet a megadott argumentummal:
     > **Python-parancs (platformfüggő):** a példákban `python3` szerepel (Linux/macOS). **Windowson** a `python3` gyakran nem létezik — vagy a Microsoft Store stubja, ami megnyitja a Store-t —, ezért ott `python` vagy `py -3` a helyes hívás. Ha a `python3` „command not found" / „not recognized" hibát ad, **próbáld újra `python`-nal, majd `py -3`-mal**, ugyanazokkal a paraméterekkel. Ez nem a szkript hibája, és nem kell miatta megállni.

     ```bash
     python3 <platform-script-path> <bemeneti-paraméter>
     ```
     
   - **Ha a felhasználó NEM adott meg paramétert (üresen hívta meg)**:
     Futtasd a scriptet interaktív módon (az ágens jóváhagyást kér a parancs futtatására a felhasználótól):
     ```bash
     python3 <platform-script-path>
     ```

   - **Ha a felhasználó a generált státuszfájlt kéri (`--write`)**:
     ```bash
     python3 <platform-script-path> specs/cycle-NN-<cycle-name> --write
     ```
     A script a ciklus mappájának gyökerébe írja a `cycle-status.md`-t, és a szokásos kimenetet is kiírja.

3. **Kimenet megjelenítése**:
   - **Az ág ellenőrzése — a kimenet értelmezése előtt.** Nézd meg az aktuális ágat (`git rev-parse --abbrev-ref HEAD`). Ha a kimenet tetején „Nem a ciklus ágán állsz” vagy „Csonka mappa” áll, a ciklus állapotát **ne** ítéld meg (egy „MÉG NEM FUTOTT” itt nem igaz): mondd meg a felhasználónak a ciklus ágát, és ajánld: `git switch <ág>`, majd ugyanez a parancs újra. A fő ágon állva a nyitott ciklus-ágak listája megmutatja, melyik ciklus melyik ágon él.
   - **„KAPU ZÖLD”:** a nyitott tervezési fázis záró kapuja már zöld — a következő lépés a kiírt fázis-parancs; az újrafuttatás lezárja a fázist.
   - Mutasd meg a futás eredményét a felhasználónak a chatedben.

---

## A generált `cycle-status.md` (`--write`)

A `--write` mód a ciklus mappájának gyökerébe generálja a `specs/cycle-NN-<cycle-name>/cycle-status.md` fájlt: mi futott le, mi van hátra, és egy összesített státusz.

- **🔴 Generált fájl, nem kézzel írt.** Rendering a bizonyítékból, **sosem forrás** — és **kapu soha nem olvassa**. A keret két dolgot kezel élesen külön: a **döntést** perzisztálni kell (nem levezethető), a **tényt** viszont levezetni a bizonyítékból, sosem önbevallásból. A „mi futott le" a második kategória: ha az ágens kézzel írná bele, hogy `VP2: PASS`, azzal egy önbevalló bizonyíték-csatorna nyílna a `report-gate-check.py` mellett. **Egy hazudó státuszfájl rosszabb, mint a semmi** — ezért ne szerkeszd kézzel, és ne javítsd „bele" a valóságot.
- **Mikor frissül magától:** minden **fázis-záró commitnál** (a közös `phase-commit` eljárás része), tehát sosem áll elavultan. A kézi `--write` hívás emellett bármikor működik.
- **Commitolva van:** a PR-en és a központosított úton ez az egyetlen hely, ahol az ember **gépi futtatás mellett is** látja, hol tart a ciklus. Ütközésnél nem kell feloldani: újragenerálható.
- **Mit mutat még:** a `conventions.md` `## <sec:cv_review_and_merge>` szekciója alapján a PR körének validálását is (`test-report/pr-validate/` — a riport vagy a kihagyás `skipped.md`-je) — ha a projektben van PR feladás —, és egy **Verzió** fejléc-sort: futó ciklusnál a *várható* verziót a `version-bump.py --dry-run`-ból (lépés-típussal és kiinduló értékkel, pl. `0.14.0 — várható (MINOR, kiinduló: 0.13.0)`), lezárt ciklusnál az *előállítottat* (a ciklus mappáját utoljára érintő commit `VERSION`-je). No-VCS projektben, vagy ha nincs `VERSION`, a sor elmarad.