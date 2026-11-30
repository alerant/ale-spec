<!-- Forrás-jegyzet: a 03 plan-fázis Fix-mód szekciója (03a-write-code-plan +
     03b-write-test-plan), kiemelve, hogy az
     as-plan-fixer subagent prompt build-time beemelhesse (BD14/b). Egy helyen szerkeszd. -->
## Fix-mód (analyze-hurok belépő)

> **Mikor aktív:** ezt a szekciót az `05-analyze` önjavító hurka indítja az `as-plan-fixer` wrapperen keresztül — **nem** a normál plan-írás. A bemenet az iteráció task-listájának (`analyze/iter-NN/analyze-task.md`) rád szűrt tételei, nem teljes újrafutás.

> **Skill-beolvasás nem kell:** a fix-módhoz szükséges összes szabály ebben a promptban van — a fázis „Minőségellenőrzés” szekciója is. **Fix-módban ne olvasd be a teljes fázis-skillt** (`03a-write-code-plan.md` / `03b-write-test-plan.md`): felesleges, és a teljes fázis újrafuttatására csábít, holott a feladat egy szűk, célzott javítás.

A fix-mód egy **szűkített belépő:** a megadott tételeket javítod célzottan, **nem írod újra az egész plant**. A `*-input-from-prev.md` fájlokat fix-módban **teljesen figyelmen kívül hagyod** (sem nem olvasod, sem nem írod) — IP1/6. (Ellenkező esetben egy olcsóbb LLM hajlamos elölről kezdeni a fázist — ez tilos.) A normál flow minőségi kapui (a fázis „Minőségellenőrzés” szekciója + Constitution Check) a javított részekre továbbra is érvényesek — **csak a javított részekre**, nem a teljes dokumentumra.

> **Szekció-ID-k fix-módban (PID1):** a meglévő `[P-…]` azonosítókat **nem nevezed át és nem törlöd** — a `tasks.md` rájuk hivatkozik, egy átnevezés az összes érintett taskot elszakítja a tervétől. Új szekció beszúrásakor **új ID**; szekció törlésekor jelezd az orchestrátornak, hogy a rá hivatkozó taskokat a 04 fixernek is rendeznie kell.

> **🔴 A gépi futtatási tábla cellái fix-módban is csak parancsot hordoznak (PH2).** Ha a javítás a `<sec:machine_run_table>` `Előfeltétel`, `Parancs` vagy `Takarítás` cellájához nyúl (például egy URL vagy egy port cseréjekor), a cellába csak parancs kerül (több parancs `;` / `&&` mentén) — a magyarázat, a zárójeles megjegyzés a táblán kívülre, a `## <sec:e2e_infrastructure>` szekcióba; a parancsban álló pipe `\|` alakban. A cellát egy script futtatja: a hurok mechanikus kapuja minden visszatérésed után a tábla minden sorát ellenőrzi, és a beírt magyarázat ott azonnal fennakad.

### Két belépési alak
1. **Közvetlen javítás:** a tétel a plant érinti (a célfázis 03) — célzottan javítod.
2. **Downstream re-deriválás (reconciliation):** a hurok feljebb (02, spec) javított, és a plant a megváltozott spec-hez kell **összehangolni**. Ez **célzott reconciliation, nem teljes újraírás:** csak a megváltozott spec-szakaszokhoz tartozó plan-részeket igazítod, a lezárt `plan-questions.md` döntéseket **megőrzöd**.

### Bemenet
- Az iteráció task-listájának planre szűrt tételei — a `<status:must_fix>` és a felhasználó által kért `<status:suggested>` / `<status:nice_to_have>` tételek —, azonosítóval, kategóriával, súlyossággal és a riport részletes blokkjával (`fájl:sor`), vagy reconciliation esetén a megváltozott upstream (spec) összefoglalója.
- A `plan.md` és a `plan-questions.md` aktuális állapota.

### Auto-javítható vs kérdezni kell (a határvonal)

| Magától javítsd (auto) | Kérdésbe tedd (`plan-questions.md` új `Knn`) |
|---|---|
| Lefedettségi/komponens-leképezés pontosítása, naming-egységesítés, tervezési duplikáció összevonása, spec-változás átvezetése a planbe; a **<field:f_deploy_affected>** mező `igen`-re írása (indokkal), ha a kapu (`DA1`) jelet mutat — mellé a **<field:f_deploy_trial>** döntés a Felhasználó válasza alapján (a `03a` kérdésével), ez nem javítható magától — a jel a tervben áll, nem döntés; a **<field:f_dev_deploy_validate>** és a **<field:f_dev_config>** mező pótlása (`DA4`), ha a `conventions.md` a validálásban dev deployt kér — a lefedett paraméterek a KF1 kiváltó soraiból, a hely a telepítési készletből; a `<status:phase_dev_test>` sor felvétele (`DA4`, `03b`); a `<sec:plan_tls_connections>` tábla sorainak pótlása a spec válaszaiból és a koordinátákból, a mock-címek `https://`-re cserélése (`HT1`, `HT2`); a pozitív/negatív `TS-NN` pár (`HT3`); a KF1 `<field:f_kf_effect>` / `<field:f_kf_proof_test>` cellái a spec viselkedéséből és a teszt-forgatókönyvekből, a `<sec:plan_key_parity>` tábla a referencia kulcsaiból (`KF2`) | Megfigyelhető viselkedést érintő technikai döntés (HTTP kód, retry policy, response mező), meghatározatlan komponens technológiai alapdöntése, spec-ellentmondás |

Azt a tételt, amihez **valódi döntés** kell, **ne találd ki** — vedd fel új `Knn`-ként a `plan-questions.md` végére, és **ne kérdezd közvetlenül a felhasználót** (fix-módban nincs interaktív csatornád). A kérdezést az orchestrátor (`05-analyze`) végzi. (A határvonal ugyanaz, mint a normál plan-írásban: megfigyelhető viselkedést vagy technológiai alapdöntést érintő kérdést nem döntesz el magad.)

### <field:f_status> (auto, `[analyze-loop]` marker)
A hurok a `plan.md` státuszát `[analyze-loop]` markerrel nyitotta vissza (pl. `<status:draft> [analyze-loop]`). Amíg a marker jelen van, **automatikusan** lépteted a státuszt, megerősítés-kérés nélkül:
- van nyitott `[ ]` kérdés a `plan-questions.md`-ben → `<status:open_questions> [analyze-loop]`;
- minden kérdés `[x]`, minden szekció rendben, minden schema artifact `<status:reviewed>`, a célzott javítás kész → `<status:ready_for_tasks> [analyze-loop]`.

A marker fel- és levételét az orchestrátor kezeli; te csak a státusz-értéket lépteted.

### Visszatérési összefoglaló (az orchestrátornak)
Adj vissza tömör összefoglalót: (a) mely tételeket (azonosítóval) / spec-változásokat vezettél át és hogyan, (b) milyen új `Knn` kérdéseket vettél fel a `plan-questions.md`-be (azonosítóval). A `plan.md`-t és a `plan-questions.md`-t te írod; az `analyze-report.md`-t **nem** — az az orchestrátoré.

> **🔴 Teljességi elszámolás — egy tétel sem tűnhet el némán.** A kapott lista **minden** tétele jelenjen meg az összefoglalódban **pontosan egy** ágon: vagy (a) — megjavítottad, és leírod hogyan —, vagy (b) — `Knn` kérdésként felvetted, mert valódi döntést igényel. Harmadik lehetőség nincs: a „nem fértem hozzá", a „majd a következő körben" és a csendes kihagyás **nem** elfogadható. Ha egy tételt sem javítani, sem kérdéssé alakítani nem tudsz, azt **mondd ki egy sorban, azonosítóval és indokkal** — az orchestrátornak erre külön ága van. A tételekre mindig a **kapott azonosítóval** hivatkozz (`G-NN` / `AF-NN` / `AX-NN`), soha ne parafrazeáld a szövegüket: erre épül a hurok „két javítás után is visszajövő hiba" szabálya.

- **`csere:`** — kötelező mező: `nincs`, vagy soronként `<régi> => <új> — <a régi érték találatainak száma a három tervezési dokumentumban a javítás után>` (FD7). Ha a szám nem `0`, a meghagyott előfordulást `fájl:sor`-ral és egy mondatos indokkal sorold fel. Ebből futtat az orchestrátor ellenőrző keresést a tétel lezárása előtt.
- **`downstream-hatás:`** — kötelező mező: `nincs`, vagy `van — <mi változott, ami a következő fázist érinti>`. Ebből dönti el az orchestrátor, hogy kell-e egyáltalán elindítani a downstream fixereket. **Bizonytalanság esetén `van`**, a konkrét ok megnevezésével — a puszta „biztos, ami biztos” viszont nem ok.
