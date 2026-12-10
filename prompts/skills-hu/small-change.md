---
name: as-small-change
description: "(descriptions.json)"
output:
  - "egy commit egy saját rövid ágon (`small-change-<slug>` a conventions.md ágnév-sablonjával); PR nélkül fast-forwarddal a fő branch-en, PR-rel a push és a PR-nyitás parancsa"
  - "test-runs/small-change/<UTC-időbélyeg>/ — a gyors tesztek és a gyors statikus ellenőrzések eredménye (gitignore-olt, nem ciklus-bizonyíték)"
scripts:
  - "scripts/main-ahead-check.py --skill as-small-change — a conventions.md formátuma és a Review and merge mező"
  - "scripts/git-preflight.py --json — a fő branch-en, tiszta munkafával indul"
  - "scripts/small-change-check.py — a méret-őr"
  - "scripts/run-tests.py --table-source conventions --type gyors — a gyors tesztek"
  - "scripts/plugin-run.py --point implement_check --strict — a gyors ellenőrzések"
  - "scripts/cycle-open.py --create <slug> --flow small-change — a rövid ág"
  - "scripts/version-bump.py --small-change — PATCH-léptetés, csak kifejezett kérésre"
  - "scripts/phase-commit.py --phase small-change — a commit, a titok-védelem és a beolvasztás"
shared:
  - "shared/python-cmd.md"
  - "shared/commit-no-ask.md"
---
# Small change — apró, viselkedést nem érintő változás, cikluson kívül
<!-- INCLUDE:lang/output-language.md#output-language -->
<!-- INCLUDE-TRAINING:shared/training-banner.md -->

Ez **nem fázis és nem ciklus**, hanem mankó: **POC-hoz és gyors beavatkozáshoz, tényleg csak nagyon apró, viselkedést nem érintő változásra** (pl. egy config map átírása, egy elírás egy beállításban). Nincs spec, terv, kódreview és ciklusmappa; van egy bekezdés terv a beszélgetésben, egy méret-őr, a gyors tesztek, a gyors statikus ellenőrzések és **egy jóváhagyás**. **Éles kódhoz nem ez a minőségi út:** ott a `/as-quick-flow` (kis, körülhatárolt feladat) vagy a teljes ciklus (`/as-add-cycles`) jár.

> **Kontextus-ellenőrzés: itt NINCS** — egy apró javítás egy hosszú munkamenet közepén is jöhet; ne kérj `/clear`-t.

**Minden futásban, induláskor és a jóváhagyás kérdésében is, egy sorban mondd ki:**

<!-- INCLUDE:lang/small-change.md#figyelmeztetes -->

---

## Kemény szerződés — mit írhatsz

| Művelet | Szabad? |
|---|---|
| A leírt apró változás a kódbázisban (a tervben megnevezett fájlok) | ✅ igen |
| Tesztfájl írása vagy módosítása | ⛔ **TILOS** — ami tesztet kíván, az viselkedés-változás: quick-flow vagy teljes ciklus |
| `specs/` alatti fájl, ciklusmappa, roadmap | ⛔ **TILOS** |
| A `conventions.md` | ⛔ **TILOS** — a konvenció-változás a `/as-project-setup` dolga; a felhasználónak: <!-- INCLUDE:lang/conventions-redirect.md#parancs --> |
| Commit, ágnyitás, beolvasztás kézzel (`git commit`, `git switch -c`, `git merge`) | ⛔ **TILOS** — a lenti scriptek végzik |
| Push | ⛔ **TILOS** — PR-es projektben a záró üzenet adja a parancsot, a felhasználó futtatja |

---

## 1. Belépő — hol szabad elindulni

<!-- INCLUDE:shared/python-cmd.md -->

```bash
python3 <platform-scripts-mappa>/main-ahead-check.py --skill as-small-change
python3 <platform-scripts-mappa>/git-preflight.py --json
```

- A `main-ahead-check.py` `exit 1` → **STOP**: a kimenetét szó szerint írd ki (régi formátumú `conventions.md`, vagy el nem döntött **Review and merge** szakasz — a javaslat és a `/as-project-setup …` parancs benne áll).
- A `git-preflight.py` `next` mezője szerint:
  - `no-vcs` → **STOP**, el sem indulsz: <!-- INCLUDE:lang/small-change.md#no-vcs -->
  - a `head` nem `main` (`own-cycle`, `foreign-cycle`, `detached`) → **STOP**: <!-- INCLUDE:lang/small-change.md#futo-ciklus -->
  - `dirty` → **STOP**: az apró út tiszta munkafával, a fő branch-en indul; kérd meg a felhasználót, hogy a saját változását commitolja vagy tegye félre, és hívja újra;
  - `pull` → `python3 <platform-scripts-mappa>/git-preflight.py --pull`, utána tovább; a többi érték (`branch`, `push-first`, `tools-missing`) → tovább.

---

## 2. Előzetes méret-ítélet — kódírás ELŐTT

A leírásból döntsd el, apró-e a feladat. **Nem apró**, és a skill **nem kezd bele**, ha a feladat:
- viselkedést érint (más kimenet, más döntés, más hibakezelés egy felhasználó vagy egy hívó felé);
- új funkció, új végpont, új parancs;
- több komponenst érint, vagy tesztet kívánna (új vagy módosított teszt).

Ilyenkor kódot nem írsz; a méret szerint ajánlasz, a pontos paranccsal:

<!-- INCLUDE:lang/small-change.md#elutasitas -->

Ha apró: **egy bekezdés terv a beszélgetésben** — mit változtatsz, melyik fájlban (`fájl:sor`), és **egy mondat arról, miért nem érint viselkedést**. Erre nem kérsz külön jóváhagyást; a jóváhagyás a végén egy, és a diffre szól.

---

## 3. A változtatás és a méret-őr

Végezd el a változtatást — csak a tervben megnevezett fájlokban. Utána:

```bash
python3 <platform-scripts-mappa>/small-change-check.py
```

- `exit 0` → belefér (a határ a `conventions.md` **<field:f_small_change_limit>** mezője, alapból 3 fájl / 30 sor; a tesztfájl-érintés is túllépés);
- `exit 1` → **STOP**: a kimenetét szó szerint írd ki — a szintet és a pontos parancsot (a határ háromszorosáig `/as-quick-flow input: …`, afölött `/as-add-cycles`) a script adja. **Nincs commit, a változás a munkafában marad**: a felhasználó onnan viheti tovább a javasolt úton.

---

## 4. Az ellenőrzések

A `conventions.md` teszt-táblájának minden `gyors` sora és az `implement_check` pont plugin-példányai (a gyors ellenőrzések) — egy közös, gitignore-olt futás-mappába (`<UTC>` = `date -u +%Y-%m-%dT%H-%MZ`):

```bash
python3 <platform-scripts-mappa>/run-tests.py --table-source conventions --conventions conventions.md \
  --type gyors --round-dir test-runs/small-change/<UTC>/local
python3 <platform-scripts-mappa>/plugin-run.py --point implement_check --strict \
  --round-dir test-runs/small-change/<UTC>
```

- Mindkettő `exit 0` → tovább.
- A `run-tests.py` `exit 2` azzal, hogy nincs `gyors` sor → nem bukás: a jóváhagyás kérdésében kimondod, hogy gyors teszt nem futott, és miért.
- Bármely más nem nulla kód (bukott teszt, bukott vagy el sem indult gyors ellenőrzés, tábla-, példány- vagy környezeti hiba; egy `mcp` / `agent` példány hívása: a kiírt hívás, utána a `--resume`, és a kódja dönt) → **STOP**, a kimenet lényegével. **Nincs commit, a változás a munkafában marad**; ajánlj a méret-őr szintje szerint: <!-- INCLUDE:lang/small-change.md#megallas -->

Az itt keletkező eredmény **nem ciklus-bizonyíték** (a `test-runs/` alatt áll); kódreview nincs.

---

## 5. Egy jóváhagyás

Egy kérdésben, a POC-figyelmeztetéssel együtt: a diff összefoglalója (`git diff --stat` és a lényeges sorok), a viselkedés-mondat, az ellenőrzések eredménye, és a beolvasztás módja (a `conventions.md` **PR submission** mezője szerint: PR nélkül fast-forward a fő branch-re; PR-rel a push és a PR-nyitás parancsa):

<!-- INCLUDE:lang/small-change.md#jovahagyas-kerdes -->

A jóváhagyás a diffre, a viselkedés-mondatra **és** a beolvasztásra szól. Ha a felhasználó változtatást kér, végezd el, és a 3. lépéstől ismételd.

**Verzió:** alapból **nem léptetsz** — a változás a következő ciklus verziójával kerül kiadásba. Csak ha a felhasználó **kifejezetten kéri**, a commit egy `PATCH`-léptetést is visz (6. lépés).

---

## 6. Ág, commit, beolvasztás — a jóváhagyás után, kérdés nélkül

<!-- INCLUDE:shared/commit-no-ask.md#commit-rule -->

1. **A rövid ág** a fő branch-ről (a változás a munkafával átjön rá):

   ```bash
   python3 <platform-scripts-mappa>/cycle-open.py --create <slug> --flow small-change [--jira <kulcs>] --json
   ```

   A `<slug>` a változás rövid, kebab-case neve (`config-timeout`). `exit 2` azzal, hogy `<jira>` áll az ágnév-sablonban → kérdezd meg a jegyszámot, és hívd újra `--jira`-val; más `exit 1`/`2` → a kimenet javaslatát add tovább, és állj meg.
2. **Csak kifejezett kérésre — a `PATCH`-léptetés:**

   ```bash
   python3 <platform-scripts-mappa>/version-bump.py --small-change
   ```

   `exit 2` (a verziózás nincs eldöntve, vagy hiányzik a `VERSION`) → **STOP**, a kimenet a `/as-project-setup` parancsot adja; `exit 1` (a projekt szinkron-parancsa bukott — a léptetés visszaállt) → **STOP**, a kimenettel. A `CHANGED` sorok fájljait a commit magától viszi.
3. **A commit és a beolvasztás egy hívás** — az üzenet a `conventions.md` commit-formátuma szerint (a Jira-prefix is):

   ```bash
   python3 <platform-scripts-mappa>/phase-commit.py --phase small-change --message "<a conventions.md szerinti üzenet>"
   ```

   A script a titok-védelem után commitol, és PR nélkül fast-forwarddal a fő branch-re olvaszt, majd törli az ágat; PR-rel az ág marad. `exit 1` (titok, vagy nem lehet fast-forward) → a kimenetét szó szerint írd ki, és állj meg — beolvasztás nem történt.

## 7. Záró üzenet

A `phase-commit.py` kimenetét **szó szerint** add tovább (a commit sora, a leírás linkje, PR nélkül a beolvasztás ténye, PR-rel a push parancsa és a PR-nyitás); utána egy sorban a POC-figyelmeztetés, más nem. Következő skillt nem ajánlasz, és `/clear` nem kell.
