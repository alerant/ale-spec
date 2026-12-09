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
- [ ] a négy issue `in-progress` címkéje és megjegyzése (egy megerősítéssel, a specifikáció commitja után)
- [ ] validálás (`/asdev-validate-improvement improve-list38`)

## C. Végrehajtás

- [ ] `P13` — célzott keret-teszt, a ciklus-próba kérdése
- [ ] `P5` — a gyakorló elfogadás közös függvénye és a rács-teszt
- [ ] `P1` — a `⟂` szabály és a `T7` jelzés
- [ ] `P2` — gyakorló `05` egy kör, az olvasók
- [ ] `P10` — gyakorló tervezési kapuk: lenyomat, kétszintű profil
- [ ] `P11` — a telepítő előfeltétel-ellenőrzése
- [ ] `P3` — `input-from-next.py`, `NX6`
- [ ] `P4` — a visszaküldés szabálya; gyakorló módban nincs visszaküldés
- [ ] `P6` — a megállt gyakorló validálás lezárása
- [ ] `P7` — a `03b` belépője
- [ ] `P16` — `#21`: a TLS-kapu nem olvassa a `Sources`-linkeket
- [ ] `P17` — `#22`: az építő ciklus build-fogyasztói leltára, `BC1`
- [ ] `P18` — `#20`: a `03b` száraz kapu-futása, a kérésfájl, „KAPU ZÖLD”
- [ ] `P19` — `#16`: a `cycle-status` tud a ciklus ágáról
- [ ] `P20` — kötelező dokumentáció: `doc-check`, `can-implement`, `can-merge`
- [ ] `P12` — angol asdev eszköz és keret-teszt
- [ ] `P14` — a teszt-LLD az asdev eszközben
- [ ] `P15` — az `asdev-cycle-trial` skill (az `alerant/ale-spec-test` repóval)
- [ ] `P9` — meta-prompt, záró célzott keret-teszt
- [ ] ciklus-próba 1 (`E13`): Copilot, rendes telepítés, az LLD 1. ciklusa → PR, elfogadás, `/as-finish-pr`, visszagyalulás
- [ ] ciklus-próba 2 (`E13`): Copilot, gyakorló telepítés, ugyanez
- [ ] natív Windows-próba (`E20`, a Felhasználóval)

## D. Beolvasztás

- [ ] merge a `main`-be, `chore: improvement-status`, kiadási döntés
