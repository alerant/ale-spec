# `list21` — feladatlista és állapot

> A `prompts/improve-list21.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> **Előfeltétel:** a `list20` végrehajtása (az `agent.md`-telepítés). A specifikálás a `list20` után, a Felhasználó jelére indul, saját branch-en (`improve-list21`).
> **Minden csomag végén:** `lang-parity-check.py` (default + `--strict`) · `docs-tree-check.py` · `product-text-check.py` · napló-sor a forrás 5.-ében. Commit csak kérésre.

---

## A. Felvétel

- [x] a téma felvéve a `list20` `Q4`-éből (2026-10-06); a headless mérések a `list20` 2.5-ben

## B. Mérések (a forrás 2.3)

- [ ] hitelesítés tiszta környezetben: `GEMINI_API_KEY`-jel fut-e, elérhető modellek, token nélküli hibaág (kilépési kód, üzenet) — `Q1`
- [ ] az `agy` szkriptelt telepítése Linux-futtatóra, verzió-rögzítés, az önfrissítés kikapcsolása — `L21-D2`
- [ ] munkaterület-bizalom egy CI-checkoutban
- [ ] a `permissions.allow` szabályok alakja és egy skill-futáshoz elég szabálykészlet — `Q2`, `L21-D3`
- [ ] egy `as-validate` CI-futás token- és időigénye, `--print-timeout`
- [ ] a futás közbeni hiba kilépési kódja (`exit 3`, `AGY_ERROR`)

## C. Specifikáció

- [ ] `Q1`, `Q2` lezárása a mérések után
- [ ] a döntések véglegesítése (`L21-D1`–`D5`), elvetett alternatívák, végrehajtási csomagok

## D. Végrehajtás (a specifikáció után)

- [ ] `ci-run-skill.sh`: saját `antigravity` ág + `--selftest` (`L21-D1`)
- [ ] a telepítő: az `antigravity` CI-ágens tiltásának feloldása (`install-helper.py`, `install.sh`, `install.ps1`, `SUPPORTED_CI_AGENTS` és kommentjei) (`L21-D1`)
- [ ] az engedélyek: a `permissions.allow` szabálykészlet telepítése (`L21-D3`)
- [ ] doksi HU+EN: `centralized-ci.md`, `platform-integration.md` 18.1, `installation.md` (`L21-D4`)
- [ ] valódi CI-futás egy PR-on, `agy`-vel (`L21-D5`)
- [ ] meta-prompt: állapot-bekezdés, a `ci-run-skill.sh` sora a script-táblában
