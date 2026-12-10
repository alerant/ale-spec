# `improve-list38` — a párhuzamos task-jelölés valóban megjelenik; gyakorló módban az elemzés egy kör után, a megállt validálás kérdéssel továbbenged; a visszaküldési pingpong gépiesen lehetetlen; a list37 maradékai: feladatlista és állapot

> Az `improvements/improvement-cycles/improve-list38.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `improve-list38` (a `main` `d2e1eb29`-ről). A végrehajtás csak validálás után, a Felhasználó jelére indul.

## A. Felvétel

- [x] ág, lista, feladatlista, a mért állapot (2026-12-09)

## B. Specifikáció

- [x] `Q1` — a `⟂` szabály szigorúsága → A, kötelező + `T7`
- [x] `Q2` — gyakorló `05`: a nyitva maradt `Must fix` → B, `implement-input-from-prev.md`
- [x] `Q3` — a visszaküldési korlát → A, páronként két köteg
- [x] `Q4` — a megállt gyakorló validálás lezárása → B, a `09` és a `09b` is
- [x] `Q5` — a `03b` belépője → A, helyben javítható
- [x] `Q6` — élő próba → A, Copilot (később: két teljes ciklus az `alerant/ale-spec-test`-en, `L38-D18`)
- [x] `Q7` — natív Windows → újranyitva: A, Windows-próba a zárás előtt, a Felhasználóval
- [x] `Q8` — a gyakorló tervezési kapuk → A + B, lenyomat és kétszintű profil
- [x] `Q9` — a telepítő előfeltételei → B, a list38-ba
- [x] `Q10` — az asdev eszköz nyelve → minden angol, kivéve a magyar párral bíró doksit; a körök a Felhasználó nyelvén
- [x] `Q11` — a kör végi teszt → célzott futás, a ciklus-próbáról a Felhasználó dönt
- [x] `Q12` — a teszt-LLD → minden ciklus-próbánál felajánljuk; ciklusok és lépések: a Felhasználó dönt
- [x] a négy issue `in-progress` címkéje és megjegyzése (2026-12-09, a Felhasználó jóváhagyásával)
- [x] `Q13` — a referencia-jegyzék a célzott futásban → A, 5 perces küszöb
- [x] validálás (`/asdev-validate-improvement improve-list38`, 22 megállapítás átvezetve)

## C. Végrehajtás

- [x] `P13` — célzott keret-teszt, a ciklus-próba kérdése
  - [x] elfogadási próba: `E23`, `E24`, `E25`, `E34`
- [x] `P5` — a gyakorló elfogadás közös függvénye és a rács-teszt
  - [x] elfogadási próba: `E9`, `E10`
- [x] `P1` — a `⟂` szabály és a `T7` jelzés
  - [x] elfogadási próba: `E1`, `E2`
- [x] `P2` — gyakorló `05` egy kör, az olvasók
  - [x] elfogadási próba: `E3`, `E4`, `E14`
- [x] `P10` — gyakorló tervezési kapuk: lenyomat, kétszintű profil
  - [x] elfogadási próba: `E16`, `E17`
- [x] `P11` — a telepítő előfeltétel-ellenőrzése
  - [ ] elfogadási próba: `E18`, `E19`
- [x] `P3` — `input-from-next.py`, `NX6`
  - [ ] elfogadási próba: `E5`, `E7`
- [x] `P4` — a visszaküldés szabálya; gyakorló módban nincs visszaküldés
  - [ ] elfogadási próba: `E6`
- [x] `P6` — a megállt gyakorló validálás lezárása
  - [ ] elfogadási próba: `E8`, `E15`, `E35`
- [x] `P7` — a `03b` belépője
  - [ ] elfogadási próba: `E11`
- [x] `P16` — `#21`: a TLS-kapu nem olvassa a `Sources`-linkeket
  - [ ] elfogadási próba: `E29`
- [x] `P17` — `#22`: az építő ciklus build-fogyasztói leltára, `BC1`
  - [ ] elfogadási próba: `E30`
- [x] `P18` — `#20`: a `03b` száraz kapu-futása, a kérésfájl, „KAPU ZÖLD”
  - [ ] elfogadási próba: `E31`
- [x] `P19` — `#16`: a `cycle-status` tud a ciklus ágáról
  - [ ] elfogadási próba: `E32`
- [x] `P20` — kötelező dokumentáció: `doc-check`, `can-implement`, `can-merge`
  - [ ] elfogadási próba: `E33`
- [x] `P12` — angol asdev eszköz és keret-teszt
  - [ ] elfogadási próba: `E21`, `E22`
- [x] `P14` — a teszt-LLD az asdev eszközben
  - [ ] elfogadási próba: `E26`
- [x] `P15` — az `asdev-cycle-trial` skill (az `alerant/ale-spec-test` repóval)
  - [ ] elfogadási próba: `E27`, `E28`
- [ ] `P9` — meta-prompt, záró célzott keret-teszt
  - [ ] elfogadási próba: `E12`
- [ ] ciklus-próba 1 (`E13`): Copilot, rendes telepítés, az LLD 1. ciklusa → PR, elfogadás, `/as-finish-pr`, visszagyalulás
- [ ] ciklus-próba 2 (`E13`): Copilot, gyakorló telepítés, ugyanez
- [ ] natív Windows-próba (`E20`, a Felhasználóval)

## D. Beolvasztás

- [ ] a négy issue zárása (`improvement-gate.py issues`, megerősítéssel, `completed`, a merge SHA-val; a `#20` megjegyzése: az (1) ok a list37-ben megoldódott) — `L38-D33`
- [ ] merge a `main`-be, `chore: improvement-status`, kiadási döntés
