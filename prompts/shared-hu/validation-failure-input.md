<!-- Forrás-jegyzet: a validálási hibaleírás (`failed-validation-NN.md`) mint bemenet.
     A 02, 03a, 03b, 04, 06 és 08 skill beemeli. Azt mondja meg, MIT visz át a fázis a
     leírásból; azt, hogy MIKOR nyitja újra a már kész dokumentumát, a
     `reopen-on-input.md` (RO1–RO4). A quick-flow nem emeli be (a mérete korlát): egy
     mondatos bemeneti szabályt hordoz helyette. Egy helyen szerkeszd. -->
**Validálási hibaleírás mint bemenet (`failed-validation-NN.md`, VF1–VF3).** Ha a validálás emberre várt, a teendőt egy fázistól független hibaleírás rögzíti a ciklus `test-report/<mappa>/` alatt (`validate/`, `pr-validate/`, `dev-test/`). A fogadó fázis ebből dolgozik — a validálás maga nem állított státuszt a tervezési dokumentumokon.

- **VF1 — mikor a tiéd.** A leírás `<status:fv_open>` státuszú, **és** vagy neked adták át bemenetként (`input: @…/failed-validation-NN.md`), vagy a `<field:f_fv_phase>` mezője a te fázisodat nevezi meg. Olvasd be teljesen: a *Mi bukott* és a *Melyik fázisban lehet a hiba* szakasz a feladatod, a *Mit próbált a hurok* azt mondja meg, mi nem vezetett eredményre — ne próbáld meg ugyanazt még egyszer. Több nyitott leírásnál mindet olvasd be, a sorszámuk szerint.
- **VF2 — mit viszel át.** Csak a saját fázisodra tartozó részt, a fázisod szabályai szerint:
  - **`02`:** az elfogadási feltételt (`DoD-NN`) vagy a spec tesztesetét, amely ellentmondásos, hiányos, vagy csak a megváltoztatásával lenne zöld — viselkedés-szinten, a döntést a felhasználóval egyeztetve;
  - **`03a`:** a hibás koordinátát, tervezett módosítást vagy konfigurációt;
  - **`03b`:** a hibás vagy hiányos teszt-forgatókönyvet, a gépi futtatási tábla sorát (helyőrző, környezet, hiányzó futtatási részlet) vagy a tesztfájl adatlapját;
  - **`04`:** a hiányzó vagy rossz taskot;
  - **`06`:** a kód javítását — a leírás bukott tesztje vagy tétele a javítás célja; a tesztet és az elfogadási feltételt itt sem gyengíted;
  - **`08`:** a generált dokumentáció eltéréseit, amelyeket a doc-sync kapuja megnevezett — új tételként a `doc-sync-plan.md`-be, és a kapu zöldje a bizonyíték.

  Ha úgy látod, hogy a hiba nem a te fázisodban van, ne dolgozd be: mondd ki, nevezd meg a fázist, ahol a lánc újraindul, és add meg a parancsát (`input: @…/failed-validation-NN.md`) — a leírás javaslat, a döntés a tiéd.
- **VF3 — a bedolgozás nyoma.** A leírás **Státusz** mezőjét `<status:fv_incorporated> (<fázis>)`-ra írod, a saját fázis-záró commitodban; ha egy korábbi fázis már átírta, nem írod felül. A leírás többi részéhez nem nyúlsz — az bizonyíték. A `<status:fv_closed>` státuszt nem te írod: azt annak az ellenőrzésnek a következő zöld futása írja, amelyik a leírást létrehozta. A lánc a lezárásod után a szokásos úton tér vissza a validáláshoz.
