# `list20.2` — 20.2 improvement: feladatlista és állapot

> A `prompts/improve-list20.2.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> **Helye a sorban:** a `list20.1` után, a `list21` és a `list22` előtt. Branch: `improve-list20.2` (az `improve-list20.1`-ről; 2026-10-07-én fast-forward a `main`-re, `a0b21d4`).
> **A végrehajtás csak a Felhasználó kifejezett jelére indul.** A specifikálás alatt csak a lista és ez a fájl íródik.

---

## A. Felvétel

- [x] a kör felvéve a `list20.1` két nyitott tételéből (2026-10-07)
- [x] a Copilot-hiba oka mérve: 22 `applyTo` nélküli `.instructions.md`, 1,6 MB statikus betöltés (a forrás 2.1)
- [x] a működő alak mérve: `.github/skills/<név>/SKILL.md` — a CLI elindul, a skill fut (2.2)
- [x] a `D26` Copilotra mérve: kérdés nélküli fázis-záró commit (2.3)
- [x] a 26. próba két sikertelen kiváltási kísérlete elemezve (2.4)
- [x] a `list20.1` `P17` nyitott tétele (régi fázis-útmutatás a `09-merge-deploy-test` skillben) felvéve, majd kivéve: a `list20.1`-ben javítva (`0b3dac1`)
- [x] felvéve: a `dev-test` sor pótlása a ciklusvégen, drift nélkül (Téma 3)
- [x] felvéve: dokumentáció-link a következő lépés ajánlásánál, paraméterezhető alap-URL (Téma 4, a Felhasználó kérése)
- [x] felvéve: `as-version` — a telepített verzió és forrása, egy fájlból (Téma 5, a Felhasználó kérése)
- [x] felvéve: a `spec-input-from-prev.md` értelme és a `02` bemenetei (Téma 6, a Felhasználó kérdése)
- [x] felvéve: a keret fejlesztésének állapota — `improvement-status.md`, gépileg olvasható státusz (Téma 7, a Felhasználó kérése)
- [x] felvéve: `framework-development.md` a gyökérben, a folyamat-részével (`D31`, a `list22` `L22-D7`-éből előrehozva, a Felhasználó döntése)

## B. Specifikáció

- [x] `Q1` — a skill-mappa neve — mérve: a frontmatter `name` dönt, a mappanév szabad (2026-10-07)
- [x] `Q2` — a VS Code Copilot Chat és a `.github/skills/` — 1.138 igen, 1.108 nem; a régi VS Code-ot a keret nem kezeli (2026-10-07)
- [x] `Q3` — a subagentek Copilot alatt — mérve: név szerint indulnak, a `.agent.md` modelljén (2026-10-07)
- [x] `Q4` — `model` mező a `SKILL.md`-ben — mérve: nem hat (2026-10-07)
- [x] `Q5` — gépi védőháló a riport kapujában — jelzésként, visszasorolás nélkül (2026-10-07)
- [x] `Q6` — a fixture ideje — ebben a körben, kézzel (2026-10-07)
- [x] `Q7` — megfogja-e ma kapu a hiányzó `dev-test` sort — mérve: nem, a kapu bővül (2026-10-07)
- [x] `Q8` — ki nyitja a ciklusvégi driftet — a `06` (2026-10-07)
- [x] `Q9` — alap-URL vagy sablon is — mindkettő (2026-10-07)
- [x] `Q10` — a repó neve paraméter-e — nem (2026-10-07)
- [x] `Q11` — címke vagy `main` — a telepített címke (2026-10-07)
- [x] `Q12` — melyik lépés linkje — csak a felajánlotté (2026-10-07)
- [x] `Q13` — az `alespec-install.json` helye — a platform saját mappája (2026-10-07)
- [x] `Q14` — a verzió máshol is — az `ale-spec.version` a ciklus mappájában, más nem (2026-10-07)
- [x] `Q15` — a fő ág felismerése — nincs; branch mindig, címke csak `main`/`master` címkézett commitján (2026-10-07)
- [x] `Q16` — a többi platform verziója — nem jelzi, nincs `--all` (2026-10-07)
- [x] `Q17` — a `spec-input-from-prev.md` sorsa — A) marad, szigorúbban (2026-10-07)
- [x] `Q18` — a más platform skill-mappáját olvasó Copilot — csak a dokumentáció (2026-10-07)
- [x] `Q19` — mikor íródik az `ale-spec.version` — fázisonként, ha változott (2026-10-07)
- [x] `Q20` — a fejléc-státusz értékkészlete — öt státusz, release külön oszlop, kezdet + merge dátum (2026-10-07)
- [x] `Q21` — generált vagy kézzel vezetett `improvement-status.md` — generált, `--check`-kel (2026-10-07)
- [x] `Q22` — a régi körök státusza — történeti tábla (2026-10-07)
- [x] `Q23` — a hely és a meta-prompt — `prompts/`, a meta-prompt csak tartalom (2026-10-07)
- [x] a `D9`/`D10` pontosítása: kimondott `Dev-teszt: nincs — <indok>`, `under construction` mellett nincs követelmény (a Felhasználó döntése, 2026-10-07)
- [x] a dokumentáció frissítési helyeinek leltára (3.7, a Felhasználó kérése, 2026-10-07)
- [x] a végrehajtási csomagok és az elfogadási próbák véglegesítése (5., 6.) (2026-10-07)
- [x] végrehajtási utasítás (8.) (2026-10-07)
- [x] konzisztencia-átnézés (2026-10-07)
- [x] a Felhasználó kérése a 20.2 részeként: `framework-development.md` kisbetűvel, visszamenőleges `improvement-status.md`, a meta-prompt kötelező status-szabálya (2026-10-07)
- [x] a specifikáció lezárva — a fejléc `Végrehajtásra kész` (2026-10-07)

## C. Végrehajtás (a Felhasználó jelére; a sorrend az 5. szakaszé)

- ~~`P1`~~ — nem kell: a `Q1`–`Q4` a specifikációban mérve
- [x] a fejléc `Végrehajtás alatt` (az első csomag commitjában)
- [x] `P11` — a keret fejlesztésének állapota: fejléc-alak, `improvement-status.py` (+ a telepítő kizárólistája, a `product-text-check.py` `EXEMPT` sora), `improvement-status.md` visszamenőleg minden körrel (`list1`–`list22`), `improvement-history.json`, `framework-development.md` a gyökérben, kisbetűvel (`D27`–`D31`) — próbák: 11, 12
- [x] `P2` — a Copilot-telepítés új alakja, a migráció és a telepítés utáni ellenőrzés (`D1`–`D3`) — próbák: 1, 2, 3
- [x] `P3` — a CI selftestje (`D4`) — próba: 4
- [ ] `P4` — dokumentáció és telepítő-kimenet (`D5`; 3.7, Téma 1)
- [ ] `P5` — az `analyzer` szövege, a fixture és az élő próba, a riport-kapu jelzése (`D6`–`D8`; 3.7, Téma 2) — próbák: 5, 6
- [ ] `P7` — a `dev-test` sor: kapu a tervezés végén a kimondott „nincs” alakkal, a ciklusvég drift-útja, a quick-flow riport-sora (`D9`–`D11`; 3.7, Téma 3) — próba: 7
- [ ] `P9` — `as-version`: adatfájl, `alespec-version.py`, skill HU+EN, telepítő-kimenet, a ciklus `ale-spec.version`-je, docs, a `framework-development.md` verzió-része (`D18`–`D22`; 3.7, Téma 5) — próba: 9
- [ ] `P8` — dokumentáció-link: helyőrző és feloldás, link-sor a záró és folytató üzenetekben, horgonyok, gépi őr (`D12`–`D17`; 3.7, Téma 4) — próba: 8
- [ ] `P10` — a `spec-input-from-prev.md` (A irány, `D23A`–`D25A`), a `02` bemeneteinek táblája a docs-ban (`D26`; 3.7, Téma 6) — próba: 10
- [ ] `P6` — meta-prompt: a `list20.2` tartalmi bekezdése (állapot nélkül), a táblák és listák, az állapot-szakasz első sora, a „Feladatod” új, kötelező bekezdése (a status fájlt mindig írni kell), a „Bármit is módosítasz” 8. pontja (`D27`, `D30`, `D31`)
- [ ] mind a 12 elfogadási próba (6.) lefutott, az eredmény a naplóban
- [ ] a fejléc `Végrehajtás kész` (a záró commitban)
- [ ] záró összefoglaló

## D. Beolvasztás (a végrehajtás után, külön lépés)

- [ ] a `main`-be olvasztás; a fejléc `Master merge kész` a merge commitban
- [ ] utána az `improvement-status.md` újragenerálva, külön commitban a `main`-en (`chore: improvement-status`); `improvement-status.py --check` zöld
