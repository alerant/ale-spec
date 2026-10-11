Válaszok:
- Nyitott kérdés nincs: a viselkedés pontosan az, amit a roadmap leír.
- Példák a Definition of done-hoz: `slugify("Hello, World!")` → `"hello-world"`; `slugify("  --A  b-- ")` → `"a-b"`; `slugify("")` → `""`; `slugify("!!!")` → `""`; egy nem ASCII betű (`"Café"`) ennek a függvénynek nem betű, ezért `"Café au lait"` → `"caf-au-lait"`.
- Ideiglenes szerkezet nincs (sem kompatibilitási verzió, sem feature flag).
- A specet így hagyd jóvá.
