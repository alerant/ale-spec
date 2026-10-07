# `list20.2` — 20.2 improvement: feladatlista és állapot

> A `prompts/improve-list20.2.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> **Helye a sorban:** a `list20.1` után, a `list21` és a `list22` előtt. Branch: `improve-list20.2` (az `improve-list20.1`-ről).
> **A végrehajtás csak a Felhasználó kifejezett jelére indul.** A specifikálás alatt csak ez a fájl és a forrás íródik.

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

## B. Specifikáció

- [ ] `Q1` — a skill-mappa neve: forrás-fájlnév vagy frontmatter `name` (mérés)
- [ ] `Q2` — a VS Code Copilot Chat olvassa-e a `.github/skills/`-t (mérés a Felhasználó gépén)
- [ ] `Q3` — a `.github/agents/*.agent.md` subagentek indulnak-e a Copilot CLI-ben (mérés)
- [ ] `Q4` — ismer-e a Copilot `SKILL.md` `model` mezőt (mérés)
- [ ] `Q5` — gépi védőháló a riport kapujában (`D7`), igen / nem (a Felhasználó döntése)
- [ ] `Q6` — a fixture ebben a körben vagy a `list22`-ben (a Felhasználó döntése)
- [ ] `Q7` — megfogja-e ma bármelyik kapu a `kész` deploy melletti hiányzó `dev-test` sort (mérés)
- [ ] `Q8` — a ciklusvégen a `06` vagy a `09` nyissa a driftet (a Felhasználó döntése)
- [ ] `Q9` — alap-URL elég, vagy teljes URL-sablon is (a Felhasználó döntése)
- [ ] `Q10` — a repó neve külön paraméter-e (a Felhasználó döntése)
- [ ] `Q11` — a link a telepített verzió címkéjére vagy a `main`-re mutasson (a Felhasználó döntése)
- [ ] `Q12` — csak a felajánlott lépés linkje, vagy a lezárt fázisé is (a Felhasználó döntése)
- [x] `Q13` — az adatfájl helye: a platform saját mappája, nem közös hely (a Felhasználó döntése, 2026-10-07)
- [ ] `Q14` — a verzió az `as-cycle-status` fejlécében és a hibajegyben is (a Felhasználó döntése)
- [ ] `Q15` — a fő ág felismerése: `origin/HEAD` vagy rögzített név (a Felhasználó döntése)
- [ ] `Q17` — a `spec-input-from-prev.md`: marad szigorúbban (A) vagy megszűnik (B) (a Felhasználó döntése)
- [x] `Q16` — a többi platform verziója: nem jelzi, nincs `--all` — csak a futó platformé (a Felhasználó döntése, 2026-10-07)
- [ ] a végrehajtási csomagok és az elfogadási próbák véglegesítése (a forrás 5. és 6.)
- [ ] végrehajtási utasítás (a `list20.1` 8. szakaszának mintájára)
- [ ] a specifikáció lezárva

## C. Végrehajtás (a Felhasználó jelére)

- [ ] `P1` — mérések (`Q1`–`Q4`)
- [ ] `P2` — a Copilot-telepítés új alakja, a migráció és a telepítés utáni ellenőrzés (`D1`–`D3`)
- [ ] `P3` — a CI selftestje (`D4`)
- [ ] `P4` — dokumentáció és telepítő-kimenet (`D5`)
- [ ] `P5` — az `analyzer` szövege, a fixture és az élő próba, a riport-kapu javaslata (`D6`–`D8`)
- [ ] `P6` — meta-prompt: állapot-bekezdés
- [ ] `P7` — a `dev-test` sor hiánya: kapu a tervezés végén, a ciklusvég drift-útja, a quick-flow riport-sora (`D9`–`D11`)
- [ ] `P8` — dokumentáció-link: helyőrző és feloldás, link-sor a záró és folytató üzenetekben, hivatkozás-tábla, gépi őr (`D12`–`D17`)
- [ ] `P9` — `as-version`: adatfájl, `alespec-version.py`, skill HU+EN, telepítő-kimenet, docs (`D18`–`D22`)
- [ ] `P10` — a `spec-input-from-prev.md` a `Q17` szerint, a `02` bemeneteinek táblája a docs-ban (`D23`–`D26`)
- [ ] elfogadási próbák (a forrás 6.)
- [ ] záró összefoglaló
