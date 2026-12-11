# Teljes ciklus vs. quick flow

← [Vissza a főoldalra](../../README-HU.md) · [Oldalindex](README.md)

A felhasználónak **két útja** van; a feladat súlya dönti el, melyik a megfelelő:

1. **Teljes alespec flow (00–09 fázis)** — a nagyobb, összetettebb fejlesztésekhez. Külön `spec.md` → `plan.md` → `tasks.md` dokumentumok, kereszt-fázisos `analyze`, `validate`, `doc-sync` és `review` minőségi kapukkal és önjavító hurkokkal. Üres projektnél a `00-project-setup`, új ciklusnál a `01-add-cycles` skillel indul. Ezt írja le a README többi része.

2. **Egyszerűsített (lightweight) flow** — kis, jól körülhatárolt feladatokhoz, amelyek 3-4 lépésben megoldhatók (pl. **konfiguráció összeállítása**, **egyszerűbb script megírása**, kisebb javítás (egy hibánál előbb `/as-report-bug`)). Egyetlen háromfázisú recept: `spec-plan.md` → `tasks.md` → implementáció, a `/as-quick-flow` skillben. Mindkét artefaktum **státusz-mezőt** hordoz, így a fázishatár commitolt tény (a `/as-cycle-status` is ebből olvas). Nincs külön plan/as-analyze/as-validate/as-doc-sync fázis; az opcionális ágenseket (`as-researcher`, `as-analyzer`, `as-reviewer`) csak akkor hívja, ha tényleg segítenek.

**Hogyan dönts?**

| Jellemző | Egyszerűsített flow | Teljes alespec flow |
|---|---|---|
| Tipikus feladat | konfiguráció, egyszerű script, kisebb javítás (egy hibánál előbb `/as-report-bug`) | új funkció, több komponens, összetett logika |
| Méret | 3-4 lépésben megoldható | önálló, vertikálisan vágható ciklus(ok) |
| Dokumentumok | `spec-plan.md` + `tasks.md` (mindkettő státusz-mezővel) | `spec.md` + `plan.md` + `tasks.md` |
| Minőségi kapuk | inline + opcionális ágensek | `analyze` / `validate` / `doc-sync` / `review` hurkok |
| Belépő | `/as-quick-flow` | `/as-project-setup` / `/as-add-cycles` |
| A projekt első ciklusa | nem lehet (a hibajavító ciklus sem) | mindig ez — a `08` készíti el a generált dokumentációt és a teszt-leltárt |
| Generált dokumentáció, teszt-leltár | szűk doc-sync a validálás után; a leltárba semmit nem visz (a saját tesztek a Testmo `automated` mappájában) | `08-doc-sync`; az új tesztek leltár-tételek lesznek |
| Egy sürgős feladat a futó ciklus elé | `/as-add-cycle-before-current` (quick-flow-val) | `/as-add-cycle-before-current` (teljes flow-val) — [egy ciklus elé szúrása](full-flow.md#priority-cycle) |

A két út **átjárható**: ha az egyszerűsített flow közben kiderül, hogy a feladat túlnő rajta (nagyobb kódírás, több komponens, összetett tervezés), a skill megállítja a munkát és **átirányít a teljes folyamatra** (`01-add-cycles`). Fordítva is: a `01-add-cycles` és a `03a-write-code-plan` jelzi, ha a feladat túl egyszerű a teljes ciklushoz, és javasolja az egyszerűsített flow-t.

**Ami egyik út sem: az apró út (`/as-small-change`).** POC-hoz és gyors beavatkozáshoz, **tényleg csak nagyon apró, viselkedést nem érintő változásra** (pl. egy config map átírása) — mankó, nem minőségi út. Cikluson kívül megy, spec, terv és kódreview nélkül: egy bekezdés terv a beszélgetésben, a változtatás, egy scriptből mért méret-őr (`small-change-check.py`; alapból 3 fájl / 30 sor a fő branch-hez mérve, tesztfájl nem változhat — a határ a `conventions.md` *Apró út határa* mezőjében), a `gyors` tesztek és az `implement_check` pont gyors ellenőrzései, **egy jóváhagyás**, majd saját rövid ág, commit és PR nélkül fast-forward a fő branch-re. **Mikor nem ez:** ha a változás viselkedést érint, új funkció, több komponenst érint vagy tesztet kívánna, a skill kódírás előtt elutasítja, és a méret szerint a quick-flow-t vagy a teljes ciklust ajánlja; a méret-őr túllépésénél (a határ háromszorosáig a quick-flow, afölött a teljes ciklus) és bármely bukásnál nincs commit, a változás a munkafában marad. Éles kódhoz a quick-flow vagy a teljes ciklus való. Verziót alapból nem léptet; kifejezett kérésre `PATCH`-et, ugyanabban a commitban.

**Nem tudod, melyik kell?** Kérdezd meg: `/as-help <a feladat egy mondatban>` — a keret használatáról a projektbe telepített dokumentációból válaszol, és megmondja, melyik paranccsal indulj.

## Mindkét út előtt (opcionális): `/as-brainstorm`

A két út **közös előszobája** a `/as-brainstorm` segédparancs — arra az esetre, amikor még nem a *méret* a kérdés, hanem az, hogy **mit és hogyan** akarunk egyáltalán. („Hogyan valósítsunk meg egy központi cert kezelést?", „Érdemes-e kiszervezni az auth-ot?") Ez a rés a `00–09` flow **előtt** van: a `01-add-cycles` már azt feltételezi, hogy tudod, mit akarsz (csak ciklusokra kell bontani), a `/as-quick-flow` pedig azt, hogy a feladat kicsi és világos.

**Mit tesz:**
- **Orientálódik** a projektben: `conventions.md`, `docs-generated/system-overview.md` (as-built igazság), `docs-generated/README.md` (mappa-index), `specs/roadmap.md` — téma szerint az `architecture.md` és a `design-drift.md`. A teljes `specs/` fa bedarálása tilos.
- **A kódbázis-feltárást olcsó, párhuzamos `as-researcher` subagentekkel** végzi (Mód B, read-only, legolcsóbb tier, „soha nem nyers fájltartalom") — a beszélgetés kontextusát így egy leletlista terheli, nem fájlok tucatja.
- **Beszélget, nem monologizál:** egyszerre **egy** kérdés, minden javaslatnál **2–3 alternatíva trade-offokkal + explicit ajánlás** — köztük mindig a „nem csináljuk / mással oldjuk meg” a költségével —, kötelező illesztés a meglévő rendszerhez és a `conventions.md`-hez, és tilos az igenelés — a fel nem hozott kockázat az ágens hibája.
- **Perzisztál:** a session anyaga a `.as-brainstorm/brainstorm-NN-<slug>.md` munkafájlba kerül, fix csontvázzal (*Cél · Feltárt tények forrással · Alternatívák · Döntések · Nyitott kérdések · Javasolt ciklus-vágás · Ellenérvek · Miből látszik a siker · Napló*). Minden érdemi kör után **bővül** — soha nem íródik újra. Így egy `/clear`, összeomlás vagy napokkal későbbi visszatérés után is folytatható: `/as-brainstorm folytassuk a 04-est`.

**Kemény korlátok:** kódot nem ír, `git`-et nem futtat, és a `.as-brainstorm/` mappán kívül **egyetlen fájlt sem** módosít — egyetlen kivétellel: ha a `.gitignore`-ból hiányzik a `.as-brainstorm/*` sor (a telepítő írja), az első futáskor kérdezés nélkül felveszi — egy követetlen munkafájl megállítaná a `/as-finish-pr`-t. A végén **javasol**, de nem lép be a következő skillbe; ha a téma egy meglévő viselkedés hibája, a hibajavító utat (`/as-report-bug brainstorm: NN`), nem a quick-flow-t; egy nagyon apró, viselkedést nem érintő változásnál (pl. egy config map) az `/as-small-change`-et is ajánlhatja, a figyelmeztetéssel, hogy POC-hoz és gyors beavatkozáshoz való, éles kódhoz nem.

**A híd a flow felé:** a nyers munkafájl **helyi és gitignore-olt** (nyers gondolkodás, nem leadandó) — ami megőrzésre érdemes, az a ciklus `cycle-design-input.md`-jébe desztillálódik, és *az* kerül commitba:

```
/as-brainstorm hogyan legyen központi cert kezelés
        ↓                      .as-brainstorm/brainstorm-04-central-cert.md   (gitignore-olt)
/as-add-cycles brainstorm: 04
        ↓                      specs/cycle-NN-<name>/cycle-design-input.md    (commitolt)
/as-write-spec
```

A `01-add-cycles` a *Javasolt ciklus-vágás* szekciót a roadmap-javaslat kiindulásának veszi, a *Nyitott kérdések* kipipálatlan tételeit pedig **kérdésként** teszi fel — amit a munkafájl megválaszol, azt nem kérdezi meg újra —, a *Miből látszik a siker* sikermérőit pedig a `cycle-design-input.md`-be viszi. **Egy brainstorm el is vethető:** ha a „nem csináljuk” alternatíva nyer, a munkafájl `Elvetve` státusszal zárul (az ok a Döntések és a Napló végén), a záró üzenet nem ajánl következő parancsot, és az `01` egy elvetett brainstormból nem készít ciklust — megáll, és megmondja, hogy a brainstorm elvetve zárult. **Egy híd, egy irány:** a `02-write-spec` nem a brainstormot olvassa, hanem a `cycle-design-input.md`-t. **Jira és Confluence is lehet bemenet:** ha a projektben a `cycle_open_sources` pontra példány van kötve, az `01` egy Jira-kulcsot vagy kulcslistát és oldalak URL-jét (Confluence, wiki, SharePoint, …) is elfogadja; ezeket a ciklus `cycle-sources.md`-jébe írja, és a pont példányai innen olvasnak. **Egy hiba másik hídon megy:** ha a brainstorm egy meglévő viselkedés hibáját tárta fel, az átadás a `/as-report-bug brainstorm: NN` — a hibajegy a munkafájlból töltődik, és a [hibajavító út](full-flow.md#bugfix-route) a futó ciklushoz igazítja a helyét (a futó ciklus része, vagy egy elé szúrt hibajavító ciklus).
