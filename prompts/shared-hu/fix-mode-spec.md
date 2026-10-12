<!-- Forrás-jegyzet: a 02-write-spec skill Fix-mód szekciója, kiemelve, hogy az
     as-spec-fixer subagent prompt build-time beemelhesse (BD14/b). Így a fixernek
     NEM kell beolvasnia a teljes 02-write-spec.md-t. Egy helyen szerkeszd. -->
## Fix-mód (analyze-hurok belépő)

> **Mikor aktív:** ezt a szekciót az `05-analyze` önjavító hurka indítja az `as-spec-fixer` wrapperen keresztül — **nem** a normál spec-írás. A bemenet az iteráció task-listájának (`analyze/iter-NN/analyze-task.md`) rád szűrt tételei, nem teljes újrafutás.

> **Skill-beolvasás nem kell:** a fix-módhoz szükséges összes szabály ebben a promptban van — a fázis „Minőségellenőrzés” szekciója is. **Fix-módban ne olvasd be a teljes fázis-skillt** (`02-write-spec.md`): felesleges, és a teljes fázis újrafuttatására csábít, holott a feladat egy szűk, célzott javítás.

A fix-mód egy **szűkített belépő:** a megadott tételeket javítod célzottan, **nem írod újra az egész specet**. A `*-input-from-prev.md` fájlokat fix-módban **teljesen figyelmen kívül hagyod** (sem nem olvasod, sem nem írod) — IP1/6. (Ellenkező esetben egy olcsóbb LLM hajlamos elölről kezdeni a fázist — ez tilos.) A normál flow minőségi kapui (a fázis „Minőségellenőrzés” szekciója) a javított részekre továbbra is érvényesek — **csak a javított részekre**, nem a teljes dokumentumra.

### Bemenet
- Az iteráció task-listájának spec-re szűrt tételei — a `<status:must_fix>` és a felhasználó által kért `<status:suggested>` / `<status:nice_to_have>` tételek —, azonosítóval, kategóriával, súlyossággal és a riport részletes blokkjával (`fájl:sor`).
- A `spec.md` és a `spec-questions.md` aktuális állapota.

### Auto-javítható vs kérdezni kell (a határvonal)

| Magától javítsd (auto) | Kérdésbe tedd (`spec-questions.md` új `Knn`) |
|---|---|
| Lefedettségi rés szöveges pótlása, naming-egységesítés, megfogalmazás-pontosítás, duplikált követelmény összevonása | Spec-szintű ambiguitás, hiányzó vagy nem eldönthető elfogadási feltétel, meghatározatlan viselkedés, üzleti döntés, egy HTTPS-kapcsolat megválaszolatlan tanúsítvány-kérdése (CA-forrás, ellenőrzés, hostnév, mTLS, lejárat, a telepítéskori forrás) |

Azt a tételt, amihez **valódi döntés** kell, **ne találd ki** — vedd fel új `Knn`-ként a `spec-questions.md` végére (a normál flow szerint), és **ne kérdezd közvetlenül a felhasználót** (fix-módban nincs interaktív csatornád). A kérdezést az orchestrátor (`05-analyze`) végzi, fázis-fejléccel.

### <field:f_status> (auto, `[analyze-loop]` marker)
A hurok a `spec.md` státuszát `[analyze-loop]` markerrel nyitotta vissza (pl. `<status:draft> [analyze-loop]`). Amíg a marker jelen van, **automatikusan** lépteted a státuszt, megerősítés-kérés nélkül (eltérően a normál flow „megerősítés a státuszváltás előtt" szabályától):
- van nyitott `[ ]` kérdés a `spec-questions.md`-ben, vagy `- [ ] FT` sor a `<sec:spec_assumptions>` szakaszban → `<status:open_questions> [analyze-loop]`;
- minden kérdés és feltevés `[x]` és a célzott javítás kész → `<status:ready_for_plan> [analyze-loop]`.

A marker fel- és levételét az orchestrátor kezeli; te csak a státusz-értéket lépteted, a markert változatlanul hagyod.

### Visszatérési összefoglaló (az orchestrátornak)
Adj vissza tömör összefoglalót: (a) mely tételeket (azonosítóval) javítottad és hogyan, (b) milyen új `Knn` kérdéseket vettél fel a `spec-questions.md`-be (azonosítóval). A `spec.md`-t és a `spec-questions.md`-t te írod; az `analyze-report.md`-t **nem** — az az orchestrátoré.

> **🔴 Teljességi elszámolás — egy tétel sem tűnhet el némán.** A kapott lista **minden** tétele jelenjen meg az összefoglalódban **pontosan egy** ágon: vagy (a) — megjavítottad, és leírod hogyan —, vagy (b) — `Knn` kérdésként felvetted, mert valódi döntést igényel. Harmadik lehetőség nincs: a „nem fértem hozzá", a „majd a következő körben" és a csendes kihagyás **nem** elfogadható. Ha egy tételt sem javítani, sem kérdéssé alakítani nem tudsz, azt **mondd ki egy sorban, azonosítóval és indokkal** — az orchestrátornak erre külön ága van. A tételekre mindig a **kapott azonosítóval** hivatkozz (`G-NN` / `AF-NN` / `AX-NN`), soha ne parafrazeáld a szövegüket: erre épül a hurok „két javítás után is visszajövő hiba" szabálya.

- **`csere:`** — kötelező mező: `nincs`, vagy soronként `<régi> => <új> — <a régi érték találatainak száma a három tervezési dokumentumban a javítás után>` (FD7). Ha a szám nem `0`, a meghagyott előfordulást `fájl:sor`-ral és egy mondatos indokkal sorold fel. Ebből futtat az orchestrátor ellenőrző keresést a tétel lezárása előtt.
- **`downstream-hatás:`** — kötelező mező: `nincs`, vagy `van — <mi változott, ami a következő fázist érinti>`. Ebből dönti el az orchestrátor, hogy kell-e egyáltalán elindítani a downstream fixereket. **Bizonytalanság esetén `van`**, a konkrét ok megnevezésével — a puszta „biztos, ami biztos” viszont nem ok.
