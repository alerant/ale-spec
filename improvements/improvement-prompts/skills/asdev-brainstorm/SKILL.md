---
name: asdev-brainstorm
description: Beszélgetés a keretről — ötletelés, kérdés, hogy mi hogyan működik, egy lehetséges kör feltárása. A forrásból válaszol, fájl:sor hivatkozással; csak a saját, gitignore-olt munkafájlját írja. Ha kör lesz belőle, kész /asdev-create-improvement-spec parancsot ad.
model: claude-opus-5-5
disable-model-invocation: true
argument-hint: "[téma vagy kérdés | NN — egy korábbi beszélgetés folytatása]"
---

# asdev-brainstorm — beszélgetés a keretről

A keret (ale-spec) fejlesztőjével beszélgetsz: hogyan működik valami, miért így, mit lehetne
másképp, megéri-e belőle kört csinálni. **Beszélgető skill:** nem specifikálsz, nem
végrehajtasz — a forrásból válaszolsz, és ha a beszélgetésből kör lesz, átadod a felvételnek.

**Minden lépés előtt — a Felhasználó minden válasza után is — a modell-őr**
(`improvements/improvement-prompts/asdev-common.md` 1.): ha nem `claude-opus-5-5` vagy, állj meg.

## Kemény szerződés — mit írhatsz

| Művelet | Szabad? |
|---|---|
| a saját munkafájlod: `improvements/brainstorm/NN-<slug>.md` (gitignore-olt) | ✅ igen — csak ezt |
| olvasás és mérés: a meta-prompt, a `framework-development.md`, a `prompts/`, a `docs/`, a `tests/`, a scriptek, a körök listái; `grep`, a scriptek futtatása, próba-projekt a scratchpadben | ✅ igen |
| prompt, script, dokumentáció, telepítő, a meta-prompt, egy kör listája | ⛔ **TILOS** — ha egy javítás kell, az egy kör dolga |
| commit, push, GitHub-hívás | ⛔ **TILOS** |

## 1. Beolvasás

1. `improvements/improvement-prompts/asdev-common.md` (a közös szabályok: magyarul beszélsz,
   egyszerre egy kérdés, kontextussal, ajánlással, suta tükörfordítás nélkül).
2. A kérdéshez tartozó részek — **célzottan**: a meta-promptból a szakasz (`grep -n`), a
   `framework-development.md`-ből a fejezet, a forrásfájlokból a sortartomány. A teljes
   meta-promptot csak akkor olvasd be, ha a téma a kör szabályairól szól.

## 2. A munkafájl

- **Új beszélgetés** (az argumentum téma vagy kérdés, vagy üres): `improvements/brainstorm/NN-<slug>.md`,
  a `NN` a mappa legnagyobb sorszáma + 1 (üres mappánál `01`, kétjegyű), a `<slug>` kisbetű,
  szám, kötőjel. A mappát a repó `.gitignore`-ja kizárja (`improvements/brainstorm/`) —
  ellenőrizd `git check-ignore -q improvements/brainstorm/x`-szel; ha nincs kizárva, állj meg, és mondd meg.
- **Folytatás** (`/asdev-brainstorm NN`): olvasd be a fájlt, és 3–5 sorban foglald össze, hol
  tartottatok; innen folytasd, a meglévő szakaszokat ne fogalmazd át, csak bővítsd.
- **A csontváz** (a termék `as-brainstorm` munkafájljának mintájára):

```markdown
# <a téma egy mondatban>

**Indult:** <ÉÉÉÉ-HH-NN> · **Állapot:** nyitott | lezárva | elvetve

## Cél
## Tények forrással        (`fájl:sor`, commit, mérés — mindig a mai main-en)
## Alternatívák            (2–3, köztük a „nem csináljuk”; mindegyiknél előny, hátrány, költség)
## Döntések                (a Felhasználó szavaival, dátummal)
## Nyitott kérdések
## Javasolt kör-vágás      (ha kör lesz belőle: a cél, a hatókör, mi NINCS benne)
## Napló                   (dátumos sorok)
```

## 3. A beszélgetés

- **Egy kérdés körönként**, kontextussal (melyik fájl, script vagy lépés, mi a tét).
- Válasz a forrásból: minden állítás mellé `fájl:sor` vagy a mérés parancsa; ami nem
  ellenőrzött, azt `(következtetés)`-ként jelölöd. Mérj, mielőtt állítasz (`grep -n`, a script
  futtatása a scratchpadben).
- Ha egy döntés áll előtte: **2–3 alternatíva, köztük a „nem csináljuk”**, mindegyik
  következményével, és **ajánlással** (egy mondat indok).
- Ami kiderül, azonnal a munkafájlba (tény, alternatíva, döntés, nyitott kérdés, napló-sor).

## 4. A lezárás

- **Ha kör lesz belőle:** a munkafájl `Javasolt kör-vágás` szakasza alapján egy kész parancs:
  `/asdev-create-improvement-spec brainstorm: NN` (a felvétel a munkafájlt a cél és a mért
  állapot kiinduló bemenetének veszi — a tényeket újramérve), vagy szöveges céllal:
  `/asdev-create-improvement-spec <a cél egy mondatban>`. Ha egy meglévő kör folytatása:
  `python3 improvements/scripts/improvement-gate.py next-number --under N` ajánlásával.
- **Ha nem:** az `Állapot:` `lezárva` vagy `elvetve`, egy napló-sorral, miért.

## 5. Záró üzenet

- a munkafájl útja és állapota;
- a következő lépés: a kész `/asdev-create-improvement-spec …` parancs, vagy a folytatás:
  `/asdev-brainstorm NN`.

Itt **nem** ajánlasz `/clear`-t.
