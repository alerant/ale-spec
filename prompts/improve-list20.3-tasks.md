# `list20.3` — 20.3 improvement: feladatlista és állapot

> A `prompts/improve-list20.3.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> **Helye a sorban:** a `list20.2` után, a `list21` és a `list22` előtt. Branch: `improve-list20.3` (az `improve-list20.2`-ről).
> **A végrehajtás csak a Felhasználó kifejezett jelére indul.** A specifikálás alatt csak a lista és ez a fájl íródik.

---

## A. Felvétel

- [x] a kör felvéve a `list20.2` körön kívüli leleteiből (2026-10-07)
- [x] mérve: a `descriptions.json` elavult / hiányos sorai (2.1), a nem elavult találatok (2.2), a demó `conventions.md`-je (2.3)
- [x] a 3. téma felvéve: a projekt architektúrája a tervben (flowx `cycle-02`, az Antigravity elemzése); mérve: a keret mai állapota és a javaslatok értékelése (2.4)

## B. Specifikáció

- [x] `Q1` — a hívók a leírásban → (a): a mondat kikerül, a forrás a `called_by` (2026-10-07)
- [x] `Q2` — gépi őr az elavult leírásra → (a): a `product-text-check.py` bővül, három szabály (2026-10-07)
- [x] `Q3`/1 — a `09` merge-típusa → (a): a `09` olvassa a `Merge típusa` mezőt (2026-10-07)
- [x] `Q3`/2 — a demó projekt elavult skill-neve → (a): javítás a demó `main`-jén, push megerősítéssel (2026-10-07)
- [x] `Q4` — a 3. téma hatóköre → (b): `D4`–`D6`, `D8` (2026-10-07)
- [x] `Q5` — a `Réteg:` mező gépi őre → (a): kapu az `analyze-gate-check.py`-ban (2026-10-07)
- [x] `Q6` — a `03b` és a `04` → (a): nincs keret-szabály, a `conventions.md` tesztelési következménye (2026-10-07)
- [x] `Q7` — a quick-flow → (a): félmondat a meglévő sorban (2026-10-07)
- [x] `Q8`/1 — mikor kötelező az architektúra-alszakasz → (b): mindig, átmenettel (2026-10-07)
- [x] `Q8`/2 — egy alszakasz vagy kettő → (a): egy (2026-10-07)
- [x] a `D2` átnézésének előzetes mérése (a teljes `descriptions.json` ↔ a skillek és ágensek törzse) — 2.2a (2026-10-07)
- [x] `Q9` — a leírás két forrása → (a): jelölő a forrás-frontmatterben, a szöveg csak a JSON-ban (2026-10-07)
- [x] `Q10` — a `D13` átmenete a futó ciklusokra → (a): a terv státusza dönt (2026-10-07)
- [x] a csomagok és az elfogadási próbák véglegesítése (5., 6.)
- [x] végrehajtási utasítás (8.)
- [x] a specifikáció lezárva — a fejléc `Végrehajtásra kész` (2026-10-07)
- [x] újranyitva a 4. témával — a fejléc `Specifikáció alatt` (2026-10-07); mérve (2.5)
- [x] `Q11` — a mappa neve és helye → nincs új mappa: `spec-input-for-upcoming.md` a saját ciklus mappájában (2026-10-07)
- [x] `Q12` — a mappa tartalma → okafogyott
- [x] `Q13` — az `01` szerepe → a `Q16`-ba olvadt
- [x] `Q14` — a quick-flow → rákérdez: megvalósítja, vagy továbbmásolja a saját fájljába (2026-10-07)
- [x] `Q15` — mikor a fájl, mikor roadmap-sor → (b): fájl + egysoros roadmap-mutató (2026-10-07)
- [x] `Q16` — melyik fájlt nézi az `01` → (c): lánc + gyűjtés (2026-10-07)
- [x] a 4. téma csomagja és próbái (5., 6.: `P6`, 10–12. próba), a 8. szakasz igazítása
- [x] a specifikáció újra lezárva — a fejléc `Végrehajtásra kész` (2026-10-07)
- [x] a 4. téma és a dokumentáció részletes átnézése — két téves 2.2a-lelet javítva, az 5.1 doksi-tábla felvéve; a fejléc vissza `Specifikáció alatt` (2026-10-07)
- [x] `Q17` — ha a következő ciklus már fel van véve → (a): a `02` követi a mutatót (2026-10-07)
- [x] `Q18` — a dokumentáció „Hívja” oszlopa → (a): marad, `DG9` őrzi (2026-10-07; a `DG7` foglalt volt)
- [x] a specifikáció harmadszor lezárva — a fejléc `Végrehajtásra kész` (2026-10-07)
- [x] záró átnézés (belső ellentmondások + tényállítások) — javítva, új kérdés nélkül; a fejléc `Végrehajtásra kész` marad (2026-10-07)

## C. Végrehajtás (a Felhasználó jelére)

- [x] a fejléc `Végrehajtás alatt` (az első csomag commitjában)
- [x] `P1` — az eleji újramérés (változott-e a 2.2a óta), a leírások javítása, a teljes átnézés (2.2a) és az elavult törzsek
- [x] `P2` — a hívók, a gépi őr, az egy forrás és a doksi „Hívja” oszlopa (`D3`, `D10`, `D14`, `D22`)
- [x] `P3` — a `09` / `09b` merge-típusa és a demó projekt (`D11`, `D12`)
- [x] `P5` — a projekt architektúrája a tervben (`D4`–`D9`, `D13`)
- [x] `P6` — a következő ciklus részletes bemenete (`D15`–`D17`, `D19`–`D21`)
- [x] `P4` — meta-prompt
- [x] az elfogadási próbák lefutottak (1–13) — az élő próbák (4., 5., 11., 12.) a Felhasználó engedélyével, lásd a napló „Élő próbák” sorát
  - [x] a quick-flow „nem” ága és a már felvett ciklus tétele — javítva (2026-10-08, a Felhasználó döntése, a napló sora)
  - [x] a `cycle-status.py` flow-jelzése `plan.md` előtt — javítva (2026-10-08, a Felhasználó döntése, a napló sora)
- [x] a demó push-a (`D12`) — a Felhasználó megerősítésével (2026-10-08): `4bc00aa..11b66ee`, a javítással együtt a két korábbi init-commit is
- [x] a fejléc `Végrehajtás kész` (a záró commitban)

## D. Beolvasztás

- [x] a `main`-be olvasztás; a fejléc `Master merge kész` a merge commitban
- [ ] utána az `improvement-status.md` újragenerálva, külön commitban (`chore: improvement-status`)
