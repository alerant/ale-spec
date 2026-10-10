---
name: asdev-validate-improvement
description: Egy fejlesztési kör (improve-list vagy bugfix lista) validálása — mindig a második lépés, nélküle nincs végrehajtás. Az improvement-validator ágenssel friss szemmel ellenőrizteti a listát, a javítható leleteket maga javítja, a döntést kívánókat megkérdezi, és ha minden rendben, commitol. Státusz → Végrehajtásra kész.
model: claude-opus-5-5
disable-model-invocation: true
argument-hint: "<lista, pl. improve-list23 vagy bugfix-2026-10-10-slug>"
---

# asdev-validate-improvement — a kör validálása

Egy specifikált kör listáját vizsgáltatod meg egy független ágenssel, átvezeted a leleteket,
és ha nem marad nyitott lelet, a kört `Végrehajtásra kész`-re állítod. Ez **mindig a
második lépés** a `create` / `report-bug` / `from-issue` után: nélküle az
`asdev-impl-improvement-from-spec` kapuja (`improvement-gate.py can-implement`) nem enged.

**Minden lépés előtt — a Felhasználó minden válasza után is — a modell-őr**
(`improvements/improvement-prompts/asdev-common.md` 1.): ha nem `claude-opus-5-5` vagy, állj meg.

## 1. Beolvasás és a lista

1. `improvements/improvement-prompts/asdev-common.md`; a meta-prompt (`improvements/meta-improve-prompts.md`)
   **Feladatod** szakasza; `improvements/framework-development.md`.
2. A lista: az argumentum (`improve-list23`, `list23`, `23`, `bugfix-2026-10-10-slug`), ennek
   hiányában a mostani ág neve (`improve-listNN` → `improve-listNN.md`; `bugfix/<slug>` → az
   egyetlen `bugfix-*-<slug>.md`). Ha nem egyértelmű, kérdezd meg.
3. Ellenőrizd: a mostani ág a lista `Branch:` sorában álló ág (ha nem, és a munkakönyvtár
   tiszta, válts rá; ha nem tiszta, állj meg); a státusz `Specifikáció alatt` (vagy
   `Végrehajtásra kész` — ilyenkor újravalidálás, mert a lista a validálás óta változott).

## 2. Az ellenőrző ágens

Indítsd az `improvement-validator` ágenst (Agent eszköz, `subagent_type: improvement-validator`)
ezzel a feladattal:

> Validáld ezt a kört: lista `improvements/improvement-cycles/<név>.md`, feladatlista
> `<név>-tasks.md`. A leleteidet ide írd: `improvements/improvement-cycles/<név>-validation.md`.

Ha az ágens nem érhető el (a telepítés hiányzik: `improvements/install.sh`), állj meg, és
mondd meg — a validálást nem végzed el helyette, mert a független szem a lényege.

## 3. A leletek átvezetése

Olvasd be a `-validation.md`-t.

- **`javítható`**: javítsd a listában vagy a `-tasks.md`-ben — amit csak tudsz, magad. Ha a
  javaslat mérésre épül, a mérést ismételd meg, mielőtt átírod.
- **`döntés kell`**: tedd fel kérdésként a Felhasználónak, a közös szabály szerint —
  kontextussal (melyik fájl, script, lépés; a lehetőségek és következményük), egyszerre
  egyet. A választ a lista **4. Kérdések** szakaszába írod (új `Q…` sor, lezárva, „hová
  került”), és átvezeted a döntésbe; a `-tasks.md` B szakaszába egy pipált sor kerül.
- A `-validation.md` végére egy **„Átvezetés”** szakaszt írsz: leletenként egy sor —
  javítva / kérdés → `Q…` / nem lelet (indokkal).

Ha a leletek érdemben megváltoztattak egy döntést vagy egy csomagot, indítsd az ágenst még
egyszer (új `-validation.md` kör, a régi tartalom alá fűzve). Legfeljebb három kör; ha a
harmadik után is van új `döntés kell` lelet, állj meg, és mondd meg, melyik.

## 4. A nyitott kérdések

A kör csak akkor lehet `Végrehajtásra kész`, ha nincs nyitott kérdés — a kapu ugyanígy
méri: a `-tasks.md` B szakaszában nincs `[ ]` állapotú `` `Q…` `` sor, és a lista
Kérdések szakaszában nem áll a „nyitva” szó.

## 5. A validáló commit

1. A fejléc: `` > **Állapot:** `Végrehajtásra kész` (<ma>) — <félmondat> ``.
2. A lista Naplójába egy sor: a validálás, a leletek száma, mi lett belőlük.
3. A `-tasks.md` B szakaszában a validálás sora pipálva.
4. ```bash
   python3 improvements/scripts/improvement-status.py
   python3 improvements/scripts/improvement-status.py --check
   git add improvements/improvement-cycles/<név>.md improvements/improvement-cycles/<név>-tasks.md \
           improvements/improvement-cycles/<név>-validation.md improvements/improvement-status.md
   git commit -m "docs: improve-listNN — validálva, Végrehajtásra kész"
   # hibajavításnál: "docs: bugfix-<slug> — validálva, Végrehajtásra kész"
   python3 improvements/scripts/improvement-gate.py can-implement <név>   # exit 0 kell
   ```
   Ha a kapu nem enged, az okot javítsd (és új validáló commit), vagy állj meg vele.

A végrehajtás innentől **nem** változtathat a listán a pipákon, az `Állapot:` soron és a
Napló új sorain kívül — ha mégis kell, az újravalidálás.

## 6. Záró üzenet

- a validálás eredménye (leletek: javítva / kérdésből döntés), a commit;
- **figyelmeztetés: a végrehajtás előtt `/clear` kell**, hogy az `impl` friss kontextussal,
  a specifikálás beszélgetése nélkül induljon;
- a pontos következő parancsok:

  ```
  /clear
  /asdev-impl-improvement-from-spec <név>
  ```
