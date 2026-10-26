# `list24.3` — Dev deploy és dev-teszt a validálásban: feladatlista és állapot

> Az `improvements/improvement-cycles/improve-list24.3.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `improve-list24.3` (a `main` `3723a7e`-ről, 2026-10-26-tól a `95d09d0`-n). A végrehajtás csak validálás után,
> a Felhasználó jelére indul (a `list24.2` beolvasztva).

## A. Felvétel

- [x] ág és worktree (`../ale-spec-improve-list24.3`), a lista és ez a fájl, felvételi commit

## B. Specifikáció

- [x] Q1 — valódi dev deploy a 07-ben (L24.3-D1)
- [x] Q2 — a 09 első deployja marad (L24.3-D3)
- [x] Q3 — fájl + konfig feltételek, két ponton (L24.3-D6)
- [x] Q4 — egy felismerő (L24.3-D2)
- [x] Q5 — az útvonal a `conventions.md`-ben, mindig a helyi gépen (L24.3-D4)
- [x] Q6 — mező + `dev-test` sorok + `Dev-konfiguráció` (L24.3-D7)
- [x] Q7 — egyszeri megerősítés, visszaállítás kimerüléskor (L24.3-D9)
- [x] Q8 — a 09 dev-teszt hurka önjáró, a dev deploy a validálási kör része (L24.3-D13–D15)
- [x] Q9 — (#13) a hibajavító ciklus neve: `cycle-NN.M_bugfix_<slug>` (L24.3-D16)
- [x] Q10 — a sorszám futó ciklus nélkül és a futó elé; a régi ciklusokhoz nem nyúlunk (L24.3-D17, D18)
- [x] Q11 — (validálási lelet #4) a `dev-test` mappa bizonyítéka: kísérlet-blokk (L24.3-D19)
- [x] Q12 — felfüggesztett ciklus: futónak számít; futó hibajavítót másik nem előz meg (L24.3-D20)
- [x] Q13 — a felfüggesztés kapuja minden nyitott hibajavító ciklust néz (L24.3-D21)
- [x] validálás (`/asdev-validate-improvement improve-list24.3`, 3 kör, 2026-10-26)
- [x] Q14 — (P8, a Felhasználó késői kérése) hol szól: `09`, `09b`, központi `09a` (L24.3-D22)
- [x] Q15 — a script írja a farkat, az ágens felajánlja a váltást (L24.3-D23, D24)
- [x] Q16 — No-VCS: a `08` farka a `09` `n/a` ágára vezet, a folytatás ott szól (L24.3-D25)
- [x] újravalidálás a P8-cal (`/asdev-validate-improvement improve-list24.3`, 4–5. kör, 2026-10-26)

## C. Végrehajtás

- [x] előfeltétel: `list24.2` beolvasztva, az ág a friss `main`-re téve, a hivatkozások újramérve (2026-10-26, `95d09d0`)
- [x] P1 — a `conventions.md` új szekciója, az olvasók, a formátum `5`, a `frissítés` átvezetése (+ doksi, 9. szakasz)
- [x] P2 — a terv számonkérése (`DA1` a táblából, `DA4`, a terv két új mezője)
- [x] P3 — a `07` dev-deploy lépése, a belépő diff-újramérése
- [x] P4 — a másik út (`validate-quick-flow`)
- [x] P6 — a `09` önjáró dev-teszt hurka, a doksi új alszakaszával (`self-healing-loops.md`)
- [x] P7 — a hibajavító ciklus sorszáma és neve (`cycle_ids.py`, `cycle-open.py --bugfix --before`, a 15 script, #13)
- [x] P5 — meta-prompt, a dokumentáció söprése (E11), referencia-jegyzék, záró keret-teszt
- [x] P8 — a hibajavító ciklus vége visszavezet a felfüggesztett ciklushoz (`phase-close.py`, a `09` / `09a` / `09b` skill, + doksi)

## E. Elfogadási próbák

- [x] E1 — friss `00`: `5`-ös formátum, az új szekció, régi fájlon megállás
- [x] E2 — a `frissítés` átvezetése, a `DA1` ugyanazt adja
- [x] E3 — terv-idő: `config: env`, `DA4`
- [x] E4 — `no-pr` / `all` útvonal
- [x] E5 — a `07` lépése csonk-parancsokkal, visszaállítás csak megálláskor, egyszeri megerősítés
- [x] E6 — a `07` belépője: diff-drift
- [x] E7 — quick-flow felismerés, a méret ≤ 445
- [x] E8 — söprés: `Telepítési fájlok`, „csak a ciklusvég”
- [x] E10 — a `09` önjáró hurka
- [x] E11 — dokumentáció, a `self-healing-loops` új alszakasza
- [x] E12 — `cycle-open.py`: a hibajavító ciklus neve és sorszáma
- [x] E13 — a 15 script és a `version-bump.py` az alsorszámmal
- [x] E14 — söprés: `bugfix-for`, „nem a szám hordozza”
- [x] E15 — `report-bug.md`: minden ágon keres, a felfüggesztett futó, futó hibajavítónál Ág 1 kérdés nélkül
- [x] E16 — `phase-close.py`: a folytatás-farok a `09` / `09b` / központi `09a` végén
- [x] E9 — minden kötelező ellenőrzés és a keret-teszt zöld

## D. Beolvasztás

- [x] merge a `main`-be, `chore: improvement-status`
- [x] a #13 lezárása (`improvement-gate.py issues`), megerősítés után
- [x] release-döntés: `v3.1.0` (a Felhasználó döntése; az ajánlás `v4.0.0` volt)
