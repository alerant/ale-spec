# `list21` — feladatlista és állapot

> A `prompts/improve-list21.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> **Előfeltétel:** a `list20` végrehajtása (az `agent.md`-telepítés) — teljesült. A `list22` nem előfeltétel, és a `list21` után fut (a Felhasználó döntése, 2026-10-06). Branch: `improve-list21`.
> **Állapot:** a specifikáció kész (2026-10-06), a végrehajtás a Felhasználó jelére indul.
> **Minden csomag végén:** `lang-parity-check.py` (default + `--strict`) · `docs-tree-check.py` · `product-text-check.py` · a forrás 6.1-es szakaszának csomagra vonatkozó próbái · napló-sor a forrás 7.-ében. Commit csak kérésre.

---

## A. Felvétel

- [x] a téma felvéve a `list20` `Q4`-éből (2026-10-06); a headless mérések a `list20` 2.5-ben
- [x] a specifikálás indul: branch, az elavult tények javítása, a szerkezet pótlása (0., 4., 6., 6.1), `Q3`–`Q6` (2026-10-06)

## B. Mérések (a forrás 2.3–2.12)

- [x] hitelesítés tiszta környezetben: `GEMINI_API_KEY`-jel fut-e, elérhető modellek, token nélküli hibaág (kilépési kód, üzenet) — `Q1` (2.4)
- [x] OAuth-tokenfájl: a régi secret újrahasználható; csak olvasható tokenfájllal is fut; projekt-szintű `modelProvider` nem kell (2.3/1a–c)
- [x] az `agy` szkriptelt telepítése Linux-futtatóra, verzió-rögzítés, az önfrissítés kikapcsolása — `L21-D2` (2.7)
- [x] munkaterület-bizalom egy CI-checkoutban — nincs kérdés; a `~/.gemini` írható legyen (2.3/3)
- [x] a `permissions.allow` szabályok alakja, helye és illesztése — `Q2`, `L21-D3` (2.5)
- [x] értelmező szűkítése (csillag nem; teljes parancs-előtag igen), `write_file` engedély alakja (mappa-előtag) — OAuth-tal (2.5)
- [x] egy `as-validate` futás parancsai; összetett parancs és átirányítás illesztése (2.9) → `Q8`
- [x] `/dev/null`-ba irányítás és `2>&1` (engedhető); `denied_actions` a `stream-json` `result` eseményében (2.10)
- [x] egy `as-validate` CI-futás token- és időigénye — ~28 perc Pro, ~23 perc Flash (2.8, 2.9)
- [x] a futás közbeni hiba kilépési kódja (`exit 3`, `AGY_ERROR`) — `402`/`429`/`503`, mind `exit 3` (2.4)
- [x] a kimaradt művelet („auto-denied”) jele: `denied_actions` a JSON-ban — `Q3` (2.5)
- [x] subagentek egy valódi `as-validate` futásban `-p` módban, az `agent.md`-ből — `L21-D5` (2.9)
- [x] modell: `--model` értékei, alapmodell kulccsal és OAuth-tal — `Q5` (2.6)
- [x] a `flash` tier → `gemini-3.8-flash-tiered`, a `pro` tier → `gemini-3.1-pro-low` (OAuth, 2.9, 2.3/7)
- [x] a `claude-code` CI-ág ugyanezen a cikluson, felhasználói beállítások nélkül: a heredoc ott átmegy — a 2.10 feltevése téves volt (2.11)
- [x] az `L21-D3` + `L21-D10` prototípusa `rules` módban: `PASS`, nincs `denied_actions`, a riport-írók `write_to_file`-lal írtak (2.12)
- [ ] *(nem blokkol)* a tierek kulccsal; a régi `agy`-verziók letölthetősége — a `P5` mérheti

## C. Specifikáció

- [x] `Q1` lezárva — mindkét út (`L21-D6`)
- [x] `Q2` lezárva — szabálylista (`L21-D3`)
- [x] `Q3` lezárva — hibával megáll (`L21-D7`)
- [x] `Q4` lezárva — saját ág (`L21-D1`)
- [x] `Q5` lezárva — a `models.json` szabályozza (`L21-D8`)
- [x] `Q6` lezárva — helyben, majd Actions; két PR (`L21-D5`)
- [x] `Q7` lezárva — a legfrissebb, rögzítés a doksiban (`L21-D2`)
- [x] `Q8` lezárva — lista + prompt-szabály, kapcsolóval felmentés (`L21-D9`, `L21-D10`)
- [x] a döntések véglegesítése (`L21-D1`–`D10`), elvetett alternatívák, végrehajtási csomagok, tesztelés (2026-10-06)
- [x] az `L21-D10` (`Write` a két ágensnek; a blokk: 9 ágens + 4 CI-skill) és a nevek jóváhagyva (2026-10-06)
- [x] `Q9` lezárva — az `ERROR` figyelmeztet, a kapuk döntenek; a `denied_actions` megállít (`L21-D7` pontosítva)

## D. Végrehajtás (a Felhasználó jelére)

### `P0` — `models.json` (`L21-D8`)
- [ ] `antigravity.ci_agent` = `{"model": "gemini-3.1-pro-high"}` + `_model_values` (CLI-azonosító, nem tier; `@inherit` = nincs `--model`)
- [ ] `install-helper.py`: a `ci_agent` beolvasása és átadása a CI-ág paramétereinek

### `P1` — `prompts/ci/ci-run-skill.sh` (`L21-D1`, `D2`, `D3`, `D6`, `D7`, `D8`, `D9`)
- [ ] az `antigravity)` ág cseréje: `agy -p … --output-format stream-json --model …` (+ `--dangerously-skip-permissions` `skip` módban)
- [ ] `AGY_CLI_DISABLE_AUTO_UPDATE=true` export; `agy --version` naplózása, 1.2.11 alatt megállás
- [ ] a `~/.gemini/antigravity-cli/settings.json` összefésülése: `permissions.allow` (scriptek futáskor felsorolva, két `python`-alakban; `git`-alparancsok; olvasó segédparancsok; `write_file(<checkout>)`; `AS_CI_ALLOWED_COMMANDS`); `modelProvider: "gemini"` csak kulcs esetén
- [ ] a `result` esemény kiértékelése, a kilépési kódtól függetlenül: `denied_actions` → megáll; hiányzó `result` → megáll; `"status":"ERROR"` / `AGY_ERROR` → figyelmeztetés (`short_error`, `retryable`), utána a kapuk döntenek
- [ ] a fejléc-tábla és a `--selftest` `antigravity` ága (PATH, verzió, hitelesítés, modell, engedély-mód)
- [ ] `prompts/ci/ci-run-review-merge.sh` `CE-PRE`: `antigravity` hitelesítés-ellenőrzés (`GEMINI_API_KEY` vagy tokenfájl)

### `P2` — a telepítő (`L21-D1`, `L21-D9`)
- [ ] `install-helper.py`: `SUPPORTED_CI_AGENTS` + `antigravity`, `_validate_ci_flags` tiltásának törlése, a kommentek
- [ ] `install.sh`: menü (választható), kapcsoló-ellenőrzés, súgó; `--ci-agent-permissions rules|skip` (csak `antigravity` mellett; `skip`-nél figyelmeztetés)
- [ ] `install.ps1`: ugyanez
- [ ] ellenőrzés: `install.sh` / `install.ps1` mind az öt CI-ággal; a `--selftest` mindegyiken; a nem-CI kimenet a mostanival egyezik (a `P3` előtt)

### `P3` — a keret szövege (`L21-D10`)
- [ ] `prompts/shared-hu/file-writes.md` + `prompts/shared-en/file-writes.md` — feltételes alak („ha fájlt írsz…”), mert a `doc-sync-planner` read-only
- [ ] beemelés a kilenc `Bash`-t használó ágensbe (`reviewer`, `test-reviewer`, `test-runner`, `implement-fixer`, `review-fixer`, `spec-fixer`, `plan-fixer`, `tasks-fixer`, `doc-sync-planner`) a `shared:` listával együtt, HU+EN
- [ ] beemelés a négy CI-skillbe (`07-validate`, `validate-quick-flow`, `09a-create-pr`, `09b-merge`), HU+EN
- [ ] a `reviewer` és a `test-reviewer` `tools:`-a `Write`-tal, a leírásuk pontosítva (kódot nem módosít, csak a saját kimenetét írja), HU+EN
- [ ] ellenőrzés: a telepített `agent.md`-ben `write_to_file` (Antigravity), Claude-nál `Write`; Cursoron és Codexen nincs read-only korlát; a blokk egyszer szerepel; az `as-quick-flow` sorszáma változatlan

### `P4` — doksi HU+EN (`L21-D4`)
- [ ] `centralized-ci.md` — az `agy` mint CI-ágens (telepítés, önfrissítés, hitelesítés, modell, engedély-módok, `AS_CI_ALLOWED_COMMANDS`, rögzítés, futásidő)
- [ ] `platform-integration.md` — a „nincs bekötve” bekezdés átírása, az `agy -p` mért tulajdonságai
- [ ] `installation.md` — `--ci-agent antigravity`, `--ci-agent-permissions`
- [ ] `model-selection.md` — a `ci_agent` kulcs; a `pro` tier `-p` módban `gemini-3.1-pro-low`
- [ ] `skills-and-agents.md` — a `reviewer` és a `test-reviewer` eszköze és szerepe
- [ ] `quality-gates.md` — a `reviewer` „read-only diagnoszta” mondata
- [ ] `README.md` + `README-HU.md` — a „CI-ágensként nincs bekötve” figyelmeztetés
- [ ] `ale-spec-directory-structure.md` — a `ci-run-skill.sh` sora (ágens-ágak) és a közös blokkok táblája (`file-writes.md`)
- [ ] `prompts/ci/pipelines/` — a minta pipeline `antigravity` változata
- [ ] záró keresés: nincs elavult „nincs bekötve” / „four agent branches” / „read-only reviewer” állítás

### `P5` — elfogadás (`L21-D5`)
- [ ] `P5a` helyben, konténerben: az `ale-spec-test` két PR-ja (teljes + quick-flow), `rules` módban (`AS_CI_ALLOWED_COMMANDS=command(python -m pytest)`), `denied_actions` nélkül
- [ ] `P5b` GitHub Actions-ben, a minta pipeline-nal (telepítés, secret, önfrissítés kikapcsolva)

### `P6` — meta-prompt
- [ ] állapot-bekezdés a tanulsággal; a `ci-run-skill.sh` sora a script-táblában; a közös blokkok táblája (`file-writes.md`); az ellenőrzőpontok `Write`-tal bővült ágensei
