# `list20.3` — 20.3 improvement: feladatlista és állapot

> A `prompts/improve-list20.3.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> **Helye a sorban:** a `list20.2` után, a `list21` és a `list22` előtt. Branch: `improve-list20.3` (az `improve-list20.2`-ről).
> **A végrehajtás csak a Felhasználó kifejezett jelére indul.** A specifikálás alatt csak a lista és ez a fájl íródik.

---

## A. Felvétel

- [x] a kör felvéve a `list20.2` körön kívüli leleteiből (2026-10-07)
- [x] mérve: a `descriptions.json` elavult / hiányos sorai (2.1), a nem elavult találatok (2.2), a demó `conventions.md`-je (2.3)

## B. Specifikáció

- [ ] `Q1` — a hívók a leírásban
- [ ] `Q2` — gépi őr az elavult leírásra
- [ ] `Q3` — a demó projekt
- [ ] a `D2` átnézésének előzetes mérése (a teljes `descriptions.json` ↔ a skillek és ágensek törzse)
- [ ] a csomagok és az elfogadási próbák véglegesítése (5., 6.)
- [ ] végrehajtási utasítás (8.)
- [ ] a specifikáció lezárva — a fejléc `Végrehajtásra kész`

## C. Végrehajtás (a Felhasználó jelére)

- [ ] a fejléc `Végrehajtás alatt` (az első csomag commitjában)
- [ ] `P1` — a leírások javítása és a teljes átnézés
- [ ] `P2` — a hívók és a gépi őr
- [ ] `P3` — a demó projekt (a `Q3` szerint)
- [ ] `P4` — meta-prompt
- [ ] az elfogadási próbák lefutottak
- [ ] a fejléc `Végrehajtás kész` (a záró commitban)

## D. Beolvasztás

- [ ] a `main`-be olvasztás; a fejléc `Master merge kész` a merge commitban
- [ ] utána az `improvement-status.md` újragenerálva, külön commitban (`chore: improvement-status`)
