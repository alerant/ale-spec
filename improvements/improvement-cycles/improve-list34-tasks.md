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

## C. Végrehajtás

- [ ] `P1` — a scriptek (`doc_parsers`, `run-tests.py`, `validate-gate-check.py`; a `pr-round.py` változatlansága) és a lang-kulcsok
- [ ] `P2` — `analyze-gate-check.py` (`DA1`–`DA4`)
- [ ] `P3` — T0-esetek
- [ ] `P4` — a promptok (`hu`, `en`), a quick-flow mérete
- [ ] `P5` — a dokumentáció, a meta-prompt
- [ ] `P6` — záró söprés, a kör tesztje

## C2. Elfogadási próbák

- [ ] `E1` — `nem` → a `--sandbox` `exit 0`, a `--dev-deploy --dry-run` `skip`, a terv döntését nevezi
- [ ] `E2` — `nem` → a `package-smoke` `NOT_RUN` a `kimaradas` okkal, a felmentő sor, a `RUN1` zöld, nincs PS1
- [ ] `E3` — `igen` → a mai viselkedés
- [ ] `E4` — hiányzó mező → `DA1` Must fix, `--stage start` `exit 1` (a `pr-validate` és a `dev-test` mappában nem)
- [ ] `E5` — quick-flow: két sor, a mező nélkül `yes`, `nem` → `exit 1`
- [ ] `E6` — `as-quick-flow` ≤ 445 mind a négy nyelvpáron; a parity-, doksi- és termékszöveg-kapuk zöldek
- [ ] `E7` — a söprés (`saját, tesztelt feladata` / `own, tested task`)
- [ ] `E8` — `nem` → nincs `DA2`/`DA3`/`DA4`
- [ ] `E9` — nem érintett ciklus: a projekt-szintű PS1 változatlan
- [ ] `E10` — a `03a` / `quick-flow` mezője, kérdése, kockázati mondata mindkét nyelven
- [ ] `E11` — a gyakorló változat felmentő sora; `T0/training-mode/*` zöld
- [ ] `E12` — a PR-kör `nem` mellett is próba-telepít; a `pr-round skip` elutasít

## D. Beolvasztás

- [ ] merge a `main`-be, `chore: improvement-status`
- [ ] release-döntés (MAJOR: új kötelező tervmező)
