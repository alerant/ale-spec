# Oldalindex — az Ale-spec dokumentációja

← [Vissza a főoldalra](../../README-HU.md)

A keretrendszer referencia-dokumentációja, témánként egy oldal. Az angol fa a
[`docs/en/`](../en/README.md) alatt él, ugyanazokkal a fájlnevekkel.

| oldal | mire válaszol |
|---|---|
| **Kezdés** | |
| [Quick start](quick-start.md) | Egy teljes ciklus végigvitele egy kis példán: lépésenként a parancs, a keletkező fájl és a záró üzenet — plusz egy apró változás és egy hibabejelentés. |
| [Installáció](installation.md) | A teljes telepítés: a lépések, az öt támogatott platform, a két nyelvi tengely, és hogy mi kerül a projektbe. |
| *(a projektben)* `.alespec-docs/` | Ez a dokumentáció a projektbe is települ, a projekt nyelvén (az induló fájl: `00-KEZDD-ITT.md`); a `/as-help <kérdés>` innen válaszol a keret használatáról. |
| [Meglévő kódbázis](existing-project.md) | Az ale-spec bevezetése egy működő kódbázisba: a beállítás a kódból, a határolt első ciklus, a dokumentáció első felvétele, és mit ne tegyél elsőre. |
| **Megértés** | |
| [Fogalmak](concepts.md) | Miért spec-vezérelt fejlesztés, a fontos szavak egy táblában, és mit nem állít a keret. |
| [Az Ale-spec SDLC](alespec-sdlc.md) | A fejlesztés teljes menete: ciklus és verzió, roll-forward és in-app verziózás, a hibajavítás útja, és hol ér véget a keret. |
| [Teljes ciklus vs. quick flow](routes.md) | Melyik út illik a feladathoz — a döntési tábla, az apró út, és a `/as-brainstorm` előszoba mindkettő előtt. |
| **A folyamat** | |
| [Teljes alespec flow (00–09)](full-flow.md) | A sokfázisú út: a magas szintű ábra, a tesztelési pontok, és egy példa prompt-folyam egy cikluson át. |
| [Egyszerűsített (lightweight) flow](lightweight-flow.md) | A háromfázisú út: folyamatábra, kör-megszakítók, opcionális ágensek, indító prompt. |
| [Az önjavító hurkok](self-healing-loops.md) | Az `05-analyze` és a `07-validate` hurok részletesen, plusz a közös konvencióik. |
| [Egy ciklus artifact fájljai](cycle-artifacts.md) | Mit hagy maga után egy ciklus, a fázisok közötti átadás, a `plan.md` táblái, a kérdéskezelés és a `Kész` státusz-lifecycle. |
| [Minőségi kapuk, döntési napló és review](quality-gates.md) | A kódelemzés (a `validate_scan` pont pluginjai), a döntési napló, a validációs riport és az as-reviewer ágens. |
| [docs-generated/ — élő dokumentáció](living-docs.md) | Az élő rendszerdokumentáció, a teszt-konvenciók, a PDF-export és a cikluson kívüli teszt-futtatás. |
| **Beállítás és integráció** | |
| [conventions.md — Projekt konvenciók](conventions.md) | A projekt konvenciós fájlja, a branching stratégia, a worktree-k és a fázis-záró commit. |
| [Modellek és effort-szintek automatikus választása](model-selection.md) | Melyik lépés melyik modellen, mekkora efforton fut, és hogy ezt a `models.json` hogyan vezérli. |
| [Pluginok](plugins.md) | Hogyan épül fel egy plugin (a pontok és mind a 39 pont referenciája, a bemenet és a válasz), a kód és a példány, a példányosítás az `/as-project-setup`-pal, az új plugin — és a tizennégy gyári plugin (köztük a Sonar, a `gitleaks`, a `trivy-fs`, a `zap`, a `testmo`, a `confluence-docbridge` és a `knowledge-base`). |
| [CICD](centralized-ci.md) | A PR feladása utáni gépi kör: a lánc, a `.ci/` belépők, a szolgáltatói beállítások, a titkok és a hibakeresés. |
| [Ágens-specifikus integráció](platform-integration.md) | A platform-korlátok: parancs-futtatás a subagentekben, Antigravity CLI, Codex CLI. |
| **Referencia** | |
| [Skillek, agentek és a frontmatter séma](skills-and-agents.md) | A skill-index, az agent-index, és a frontmatter, amit minden prompt-fájl hordoz. |
| [A részletes folyamatábra](process-diagram.md) | A 00–09 fázisok teljes folyamatábrája egy képben. |
| **Üzemeltetés** | |
| [Frissítés, eltávolítás, hibaelhárítás](upgrade.md) | Mit csinál az újratelepítés a módosított és az ütköző fájlokkal, hogyan távolítasz el vagy váltasz platformot, és mi a teendő, ha a telepítő megáll. |
| [Hibaelhárítás](troubleshooting.md) | Ha egy fázis vagy egy script megáll: tünet → ok → teendő, és a script-kimenetekben látott azonosítók szójegyzéke. |
