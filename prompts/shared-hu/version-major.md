<!-- Forrás-jegyzet: a termék verzió-lépésének MAJOR jelei. A 02 és a 03a
     skill beemeli. Egy helyen szerkeszd. -->
**A verzió-lépés alapból mechanikus** — normál ciklus → `MINOR`, hibajavító ciklus → `PATCH` (a merge-ág `version-bump.py`-ja lépteti); a segédkód-ciklus (csak tesztelési segédkód változott) nem léptet. **`MAJOR`-t a keret nem számol és nem dönt, hanem jel láttán KÉRDEZ**. Ha az alábbi jelek **bármelyike** fennáll, **kötelezően rákérdezel** — egyetlen kérdésben, javaslattal és indokkal (3. elv):

| Jel | Hol olvasható | Miért törés |
|---|---|---|
| szerződés-elem **kivezetése** (endpoint, mező, enum, hibakód) | a spec kivezetés-tiltást ellenőrző `DoD`-pontja | a régi hívó eltörik |
| egy **kompatibilitási verzió kivezető ciklusa** | a roadmap kivezetési tétele | a contract-fázis maga a törés |
| **szerződés-változás a régi verzió megtartása nélkül** | a spec szerződés-`DoD`-párja; a plan `<sec:schema_artifacts>` szekciója | nincs mellette kompatibilitási verzió |
| **destruktív séma-migráció** | a plan `<sec:planned_changes>` / `<sec:config_build_changes>` szekciója | adat-szintű törés |

**Nem jel:** törő interfész, ha mellette a régi verzió megmarad (in-app verziózás) — ott a `MINOR` elég.

- **Jóváhagyott `MAJOR`** → a `plan.md` fejlécébe `**<field:f_version_step>:** major` kerül; a mezőt a `03a` írja. Ha a döntés már a `02`-ben megszületett, a `02` a `plan-input-from-prev.md`-be írja (IP1), és a `03a` onnan veszi át — **nem kérdez újra**.
- **Elutasított javaslat** → a mező elmarad; a döntés egy sora a `02`-ben a `plan-input-from-prev.md`-be, a `03a`-ban a `<sec:risks_and_decisions>` szekcióba kerül, hogy a következő fázis ne kérdezze újra.
- **Jel nélkül nincs kérdés**, és a mező elmarad. Más értéket (`minor`, `patch`) ne írj: a `version-bump.py` csak a `major`-t értelmezi, minden mást `exit 2`-vel visszautasít.
