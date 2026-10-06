# `list20` — feladatlista és állapot

> A `prompts/improve-list20.md` minden döntésének és érintett fájljának végrehajtási állapota.
> `[x]` = kész, `[ ]` = hátra van. Minden tétel mellett a forrás (`L20-Dn`, `Qn`, szakaszszám).
> A csomagolást a forrásdokumentum **6.** szakasza rögzíti (`P1`–`P7`).
> **Minden csomag végén:** `lang-parity-check.py` (default + `--strict`) · `docs-tree-check.py` ·
> `product-text-check.py` · napló-sor a forrás 7.-ében. (A `sync-gemini-agents.py --check` a `P3`-ig fut, utána a script megszűnik.)
> A telepített `as-quick-flow` mérete mindkét nyelven ≤ 445 sor marad — a `P4` után és a végén mérve.
> **A végrehajtás csak a Felhasználó kifejezett jelére indul**, csomagonként. Commit csak kérésre. Branch: `improve-list20`.
> **Sorrend:** `P1` maradék → `P2` → `P3` → `P4` → `P5` → `P5b` (az ágens tesztje) → `P7`, majd a Felhasználó `P6`-ja. A `P3` a `P2` után jön: a tükröket csak akkor lehet törölni, ha a telepítő már a `.md`-ből dolgozik.

---

## A. Tervezés (a forrásdokumentum)

- [x] Hatókör (0.1), indíték (1.), a mért állapot (2.1–2.6)
- [x] Döntések (3.: `L20-D1`–`D8`), elvetett alternatívák (4.)
- [x] Végrehajtási csomagok és sorrend (6.)
- [x] `Q1` → a `gemini-agent` tükrök megszűnnek (`D2`) · `Q2` → megállás és újratelepítés, átvétel nélkül (`D4`) · `Q3` → közös újrajátszás a `list20` után (`D6`) · `Q4` → itt csak a téves headless-állítás javítása, a CI-ágens a `list21`-ben
- [x] A két telepítő-sor felvéve (`D7`, a Felhasználó kérése)
- [x] Az implementáció utáni Antigravity-teszt felvéve (`D8`, `P5b`, a Felhasználó kérése)

## P1. Mérések

- [x] a CLI az `agent.json`-t nem tölti be: napló (`manage_subagents list` → 0) + headless próba (`agent.md` igen, `agent.json` nem) + changelog (2.2)
- [x] az orchestrátor újragépel és rövidít: a `define_subagent` által írt `agent.md`-k mérete, a `plan-fixer` tartalma (2.3)
- [x] az `agent.md` nagy prompttal (84 KB, kódszó a végén) és több H1-gyel is egészben megérkezik (2.4)
- [x] ismeretlen eszköznév (`Edit`, `Glob`) → az ágens el sem indul; a régi nevek feloldódnak (2.4)
- [x] az `agy` 1.3.0-nak van headless módja, kijelző nélkül is; a hibaágak kilépési kódjai; a „nincs headless” mérés az IDE-binárisra szólt (2.5)
- [ ] a `multi_replace_file_content` elérhető-e egy `agent.md`-ben listázva (ha nem: kimarad a leképezésből) (`D3`)
- [ ] a `find_by_name` a `Glob` megfelelője-e (mintára keres-e fájlnevet) (`D3`)
- [ ] a frontmatter-mezők hatása egy próba-fixeren: `inheritCustomizations: false` (nem lát skill-katalógust), `inheritMcp: false`, `hidden: true` (hívható marad `invoke_subagent`-tel), `model: flash` (ezen fut) (`D1`)
- [ ] hogyan kérdezhető le headless a telepített skillek listája (`/skills`, print módú lekérdezés vagy a modell válasza) (`D8`/1)
- [ ] a 2.4 próbái egy `agy` 1.2.11-hez közeli verzión, ha elérhető — a verzióhatár igazolására; ha nem, a határ a changelogra támaszkodik, és ezt a doksi kimondja (`D7`)

## P2. A telepítő (`L20-D1`, `L20-D3`, `L20-D7`)

**Az új formátum**
- [ ] `install-helper.py`: Antigravity-n az ágensek forrása az `agents-<lang>/<név>.md` (nem a `gemini-agent/` tükör); a kimenet `.agents/agents/<név>/agent.md` (`D1`, `D2`)
- [ ] a frontmatter: `name`, `description` (a projekt nyelvén, a `descriptions.json`-ból, ahogy a többi platformon), `model` (a `models.json` antigravity-tierje; `@inherit` → a mező elmarad), `tools` (`D3`), `inheritCustomizations: false`, `inheritMcp: false`, `hidden: true` (`D1`)
- [ ] a törzs: a `prepare_agent_content` kimenete (INCLUDE, nyelvi tokenek, scripts-mappa) + a „Recommended Model/Effort” blokk; a modell-ajánló blokk kivételével bájtra egyezik a Claude-ágens törzsével (`D1`)
- [ ] eszköz-leképezés egy helyen: `Read` → `view_file`, `list_dir` · `Grep` → `grep_search` · `Glob` → `find_by_name` · `Bash` → `run_command` · `Edit` → `replace_file_content` (+ `multi_replace_file_content`, a P1 szerint) · `Write` → `write_to_file`; ismeretlen frontmatter-eszköz → a telepítés hibával áll meg (`D3`)
- [ ] újratelepítéskor a projektben maradt `.agents/agents/<név>/agent.json` eltávolítása (csak a keret saját ágenseinél) (`D1`)

**A régi sor**
- [ ] `antigravity-legacy` platform-kulcs: `.agents/agents/<név>/agent.json` a mai sémával, a `.md`-ből előállítva (`name`, `displayName`, `description`, `hidden`, `model`, `customAgentSpec.customAgent.systemPromptSections[Instructions]`, `toolNames` — a mai eszköznév-készlet, `Edit`/`Glob`-bal); a kimenet tartalmilag egyezik a mai telepítéssel: azonos mezők, `Instructions`-tartalom és `toolNames`-halmaz (a sorrend nem őrződik, bájt-egyezés nem várható) (`D2`, `D7`)
- [ ] `install.sh` és `install.ps1` menü: `1) Google Antigravity CLI (agy 1.2.11 vagy újabb)` · `2) Google Antigravity CLI — régi, agy 1.2.11 előtti (deprecated)`; a többi platform sorszáma eggyel lejjebb, a „Választás [1-N]” és a hibaüzenet ehhez igazítva (`D7`)
- [ ] a régi sor választásakor figyelmeztetés (az agy 1.2.11-től nem kompatibilis: a CLI nem tölti be, a subagentek nem hívhatók, az ágens rövidítve írja újra a promptjukat) és `[i/N]` megerősítés; nemre vissza a menübe (`D7`)
- [ ] nem-interaktívan: `--platform antigravity-legacy` → figyelmeztetés a stderr-re, folytatás csak `--force` mellett; a `--help` a régit `(deprecated)` jelöléssel sorolja (`D7`)
- [ ] `agy --version` a menü fölött (ha az `agy` a `PATH`-on van), a hozzá illő sor „(ajánlott)” jelöléssel; `agy` nélkül nincs jelölés (`D7`)
- [ ] `LAST_PLATFORM`: mindkét kulcs; a régi előzmény `antigravity` értéke az új sort jelenti; a Codex ↔ Antigravity kölcsönös kizárás és minden `antigravity` ág (`install.sh`, `install.ps1`, `install-helper.py`) mindkét kulcsra (`D7`)

**Ellenőrzés**
- [ ] build a scratchpadbe (Antigravity új + régi, HU+EN prompt; Claude HU+EN): a Claude-telepítés bájtra változatlan; a régi sor tartalmilag a mai Antigravity-kimenet; az új sor `agent.md`-törzse = a Claude-törzs, a modell-ajánló blokk kivételével
- [ ] headless próba a frissen telepített `agent.md`-kkel: mind a 12 ágens megjelenik és elindul (nincs „unknown component”); a `plan-fixer` kódszó-próbája a prompt végéről
- [ ] a menü kézi próbája mindkét szkriptben: a régi sor figyelmeztet, nemre vissza; `--platform antigravity-legacy` `--force` nélkül megáll
- [ ] `acceptance-check.sh` 16.2 (20 telepítés) zöld
- [ ] napló-sor

## P3. A tükrök kivezetése (`L20-D2`, `Q1`)

- [ ] `prompts/agents-{hu,en}/gemini-agent/` törlése (12 + 12 `agent.json`)
- [ ] `prompts/scripts/sync-gemini-agents.py` törlése; az `install-helper.py` kizárási listájából (`:215`) és az `agents_src_dir(gemini=True)` ágból is ki
- [ ] `lang-parity-check.py` — a gemini-tükör fájllista-ellenőrzése (`:285`–`:296`) ki
- [ ] `acceptance-check.sh` — a 16.4 (`sync-gemini-agents.py --check`) helyett: a telepített `agent.md`-k frontmattere érvényes, az eszköznevek a regiszterből (vagy a 16.4 megszűnik, indokkal)
- [ ] `models.json` antigravity-szekciója változatlanul a telepítő bemenete — ellenőrizve
- [ ] napló-sor

## P4. A skillek (`L20-D4`, `Q2`)

- [ ] az „ismeretlen subagent” ág egy helyen (közös blokk vagy horgony, a meglévő szerkezethez illően): nem írod meg, nem foglalod össze, nem definiálod magad; megállsz, megnevezed a hiányzó ágenst és az újratelepítést; a fő ágens átvételét ennél az ágnál nem ajánlod fel
- [ ] a user-facing mondat a `lang/{hu,en}/` blokkban
- [ ] beemelve a hívókba: `05`, `07`, `08`, `quick-flow`, `validate-quick-flow`, és a `researcher` hívói (`00`, `01`, `02`, `03a`, `03b`, `06`, `brainstorm`) — HU+EN
- [ ] a meglévő futási hibaágak (`05:212`–`:221`, `07:275`, `08:168`, a `validate-steps.md` fallbackjai) érintetlenek; az új ág csak az ismeretlen nevet választja el tőlük
- [ ] `05:222` „Task tool subagent” → platformfüggetlen szóhasználat (HU+EN)
- [ ] az `as-quick-flow` telepített mérete ≤ 445 sor mindkét nyelven (ha a blokk nem fér bele: egy mondat a quick-flow-ban, a blokk nélkül)
- [ ] a `called_by` listák változatlanok
- [ ] napló-sor

## P5. A dokumentáció (HU+EN)

- [ ] `platform-integration.md` — a táblázat két Antigravity-sora (új `agent.md` / régi `agent.json`, deprecated, az `agy` 1.2.11-es határral), az eszköznevek; a 18.1 headless-állítása javítva (mérve, dátummal: az IDE-bináris `chat` parancsára szólt, az `agy -p` headless), a `command` ágas CI-út nem tesztelt lehetőségként (belső hivatkozás nélkül)
- [ ] `install-helper.py`, `install.sh`, `install.ps1` — az `antigravity` CI-ágens elutasításának szövege és kommentje: a mérés tárgya pontosítva (az IDE-bináris); a tiltás maga marad (`Q4`)
- [ ] `installation.md` — a platform-menü két Antigravity-sora, a figyelmeztetés, a `--platform antigravity-legacy` + `--force`
- [ ] `skills-and-agents.md` — a gemini-tükrök említése ki; az Antigravity-ágens `agent.md`-ből
- [ ] `ale-spec-directory-structure.md` — a `gemini-agent/` és a `sync-gemini-agents.py` sor ki; a telepített `.agents/agents/<név>/agent.md`
- [ ] `docs-tree-check.py`, `product-text-check.py` zöld
- [ ] napló-sor

## P5b. Az új Antigravity-telepítés tesztje (`L20-D8`) — az ágens futtatja, headless `agy`-vel

- [ ] próba-terep: a flowx-projekt scratchpad-másolata (`cycle-01`, `conventions.md`, `roadmap.md`, git-repó), friss telepítés: `antigravity`, `en`/`hu` és `hu`/`hu`; az eredeti projekt érintetlen
- [ ] skillek: mind a 22 `as-*` skill látszik; `/as-cycle-status` headless lefut (a második valódi skill az `/as-analyze` füstpróba; teszt-futtató és fájlt író skill a másolaton sem fut)
- [ ] subagentek egyenként (12): megjelennek és elindulnak (nincs „unknown component”); visszaadják a telepített promptjuk utolsó címsorát (= a telepített `agent.md` utolsó címsora) és az eszközeiket (= a `D3` leképezés)
- [ ] `plan-fixer`: a kapu-blokk jellemző sora (a TP4/b oszlop-sorrendje) szó szerint visszakérdezhető
- [ ] modell és örökítés: a subagentek naplójában a `models.json` tierje (ha a napló mutatja — ha nem, a jegyzőkönyv kimondja); a fixer nem lát skill-katalógust
- [ ] írás/olvasás: a `plan-fixer` egy kijelölt, ártalmatlan szerkesztést elvégez a másolaton; az `analyzer` írni nem tud
- [ ] füstpróba: `/as-analyze` headless a másolaton (`--print-timeout`), az első fixer-hívásig; a naplóban nincs `define_subagent` és felfedező hívás a `.agents/agents/` alatt, az elemzők a nevükön indulnak, az első bemenetük a telepített prompt méretének felel meg
- [ ] az ismeretlen subagent ága: egy `agent.md` eltávolítva → az `/as-analyze` megáll, megnevezi a hiányzót, újratelepítést kér, nem definiál maga (`D4`)
- [ ] a régi sor: az `antigravity-legacy` kimenete tartalmilag a mai telepítés; az `agy` 1.3.0 nem tölti be (a figyelmeztetés igaz)
- [ ] bukott pontnál javítás és az adott pont újrafuttatása; az eredmények (parancs, kilépési kód, a naplóból kiolvasott tények) a forrás 7. szakaszában
- [ ] napló-sor

## P6. Az újrajátszás (`L20-D6`, `Q3`) — a Felhasználó indítja

- [ ] a flowx-projekt újratelepítése az új Antigravity-sorral (`en` prompt / `hu` projekt); a régi `agent.json`-ok eltűntek
- [ ] a 3. iteráció kiinduló állapotának visszaállítása egy másolaton (a `list19` szerint: a fixer naplójának 47–87. lépése)
- [ ] elfogadás (`list20`): a subagentek `define_subagent` és felfedező hívás (`find`/`ls`/`view_file` a `.agents/agents/` alatt) nélkül indulnak; a subagentek első bemenete a telepített prompt méretének megfelelő
- [ ] elfogadás (`list19` `P7`): a három tétel javítva · `kapu: tiszta` · nincs olvasás a `.agents/scripts/` alól · shell nem ír dokumentumot · az orchestrátor üzenete szó szerinti · a fixer indítása előtt a riport fejléce és a `javítás alatt` frissült · ≤ 60 hívás · nincs 3 egymás utáni szerkesztési hiba
- [ ] jegyzőkönyv: hívásonkénti idő és `cache_read_tokens` (az idő nem elfogadási feltétel)
- [ ] az eredmény alapján a `list19` `Q1` (vágás) és `Q5` (modell) újranyitása, ha kell
- [ ] napló-sor (ide; a `list19` lezárt kör, a fájlja nem íródik)

## P7. A lezárás

- [ ] a forrás fejléce: VÉGREHAJTVA, a témák állapota
- [ ] `meta-improve-prompts.md` — új állapot-bekezdés; a `list19` bekezdésének és a `7/r` esettörténetének pontosítása (Antigravity-n a fixer a kapu-blokkot nem kapta meg) (`D5`); a „kézi kapuk” blokkból a `sync-gemini-agents.py` ki; a „tizenkét specialista subagent” bekezdésből a gemini-tükör ki
- [ ] végső ellenőrzés együtt (a forrás 6. szakasza): paritás default + `--strict`, termék-szöveg, docs-fa; build-összevetés; a `P5b` tesztjei zöldek; quick-flow ≤ 445 sor, és a három quick-flow ágens (`researcher`, `analyzer`, `reviewer`) a telepített definícióból indul; `called_by` változatlan
- [ ] napló-sor
