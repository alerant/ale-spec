# `list21` — feladatlista és állapot

> A `prompts/improve-list21.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> **Előfeltétel:** a `list20` végrehajtása (az `agent.md`-telepítés) — teljesült. A `list22` nem előfeltétel, és a `list21` után fut (a Felhasználó döntése, 2026-10-06). Branch: `improve-list21`.
> **Állapot:** a forrás fejléce szerint (2026-10-10: végrehajtás kész).
> **Minden csomag végén:** `lang-parity-check.py` (default + `--strict`) · `docs-tree-check.py` · `product-text-check.py --check` · `improvement-status.py --check` · a telepített `as-quick-flow` ≤ 445 sora mindkét nyelven · a forrás 6.1-es szakaszának csomagra vonatkozó próbái · napló-sor a forrás 7.-ében · csomagonként egy commit (`feat: improve-list21 <csomag> — …`), kérdés nélkül.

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
- [ ] *(nem blokkol, nem mérve)* a tierek kulccsal; a régi `agy`-verziók letölthetősége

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
- [x] a `main` (`list20.1`–`20.3`) beolvasztása és az átnézés (2.13): fejléc, sorszámok, kimaradt helyek, `descriptions.json`, `L21-D11` (`RETIRED`), öt kapu, 8. szakasz (2026-10-08)
- [x] `Q10` lezárva — `git checkout --` és `git rm --cached` szűk előtaggal a szabálylistán (`L21-D3`)
- [x] `Q11` lezárva — a blokk a három fixerbe is, az FD2-ből kikerül az átirányítás (`L21-D10`)
- [x] `Q12` lezárva — `P5a` OAuth-tokenfájllal, `P5b` fizetős `GEMINI_API_KEY`-jel (tartalék: Flash) (`L21-D5`)
- [x] a `main` (`list20.4`, `list20.5`, `v1.0.0`) beolvasztása (`5c62c32`) és az átnézés (2.14): sorszámok, átnevezés, kimaradt helyek, 38 script, tizenegy pontos lista, új 9. szakasz (Dokumentáció) (2026-10-10)
- [x] `Q13` lezárva — a worktree-próba a keret scriptjével, a listára `command(cd)` (`L21-D12`)
- [x] az `L21-D12` mérése (2.15): a `cd … && …` `rules` módban fut, a `cd`-hez szabály sem kell; az ingyenes kulcs napi 20 kérés/modell; a token a kulcstartóban (2026-10-10)
- [x] `Q14` lezárva — az új üzenetek `ui_text`-tel a nyelvi táblából (`L21-D13`)
- [x] a fejléc `Végrehajtásra kész`-re, `improvement-status.py` újragenerálva (2026-10-10)

## D. Végrehajtás (a Felhasználó jelére)

### `P0` — `models.json` (`L21-D8`)
- [x] `antigravity.ci_agent` = `{"model": "gemini-3.1-pro-high"}` + `_model_values` (CLI-azonosító, nem tier; `@inherit` = nincs `--model`)
- [x] `install-helper.py`: a `ci_agent` beolvasása és átadása a CI-ág paramétereinek

### `P1` — `prompts/ci/ci-run-skill.sh` (`L21-D1`, `D2`, `D3`, `D6`, `D7`, `D8`, `D9`)
- [x] az `antigravity)` ág cseréje: `agy -p … --output-format stream-json --model …` (+ `--dangerously-skip-permissions` `skip` módban)
- [x] `AGY_CLI_DISABLE_AUTO_UPDATE=true` export; `agy --version` naplózása, 1.2.11 alatt megállás
- [x] a `~/.gemini/antigravity-cli/settings.json` összefésülése: `permissions.allow` (scriptek futáskor felsorolva, két `python`-alakban; `git`-alparancsok; olvasó segédparancsok; `write_file(<checkout>)`; `AS_CI_ALLOWED_COMMANDS`); `modelProvider: "gemini"` csak kulcs esetén
- [x] a `result` esemény kiértékelése, a kilépési kódtól függetlenül: `denied_actions` → megáll; hiányzó `result` → megáll; `"status":"ERROR"` / `AGY_ERROR` → figyelmeztetés (`short_error`, `retryable`), utána a kapuk döntenek
- [x] a fejléc-tábla és a `--selftest` `antigravity` ága (PATH, verzió, hitelesítés, modell, engedély-mód) — a 448. sortól álló `case "$agent"` blokkban; a súgó (244. sor) ágensfelsorolása
- [x] új `__BS_…__` helyőrzők a modellnek és az engedély-módnak (a 95–97. sor mintájára)
- [x] a szabálylista bővítése: `git checkout --`, `git rm --cached` (`Q10`), `cd` (`L21-D12`); az új üzenetek `ui_text`-tel, a kulcsok HU+EN a `status-keys.json`-ba, a `ui_text` segéd a `ci-run-review-merge.sh` mintájára (`L21-D13`)
- [x] `prompts/ci/ci-run-review-merge.sh` `CE-PRE` (659–680. sor): `antigravity` hitelesítés-ellenőrzés (`GEMINI_API_KEY` — a `.alespec-secrets/`-ből is — vagy tokenfájl)

### `P2` — a telepítő (`L21-D1`, `L21-D9`)
- [x] `install-helper.py`: `SUPPORTED_CI_AGENTS` + `antigravity` (199. sor) és a kommentblokk (180–186.), `_validate_ci_flags` tiltásának törlése (1780–1787.), `--ci-agent-permissions`, a helyőrzők cseréje
- [x] `install.sh`: menü (választható, 476–494.), kapcsoló-ellenőrzés (1102–1119.), súgó (1032–1037.), az 1150. sor hibaüzenete; `--ci-agent-permissions rules|skip` (csak `antigravity` mellett; `skip`-nél figyelmeztetés)
- [x] `install.ps1`: `[ValidateSet]` (41.) és kommentje, menü (561–579.), súgó (1121–1125.), az 1181. sor hibaüzenete; `-CiAgentPermissions` (`[ValidateSet("rules","skip")]`), `Build-HelperCiArgs` (605.)
- [x] ellenőrzés: `install.sh` / `install.ps1` mind az öt CI-ággal; a `--selftest` mindegyiken; a nem-CI kimenet a mostanival egyezik (a `P3` előtt)

### `P3` — a keret szövege (`L21-D10`)
- [x] `prompts/shared-hu/file-writes.md` + `prompts/shared-en/file-writes.md` — feltételes alak („ha fájlt írsz…”), mert a `doc-sync-planner` read-only
- [x] beemelés a kilenc `Bash`-t használó ágensbe (`reviewer`, `test-reviewer`, `test-runner`, `implement-fixer`, `review-fixer`, `spec-fixer`, `plan-fixer`, `tasks-fixer`, `doc-sync-planner`) `<!-- INCLUDE:shared/file-writes.md -->` markerrel és a `shared:` listával (öt ágensnél új kulcs), HU+EN
- [x] beemelés a négy CI-skillbe (`07-validate`, `validate-quick-flow`, `09a-create-pr`, `09b-merge`), HU+EN
- [x] `shared-{hu,en}/fixer-discipline.md` FD2: az átirányítás és a `tee` kikerül (a `file-writes.md`-ben áll), a Python egysoros és a `sed` tilalma marad (`Q11`)
- [x] `L21-D12`: a `worktree-setup.py` új módja (a pillanatképből létrehozott és lebontott javítás előtti worktree); a `shared/fix-mode-implement.md` 71–81. sorának kódblokkja erre és egy `cd … && <teszt>` sorra szűkül, HU+EN
- [x] a `reviewer` és a `test-reviewer` `tools:`-a `Write`-tal, HU+EN; a leírásuk a `prompts/lang/{hu,en}/descriptions.json`-ban (kódot nem módosít, csak a saját kimenetét írja — „Read-only” nélkül); a törzs „read-only diagnoszta” mondata (`reviewer.md:83`, `test-reviewer.md:84`)
- [x] a forrás 9. szakaszának `P3`-as sorai (`ale-spec-directory-structure.md` 1.4 `file-writes.md`; 1.4 `fix-mode-implement.md`, 1.6 `worktree-setup.py`, `self-healing-loops.md` 4.4), HU+EN
- [x] ellenőrzés: a telepített `agent.md`-ben `write_to_file` (Antigravity, a legacy kimenetben is), Claude-nál `Write`; Cursoron és Codexen nincs read-only korlát; a blokk egyszer szerepel; az `as-quick-flow` sorszáma változatlan (443 HU / 445 EN)

### `P4` — doksi HU+EN (`L21-D4`, `L21-D11`)
- [x] a forrás 9. szakaszának minden `P4`-es sora, mindkét nyelven (`centralized-ci.md` 3.1, 5., 6./6.2, 8., 9.; `platform-integration.md` 18.1; `installation.md` kapcsoló-tábla és platform-pont; `conventions.md` `:24`; `model-selection.md`; `skills-and-agents.md` 7. és 8.; `quality-gates.md` 17–18.; `self-healing-loops.md` 4.5; nyitólapok 3.4; `ale-spec-directory-structure.md` 1.3 és 1.6.a)
- [x] `prompts/lang/{hu,en}/00-project-setup.md` 150. sora (telepített termék-szöveg)
- [x] `product-text-check.py` `RETIRED`: a „nincs bekötve” / „not wired in as a CI agent” minta, indokkal (`L21-D11`)
- [x] `prompts/ci/pipelines/` — a minta pipeline `antigravity` változata
- [x] záró keresés (`docs/`, `prompts/lang/`, `prompts/skills-*`, `prompts/agents-*`, nyitólapok, meta-prompt): nincs elavult „nincs bekötve” / „four agent branches” / „read-only reviewer” állítás (kivétel a `centralized-ci.md` 734. sora)

### `P5` — elfogadás (`L21-D5`)
- [x] `P5a` helyben (a gazdagépen, friss `HOME`-mal, kulcstartós bejelentkezéssel — tokenfájl nincs): a lánc és a megállás működik, zöld `rules` módban nincs — a döntés szerint elfogadva: az `ale-spec-test` két PR-ja (teljes + quick-flow), `rules` módban (`AS_CI_ALLOWED_COMMANDS=command(python -m pytest)`), `denied_actions` nélkül — OAuth-tokenfájllal (előtte a Felhasználó egy D-Bus nélküli konténerben bejelentkezik, 2.15), csak olvashatóan csatolva, az alapmodellel
- lezárva (a Felhasználó döntése, 2026-10-10: az (a) út — eldobható futtatón `skip`, a `rules` szigorú, „megállhat” mód): **`P5a` zöld elfogadás `rules` módban** — a megállító ág működik (minden kihagyott lépés `exit 2`-vel, a parancs nevével), de öt javító kör után is minden futás egy újabb listán kívüli shell-alakon áll meg (heredoc, `sed -i`, `$(date …)`, `test -f`, `> fájl` + shell-változó, a venv abszolút útja, `which`); a futtatás a gazdagépen, friss `HOME`-mal, kulcstartós bejelentkezéssel (tokenfájl nincs). Lehetőségek: (a) a `skip` mód a CI-ajánlás eldobható futtatón, a `rules` szigorú, „megállhat” módként dokumentálva; (b) a szabálylista bővítése a mért alakokkal (`which`, a venv-útvonal mint `AS_CI_ALLOWED_COMMANDS`) és újabb kör — a mérések szerint nem konvergál; (c) a skill-szöveg további szigorítása (pl. a kör parancsait kizárólag a keret scriptjein át futtatni) — nagyobb, külön kör; (d) a 2.12 mintájára Flash-alapértelmezés a `ci_agent`-ben és újramérés.
- [x] `P5b` GitHub Actions-ben (2026-10-10, PR #7: `skip` módban PASS és beolvasztás; `rules` módban a lánc működik, a kör a `denied_actions`-ön megáll — lásd a `nyitott:` tételt), a minta pipeline-nal (telepítés, secret, önfrissítés kikapcsolva) — fizetős `GEMINI_API_KEY` secretként (a Felhasználó állítja be; híján a `P5b` elmarad — az ingyenes kulcs kerete kevés, 2.15); push és PR csak a Felhasználó jóváhagyása után (forrás 8./4.)

### `P6` — meta-prompt
- [x] állapot-bekezdés a tanulsággal; a `ci-run-skill.sh` sora a script-táblában; a közös blokkok táblája (`file-writes.md`); a tizenegy ellenőrzőpont 1. pontjához a `Write`-tal bővült két ágens
