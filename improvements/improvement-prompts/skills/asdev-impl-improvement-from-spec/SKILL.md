---
name: asdev-impl-improvement-from-spec
description: Egy validált fejlesztési kör (improve-list vagy bugfix lista) végrehajtása — a kapu (improvement-gate.py can-implement) után csomagonként végrehajt, pipálja a -tasks.md-t és commitol; nem áll meg, amíg kész nincs, vagy a Felhasználó döntése nem kell. Státusz → Végrehajtás alatt → Végrehajtás kész.
model: claude-opus-5-5
disable-model-invocation: true
argument-hint: "<lista, pl. improve-list23 vagy bugfix-2026-10-10-slug>"
---

# asdev-impl-improvement-from-spec — a kör végrehajtása

Egy validált kör listáját hajtod végre, a lista **8. Végrehajtási utasítása** szerint.

**Minden lépés előtt — a Felhasználó minden válasza után is — a modell-őr**
(`improvements/improvement-prompts/asdev-common.md` 1.): ha nem `claude-opus-5-5` vagy, állj meg.

## 1. A kapu — először, mindig

```bash
python3 improvements/scripts/improvement-gate.py can-implement <lista>
```

- `exit 0`: mehet.
- `exit 1`: **állj meg.** Írd ki a kapu okát, és ajánld: `/asdev-validate-improvement <lista>`.
  A kaput nem írod felül a saját ítéleteddel, és a listát nem javítod meg, hogy átmenjen.

A kapu `Végrehajtás alatt` mellett is átenged, ha a validálás óta csak a végrehajtás nyomai
változtak (pipák, `Állapot:` sor, naplósorok) — ez a megszakadt végrehajtás folytatása.

## 2. Beolvasás

1. `improvements/improvement-prompts/asdev-common.md`.
2. `improvements/meta-improve-prompts.md` — a teljes fájl; a **Feladatod** ellenőrzési
   listája minden csomagnál érvényes (mindkét nyelvi fa, a mérő script, a quick-flow, a
   megszakadás, az ágens-szerződés, a termék szövege, a státusz, a `descriptions.json`, a
   `RETIRED`, a dokumentáció).
3. `improvements/framework-development.md` — a kötelező ellenőrzések táblája és a keret
   tesztjei (6. szakasz).
4. A lista és a `-tasks.md` **teljes egészében**.
5. Az ág: a lista `Branch:` sora. Ha nem azon állsz, és a munkakönyvtár tiszta, válts rá;
   ha nem tiszta, állj meg.

**Folytatásnál** (`Végrehajtás alatt`): a horgony a `-tasks.md` C szakaszának első `[ ]`
tétele, a lista Naplója és az utolsó csomag-commit (`git log --oneline -10`). A munkakönyvtár
commitolatlan változását nézd meg, mielőtt bármit írsz — ha nem tudod eldönteni, melyik
csomaghoz tartozik, kérdezz.

## 3. Csomagonként

A csomagokat a lista sorrendjében hajtod végre; **csomagonként egy commit**:

1. a csomag döntéseinek végrehajtása (kód, prompt mindkét nyelvi fán, dokumentáció mindkét
   nyelven — a lista 9. szakaszának a csomaghoz tartozó sorai ugyanebben a commitban);
2. a csomag próbái; a **kötelező ellenőrzések** a `framework-development.md` táblája szerint
   (a nyelvi paritás default és `--strict`, a doksi-fa, a termék szövege, a quick-flow
   mérete, ha érintett, az állapot-tábla), és a keret tesztjeiből a csomag által érintett
   tokenmentes szintek (`python3 tests/run-framework-test.py --type auto --level 0` …; a
   referencia-jegyzék szándékolt változása `--type auto --level 0 --accept`, a Naplóban
   megindokolva); a végigfutás (`--level e2e`) csomagonként csak akkor, ha a lista előírja —
   tokenbe kerül;
3. a `-tasks.md` pipája, a lista Naplójába egy sor (mi készült, mi derült ki — a próbák
   eredménye is);
4. az **első** csomag commitjában a fejléc `Végrehajtás alatt`; a tábla újragenerálva;
5. `python3 improvements/scripts/improvement-status.py --check`, majd
   `git commit -m "feat|fix|docs: improve-listNN Pk — <félmondat>"`.

A listán a végrehajtás alatt **csak** a pipák, az `Állapot:` sor és a Napló új sorai
változnak. Ha a lista egy állítása a végrehajtás közben hamisnak bizonyul (egy sorszám
elcsúszott, egy fájl máshol van), a helyeset végrehajtod, és a Naplóba írod — a lista
szövegét nem írod át.

## 4. Mikor állsz meg

**Nem állsz meg, amíg kész nincs** — kivéve, ha:

- egy próba olyan hibát hoz, amelyhez a Felhasználó döntése kell (két érvényes út, a
  hatókör bővülne, a lista egy döntése a mérés szerint nem végrehajtható);
- egy kifelé ható lépés jön (push, GitHub, külső szolgáltatás), amit a lista előír — ehhez
  megerősítés kell;
- egy élő próba a Felhasználó kezét kívánja (interaktív bejelentkezés, másik gép).

Megálláskor: ami kész, az commitolva; a Naplóban egy sor a megállás okáról; a Felhasználónak
a kérdés kontextussal, és hogy a válasz után ugyanez a parancs folytatja.

## 5. A keret tesztje és a záró commit

1. Minden C-tétel pipálva.
2. **Fő körnél** (`improve-list…`): a meta-prompt „A promptok aktuális állapota” szakaszába a
   szokásos összefoglaló bekezdés (`**Az `improvements/improvement-cycles/improve-listNN.md`
   VÉGREHAJTVA** (<dátum>): …` — mi változott, és a kör tanulsága egy mondatban) — **az utolsó
   csomag commitjában**, a keret tesztje előtt (a teszt már ezt az állapotot méri).
3. **A keret tesztje** a kör tervével, tiszta munkafán — a terv `type:`-ja szerint (`auto`:
   T0 + T1 + T1′, tokenmentes; `e2e`: ugyanez + a végigfutás):
   ```bash
   python3 tests/run-framework-test.py --auto --plan improvements/improvement-cycles/<lista>.md
   ```
   Piros futás → **nem** írsz `Végrehajtás kész`-t: javítod (a hozzá tartozó csomag mintájára,
   új commitban), és újrafuttatod; ha a javításhoz döntés kell, megállsz (4. szakasz).
4. A zöld futás azonosítója (`tests/results/<mappa>`), a futott rétegek — `e2e`-nél a
   végigfutás költsége, ideje és az ismételt lépések is — a Naplóba; a fejléc `Végrehajtás kész`; a Naplóban a záró sor; a tábla
   újragenerálva, `--check` zöld.
5. `git commit -m "docs: improve-listNN — Végrehajtás kész"` — ez a commit **csak a kör saját
   fájljait** írja (a lista, a `-tasks.md`, az állapot-tábla): a `can-merge` így a zöld futást
   erre az ágra érvényesnek látja; bármely más fájl változása új futást kér.

Push nincs.

## 6. Záró üzenet

- a csomagok és próbák összegzése, a nyitva maradt tételek (ha vannak);
- a következő lépés: `/asdev-merge-and-release <lista>`.

Itt **nem** ajánlasz `/clear`-t.
