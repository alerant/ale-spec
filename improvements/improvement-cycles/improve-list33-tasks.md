# `improve-list33` — Gyakorló mód: `install.sh --training-mode`: feladatlista és állapot

> Az `improvements/improvement-cycles/improve-list33.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `improve-list33` (a `main` `10245f3`-ról). A végrehajtás csak validálás után, a Felhasználó jelére indul.

## A. Felvétel

- [x] ág, lista, feladatlista, a mért állapot (2026-11-29)

## B. Specifikáció

- [x] `Q1` — a kör sorszáma (`33`)
- [x] `Q2` — a gyakorló változat tartalma (A: gépi kapuk + egy ágens, hurok nélkül)
- [x] `Q3` — a `validate-quick-flow` is (igen)
- [x] `Q4` — újratelepítéskor visszaáll (igen, egy kiírt sorral)
- [x] `Q5` — csak izolált módban (igen; a PR-es lezárás izolált módban lefedett)
- [x] `Q6` — a piros ❗ figyelmeztetés hatóköre (a ciklus `.md`-jei + `roadmap.md` + `conventions.md`)
- [x] `Q7` — a gyakorló `05` ágenshívása (`as-analyzer` hatókör nélkül + `as-analyzer-exec` párhuzamosan)
- [x] `Q8` — a gyakorló `07` lépései (minden `validate`-teszt + TR3 + `test-substance-check`, deploy nélkül)
- [x] validálás (`/asdev-validate-improvement improve-list33`) — 17 lelet: 15 javítva, 2 kérdésből döntés (`Q7`, `Q8`)

## C. Végrehajtás

- [x] `P1` — a telepítő (`install.sh`, `install.ps1`, `install-helper.py`, `alespec-version.py`, `lang-parity-check.py`)
- [x] `P2` — a gyakorló `05-analyze` (`hu`, `en`)
- [x] `P3` — a gyakorló `07-validate` (`hu`, `en`)
- [x] `P4` — a gyakorló `validate-quick-flow` (`hu`, `en`)
- [x] `P5` — a figyelmeztetés (`training_banner`, `phase-commit.py`, `main-ahead-check.py`, a `00`/`09`/`09a`/`09b` hívása, T0-esetek)
- [x] `P6` — a tesztek (bats + Pester, `T0/training-mode/*`, a tartalmi próba)
- [x] `P7` — a dokumentáció (quick-start példák, `installation.md`, a 9. szakasz többi sora; meta-prompt, `framework-development.md`)
- [x] `P8` — záró söprés, `run-framework-test.py --auto --plan`, Napló

## C2. Elfogadási próbák

- [x] `E1` — gyakorló telepítés: a három skill a gyakorló változat, a kulcs, az `ON` sor; `install.ps1` bájt-egyezés
- [x] `E2` — újratelepítés kapcsoló nélkül: a teljes változat vissza, a kulcs nincs, az `OFF` sor
- [x] `E3` — `--training-mode` + `centralized`: hiba, nem nulla kilépés, a célmappába nem ír
- [x] `E4` — `alespec-version.py`: `(training mode)` jelölés
- [x] `E5` — `T0/training-mode/*` zöld; a jegyzék csak a felsorolt script- és `lang-keys.json` sorokban tér el
- [x] `E6` — a gyakorló szövegek tartalmi próbája és a `lang-parity-check.py` (`training/`) zöld
- [x] `E7` — a dokumentáció: a quick-start két példája, az `installation.md` sora; `docs-tree-check.py` zöld
- [x] `E8` — `run-framework-test.py --auto --plan` zöld
- [x] `E9` — gyakorló scratch-projekt: a `00` és egy `phase-commit.py`-os commit után a blokk pontosan egyszer
- [x] `E10` — a kapu-scriptek ítélete a blokkal és nélküle azonos

## D. Beolvasztás

- [x] merge a `main`-be (`/asdev-merge-and-release`), `chore: improvement-status`
- [x] release-döntés (nincs új release)
