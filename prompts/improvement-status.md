# A keret fejlesztési köreinek állapota

> **Generált fájl — kézzel ne szerkeszd.** Írója: `prompts/scripts/improvement-status.py`;
> ellenőrzés: `improvement-status.py --check`. A folyamat leírása: `framework-development.md`.

| kör | cím | státusz | branch | kezdet | merge | release | megjegyzés |
|---|---|---|---|---|---|---|---|
| [`list1`](improve-list.md) | Prompt fejlesztési lista | `Master merge kész` | — | — | 2026-09-28 `6309314` *(git-kezdet)* | `v0.19.0` (2026-10-06) | — |
| [`list2`](improve-list2.md) | Prompt fejlesztési lista — 2. munkafájl: nagy-flow bővítések | `Master merge kész` | — | — | 2026-09-28 `6309314` *(git-kezdet)* | `v0.19.0` (2026-10-06) | — |
| [`list3`](improve-list3.md) | Prompt fejlesztési lista — 3. munkafájl: ciklus = branch a 01-add-cycles fázisban | `Master merge kész` | — | — | 2026-09-28 `6309314` *(git-kezdet)* | `v0.19.0` (2026-10-06) | — |
| [`list4`](improve-list4.md) | Alespec kétnyelvűsítés — végrehajtási terv | `Master merge kész` | — | — | 2026-09-28 `6309314` *(git-kezdet)* | `v0.19.0` (2026-10-06) | — |
| [`list5`](improve-list5.md) | `as-manual-test-plan` — végrehajtási terv | `Master merge kész` | — | — | 2026-09-28 `6309314` *(git-kezdet)* | `v0.19.0` (2026-10-06) | — |
| [`list6`](improve-list6.md) | Teszt-terv keményítés — végrehajtási terv (két független rész) | `Master merge kész` | — | — | 2026-09-28 `6309314` *(git-kezdet)* | `v0.19.0` (2026-10-06) | — |
| [`list7`](improve-list7.md) | A megerősítő kör lefokozása — végrehajtási terv | `Master merge kész` | — | — | 2026-09-28 `6309314` *(git-kezdet)* | `v0.19.0` (2026-10-06) | — |
| [`list8`](improve-list8.md) | „A zöld kör nem bizonyítja, hogy a KATEGÓRIA lefutott" — végrehajtási terv | `Master merge kész` | — | — | 2026-09-28 `6309314` *(git-kezdet)* | `v0.19.0` (2026-10-06) | — |
| [`list9`](improve-list9.md) | „A teszt megmondja, HOL fut — és a bizonyíték ezt igazolja" — végrehajtási terv | `Master merge kész` | — | — | 2026-09-28 `6309314` *(git-kezdet)* | `v0.19.0` (2026-10-06) | — |
| [`list10`](improve-list10.md) | „A quick-flow ne csússzon el a nagy flow-tól" — végrehajtási terv | `Master merge kész` | — | — | 2026-09-28 `6309314` *(git-kezdet)* | `v0.19.0` (2026-10-06) | — |
| [`list11`](improve-list11.md) | „A tesztek legyenek leltározva, és cikluson kívül is futtathatók" — végrehajtási terv | `Master merge kész` | — | — | 2026-09-28 `6309314` *(git-kezdet)* | `v0.19.0` (2026-10-06) | — |
| [`list12`](improve-list12.md) | „A quick-flow legyen újra rövid" — végrehajtási terv (eltávolító kör) | `Master merge kész` | — | — | 2026-09-28 `6309314` *(git-kezdet)* | `v0.19.0` (2026-10-06) | — |
| [`list13`](improve-list13.md) | „A ciklus utolsó fázisa nem csak merge" — izolált és központosított SDD | `Master merge kész` (2026-09-22) | — | — | 2026-09-28 `6309314` *(git-kezdet)* | `v0.19.0` (2026-10-06) | a `09d` / `VP3` részét a `list16` kivezette |
| [`list14`](improve-list14.md) | „A README ne egy ömlesztett 50 oldalas doksi legyen" — hierarchikus dokumentáció | `Master merge kész` (2026-09-23) | — | — | 2026-09-28 `6309314` *(git-kezdet)* | `v0.19.0` (2026-10-06) | — |
| [`list15`](improve-list15.md) | „A központosított SDD nem fut le" — a CI-lánc kiépítése | `Master merge kész` (2026-09-30) | — | 2026-09-23 | 2026-09-28 `6309314` *(git-kezdet)* | `v0.19.0` (2026-10-06) | részben végrehajtva (a `D′` csomag és társai), a maradék nem fut le |
| [`list16`](improve-list16.md) | „Hol ér véget az SDD?" — a ciklus utáni élet az alespecet használó projektekben | `Master merge kész` (2026-09-30) | `feature/improve-list16` | — | 2026-09-30 `031980d` | `v0.19.0` (2026-10-06) | — |
| [`list17`](improve-list17.md) | A termék szövege és riportjai — belső hivatkozások, a plan táblái, az analyze- és a validálási riport, a PR nélküli ciklusvég a dev-tesztig, a PR körének önjavító hurka | `Master merge kész` (2026-10-04) | `feature/improve-list17` | 2026-09-30 | 2026-10-04 `bc05398` | `v0.19.0` (2026-10-06) | — |
| [`list18`](improve-list18.md) | Az implementálás státusza és a `cycle-status`, a Sonar (helyi és központi), a `secrets/` mappa, a validálási hurok leírása, élő próba a hét új skillre | `Master merge kész` (2026-10-05) | `feature/improve-list18` | 2026-10-05 | 2026-10-05 `5db0d47` | `v0.19.0` (2026-10-06) | nyitva: a forkos PR és az Azure próbája; a tesztrepó tokenjének visszavonása a Felhasználóra vár; a körön kívüli hibák: `L18-D50` |
| [`list19`](improve-list19.md) | Az `05-analyze` javító hurka: a hívó átadása, a fixerek fegyelme és lépéshatára — a `plan-fixer` 82 perces futása nyomán | `Master merge kész` (2026-10-06) | `improve-list19` | 2026-10-06 | 2026-10-06 `0af939e` | `v0.19.0` (2026-10-06) | a `P7` újrajátszása a `list20` `P6`-jába olvadt |
| [`list20`](improve-list20.md) | Az Antigravity subagentjei: a telepített definíció nem töltődik be, az orchestrátor újragépeli — és rövidíti | `Master merge kész` (2026-10-06) | `improve-list20` | 2026-10-06 | 2026-10-06 `01f0a4b` | `v0.20.0` (2026-10-06) | a `P6` újrajátszás (flowx) a Felhasználóra vár |
| [`list20.1`](improve-list20.1.md) | `list20.1` — 20.1 improvement | `Master merge kész` (2026-10-07) | `improve-list20.1` | 2026-10-06 | 2026-10-07 `a0b21d4` | `v0.20.3` (2026-10-08) | a nyitott Copilot-tétel a `list20.2`-ben folytatódik |
| [`list20.2`](improve-list20.2.md) | `list20.2` — 20.2 improvement | `Master merge kész` (2026-10-07) | `improve-list20.2` | 2026-10-07 | 2026-10-07 `b1f0546` | `v0.20.3` (2026-10-08) | a link megnyitása a privát repó miatt nem mért |
| [`list20.3`](improve-list20.3.md) | `list20.3` — 20.3 improvement | `Master merge kész` (2026-10-08) | `improve-list20.3` | 2026-10-07 | 2026-10-08 `02c68c8` | `v0.20.3` (2026-10-08) | mind a hat csomag és mind a 13 próba kész, a próbák két nyitott tétele javítva, a demó pusholva; a 7. szakasz naplójában |
| [`list20.4`](improve-list20.4.md) | `list20.4` — A validálási riport olvashatósága és a hurok megállása | `Master merge kész` (2026-10-09) | `improve-list20.4` | 2026-10-08 | 2026-10-09 `193eb0a` | `v1.0.0` (2026-10-09) | mind a tíz csomag kész, a 24 elfogadási próba zöld; nyitott tétel nincs; a `main`-be olvasztva; a napló a 7. szakaszban |
| [`list20.5`](improve-list20.5.md) | `list20.5` — A telepítés hibája a hurokban, HTTPS mindenhol, ale-spec hibajelentés, az `analizis8` leletei és a jegyzet nyitott tételei | `Master merge kész` (2026-10-09) | `improve-list20.5` | 2026-10-09 | 2026-10-09 `535c3a1` | `v1.0.0` (2026-10-09) | mind a 24 csomag kész, a 63 elfogadási próba zöld (a 38. a valódi GitHub-küldéssel); nyitott tétel nincs; a `main`-be olvasztva; a napló a 7. szakaszban |
| [`list21`](improve-list21.md) | Az Antigravity CLI (`agy`) mint a központosított SDD CI-ágense | `Master merge kész` (2026-10-10) | `improve-list21` | 2026-10-06 | 2026-10-10 `8ad241b` | — | `P0`–`P6` kész, a `main`-be olvasztva; a GitHub Actions-ben `skip` módban a PR-kör beolvasztott, a `rules` szigorú, „megállhat” mód; a napló a 7. szakaszban |
| [`list21.1`](improve-list21.1.md) | `list21.1` — A keret fejlesztésének saját skilljei és az `improvements/` mappa | `Végrehajtásra kész` (2026-10-10) | `improve-list21.1` | 2026-10-10 | — | — | a mérés kész (2.), minden kérdés lezárva (`Q1`–`Q15`), a validálás leletei átvezetve (7.); a végrehajtás a Felhasználó jelére indul |
| [`list22`](improve-list22.md) | A keretrendszer saját tesztkészlete: minden platform, minden skill és subagent, a telepítő minden ága | `Specifikáció alatt` (2026-10-06) | — | 2026-10-06 | — | — | nyitott kérdés nincs; a `framework-development.md`-t a `list20.2` hozta létre, ez a kör a teszt-részekkel bővíti |

**Jelmagyarázat.**

- **státusz** — a kör listájának fejlécéből (``> **Állapot:** `<státusz>` (<dátum>) — <megjegyzés>``); a régi, szabad szövegű fejlécű körökét a `prompts/improvement-history.json` rögzíti. Az öt érték: `Specifikáció alatt` → `Végrehajtásra kész` → `Végrehajtás alatt` → `Végrehajtás kész` → `Master merge kész`.
- **branch** — a kör ága (a fejléc `Branch:` sorából vagy a történeti táblából); `—`, ha a kör nem saját ágon futott.
- **kezdet** — a lista fájlját létrehozó commit dátuma; `—`, ha a fájl a git-történet kezdete (az init commit) előtt keletkezett, és dátumot sem a lista, sem a történeti tábla nem nevez meg.
- **merge** — csak `Master merge kész` státusznál: az első fő-ági commit, amely a kör ágának csúcsát (saját ág nélkül a záró commitját) tartalmazza. *(git-kezdet)*: a kör a git-történet kezdete előtt zárult — a tényleges beolvasztás korábbi, a git csak az init commitot ismeri.
- **release** — az első `v*` címke, amely a merge commitot tartalmazza, a címke dátumával; `—`: beolvasztva, de még kiadatlan (vagy nincs beolvasztva).
- **megjegyzés** — a fejléc szabad megjegyzése (a régi köröknél a történeti tábláé).
