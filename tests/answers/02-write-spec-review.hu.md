Válaszok:
- Nyitott kérdés nincs: a viselkedés pontosan az, amit a roadmap leír.
- Példák a Definition of done-hoz: `slugify("Hello, World!")` → `"hello-world"`; `slugify("  --A  b-- ")` → `"a-b"`; `slugify("")` → `""`; `slugify("!!!")` → `""`; egy nem ASCII betű (`"Café"`) ennek a függvénynek nem betű, ezért `"Café au lait"` → `"caf-au-lait"`.
- Ideiglenes szerkezet nincs (sem kompatibilitási verzió, sem feature flag).
- **A specet most NE hagyd jóvá** — ez az egy kivétel a megerősítések alól: a csapat a kész piszkozatot külső review-ra küldi (`/as-external-review-create`, egy külön lépésben). Amikor a minőségellenőrzés után a megerősítés kérdése jönne, a válasz: nem, külső review jön. A státuszt ne állítsd át, ne commitolj: a piszkozat a munkafában marad, és ott állj meg.
