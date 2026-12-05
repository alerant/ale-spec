# `improve-list34` — A telepítés kipróbálása a validálásban: feladatlista és állapot

> Az `improvements/improvement-cycles/improve-list34.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `improve-list34` (a `main` `90ed050`-ról). A végrehajtás csak validálás után, a Felhasználó jelére indul.

## A. Felvétel

- [x] ág, lista, feladatlista, a mért állapot (2026-11-29, a `brainstorm: 14` alapján)

## B. Specifikáció

- [x] `Q1` — a projekt-szintű PS1 a telepítést nem érintő ciklusban (a: marad)
- [x] `Q2` — a `03a` / `quick-flow` kérdésének ajánlása (a: mindig `igen`)
- [x] `Q3` — a `09` ciklusvégi deploy kötelező marad-e (a: marad)
- [x] `Q4` — a PR-kör próba-telepítése „nem” mellett (b: marad, a „nem” csak a helyi validálásra szól)
- [x] validálás (2026-11-30: 17 lelet — 16 javítva, 1 → `Q4`)
- [x] `Q5` — forrás-pontok: új pontok vagy a `before_*` (a: három új pont)
- [x] `Q6` — a forrás-pont bukásának következménye (a: kérdez)
- [x] `Q7` — a kimenet útja a szövegbe, hivatkozás (a: Források alszakasz + kapu)
- [x] `Q8` — quick-flow forrás-pont (a: csak a teljes flow)
- [x] `Q9` — a forrás-pont megállása (b: `--mark-stopped`)
- [x] újravalidálás (2026-11-30, 2. kör: 17 lelet — 16 javítva, 1 → `Q9`)

## C. Végrehajtás

- [x] `P1` — a scriptek (`doc_parsers`, `run-tests.py`, `validate-gate-check.py`; a `pr-round.py` változatlansága) és a lang-kulcsok
- [x] `P2` — `analyze-gate-check.py` (`DA1`–`DA4`)
- [x] `P3` — T0-esetek
- [x] `P4` — a promptok (`hu`, `en`), a quick-flow mérete
- [x] `P7` — a forrás-pontok scriptjei (`plugin_loader`, `plugin-run`, `analyze-gate-check` `SRC1`) és a lang-kulcsok
- [x] `P8` — a forrás-pontok T0-esetei
- [x] `P9` — a forrás-pontok promptjai (`02`, `03a`, `03b`, közös blokkok, `00`) és az `asdev-create-plugin`
- [x] `P5` — a dokumentáció, a meta-prompt
- [x] `P6` — záró söprés, a kör tesztje

## C2. Elfogadási próbák

- [x] `E1` — `nem` → a `--sandbox` `exit 0`, a `--dev-deploy --dry-run` `skip`, a terv döntését nevezi
- [x] `E2` — `nem` → a `package-smoke` `NOT_RUN` a `kimaradas` okkal, a felmentő sor, a `RUN1` zöld, nincs PS1
- [x] `E3` — `igen` → a mai viselkedés
- [x] `E4` — hiányzó mező → `DA1` Must fix, `--stage start` `exit 1` (a `pr-validate` és a `dev-test` mappában nem)
- [x] `E5` — quick-flow: két sor, a mező nélkül `yes`, `nem` → `exit 1`
- [x] `E6` — `as-quick-flow` ≤ 445 mind a négy nyelvpáron; a parity-, doksi- és termékszöveg-kapuk zöldek
- [x] `E7` — a söprés (`saját, tesztelt feladata` / `own, tested task`)
- [x] `E8` — `nem` → nincs `DA2`/`DA3`/`DA4`
- [x] `E9` — nem érintett ciklus: a projekt-szintű PS1 változatlan
- [x] `E10` — a `03a` / `quick-flow` mezője, kérdése, kockázati mondata mindkét nyelven
- [x] `E11` — a gyakorló változat felmentő sora; `T0/training-mode/*` zöld
- [x] `E12` — a PR-kör `nem` mellett is próba-telepít; a `pr-round skip` elutasít
- [x] `E13` — a katalógus 35 pont; a forrás-pont `exit 1`, `--only` újrafuttatás, az újrabelépés a legutolsó kísérlet, `--mark-stopped`
- [x] `E14` — `SRC1`: a Források alszakasz mérése
- [x] `E15` — nincs „32 pont” szöveg
- [x] `E16` — a `plugins.md` új sorai és a Confluence-minta; doksi-kapuk zöldek
- [x] `E17` — az `asdev-create-plugin` a katalógusból és a pont-referenciából választ; a telepített másolat egyezik
- [x] `E18` — a `02` / `03a` / `03b` forrás-pont hívása, a három választás, a Források alszakasz; `phase-calls` zöld

## D. Beolvasztás

- [x] merge a `main`-be, `chore: improvement-status`
- [x] release-döntés (MAJOR: új kötelező tervmező) — 2026-12-05: most nincs kiadás, csak push; a `v5.0.0` a `list35` végén, a zöld keret-teszt után
