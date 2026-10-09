# `list20.5` — A telepítés hibája a hurokban, HTTPS mindenhol, ale-spec hibajelentés és az `analizis8` leletei: feladatlista és állapot

> A `prompts/improve-list20.5.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> **Helye a sorban:** a `list20.4` után, a `list21` és a `list22` előtt. Branch: `improve-list20.5` (a `main` `114f87c`-ről).
> **A végrehajtás csak a Felhasználó kifejezett jelére indul.** A specifikálás alatt csak a lista és ez a fájl íródik.

---

## A. Felvétel

- [x] a kör felvéve; az 1. téma a flowx-java `cycle-02` két dev-teszt bukásából (2026-10-09)
- [x] mérve: a két bukás, a projekt saját `image-smoke.sh`-ja, a keret mai `09`/`09b` szerkezete (2.1, 2.2)
- [x] mérve: a quick-flow mérete (443 / 445 sor), a `.ci/` tulajdon-szabálya, a `.alespec-*` README-k telepítése

## B. Specifikáció

- [x] `Q1` — hol fusson a telepítés és a dev-teszt → a Felhasználó iránya: `D1`–`D3` (2026-10-09)
- [x] `Q2` — a telepítést érintő ciklus felismerése → (b): mező a tervben + két gépi jel (`D4`)
- [x] `Q3` — hol fut a kipróbálás a cikluson belül → (a): a `07` teljes körének utolsó lépése (`D5`; a visszaállítás helyett a `D13`/`D14` óta a próba-példány lebontása)
- [x] `Q4` — hozzáférés nélkül → (a): a `00` mezője + a telepítéshez hasonló `package-smoke` (`D6`)
- [x] `Q5` — a `09` hurka → (a): a `09b` mintája (`D7`)
- [x] `Q6` — a központosított hely → (c), majd pontosítva: csak egy üres, a projekt által kitöltendő hook (`D8`); részletes doksi (`D10`)
- [x] `Q7` — a quick-flow → (c): a validálás és a ciklusvég, a felismerés a diffből (`D9`)
- [x] `Q8` — a hook helye → (b): `.alespec-hooks/` (`D11`)
- [x] `Q9` — a `.alespec-*` README frissítése → (a): a kereté, minden telepítéskor (`D12`)
- [x] a validálás próba-célba telepít, a módját a projekt-beállítás dönti el → a Felhasználó iránya (`D13`)
- [x] `Q10` — a próba-cél mechanizmusa → (a): egy projekt-hook, `sandbox.sh up|smoke|diag|down`, helyben és CI-ben ugyanaz (`D14`); a `D5`/`D6`/`D8`/`D11` és a csomagok, próbák, doksi-terv átírva
- [x] a projekt-beállítás a telepítést sarkalatos pontként kezeli; a „még nincs kitalálva” állapot és emlékeztetői (`D15`)
- [x] csomagok, próbák, végrehajtási utasítás, Dokumentáció szakasz megírva (2026-10-09)
- [x] felvéve a 2. téma (HTTPS mindenhol, a tanúsítvány a tervezésben); mérve: a keret szövege, a flowx-java mockjai, a `failed-validation-03`/`04` (2.1, 2.3)
- [x] `Q11` → (a): `HTTPS mindenhol` mező, kivétel-lista, `HT1` (`D17`)
- [x] `Q12` → (a): `local-tls.py` (`D18`)
- [x] `Q13` → (a): kérdéssor a `02`-ben, `TLS-kapcsolatok` tábla, pozitív/negatív tesztek, `HT2`/`HT3` (`D19`)
- [x] `Q14` → (b): quick-flow — a közös részek + egy mondat (`D20`)
- [x] a 2. téma csomagjai (`P11`–`P13`), próbái (24.–32.) és doksi-sorai (2026-10-09)
- [x] felvéve a 3. téma (önelemzés, ha a keret elakad); mérve: a flowx-java `tmp/analizis*.md` kilenc fájlja (2.4)
- [x] `Q15` → kézi parancs, `/as-report-alespec-issue`; az emlékeztető sor jóváhagyva (`D22`)
- [x] `Q16` → (a): követett `.alespec-issues/`, kötött sablon (`D23`)
- [x] `Q17` → (a): a fő ágens írja (`D24`)
- [x] `Q18` → projektfüggő továbbítás, alapból issue az ale-spec repóban, projekt-kóddal, jóváhagyással (`D25`)
- [x] a 3. téma csomagjai (`P14`–`P16`), próbái (33.–40.) és doksi-sorai (2026-10-09)
- [x] konzisztencia-átnézés: 28 javítás (a cím és a hatókör, a hook `4`-es kódja és a környezeti hiba útja, az `Előkészítés` a TLS- és HTTP-szabályokban, a `.alespec-*` mappák teljes listája, a `09` hurka és a `08` újrafuttatása, `7/v`–`7/x`) (2026-10-09)
- [x] felvéve a 4. (záró) téma: a flowx-java `tmp/analizis8.md`; mérve a mai `main`-hez (2.5)
- [x] `D26` — az apró leletek csomagja, jóváhagyva
- [x] `Q19` → (a): a hibaleírás kiváltó oka, `failed-validation.py check`, pillanatkép (`D27`)
- [x] `Q20` → (a): a KF1 `Hatás` / `Igazoló teszt`, `KF2`, kulcs-paritás, projekt-szintű kötés-ellenőrzés (`D28`)
- [x] `Q21` → (a): `Előkészítés` oszlop, a környezeti hiba külön útja, a `06` záró futtatása (`D29`)
- [x] `Q22` → (a): a `08` határa, korai jelzés, újrafuttatási ág (`D30`)
- [x] a 4. téma csomagjai (`P17`–`P21`), próbái (41.–51.) és doksi-sorai (2026-10-09)
- [x] a specifikáció lezárása: `Végrehajtásra kész` (2026-10-09) — **újranyitva** ugyanaznap az 5. témával
- [x] a Dokumentáció szakasz újramérése döntésenként (`grep`): a `skills-and-agents.md` skill- és agent-sorai, az `ale-spec-directory-structure.md` skill-, közös blokk- és script-sorai felvéve; a `model-selection.md`, a `platform-integration.md` és a `routes.md` mérve nem érintett (2026-10-09)
- [x] felvéve az 5. téma: a `jegyzet.md` nyitott tételei; mérve mind a 20 tétel (2.6): 13 kész, 6 nyitott — `Q23`–`Q28` (2026-10-09)
- [x] `Q23` → (a): külön kör, a doksi lehetőségként említi (`D31`)
- [x] `Q24` → (a): élő próba mind a négy ágra (`D32`)
- [x] `Q25` → (a): `roadmap-merge.py` a merge-ágon (`D33`)
- [x] `Q26` → (a): élő futtatással talált négy hiba + gépi őr (`DG10`) (`D34`)
- [x] `Q27` → (a)+(c): a terv mezője + a 3/a harmadik választása (`D35`)
- [x] `Q28` → később, külön körben (`D36`)
- [x] az 5. téma csomagjai (`P22`–`P24`), próbái (52.–62.) és doksi-sorai (2026-10-09)
- [x] a specifikáció újbóli lezárása: `Végrehajtásra kész` (2026-10-09)

## C. Végrehajtás

- [x] `P1` — a projekt-beállítás, a hook váza és a közös olvasó (`D4`, `D11`, `D14`, `D15`)
- [x] `P2` — a terv mezője és kapuja (`D4`)
- [x] `P3` — a próba-telepítés a `07` teljes körében (`D5`, `D13`)
- [x] `P4` — a telepítéshez hasonló helyi próba (`D6`)
- [x] `P5` — a `09` javító hurka (`D7`)
- [x] `P6` — a PR köre (`D8`)
- [x] `P7` — a quick-flow (`D9`)
- [x] `P8` — a `.alespec-*` README-k (`D12`)
- [x] `P11` — a HTTPS projekt-szintű része és a helyi tanúsítványok (`D17`, `D18`)
- [x] `P12` — a tanúsítvány a spec-ben, a tervben és a tesztekben (`D17`, `D19`)
- [x] `P13` — a HTTPS a quick-flow-ban (`D20`)
- [x] `P14` — az `as-report-alespec-issue` skill és a sablon (`D22`–`D24`)
- [x] `P15` — a továbbítás (`D25`)
- [x] `P16` — az emlékeztető sor (`D22`)
- [x] `P17` — az apró leletek (`D26`)
- [x] `P18` — a hibaleírás kiváltó oka (`D27`)
- [x] `P19` — a konfigurációs kulcs hatása (`D28`)
- [x] `P20` — az előkészítés és a környezeti hiba (`D29`)
- [x] `P21` — a `08` határa és újrafuttatása (`D30`)
- [x] `P22` — a roadmap gépi egyesítése (`D33`)
- [x] `P23` — a CI-példák és az őrük (`D34`)
- [x] `P24` — a `09` deployja, ha a ciklus már telepített (`D35`)
- [x] `P9` — a dokumentáció és a meta-prompt (`D10`)
- [ ] `P10` — a záró próbák (21.–23.) és a `report-bug` / `synchronize-cycle` élő próbái (52.–55., `D32`)

## D. Nyitott tételek

*(A végrehajtás tölti ki: `nyitott:` sorok.)*

- nyitott: a `P10` élő próbáinak hibái, még javítandók (ebben a körben): `plan-fixer` nem kapja meg a `TLS-kapcsolatok` tábla sablonját (29. próba); `run-tests.py --deploy-state` nem ellenőrzi a `sandbox` kategóriát `homokozó` / `helyi klaszter` mellett; `alespec-issue.py` fejléc-olvasó (`Érintett ciklus` álnév, a belső backtickek, a `A projekt HEAD-je` mező); `roadmap-merge.py` az új ciklus-szakaszt a záró `Input for future cycles` után, `---` nélkül teszi. A C-csoport (9, 10, 31É, 41/n, 47, 48, 50É) jelentése még nem érkezett meg.
- nyitott (következő kör, a korábbi körökből örökölt): `synchronize-cycle` A ága nem ellenőrzi gépileg, hogy a hibajavító ciklus már a `main`-en van-e; `phase-close.py` `commit_line()` commit nélküli lépésnél is „a fázis commitja” sort ír; `cycle-status.py` a ⏸ sorban nem nevezi a hibajavító ciklust; a záró üzenetben a doksi-link és a `phase-close.py` kimenetének sorrendje ellentmondásos; a `report-alespec-issue` nem mondja meg, mi legyen egy már meglévő, nem továbbított jelentéssel.
- nyitott: a 38. próba (valódi küldés egy scratch GitHub-repóba) — a `gh` be van jelentkezve, de egy repó és egy issue létrehozása a Felhasználó fiókjában kifelé menő lépés; jóváhagyásra vár (lehetőségek: privát scratch-repó létrehozása és törlése a próba után · a meglévő keret-repóba egy `alespec-issue` címkés próba-issue, utána lezárva · nem futtatjuk). A `gh`-csonkos próba a valódi utat lefedte.
