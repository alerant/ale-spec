<!--
  KÖZÖS leírás a FÁZISOK KÖZÖTTI ÁTADÁSRÓL (`*-input-from-prev.md`) — IP1.
  Ez NEM önálló skill/agent, hanem megosztott szövegblokk, amelyet a telepítő
  (install-helper.py) build-time INLINE beágyaz a hivatkozó skill telepített
  változatába (a `INCLUDE:shared/input-from-prev.md` marker helyére).
  Hivatkozik rá: 01-add-cycles, 02-write-spec, 03a-write-code-plan, 03b-write-test-plan, 04-write-tasks,
  07-validate. A quick-flow NEM (háromfázisú, egy kontextusban fut); a
  `spec-input-for-upcoming.md` tételeit az 1. fázisa a saját szabálya szerint kezeli.
  A skill a marker KÖRÉ írja a saját, fázis-specifikus részét (mit olvas be,
  mely fájlokba írhat) — ez a blokk csak a közös szabályokat tartalmazza.
  Nincs frontmattere: a tartalma szó szerint bemásolódik. Itt szerkeszd.
-->

**Mire jó (IP1):** egy fázisban gyakran felszínre kerül olyan információ, ami **értékes, de nem oda tartozik** — túl technikai, túl részletes, vagy egyszerűen a következő fázis dolga. A skillek eddig ezt **törlésre** utasították (pl. a 02: „ha egy mondat technológiát, fájlnevet, függvényt nevez meg → az plan-be való, töröld a spec-ből"), vagyis az infó elveszett. Ezek a fájlok adnak neki célt a kuka helyett. Ezek a fájlok előre visznek; visszafelé — ha egy későbbi tervezési fázis egy korábbi fázis dokumentumában talál hiányt — a `*-input-from-next.md` a csatorna (a visszaküldés szabálya), nem ezek.

**A fájlok** — mind a ciklus mappájában (`specs/cycle-NN-<cycle-name>/`):

| Fájl | Ki írhat bele | Ki fogyasztja |
|---|---|---|
| `spec-input-from-prev.md` | 01-add-cycles | **02**-write-spec |
| `plan-input-from-prev.md` | 01, 02 | **03**-write-plan |
| `tasks-input-from-prev.md` | 02, 03 | **04**-write-tasks |
| `validate-input-from-prev.md` | 03, 04 | **07**-validate |
| `implement-input-from-prev.md` — csak **gyakorló telepítésben**: az elemzés nyitva maradt `<status:must_fix>` tételei | a gyakorló **05**-analyze (gyakorló elfogadásnál) | **06**-implement |
| a roadmap célciklus-bejegyzésének `<sec:roadmap_input_from_prev>` alszakasza (vagy a `<sec:roadmap_input_future>` szakasz) — egy **későbbi ciklusnak** szóló tétel (5. szabály) | bármely fázis (tervezés, `06`, `07`), csak hozzáfűzéssel | a célciklus **02**-je; a `<sec:roadmap_input_future>` tételeit az **01**-add-cycles osztja be |
| `spec-input-for-upcoming.md` — a **következő ciklusnak** szóló, részletgazdag tétel (8. szabály); a **saját** ciklus mappájában | a ciklus bármely fázisa (tervezés, `06`, `07`), csak a fájl végére fűzve | a következő ciklus felvételekor az **01**-add-cycles (vagy a quick-flow 1. fázisa) veszi át az új ciklus `spec-input-from-prev.md`-jébe; ha a következő ciklus már fel volt véve, annak **02**-je a roadmap-mutatót követve |

**Egy fázis több fájlba is írhat** ugyanabban a futásban, ha az infót szét kell szórni (pl. a 02-ben felmerülő technikai részlet a `plan-input`-ba, a belőle következő tesztelési előfeltétel a `validate-input`-ba megy).

> A **06-implement** szándékosan **nem** kap ilyen fájlt: az eleve beolvassa a `plan.md`-t és a `tasks.md`-t, tehát az implementációs részlet oda tartozik, nem külön csatornába. Egyetlen kivétel a gyakorló telepítés: ott a gyakorló `05` a nyitva maradt `<status:must_fix>` tételeket az `implement-input-from-prev.md`-ben adja át neki. A következő ciklusnak szóló részletes tételt viszont a `spec-input-for-upcoming.md`-be írja (8. szabály).

**Tétel-formátum** (checkbox-lista, a kérdés-fájlok mintájára):

```md
<!-- INCLUDE:lang/input-from-prev.md#IP1-tetel-formatum -->
```

**Szabályok:**

1. **Sosem törlünk.** A lezárt tételt `[x]`-szel jelöljük, és egy soros megjegyzést írunk mellé (`→ beépítve: <hova>` vagy `→ elvetve: <miért>`). A szöveg és a döntés megmarad.
2. **Nem blokkol** — ellentétben a `*-questions.md` nyitott kérdéseivel, egy nyitott `[ ]` tétel **nem állítja meg** a fázist menet közben. **De a fázis lezárásakor nem maradhat nyitott tétel:** a minőségellenőrzés kötelező pontja, hogy minden tétel vagy **beépült**, vagy **explicit indokkal elvetett**. Csendben átlépni rajta tilos.
3. **Nem kérdez.** Határvonal a `*-questions.md`-hez: a **kérdés** = „nem tudom, döntsd el"; az **input-from-prev** = „tudom, de nem ide tartozik". Ha egy tétel eldöntendő kérdés **is**, akkor kérdésként vedd fel a saját fázisod `*-questions.md`-jébe — az input-fájl csak átad, nem kérdez.
4. **Üres vázat ne készíts.** A fájl **csak akkor jön létre**, ha van mit beleírni — mind a négyre érvényes, a `spec-input-from-prev.md`-re is. Ha nincs átadandó infó, a fájl ne létezzen — a fogyasztó fázis a hiányát nem tekinti hibának (a csatornáról a skill szövegéből tud, nem a fájl jelenlétéből).
   > **Az üres váz nem felszólítás a kitöltésre:** ha nincs átadandó tétel, a lista maradjon üres — ne találj ki tételeket, hogy „ne legyen üres a fájl".
5. **Ami nem a következő fázisba, hanem egy későbbi CIKLUSBA tartozik** (a következő ciklusnak szóló **részletgazdag** tétel kivételével — 8. szabály) (vagy egy tételt a következő ciklusra halasztunk), az **azonnal a roadmapba** kerül, **csak hozzáfűzéssel**, a forrás-ciklus és -fázis megnevezésével: a célciklus bejegyzésének `### <sec:roadmap_input_from_prev>` alszakaszába (ha még nincs, a hozzáfűzés hozza létre a bejegyzés végén); ha a célciklus még nincs a roadmapban, a roadmap végi `## <sec:roadmap_input_future>` szakaszba — azt az `01-add-cycles` osztja be, amikor a ciklust felveszi. Ez az egyetlen roadmap-írás, amely minden fázisnak megengedett (az írási határ kivétele; a `write-scope-check.py` csak a hozzáfűzést és egy meglévő tétel lezárását — `[x]` + megjegyzés, a szöveg változatlan — engedi). A célciklus `02`-je a bejegyzés alszakaszát bemenetként olvassa. Formátum:

   ```md
   <!-- INCLUDE:lang/input-from-prev.md#IP5-kesobbi-ciklus-formatum -->
   ```

   A négy átadó fájlba kizárólag az **aktuális ciklus** további fázisainak szánt infó kerül. A roadmap bemeneti tétele lezárva sem törlődik (1. szabály), és a fázis lezárásakor nyitva maradhat — a gazdája a célciklus `02`-je, illetve a beosztásig az `01`. (A régi ciklusok `later-cycles-input.md` fájljait az `01` még beosztja; új tétel oda nem kerül.)

   **Egy tétel egy helyen.** Ami egy korábbi ciklusból jön, annak a célciklus roadmap-bejegyzésének `### <sec:roadmap_input_from_prev>` alszakasza az egyetlen helye: az `01` nem másolja át az átadó fájlokba (a `spec-input-from-prev.md`-be sem). A célciklus `02`-je a feldolgozáskor dönt: a viselkedés a `spec.md`-be kerül (`→ beépítve: …`); a technikai részlet a `plan-input-from-prev.md`-be, és a roadmap-tételt `[x] → továbbadva: plan-input-from-prev.md` jelöléssel zárja.
6. **Az önjavító hurkok (05/07/09 fix-módjai) ezeket a fájlokat teljesen figyelmen kívül hagyják** — sem nem olvassák, sem nem írják. A fix-mód célzott javítás egy `<status:must_fix>` listára; az átadás-mechanizmus újrafuttatása ott csak költség és zaj lenne. (Az 05 **read-only diagnózisa** ettől külön dolog: az jelzi, ha egy tétel nyitva maradt — lásd az 05 skillt.)
7. **Ne írd át a másik fázis artefaktumát.** Ha a 02-ben plan-szintű részlet merül fel, azt a `plan-input-from-prev.md`-be írod — **nem** a `plan.md`-be (az még nem is létezik, vagy nem a te fázisod gazdálkodik vele).
8. **A következő ciklusnak szóló részletes tétel — `spec-input-for-upcoming.md`.** Ha egy tétel a **következő** ciklusnak szól, és egy mondatnál több konkrét adatot hordoz (mezőlista, hibaeset-mátrix, példa kérés / válasz, a felhasználó szó szerinti megkötése), a roadmap egy sora elveszítené a részletét. Ilyenkor:
   - **A részlet egyetlen helye** a **saját** ciklus mappájának `spec-input-for-upcoming.md`-je: **a fájl végére** fűzöd, a lenti formátumban (checkbox, a forrás-ciklus és -fázis megnevezésével), és **csak ha még nincs benne** — tartalmi egyezés, nem szöveg-egyezés; a meglévő tételt nem írod át. Csak tétellel jön létre (4. szabály). Erre a fájlra a `06` és a `07` is ír.
   - **A roadmapba egy egysoros mutató** kerül, csak hozzáfűzéssel — a részletet **nem ismétli**, csak a témát és a fájlt nevezi meg. Előbb nézd meg, felvette-e már az `01` a következő ciklust (`NN+1`: a roadmapban van a bejegyzése, vagy létezik a mappája / az ága): ha igen, és a `spec.md`-je még nincs jóváhagyva, a mutató annak bejegyzésének `### <sec:roadmap_input_from_prev>` alszakaszába kerül; egyébként (még nincs felvéve, vagy a `02`-je már lezárult) a `## <sec:roadmap_input_future>` szakaszba.
   - A **rövid**, egy mondatba férő tétel, és a **nem a következő**, hanem egy későbbi ciklusnak szóló tétel marad az 5. szabály útján.
   - **Az átvétel és a lezárás.** Új ciklus felvételekor az `01` átveszi a tételeket az új ciklus `spec-input-from-prev.md`-jébe (előbb az előző ciklus fájljából, utána biztonsági hálóként minden más `specs/cycle-*/spec-input-for-upcoming.md` nyitott tételét — kivéve azt, amelynek mutatója egy már felvett ciklus `### <sec:roadmap_input_from_prev>` alszakaszában áll nyitva: az azé a ciklusé); ha a következő ciklus már fel volt véve, a `02`-je a mutatót követve közvetlenül a forrásfájlból dolgozik; a quick-flow 1. fázisa rákérdez. Aki átveszi, továbbadja vagy feldolgozza, **a forrásban zárja** a tételt (`[x] … → átvéve: …` / `→ továbbadva: …` / `→ beépítve: …` / `→ elvetve: …`), és ugyanígy a roadmap-mutatót. Ez az egyetlen írás **más ciklus mappájában**: csak egy meglévő tétel lezárása, a szöveg változatlan — a `write-scope-check.py` minden más változást sértésnek lát.
   - A forrás-fázis lezárásakor a tétel nyitva maradhat (2. szabály kivétele) — a gazdája az átvevő.

   Formátum (a fájl és a roadmap-mutató):

   ```md
   <!-- INCLUDE:lang/input-from-prev.md#IP8-kovetkezo-ciklus-formatum -->
   ```
