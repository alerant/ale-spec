# Az Antigravity CLI (`agy`) mint a központosított SDD CI-ágense

> **Állapot: FELVÉVE (2026-10-06), a specifikálás a `list20` után indul.** A kör a `list20`-ból vált ki (`Q4`): ott csak a téves „nincs headless Antigravity” állítás javítása marad, a CI-ágens felvétele ide kerül. Végrehajtás nem indult; a mérések egy része a `list20` 2.5-ös szakaszában már megvan, a többi (2.3) nyitott. **Előfeltétel:** a `list20` végrehajtása (az `agent.md`-telepítés) — nélküle CI-ben is az orchestrátor gépelné újra a subagentek promptját. **Előfeltétel (2026-10-06 óta):** a `list22` tesztkészlete is, hogy a telepítő CI-ágának módosítását már a tesztek védjék.
>
> | téma | állapot | döntések | kérdés |
> |---|---|---|---|
> | 1. hitelesítés a CI-futtatón | mérendő | — | `Q1` |
> | 2. az `agy` telepítése és verzió-rögzítése a futtatón | mérendő | `L21-D2` | — |
> | 3. engedélyek: `--dangerously-skip-permissions` vagy `permissions.allow` | mérendő | `L21-D3` | `Q2` |
> | 4. a keret támogatása: `ci-run-skill.sh` ág, `--selftest`, a telepítő tiltásának feloldása, doksi | specifikálandó | `L21-D1`, `L21-D4` | — |
> | 5. valódi CI-futás egy PR-on | a végrehajtás része | `L21-D5` | — |
>
> *(Források: a `list20` 2.5 (headless mérések, 2026-10-06); `prompts/ci/ci-run-skill.sh`; `install-helper.py` `_validate_ci_flags` (`CI_AGENT == "antigravity"` → hiba); `install.sh`/`install.ps1` CI-ágens menüje; az `agy changelog`. Branch a specifikálás indulásakor: `improve-list21`. Pipálólista: `prompts/improve-list21-tasks.md`.)*

---

## 0.1 A kör hatóköre

A központosított SDD útján a CI a `.ci/ci-run-skill.sh`-val hívja az ágenst (`/<skill> input: @<ciklus> …`), és a verdiktet a determinisztikus kapuk adják. Ma a támogatott CI-ágensek: `claude-code`, `cursor`, `copilot`, `command`; az `antigravity`-t a telepítő **elutasítja**, mert a 2026-09-22-i mérés szerint nincs headless módja. A `list20` 2.5 mérése szerint ez az **`antigravity` IDE-binárisra** (1.107.0) igaz, az **`agy` CLI-re** (1.3.0) nem. A kör célja: az `agy` a `claude-code`-dal egyenrangú, kipróbált CI-ágens legyen — vagy mért indokkal kimondani, miért nem.

**Nem tartozik ide:** az Antigravity subagent-formátuma (`list20`); az izolált út (ott nincs CI-ágens); más platformok CI-ága.

## 1. Az indíték

2026-10-06-án a `list20` mérései közben kiderült, hogy az `agy -p` kijelző, terminál és bemenet nélkül is végigfut, shell-parancsot hajt végre, JSON-t ad (`--output-format json`), és a print módban a slash-parancsok és a skillek is kibomlanak (a `--disable-slash-commands` kapcsoló alapból ki van kapcsolva). A Felhasználó kérdésére (*„ez azt jelenti, hogy CI/CD-ben is lehetne használni agy-at?”*) a válasz: elvben igen, de öt dolog hiányzik vagy nincs mérve — ezek a kör témái.

## 2. A mért állapot

### 2.1 Mérve (a `list20` 2.5-ből, 2026-10-06, `agy` 1.3.0)

- Kijelző (`DISPLAY`, `WAYLAND_DISPLAY`, D-Bus nélkül), TTY és stdin nélkül: `agy -p … --output-format json --dangerously-skip-permissions` → shell-parancs lefutott, `{"status":"SUCCESS",…}`, `exit 0`.
- Érvénytelen modell → `exit 1`, `"status":"ERROR"`, `error:` sor a stderr-en. A changelog szerint futás közbeni modell- vagy ágens-hiba → `exit 3` + `AGY_ERROR: {…}` sor (nem mért).
- **Engedély nélküli eszköz → `exit 0`**, a művelet elmarad, csak figyelmeztetés: *„no output produced — a tool required the "command" permission that headless mode cannot prompt for, so it was auto-denied”*. Az ágens kilépési kódja tehát nem verdikt — a keret erre már épít (a `ci-run-skill.sh` verdiktje a kapuké).

### 2.2 A keret mai állapota

- `install-helper.py:1274` — `CI_AGENT == "antigravity"` → hiba („nincs headless módja”), javaslatként a `command` ág; `install.sh:397`/`install.ps1:476` — a menüben látszik, de nem választható; `SUPPORTED_CI_AGENTS` kommentje ugyanezt indokolja.
- **A `command` ág ma is elfogadja az `agy`-t**, kódváltozás nélkül (nem próbált):
  ```bash
  ./install.sh --platform antigravity --sdd-mode centralized --ci-agent command \
    --ci-agent-command 'agy -p "{prompt}" --dangerously-skip-permissions --output-format json'
  ```

### 2.3 Nyitott mérések

1. **Hitelesítés a CI-futtatón:** a fejlesztői gépen a felhasználó OAuth-tokenje él (`~/.gemini/antigravity-cli/antigravity-oauth-token`); a changelog `GEMINI_API_KEY`-es headless sessiont említ. Mérendő: tiszta környezetben (új felhasználó / konténer, OAuth-token nélkül) fut-e `GEMINI_API_KEY`-jel, milyen modellek érhetők el, és mi a hibaág token nélkül (kilépési kód, üzenet).
2. **Telepítés a futtatóra:** az `agy` egy ~210 MB-os bináris (`~/.local/bin/agy`). Mérendő: van-e hivatalos, szkriptelhető telepítési út Linux-futtatóra (konténer-image, letöltési URL, `agy install`), rögzíthető-e a verzió, és kikapcsolható-e az önfrissítés (a fejlesztői gépen a bináris 2026-10-06 09:32-kor magától frissült).
3. **Munkaterület-bizalom:** a scratchpad-próbákban egy friss git-repóban kérdés nélkül futott; mérendő egy CI-checkoutban (más felhasználó, más út).
4. **Engedélyek szűkítése:** a `permissions.allow` szabályok alakja a `settings.json`-ban (a figyelmeztetés példája: `command(<target>)`), és hogy egy skill futásához (a scriptek, `git`, a projekt build- és teszt-parancsai) milyen szabálykészlet elég.
5. **Kvóta és idő:** egy `as-validate` CI-futás token- és időigénye, a `--print-timeout` és a futtató időkorlátja.

## 3. Döntés-javaslatok (a specifikáláskor véglegesítendők)

- **`L21-D1` — saját `antigravity` ág a `ci-run-skill.sh`-ban** a `claude-code` mintájára (`agy -p "<skill-hívás>" --output-format json …`), a telepítő tiltásának feloldásával (`install-helper.py`, `install.sh`, `install.ps1`, a `SUPPORTED_CI_AGENTS` és a kommentjei), a `--selftest` felvételével (a `00` futtatja). Az ágens-parancs build-time bedrótozott, ahogy a többi ágé.
- **`L21-D2` — rögzített `agy`-verzió** a futtatón (legalább 1.2.11, a `list20` `agent.md`-határa), a doksiban a telepítés szkriptelt útjával; az önfrissítés kikapcsolva, ha a CLI engedi.
- **`L21-D3` — az engedélyek** (`Q2`): elsődlegesen `permissions.allow` szabálykészlet, amelyet a telepítő a projektbe ír (ahogy Claude Code-nál a `permissions.deny`-t a `secrets/`-re); a `--dangerously-skip-permissions` csak kimondott, dokumentált vészmegoldás.
- **`L21-D4` — a doksi:** `centralized-ci.md` (az `agy` mint CI-ágens: hitelesítés, telepítés, engedélyek), `platform-integration.md` 18.1 (a headless szakasz), `installation.md`; HU+EN.
- **`L21-D5` — elfogadás valódi CI-futással:** egy PR-on a `ci-run-review-merge.sh` teljes köre (`as-validate` a `pr-validate/` mappába) `agy`-vel, a subagentek a telepített `agent.md`-ből (nincs `define_subagent`), a verdikt a kapukból.

## 4. Nyitott kérdések (a specifikálás indulásakor)

**`Q1` — Melyik hitelesítési utat támogassa a keret CI-ben?**
*Háttér:* a fejlesztői gépen OAuth-token él, CI-ben interaktív bejelentkezés nincs. A `GEMINI_API_KEY` a kézenfekvő út, de a modell-hozzáférése és a kvótája eltérhet az előfizetéses OAuth-tól (2.3/1).
*Javaslat:* a mérés után dönteni; előzetesen a `GEMINI_API_KEY` CI-secretként, ahogy a többi ágens kulcsa.

**`Q2` — Engedélyek: szabálylista vagy teljes felmentés?**
*Háttér:* engedély nélküli eszköznél az `agy` csendben kihagyja a műveletet és `exit 0`-val lép ki (2.1); a `--dangerously-skip-permissions` mindent enged, a futtató pedig a repó teljes tartalmához és a CI-secretekhez fér.
*Javaslat:* `permissions.allow` szabálylista (`L21-D3`), a teljes felmentés csak dokumentált vészmegoldás.

## 5. Napló

- **2026-10-06** — a lista felvéve a Felhasználó kérésére (*„ezeket vedd fel a 21-es listába”*), a `list20` `Q4`-éből kiváltva: a `list20`-ban csak a téves headless-állítás javítása marad. A mérések a `list20` 2.5-ből; a nyitott mérések a 2.3-ban. Fájlt a 21-es listán kívül nem írtam (a `list20` `Q4`-ének lezárásán túl).
