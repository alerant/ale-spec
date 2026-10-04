<!-- Forrás-jegyzet: a `bugfix-XX/` hibajegyek mint bemenet (5.1). A 02 és a
     03a skill beemeli. Egy helyen szerkeszd. -->
**Hibajegy-bemenet (`bugfix-XX/`).** Ha a ciklus mappájában `bugfix-*/bug-report.md` áll `<status:bugfix_recorded>` státusszal (az `as-report-bug` írta), az **bemenet** — több is lehet, mindet olvasd be:

- **A `02`** a **viselkedést** viszi át: a várt viselkedésből elfogadási feltétel (`DoD-NN`), a reprodukáló tesztből teszteset a `<sec:test_specification>`-ben — ebből lesz a javítás `[RED]`-je (`RED1`). A javítás a meglévő szerződés **helyreállítása**; ha mégis szerződést változtat, a verzió-lépés és az ideiglenes szerkezetek szabálya érvényes.
- **A `03a`** a **megvalósítást**: az érintett komponenst, a repró-lépésekből a hibás kódutat; a `[P-…]` bejegyzés `<field:f_purpose>` sora hivatkozza a hibajegyet.
- **A bedolgozás nyoma:** a hibajegyet az a fázis dolgozza be, amelyik **először** olvassa — normál esetben a `02` —, és a **Státusz** mezőjét `<status:bugfix_incorporated> (cycle-NN, <fázis>)`-ra írja, a saját fázis-záró commitjában. Ha a státusz már `<status:bugfix_incorporated>`, a későbbi fázis nem írja át — a hibajegyet bemenetként használja.
- **Ha a dokumentumod már kész:** a `<status:bugfix_recorded>` hibajegy újranyitási ok — a menetét a *Ha a dokumentumod már kész: újranyitás nyitott bemenetnél* szakasz (RO1–RO4) mondja meg.
- A hibajegy fájljaihoz (logok, képernyőképek) **nem nyúlsz** — azok bizonyítékok.
