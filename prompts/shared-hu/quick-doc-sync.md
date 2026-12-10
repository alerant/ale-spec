<!-- Forrás-jegyzet: a quick-flow szűk doc-syncje (QD1–QD8). A validate-quick-flow PASS-ága
     emeli be, a lezáró commit elé. A teljes 08-doc-sync szabályait NEM másolja: ahol azonos,
     a 08 szakaszára hivatkozik; egy helyen szerkeszd. -->
### A szűk doc-sync — a quick-flow ciklus dokumentációja (QD1–QD8)

A quick-flow és a hibajavító quick-flow is **frissíti a generált dokumentációt** a ciklus végén — enélkül a `docs-generated/` elmászik a valóságtól, és a következő ciklus specje elavult „current truth”-ból dolgozik. Ez a lépés a teljes `08-doc-sync` **szűk, gyors változata**: tervező subagent, `doc-sync-plan.md` és bootstrap nélkül, gépies érintettségi szabállyal. **Csak a `validate` kör-mappában fut** (a PR köre és a dev-teszt javító hurka nem futtatja újra).

- **QD1 — Előfeltétel.** A `docs-generated/system-overview.md` létezik (az első-ciklus őr miatt mindig: a projekt első ciklusa teljes ciklus). Ha mégsem: **állj meg**, ne építs dokumentációt — a teljes `/as-doc-sync` kell (egyszeri bootstrap), utána ez a lépés újrafuttatható.
- **QD2 — A ciklus saját tesztjei (a leltáron kívül).** A quick-flow a teszt-leltárba **semmit nem visz** — se új tételt, se módosítást. A ciklus új tesztjeit a ciklus mappájába gyűjti egy hívás:

  ```bash
  python3 <platform-scripts-mappa>/test-inventory-check.py --record-quick-flow specs/<a ciklus mappája>
  ```

  A `quick-flow-tests.md` a ciklus diffjéből áll elő (az új tesztfájl egészében, egy leltározott fájl új tesztmetódusai név szerint); **kézzel ne szerkeszd**. A leltár-kapu és egy későbbi teljes ciklus `08`-a ezeket nem követeli és nem veszi fel; a Testmo-ban a `cycles/<ciklus>/automated` mappa esetei (a Testmo plugin `results` módja hozza létre a validálás végén).
- **QD3 — Az érintett `docs-generated/` fájlok.** A `docs-generated/` minden fájljára (a `test-inventory/` kivételével) a `08` gépies érintettségi szabálya (DS24e): **érintett**, ha a ciklus diffje (`git diff --name-only <fő ág>...HEAD`) olyan komponenst, flow-t, végpontot, konfigurációt mozdít, amit a fájl fejléc-scope-ja (DS17) lefedettként deklarál — **csak az érintett szekciókat** írod át (az elavult szöveg lecserélve, nem toldva), a fejléc coverage-markerét a ciklus azonosítójára (`cycle-NN` / `cycle-NN.M`) emeled; **érintetlen fájlhoz nem nyúlsz**. A `spec-plan.md` technikai vázlata a forrás a szándékhoz, a kód (`src/` vagy a projekt kódmappái) az elsődleges igazság. Átfogalmazás, „szépítés”, egész fájl újraírása **tilos**. Az `architecture.md`-hez csak akkor nyúlsz, ha a diff érinti.
- **QD4 — `design-drift.md`.** Ha a megvalósítás eltér a `docs-generated/` egy tervezett állításától, és azt ez a ciklus nem a dokumentáció frissítésével oldja fel (pl. tudatos, ideiglenes eltérés), egy sor a `docs-generated/design-drift.md` nyitott eltérései közé, a ciklus azonosítójával. A „következő teljes ciklusra vár” halasztó sor **nincs többé** — a doksit ez a lépés frissíti.
- **QD5 — Mappa-index.** Ha új fájl keletkezett a `docs-generated/`-ben, a `docs-generated/README.md` index-sort kap (DS21 — a kapu halmaz-egyezést mér).
- **QD6 — `specs/test-conventions.md`: egyetlen kérdés.** A tételes promóciós kérdéssor (a `08` TC12-je) itt **nem** fut. Egy kérdés a Felhasználónak, kontextussal: *„A ciklus tesztjei közül van-e olyan, amelynek a futtatási receptjét (indítás, URL, teszt-user, előfeltétel) projekt szintre emelnéd a `specs/test-conventions.md`-be?”* — ajánlással (alapértelmezés: nincs). Igen esetén a tételt a `08` TC10–TC11 szabálya szerint, önhordóan veszed fel, és a `tc8-gate-check.py` zöld kell legyen.
- **QD7 — Kapuk, mind zöld a commit előtt.**

  ```bash
  python3 <platform-scripts-mappa>/ds22-gate-check.py docs-generated/ --marker <cycle-NN> \
    --changed-file <minden QD3-ban módosított fájl> --spec-file specs/<a ciklus mappája>/spec-plan.md
  python3 <platform-scripts-mappa>/test-inventory-check.py
  ```

  (A `tc8-gate-check.py` csak a QD6 igenje után.) Bukásnál a kimenet tételeit javítod (a hiányzó index-sor, a nem emelt marker, egy szerződés-horgony, ami nem landolt), és a kapu újrafut. A leltár-kapu a QD2 listája után a ciklus saját tesztjeit nem követeli; ha mégis egy tesztfájlt hiányol, az nem a ciklusé (egy korábbi, leltározatlan fájl): **ne vedd fel**, mondd ki a Felhasználónak, és javasold a következő teljes ciklus `08`-át.
- **QD8 — Az `after_doc_sync` pont** (a dokumentáció pluginjai — pl. a Confluence-közlés, a Testmo `cases` módja):

  ```bash
  python3 <platform-scripts-mappa>/plugin-run.py --point after_doc_sync --cycle-dir specs/<a ciklus mappája>
  ```

  `exit 0` → tovább; `exit 2` → ember dönt, a commit addig nem készül. A dokumentáció változásai a validálás lezáró commitjába kerülnek (a módosított követett fájlok; az új fájlok `--add`-dal).
