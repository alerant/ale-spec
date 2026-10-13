# `list-speckit-02` — A tervezési fázisok szövege: kérdések egy szavas válasszal, feltevések, a terv vakfoltjai, ciklus-összefoglaló

> **Állapot:** `Master merge kész` (2026-10-13) — a `main`-be olvasztva a kapu megkerülésével (élő teszt csak hu-hu `claude`-on; a teljes futás elmaradt)
> **Branch:** `speckit-adoption`
>
> **A cél** (a Felhasználó, 2026-10-11): a spec-kit elemzés alapján négy körben átvenni, ami az ale-spec **használatát** olcsóbbá teszi, a szigor feladása nélkül (`../roadmap.md`). Ez a második kör. Egy közepes funkció ma 20–40 kérdést kér, a spec- és a plan-kérdés csupasz (nincs mellette opció és ajánlás), a ciklus végén pedig nincs egyoldalas válasz arra, mi készült el és mi bizonyítja. Az A körrel párhuzamosan futhat, mert nincs közös fájljuk; a C kör erre épül.
>
> **Kiindulás:** a `speckit-adoption` ág `8c2cf16` commitja (az A kör végrehajtása után; az A kör `Végrehajtás alatt`, csak a záró teljes tesztfutása van hátra). A 2. szakasz 2026-10-12-én újramérve; a 3. szakasz döntései a Felhasználóval egyenként lezárva (4. szakasz).

## 1. A kör hatóköre

**Benne van.**
- **A kérdések alakja** minden tervezési fázisban, ahol a keret kérdést rögzít (`01`, `02`, `03a`/`03b`, `04`, `08`), egy közös sablonban: kérdő mondat, `Miért számít`, opciók, javaslat; `ok` és `mind ok` (`1.1`, `3.4`).
- **Kevesebb kérdés, a szigor feladása nélkül:** sorrend hatás szerint, puha plafon (körönként ≤ 5), az apróságok jóváhagyandó **Feltevések**-ként, egy tételes kérdésben; a hallgatás nem jóváhagyás.
- **Az elavult mondat cseréje** a válasz bedolgozásakor.
- **A terv vakfoltjai:** a viselkedés-leírás követelményei DoD-pontot kapnak (`3.10`, minőségkapu + `as-analyzer`); egyszerűség- és döntés-tábla a `03a`-ban (`1.12`, gépi meglét-ellenőrzéssel); terminológiai sodródás az `as-analyzer`-ben (`1.13`); a spec-ellenőrzés nyoma a spec fejlécében.
- **A ciklus eredménye egy helyen:** a generált `cycle-status.md` „Eredmény” része a `07` és a `09` után (`2.5`).
- **7/o:** a kérdés-alak, a puha plafon és a Feltevések a quick-flow-ban is, a mérete növelése nélkül; a ciklus-eredmény ott is (`D11`).
- **Egy új T3-eset** a `02`-re hiányos bemenettel és `mind ok` válaszlappal (`Q4`).

**Nincs benne:**
- a `00` kérdései és a fokozatos beállítás (C kör, de ugyanezt a sablont használja majd);
- kemény plafon a kérdések számára (`Q1`);
- gépi ellenőrzés a viselkedés-leírás DoD-hivatkozásaira (`Q3`);
- új összefoglaló-fájl és -script (`Q2`, a `cycle-status.md` bővül helyette);
- a `D6`–`D9` a quick-flow-ban (`D11`);
- szakterületi checklist (`2.9`, igény szerint).

## 2. A mért állapot (2026-10-12, `speckit-adoption` `8c2cf16`)

Újramérve; ahol a vázlat sorszáma elcsúszott vagy a tény megváltozott, az itt jelölve van. A sorszámok a `-hu` fára szólnak; az `-en` fa szerkezete azonos (`lang-parity-check.py`).

- **Csupasz kérdés-sablon, négy helyen:**
  - `prompts/lang/hu/02-write-spec.md:14–16` (`#spec-questions-struktura`) és `prompts/lang/hu/03a-write-code-plan.md:14–16` (`#plan-questions-struktura`): `- [ ] K01 — [kérdés szövege]`; nincs opció, ajánlás, indok.
  - **A `03b`-nek nincs saját sablonja:** a `plan-questions.md` a `03a` és a `03b` közös fájlja (`skills-hu/03b-write-test-plan.md:164`), tehát a `03a` sablonja fedi.
  - **A `01` kérdései** nem külön fájlban, hanem a roadmap `## Nyitott kérdések` listájában állnak (`lang/hu/01-add-cycles.md:18`, `- [ ] K01 — <kérdés szövege>`; a szabály `skills-hu/01-add-cycles.md:240–254`), ugyanígy csupaszon.
  - A felhasználói doksi is a csupasz alakot mutatja (`docs/{hu,en}/cycle-artifacts.md:233–237`, 12. szakasz).
- **A jó alak már megvan, máshol:** `prompts/lang/hu/questions-tasks.md:14–16` (`04`, `as-tasks-fixer`) és `prompts/lang/hu/08-doc-sync.md:42–46` (`#doc-sync-questions-struktura`): `· (a) … · (b) … · javaslat: (a), mert …`, és fölötte „válaszként elég a sorszám és a betű; `ok` = a javaslat”. A tudásbázis ezt a sablont rögzíti (`meta-improve-prompts.md:215`, `:220`), de a `01`/`02`/`03a` nem követte. A `Miért számít` rész egyik sablonban sincs meg.
- **Sorrend és keret:** a `skills-hu/02-write-spec.md:312–327` tíz kategóriája sorrend nélküli felfedezési segédlet; a kérdések addig jönnek, amíg van `[ ]` (`:354–358`); a `03a` ugyanígy (`03a-write-code-plan.md:158–168`, `:577–579`). Korai lezárásra (`mind ok`) nincs út.
- **Feltevések:** egy mondat a `<sec:risks>`-ben (`02-write-spec.md:231–233`: „Milyen feltételezéseken alapul a spec?”). A minőségkapu helyesen tiltja a magától kitöltést (`shared-hu/quality-check-spec.md:34`), ezért minden apróság külön kérdés. Feltevés-szekció és `FT-` azonosító a `status-keys.json`-ban nincs (grep).
- **Elavult mondat:** a `02-write-spec.md:356` (a `03a`-ban `:162`) csak az átvezetést kéri („vezessük át a döntést a `spec.md` megfelelő szekciójába”), a régi, ellentmondó mondat cseréjét nem.
- **Vakfolt:** a `<sec:components_behavior>` szabad szöveg (`02-write-spec.md:184–192`); a benne álló követelmény csak `DoD-NN`-nel követhető a láncon. Az `as-analyzer` maga írja, hogy ezeket a lefedettségi blokk nem látja (`agents-hu/as-analyzer.md:102`). A kapu-script a szakaszt csak létezésre nézi (`analyze-gate-check.py:3332`, `:3343`). **A fixture mintáján** (`tests/states/after-02`, `slugify`) a szakasz ~12 felsorolás-eleme normatív szabály, egyik sem hivatkozik `DoD-NN`-re, miközben a hat DoD-pont tartalmilag mindet fedi — egy „minden felsorolás-elem hivatkozzon” gépi szabály itt ~12 hamis riasztást adna.
- **Egyszerűség:** a `03a` `<sec:risks_and_decisions>` szakasza egy mondatot kér („Hol van választási lehetőség, és melyiket választjuk, miért?”, `03a-write-code-plan.md:482–484`); az elvetett, egyszerűbb alternatívát semmi nem kéri. A `quality-check-plan-code.md:28` az eldöntetlen alternatívát tiltja, nem az indokolatlan bonyolítást.
- **Terminológia:** az `as-analyzer` öt kategóriája között (`as-analyzer.md:86–103`) nincs; az `MK2` (`:122`) az eltérő **értéket** fogja, az eltérő **nevet** nem. (A vázlat óta az ágens neve `as-analyzer`, az A kör `P11`-e szerint.)
- **A spec-ellenőrzés nyoma:** a plannek két bélyege van (`<field:f_gate_code>` a `03a`-ból, `<field:f_gate>` a `03b`-ből, `03a-write-code-plan.md:264–265`); a specnek nincs. A spec lezárásakor két gépi ellenőrzés fut: `analyze-gate-check.py --paths-only` (`shared-hu/path-format.md:25`) és `--temp-only` (`shared-hu/quality-check-spec.md:55`); az eredményük sehol nem marad meg.
- **A ciklus vége:** a `07` `validation-report.md`-je **már tartalmaz** DoD-táblát (azonosító · ✓/✗ · indoklás), a megállapításokat állapottal és a kör döntését (a fixture `after-07` állapotán: 66 sor). A `cycle-status.md` (`cycle-status.py --write`, generált, minden fázis-záró commit része, „kapu sosem olvassa”) a fázisok állapotát és a hátralévő lépéseket mutatja, de a validálás eredményét, a nyitva hagyott tételeket és a merge eredményét nem. Egy helyen, egy oldalon a válasz tehát ma sincs meg, de a nyersanyaga két meglévő fájlban igen.
- **A teszt-fixture kérdés nélküli:** a T3 válaszlapja a `02`-re és a `03a`-ra „Nyitott kérdés nincs” (`tests/answers/02-write-spec.hu.md`, `03a-write-code-plan.hu.md`); az `after-02` állapot `spec-questions.md`-je üres, az `after-03b` `plan-questions.md`-je egyetlen (már javaslattal írt) kérdést tartalmaz. **A vázlat `E2`/`E3` próbája („a kérdések száma a mintán legalább a felére csökken”) a mai fixture-ön nem mérhető.**
- **A quick-flow mérete (7/q):** a telepített `as-quick-flow` ma **442** sor (`--project-lang hu`) és **444** (`en`), mindkét prompt-nyelven (`install-helper.py claude`, 2026-10-12); a korlát 445. **Egy sor tartalék.** A quick-flow interjúja egy mondat („kérdezz addig, amíg minden tiszta”, `skills-hu/quick-flow.md:102`), kérdésfájl nélkül.
- **Becslés** (`cmp-7` 11.): egy közepes funkció 20–40 kérdés-választ kér; a spec-kit 0–11-et, kérdésenként ajánlással.

## 3. Döntések

- **`LSK2-D1` — egységes kérdés-alak, egy közös horgonyban** *(eldöntve, 2026-10-12)*. Egy közös projekt-nyelvi horgony: `lang/<L>/questions.md#questions-struktura` (a mai `questions-tasks.md` általánosítva és átnevezve). Ezt emeli be a `01` (a roadmap `Nyitott kérdések` listájához), a `02`, a `03a` (és vele a `03b`), a `04`, a `08` és a `as-tasks-fixer`; a fázis csak a címsort adja (Spec/Plan/Tasks/Doc-sync kérdések). A közös blokk is átnevezve: `shared-{hu,en}/questions-tasks.md` → `shared-{hu,en}/questions.md`. A régi horgonyok (`#spec-questions-struktura`, `#plan-questions-struktura`, `#tasks-questions-struktura`, `#doc-sync-questions-struktura`, a `01` roadmap-sablonjának kérdés-sora) megszűnnek. Az alak:
  `- [ ] K01 — <teljes kérdő mondat>? — Miért számít: <egy mondat> · (a) … · (b) … · javaslat: (a), mert …`
  fölötte: „Válaszként elég a sorszám és a betű; `ok` = a javaslat, `mind ok` = minden nyitott kérdésre a javaslat.” A szabály a skillekben: a kérdés kérdő mondat, nem téma-címke vagy `DoD-NN`. Mindkét nyelven. *(`1.1`, `3.4`)*
- **`LSK2-D2` — sorrend hatás szerint** *(eldöntve, 2026-10-12, a `Q1`-gyel)*. A nyitott kérdések közül előbb a hatókört, utána a biztonságot, a viselkedést, végül a technikai részletet kérdezi. A `02` tíz kategóriája felfedezési segédlet marad, a sorrend a feltevésre szól.
- **`LSK2-D3` — Feltevések (jóváhagyandó)** *(eldöntve, 2026-10-12, a `Q1`-gyel)*. Új spec-szakasz a `<sec:risks>` előtt: `FT-NN` sorok, mindegyik egy javasolt alapérték, egy mondat indokkal. A felhasználó **egy kérdésben, tételesen** hagyja jóvá vagy veti el őket (`mind ok`, vagy a sorszámok szerint: „FT-02 nem, 60 mp”). Az elvetett vagy meg nem válaszolt feltevés rendes nyitott kérdés lesz a `spec-questions.md`-ben — **a hallgatás nem jóváhagyás**, és semmit nem döntünk a felhasználó helyett: a csoportosítás csak a kérdezés alakja. Új szekció-kulcs a `status-keys.json`-ba. A plan-oldal (`03a`/`03b`) ugyanezt a mintát a `plan-questions.md`-ben követi (egy `Knn` kérdés, benne a technikai alapértékek listája), új plan-szakasz nélkül.
- **`LSK2-D4` — puha plafon** *(eldöntve, 2026-10-12, `Q1`)*. Egy kérdezési körben legfeljebb 5 egyedi kérdés megy (`LSK2-D2` sorrendjében), a többi alacsony hatású pont alapértékkel a Feltevésekbe. Ha egy válasz új, nagy hatású kérdést nyit, jöhet a következő kör. Kemény plafon nincs.
- **`LSK2-D5` — elavult mondat** *(eldöntve, 2026-10-12)*. A válasz bedolgozásakor az érvénytelenné vált mondatot ki kell cserélni, nem mellé írni (`02-write-spec.md:356`, `03a-write-code-plan.md:162`, a `03b` megfelelő szabálya, `03b-write-test-plan.md:178`); fogalom-átnevezésnél az első előfordulásnál egyszeri „(korábban: X)” jelöléssel. A quick-flow-ban az interjú-mondat része (`D11`, 0 sor).
- **`LSK2-D6` — a viselkedés-leírás követelményei DoD-pontot kapnak** *(eldöntve, 2026-10-12, `Q3`)*. A `<sec:components_behavior>` minden követelménye (végpont-viselkedés, hibaág, határeset) mögött áll egy `DoD-NN`, vagy a spec kimondja, miért nincs. **Két őr, gépi ellenőrzés nélkül:** (1) egy pont a `quality-check-spec.md`-ben — a `02` lezárásakor az ágens végigmegy a szakaszon, és a DoD nélküli követelményre DoD-pontot vesz fel vagy kérdez (a felhasználó ebből legfeljebb egy kérdést lát); (2) az `as-analyzer` 5. kategóriájának mai kérdése (`as-analyzer.md:102`) célfázissal (**02**) és súlyossággal kiegészül. A spec szövegébe soronkénti hivatkozás nem kell. *(`3.10`)*
- **`LSK2-D7` — egyszerűség- és döntés-tábla a `03a`-ban** *(eldöntve, 2026-10-12)*. A `<sec:risks_and_decisions>` alatt kötelező tábla: `Döntés | Választott megoldás | Elvetett egyszerűbb alternatíva | Miért nem elég`, egy sor minden olyan `[P-…]`-hoz, amely új réteget, absztrakciót, függőséget vagy a `conventions.md` architektúrájától eltérő hívást vezet be; ha nincs ilyen, egy kimondott „nincs” sor (7/u). **Őrök:** (1) pont a `quality-check-plan-code.md`-ben (a sorok tartalma); (2) **gépi meglét-ellenőrzés** az `analyze-gate-check.py --plan-code-only`-ban (és vele a `--plan-only`-ban és a `05`-ben): a tábla megvan, legalább egy sora van, és ha a `<sec:new_dependencies>` nem „nincs”, akkor nem csak a „nincs” sor áll benne; (3) az `as-analyzer` 4. kategóriája (konvenció-ütközés) a tartalmat ítéli meg. A táblacím és az oszlopnevek új kulcsok a `status-keys.json`-ban. *(`1.12`)*
- **`LSK2-D8` — terminológiai sodródás** *(eldöntve, 2026-10-12)*. Az `as-analyzer` 2. kategóriájában (kétértelműség) új pont: ugyanaz a fogalom két (vagy több) néven a spec, a plan és a tasks között → **`Suggested`**, célfázis az a fázis, ahol a név először eltér (**02** vagy **03**). Nem találat: a projekt-nyelvi szöveg és a kód azonosítójának fordítás-párja (pl. „rendelés” ↔ `Order`), ha a pár következetes. Az `MK2` (eltérő érték) változatlan. Mindkét nyelven. *(`1.13`)*
- **`LSK2-D9` — a spec-ellenőrzés nyoma** *(eldöntve, 2026-10-12)*. A `spec.md` fejlécébe `**<field:f_gate>:** analyze-gate-check --paths-only, --temp-only — PASS (<dátum>)` sor, a plan bélyegének alakjában (a meglévő `f_gate` kulcs); a `02` a felhasználó jóváhagyása után írja, a státusszal és a fázis-záró committal egy lépésben. **Csak nyom:** a `cycle-status.md` megmutatja, belépő kapu nem olvassa (a régi, sor nélküli specekre így nem kell átmeneti szabály).
- **`LSK2-D10` — a ciklus eredménye a `cycle-status.md`-ben** *(eldöntve, 2026-10-12)*. Új fájl és új script helyett a meglévő generált nézet bővül: a `cycle-status.py --write` a `07` (quick-flow-ban az `as-validate-quick-flow`) PASS-a után egy „Eredmény” részt ír a `cycle-status.md`-be — a DoD-pontok a bizonyíték linkjével (a `validation-report.md` DoD-táblájából), a nyitva hagyott tételek („nem javítjuk”, nyitott drift), és „ezt a három fájlt nyisd meg”; a `09` (`09b`) után a merge eredményével. Generált nézet marad, kapu nem olvassa (`Q2`). *(`2.5`)*
- **`LSK2-D11` — a quick-flow (7/o, 7/q)** *(eldöntve, 2026-10-12)*. A telepített `as-quick-flow` mérete nem nő (ma 442/444, korlát 445; a tartalék sor megmarad). **Átkerül:** a kérdés-alak, a puha plafon és a Feltevések (`D1`–`D4`) — a `quick-flow.md:102` interjú-mondatának átírásával, ugyanabban a sorban: egy körben legfeljebb 5 kérdés javaslattal (`ok` = a javaslat), az apróságok javasolt alapértékkel a `spec-plan.md` `Feltevések` része alá, egy kérdésben tételesen jóváhagyva; a jóvá nem hagyott feltevés nyitott kérdés. Kérdésfájl továbbra sincs. A ciklus-eredmény (`D10`) a `cycle-status.py`-ból jön, a skill szövege nem változik érte. **Nem kerül át:** `D6`–`D9` — a nagy flow kapuin és az `as-analyzer`-en múlnak, amelyek itt nem futnak (7/q b); a túltervezés ellen a quick-flow „Tripwire” szabálya őriz.

## 4. Kérdések

- **`Q1` (lezárva, 2026-10-12) — legyen-e kemény plafon a kérdések számára?** *Miről szólt:* a spec-kit legfeljebb 5 kérdést tesz fel, a többit maga dönti el; az ale-spec ma addig kérdez, amíg van nyitott pont. **Válasz:** puha plafon — a felhasználó minden pontot okézhet vagy elvethet, nem döntünk helyette, csak jobban csoportosítjuk (a nagy hatásúak egyenként, javaslattal; az apróságok egy jóváhagyandó csomagban). → `LSK2-D2`, `LSK2-D3`, `LSK2-D4`.
- **`Q2` (lezárva, 2026-10-12) — az összefoglaló a kapuk forrása legyen-e, vagy csak generált nézet?** **Válasz:** csak nézet — a `cycle-status.md` bővül (`LSK2-D10`), amely ma is „rendering, nem forrás; kapu sosem olvassa”.
- **`Q3` (lezárva, 2026-10-12) — milyen mintán mérje a gép a „normatív állítást”?** *Miről szólt:* a DoD nélküli követelmény kiesik a `DoD → [P-…] → task → teszt` láncból; egy gépi szabály („minden felsorolás-elem hivatkozzon”) a fixture spec-jén ~12 hamis riasztást adna, és minden sorra hivatkozást kérne. **Válasz:** gépi ellenőrzés nincs; minőségkapu-pont a `02`-ben és az `as-analyzer` célzott kérdése (`LSK2-D6`).
- **`Q4` (lezárva, 2026-10-12) — hogyan bizonyítjuk a kérdés-alak és a puha plafon működését?** *Miről szólt:* a T3 fixture-je (`slugify`) nem kérdez (a spec 0, a plan 1 kérdést ad), ezért a vázlat „a kérdések száma a felére csökken” próbája rajta nem mérhető. **Válasz:** új T3-eset a `02`-re, szándékosan hiányos bemenettel és egyetlen `mind ok` válaszlappal, szerkezeti gépi próbával (`E2`, `E3`); a számszerű előtte–utána mérés nincs.

## 5. Végrehajtási csomagok

| Csomag | Mit | Döntés |
|---|---|---|
| `P1` | **Közös kérdés-sablon.** `lang/{hu,en}/questions-tasks.md` → `lang/{hu,en}/questions.md#questions-struktura` (új alak, `Miért számít`, `ok`/`mind ok` sor); `shared-{hu,en}/questions-tasks.md` → `shared-{hu,en}/questions.md`. Beemeli: `01` (a roadmap-sablon `Nyitott kérdések` listája), `02`, `03a` (és vele a `03b`), `04`, `08`, `as-tasks-fixer`; a régi horgonyok törölve. A `01`/`02`/`03a`/`03b` iterációs szabálya: kérdő mondat, `ok` = a javaslat, `mind ok`. Az `as-spec-fixer` és az `as-plan-fixer` szerződése: az új `Knn` az új alakban (a `05` `FÁZIS/Knn` továbbítása változatlan). A meta-prompt közös-blokk táblája (`:215`, `:220`) és az `ale-spec-directory-structure.md:116`. | `D1` |
| `P2` | **Sorrend és puha plafon** a `02`, a `03a` és a `03b` kérdés-szabályában: hatókör > biztonság > viselkedés > technikai részlet; körönként ≤ 5 egyedi kérdés, a többi alapértékkel feltevés. | `D2`, `D4` |
| `P3` | **Feltevések.** `status-keys.json`: új szekció-kulcs (`spec_assumptions`: „Feltevések (jóváhagyandó)” / „Assumptions (to approve)”) és a `FT` sor-alak; a spec-sablon (`02-write-spec.md`, a `<sec:risks>` előtt), soronként `- [ ] FT-NN — <alapérték> — <indok>`, jóváhagyáskor `[x]`; a `<sec:risks>` „Milyen feltételezéseken alapul” mondata a Feltevésekre mutat; a `02` státusz-szabálya: `[ ] FT` mellett nincs `<status:ready_for_plan>`; az elvetett feltevés `Knn` kérdés lesz; pont a `quality-check-spec.md`-ben. A plan-oldalon (`03a`/`03b`) a technikai alapértékek egy `Knn` kérdésben, tételesen. | `D3` |
| `P4` | **Elavult mondat:** csere, nem melléírás; átnevezésnél egyszeri „(korábban: X)” — `02`, `03a`, `03b`. | `D5` |
| `P5` | **DoD-lefedés:** pont a `quality-check-spec.md`-ben (a `<sec:components_behavior>` minden követelménye mögött `DoD-NN`, vagy kimondott ok); az `as-analyzer` 5. kategóriájának `:102`-es kérdése célfázissal (**02**) és súlyossággal. | `D6` |
| `P6` | **Döntés-tábla a `03a`-ban:** a tábla a `<sec:risks_and_decisions>` alatt (sablon, `status-keys.json`: a táblacím és az oszlopnevek); pont a `quality-check-plan-code.md`-ben; gépi meglét-ellenőrzés az `analyze-gate-check.py`-ban új check-azonosítóval, a `--plan-code-only` / `--plan-only` / teljes módban, az üzenetei a `status-keys.json` `ui` részében; az `as-analyzer` 4. kategóriája a tartalmát nézi. | `D7` |
| `P7` | **Terminológia** az `as-analyzer` 2. kategóriájában (`Suggested`); **a spec `Kapu:` sora** a spec-sablon fejlécében és a `02` zárásában (a meglévő `f_gate` kulcs). | `D8`, `D9` |
| `P8` | **A ciklus eredménye a `cycle-status.md`-ben:** a `cycle-status.py --write` új „Eredmény” része (DoD → bizonyíték link a `validation-report.md` DoD-táblájából; a nyitva hagyott tételek; „ezt a három fájlt nyisd meg”; a `09`/`09b` után a merge eredménye; a spec `Kapu:` sora), mindkét útra (teljes és quick-flow); az üzenetek és címkék a `status-keys.json`-ban. | `D10`, `D9` |
| `P9` | **Quick-flow:** a `quick-flow.md:102` interjú-mondata átírva (kérdés-alak, ≤ 5 kérdés, Feltevések a `spec-plan.md`-ben, egy tételes jóváhagyás, elavult mondat cseréje), új sor nélkül; a telepített méret mérése mindkét nyelvpáron. | `D11`, `D5` |
| `P10` | **Új T3-eset** (`Q4`): a `Step` egy változat-mezőt kap (az eset-azonosító ma a skill nevéből képződik, `tests/lib/t3.py:163`), egy új `PREPARE` lépés a ciklus bemenetét hiányossá teszi (a `cycle-design-input.md`-be két nyitott viselkedési pont), válaszlap mindkét projekt-nyelven (`tests/answers/02-write-spec-mind-ok.{hu,en}.md`: „mind ok”), ellenőrzések: `f_status` = `ready_for_plan`, nincs `- [ ] K` és `- [ ] FT`, van `FT-` sor, minden `K`-sorban `javaslat:` és `Miért számít`, legfeljebb 5 `K`-sor, a két kapu, commit, tiszta fa. A kiinduló állapotok újragenerálása (`make_states.py --from 02-write-spec`, mindkét nyelven). | `Q4` |
| `P11` | **Dokumentáció** a 9. szakasz szerint, mindkét nyelven. | — |

## 6. Elfogadási próbák

- **`E1`** A `01`, `02`, `03a`/`03b`, `04`, `08` és az `as-tasks-fixer` ugyanazt a `questions.md#questions-struktura` horgonyt emeli be; régi kérdés-horgony nem maradt (`grep -rn "questions-struktura\|questions-tasks" prompts` csak az új nevet adja); a `lang-parity-check.py` (alap és `--strict`) zöld; a telepített `as-write-spec` kérdés-sablonja tartalmazza a `Miért számít` és a `mind ok` szót.
- **`E2`** Az új T3-eset (`P10`) zöld a `claude`-on mind a négy nyelvpáron: a hiányos bemenetre a `spec-questions.md` legfeljebb 5 `K`-sort ad, mindegyikben `Miért számít` és `javaslat:` áll, a spec-ben van Feltevések szakasz `FT-` sorral, és egyetlen `mind ok` válaszlap után a spec `Tervezésre kész`, nyitott `K` és `FT` nélkül.
- **`E3`** Ugyanezen az eseten a felhasználói válaszok száma legfeljebb 2 (egy a kérdésekre, egy a feltevésekre) — a vázlat „felére csökken” mérőszáma helyett (`Q4`).
- **`E4`** Egy `- [ ] FT-01` sorral a spec nem kap `Tervezésre kész` státuszt (a minőségkapu pontja és a `02` státusz-szabálya; kézzel, a T3 eset munkamappáján egy sor visszaállításával ellenőrizve).
- **`E5`** A `quality-check-spec.md` pontja és az `as-analyzer` 5. kategóriája a DoD nélküli követelményt célfázissal (02) nevezi meg (szövegben ellenőrizve, mindkét nyelven).
- **`E6`** Az `analyze-gate-check.py --plan-code-only`: a döntés-tábla nélküli `plan.md` bukik; a „nincs” sorral átmegy; új függőség mellett csak „nincs” sorral bukik (scratch-ciklus, három változat).
- **`E7`** Az `as-analyzer` 2. kategóriájában a terminológiai pont `Suggested` szinttel, a fordítás-pár kivételével, mindkét nyelven.
- **`E8`** A `cycle-status.py --write` a `07` PASS-a után „Eredmény” részt ír (minden DoD-pont mellett ✓/✗ és link a `validation-report.md`-re), a `09` után a merge eredményével; quick-flow ciklusra is (az újragenerált `after-07`, `after-09`, és egy `after-qf` + validálás állapoton mérve).
- **`E9`** A telepített `as-quick-flow` legfeljebb 445 sor mindkét prompt- és projekt-nyelven (ma 442/444; a cél: nem nő).
- **`E10`** A `spec.md` fejlécében a `Kapu:` sor a `02` zárásakor (az újragenerált `after-02` állapoton).
- **`E11`** A `product-text-check.py --check`, a `docs-tree-check.py` és az `improvement-status.py --check` zöld.

### 6.1 Tesztelés

A kör a prompt-szöveget (`01`, `02`, `03a`, `03b`, `04`, `08`, quick-flow), két közös blokkot, a projekt-nyelvi sablonokat, a `status-keys.json`-t, két scriptet (`analyze-gate-check.py`, `cycle-status.py`), két subagentet és a tesztkészletet (`tests/lib/t3*.py`, válaszlapok, kiinduló állapotok) módosítja. **A számolt hatókör** (`run-framework-test.py --auto --dry-run --plan <lista>`, 2026-10-12): **teljes mátrix**, 990 eset, becsült ~33,5 perc — a 24 skillből 24 érintett (a `status-keys.json` minden skillbe kerül), és a közös ág `main`-hez mért diffje az A kör fájljait is tartalmazza; a terv `paths:` mezője önmagában is a teljes mátrixot adná. A kiinduló állapotokat a `02`-től újra kell generálni: a `03a` új gépi ellenőrzése (`D7`) a mai `after-03a` … `after-09` állapotokat elavulttá teszi (`T0/states`), és a spec új fejléc-sora és Feltevések szakasza is a `02`-ben keletkezik. Felmentett skip nincs. A T2/T3 a munka végén, a közös záró futásban fut (a Felhasználó döntése az A körben); csomagonként a T0 és a gyors ellenőrzések.

```framework-test
# új fájlok, a kör hozza létre: lang/{hu,en}/questions.md, shared-{hu,en}/questions.md,
# tests/answers/02-write-spec-mind-ok.{hu,en}.md; a questions-tasks.md négy fájlja a körben törlődik
type: auto
paths:
  - prompts/lang/hu/questions.md
  - prompts/lang/en/questions.md
  - prompts/lang/hu/questions-tasks.md
  - prompts/lang/en/questions-tasks.md
  - prompts/shared-hu/questions.md
  - prompts/shared-en/questions.md
  - prompts/shared-hu/questions-tasks.md
  - prompts/shared-en/questions-tasks.md
  - prompts/lang/hu/01-add-cycles.md
  - prompts/lang/en/01-add-cycles.md
  - prompts/lang/hu/02-write-spec.md
  - prompts/lang/en/02-write-spec.md
  - prompts/lang/hu/03a-write-code-plan.md
  - prompts/lang/en/03a-write-code-plan.md
  - prompts/lang/hu/08-doc-sync.md
  - prompts/lang/en/08-doc-sync.md
  - prompts/lang/status-keys.json
  - prompts/skills-hu/01-add-cycles.md
  - prompts/skills-en/01-add-cycles.md
  - prompts/skills-hu/02-write-spec.md
  - prompts/skills-en/02-write-spec.md
  - prompts/skills-hu/03a-write-code-plan.md
  - prompts/skills-en/03a-write-code-plan.md
  - prompts/skills-hu/03b-write-test-plan.md
  - prompts/skills-en/03b-write-test-plan.md
  - prompts/skills-hu/04-write-tasks.md
  - prompts/skills-en/04-write-tasks.md
  - prompts/skills-hu/08-doc-sync.md
  - prompts/skills-en/08-doc-sync.md
  - prompts/skills-hu/quick-flow.md
  - prompts/skills-en/quick-flow.md
  - prompts/shared-hu/quality-check-spec.md
  - prompts/shared-en/quality-check-spec.md
  - prompts/shared-hu/quality-check-plan-code.md
  - prompts/shared-en/quality-check-plan-code.md
  - prompts/agents-hu/as-analyzer.md
  - prompts/agents-en/as-analyzer.md
  - prompts/agents-hu/as-spec-fixer.md
  - prompts/agents-en/as-spec-fixer.md
  - prompts/agents-hu/as-plan-fixer.md
  - prompts/agents-en/as-plan-fixer.md
  - prompts/agents-hu/as-tasks-fixer.md
  - prompts/agents-en/as-tasks-fixer.md
  - prompts/scripts/analyze-gate-check.py
  - prompts/scripts/cycle-status.py
  - tests/lib/t3cases.py
  - tests/lib/t3core.py
  - tests/lib/t3.py
  - tests/answers/02-write-spec-mind-ok.hu.md
  - tests/answers/02-write-spec-mind-ok.en.md
  - tests/states
  - docs/hu
  - docs/en
  - ale-spec-directory-structure.md
extra: []
skip_exemptions: []
refresh_states:
  - after-02
  - after-03a
  - after-03b
  - after-04
  - after-05
  - after-06
  - after-07
  - after-08
  - after-09
```

## 7. Napló

- 2026-10-11 — vázlat a spec-kit elemzés roadmapjából (B kör).
- 2026-10-12 — validálás (`-validation.md`, szűkített, olcsó kör a Felhasználó kérésére): 2 lelet, mindkettő javítva (a doksi-tábla két „nem érintett” sora; az új fájlok jelölése a teszttervben) → `Végrehajtásra kész`.
- 2026-10-12 — `Vázlat` → `Specifikáció alatt`; a 2. szakasz újramérve a `8c2cf16`-on (új leletek: a `03b` sablon nélküli, a `01` kérdései a roadmapban, a fixture nem kérdez, a `validation-report.md` már hordoz DoD-táblát, a quick-flow tartaléka 1 sor, a DoD-hivatkozás gépi szabálya zajos). A `D1`–`D11` és a `Q1`–`Q4` a Felhasználóval egyenként lezárva; a `D10` a vázlat új fájlja helyett a `cycle-status.md` bővítése; a `D11` új döntés (quick-flow).
- 2026-10-12 — `P1` kész: `lang/{hu,en}/questions.md#questions-struktura` (az új alak, `ok` / `mind ok` — angolul `all ok`), `shared-{hu,en}/questions.md` két horgonnyal (`#questions-form`: a kérdés alakja, `#tasks-questions`: a `tasks-questions.md` rendje). Mérve: a nyelvi blokk nem emelhet be INCLUDE-ot (a paritás-kapu 8.5-ös szabálya), ezért a fázis címsora saját kis horgonyba került (`#spec-questions-cim`, `#plan-questions-cim`, `#tasks-questions-cim` a `lang/04-write-tasks.md`-ben, `#doc-sync-questions-cim`), a roadmap-sablon pedig a `Nyitott kérdések` címsor után kettévált (`#roadmap-struktura` + `#roadmap-struktura-folytatas`), közöttük a skill emeli be a közös listát. A három dokumentum-fixer a `#questions-form`-ot közvetlenül emeli be (nem a `fix-mode-*`-on át, mert azt a fázis-skill is beemeli). Próbák: paritás (alap, `--strict`), doksi-fa, termék-szöveg zöld; a telepített `as-02-write-spec` és `as-01-add-cycles` sablonja ellenőrizve; T0: a referencia-jegyzék szándékolt eltérése (9 fájl: a három fixer, `01`, `02`, `03a`, `03b`, `04`, `08`) → `--level 0 --accept`, utána 144/144 zöld; a quick-flow 442/444 (nem érintett).
- 2026-10-12 — `P2` kész: `shared-{hu,en}/questions.md#questions-round` (hatás szerinti sorrend, egy körben legfeljebb 5 kérdés, a többi alacsony hatású pont feltevésként, kemény plafon nincs); beemeli a `02`, a `03a` és a `03b` (a `03b`-ben az E2E teszt-stratégia a kör első kérdése marad); az „egyet tegyél fel” mondatok mindhárom fázisban (iteráció, megállási szabályok, döntési pont, újraindítás) a kérdezési körre írva; a `02` tíz kategóriája mellé: a sorrendet a kör szabálya adja. Doksi: `cycle-artifacts.md` 12. (a kör szabálya). Próbák: paritás (alap, `--strict`), doksi-fa, termék-szöveg zöld; T0: a jegyzék szándékolt eltérése (3 fájl: `02`, `03a`, `03b`) → `--accept`, 144/144 zöld.
- 2026-10-12 — `P3` kész: `status-keys.json` `spec_assumptions` („Feltevések (jóváhagyandó)” / „Assumptions (to approve)”); a spec-sablonban a `<sec:risks>` előtt a szakasz `- [ ] FT-NN — <alapérték> — <indok>` sorral, a `<sec:risks>` feltételezés-mondata a szakaszra mutat; a `02` státusz-szabálya (`- [ ] FT` mellett `<status:open_questions>`, nincs `<status:ready_for_plan>`) és új 1/b iterációs pontja (egy tételes jóváhagyás; az elvetett és a meg nem válaszolt sorból `Knn`, a sor `[x] … → elvetve: Knn`); a `fix-mode-spec.md` státusz-szabálya ugyanígy; pont a `quality-check-spec.md` `#qc-spec-checks` részében (a fixer is látja), a hibaág-pontja feltevést is enged. A plan-oldal a `shared/questions.md#plan-assumptions` horgonyban (egy `Knn`, a tételek számozva), a `03a` és a `03b` emeli be. A FT sor-alak a sablonban él, külön kulcs nem kellett (az `FT` előtag nyelvfüggetlen). Doksi: `cycle-artifacts.md` 10. (`spec.md`, `spec-questions.md` sora) és 12. (a feltevések), `full-flow.md` 4.7 (`02`, `03a`), a meta-prompt `02` sora. Próbák: paritás, doksi-fa, termék-szöveg zöld; T0: a jegyzék szándékolt eltérése (5 fájl: `02`, `03a`, `03b`, `as-spec-fixer`, `lang-keys.json`) → `--accept`, 144/144; a kiinduló állapotok kapui zöldek (a szakasz nem kötelező a kapuban).
- 2026-10-12 — `P4` kész: a `02` (2. iterációs pont), a `03a` (Tisztázás) és a `03b` (Munkafolyamat) válasz-bedolgozó mondata: az érvénytelenné vált mondat cseréje, nem melléírás; átnevezésnél egyszeri „(korábban: X)”. Doksi: `cycle-artifacts.md` 12. Próbák: paritás, doksi-fa, termék-szöveg zöld; T0: a jegyzék szándékolt eltérése (3 fájl) → `--accept`.
- 2026-10-12 — `P5` kész: pont a `quality-check-spec.md` `#qc-spec-checks` részében (a `<sec:components_behavior>` minden követelménye mögött tartalmilag fedő `DoD-NN`, vagy kimondott ok; a hiányzókra DoD-pont, ha nem dönthető el, egy közös kérdés); az `as-analyzer` 5. kategóriájának „`DoD-NN`-en túli követelmények” pontja célfázissal (**02**) és súlyossággal (`Suggested`, ha task fedi; `MK1` / `Must fix`, ha az sem). Gépi ellenőrzés nincs (`Q3`). Doksi: `skills-and-agents.md` `as-analyzer` sora. Próbák: paritás, doksi-fa, termék-szöveg zöld; T0: a jegyzék szándékolt eltérése (3 fájl: `02`, `as-analyzer`, `as-spec-fixer`) → `--accept`.
- 2026-10-12 — `P6` kész: a `03a` sablonjában a `<sec:risks_and_decisions>` alatt a `### <sec:decision_table>` tábla (új kulcsok: `decision_table`, `f_dt_decision`, `f_dt_choice`, `f_dt_simpler`, `f_dt_why_not`, `dt_none`, `no_new_dependency`; az `<sec:new_dependencies>` sablon-mondata tokenként); pont a `quality-check-plan-code.md`-ben; az `analyze-gate-check.py` `check_decision_table`: `DT1` (a tábla megvan, a fejléce a négy oszlop, van sora) és `DT2` (új függőség mellett nem csak a „nincs” sor), minden plan-módban (`--plan-code-only`, `--plan-only`, teljes), az üzenetek a `ui` részben (`ag_dt_*`); az `as-analyzer` 4. kategóriája a tábla tartalmát nézi (`Suggested`, célfázis 03). **Eltérés a listától:** a „nincs” sor értéke `nincs ilyen döntés` / `no such decision` lett, mert a puszta `nincs` kulcsértéket a paritás-kapu (11.5) minden lang-blokk köznyelvi „nincs” szavában keresi; és a `DT1`/`DT2` az `AT1` átmenetét kapta (csak `Piszkozat` / `Nyitott kérdések vannak` tervnél blokkol, a jóváhagyottnál figyelmeztet) — így a meglévő `after-03a`…`after-09` állapotok a kapun nem bukanak (a `T0/states` zöld), egy futó ciklus nem akad el a keret frissítése miatt. `E6` (scratch, az `after-03a` terve `Piszkozat`-ra állítva): tábla nélkül `exit 1` (`DT1`); `nincs ilyen döntés` sorral `exit 0`; új függőséggel és csak azzal a sorral `exit 1` (`DT2`); valódi sorral `exit 0`. Doksi: `quality-gates.md` 20. (új bekezdés), `cycle-artifacts.md` 10. (`plan.md`), a meta-prompt `03a` sora. Próbák: paritás, doksi-fa, termék-szöveg zöld; T0: a jegyzék szándékolt eltérése (5 fájl) → `--accept`, a script-üzenet kapu zöld.
- 2026-10-12 — `P7` kész: az `as-analyzer` 2. kategóriájában a terminológiai sodródás (`Suggested`, célfázis az első eltérés fázisa, 02 vagy 03; a következetes fordítás-pár nem találat; az eltérő érték továbbra is `MK2`); a spec-sablon fejlécében a `**<field:f_gate>:**` sor (a meglévő kulcs), a `02` 6. iterációs pontja a jóváhagyás után írja, csak ha a `--paths-only` és a `--temp-only` is `0`-t adott, a státusszal és a fázis-záró committal egy lépésben. Kapu nem olvassa (`E10` a `P10` újragenerált `after-02` állapotán). Doksi: `cycle-artifacts.md` 10. (`spec.md`), `skills-and-agents.md` `as-analyzer` sora, a meta-prompt `02` sora. Próbák: paritás, doksi-fa, termék-szöveg zöld; T0: a jegyzék szándékolt eltérése (2 fájl) → `--accept`.
- 2026-10-12 — `P8` kész: a `cycle-status.py` `cycle_result`: a validálás utolsó lezárt körének PASS-a után (nyitott `Must fix` nélkül) a fejléc alatt „Eredmény” rész — validálás (link, kör), a spec `Kapu:` sora (teljes flow), a merge eredménye (a roadmap-lezárás vagy a beolvasztott ciklus-ág; PR-es úton a `pr-validate` köre), a DoD-tábla (azonosító · ✓/✗ · indoklás + a `validation-report.md` linkje), a nyitva hagyott tételek (`nem javítjuk` megállapítások, függő drift), és a három megnyitandó fájl (spec / `spec-plan.md`, a riport, a kör kódreview-ja). Mindkét úton; a quick-flow skill szövege nem változott (a `09`/`09b` `--write`-ja és az `/as-cycle-status` adja). Kulcsok a `ui` részben (`cs_result*`); a „nincs” érték `nincs nyitva hagyott tétel` lett (a paritás-kapu 11.5). `E8` mérve: az `after-07` (Eredmény merge nélkül), az `after-09` (`Merge: ✓`) és az `after-qf` + a `after-07` riportjából másolt validálás (quick-flow, `spec-plan.md`) scratch-másolatán. Doksi: `cycle-artifacts.md` 13., `full-flow.md` 4.7 (`09`), `skills-and-agents.md` `/as-cycle-status`, a meta-prompt `as-cycle-status` leírása. Próbák: paritás, doksi-fa, termék-szöveg zöld; T0: a jegyzék szándékolt eltérése (2 fájl) → `--accept`.
- 2026-10-12 — `P9` kész: a `quick-flow.md` interjú-mondata (2. lépés) ugyanabban a sorban: körönként legfeljebb 5 teljes kérdő mondat hatás szerinti sorrendben, opciókkal és javaslattal (`ok`, `mind ok`), az apróságok javasolt alapértékkel a `spec-plan.md` `## <sec:spec_assumptions>` része alá (`- [ ] FT-NN`), egy tételes jóváhagyás, a jóvá nem hagyott feltevés nyitott kérdés, az elavult mondat cseréje. Kérdésfájl és új sablon-sor nincs. `E9`: a telepített `as-quick-flow` 442 / 444 / 442 / 444 sor (hu-hu, hu-en, en-hu, en-en) — nem nőtt. Doksi: `lightweight-flow.md` (a bevezető, a diagram ② csomópontja, a példa ② lépése). Próbák: paritás, doksi-fa, termék-szöveg zöld; T0: a jegyzék szándékolt eltérése (1 fájl) → `--accept`.
- 2026-10-12 — `P10` kódja kész, a kiinduló állapotok újragenerálása **nyitva**: a `Step` `variant` mezőt kapott (az eset neve `<skill>.<változat>`, mert a `plan.py` `T3:` mintája a `+`-t nem engedi; a `steps_by_skill` a változatok nélküli alap-eseteket adja, a lánc és a teljesség ezt nézi, a T3-esetek a `steps_by_case`-ből jönnek); új `PREPARE` lépés (`incomplete_input`: a `cycle-design-input.md` két nyitott viselkedési ponttal, commitolva); új ellenőrzés-fajta (`count`, alsó és felső korlát); az új eset `T3/02-write-spec.mind-ok/…` (`after-01`-ből, `02-write-spec-mind-ok.{hu,en}.md` válaszlappal: `mind ok` / `all ok`): `Tervezésre kész`, 1–5 kérdés-sor, nyitott `K` nincs, minden kérdés-sorban `javaslat:` és `Miért számít`, van `Feltevések` szakasz `FT-` sorral, nyitott `FT` nincs, a két kapu, commit, tiszta fa. A lánc `02` lépése a spec `Kapu:` sorát is méri (`E10`). Közben javítva (a `P1` sablonja): a lezárt kérdés-sor a teljes kérdést megtartja, a döntés a végére kerül — különben a lezáráskor a javaslat elveszne, és az `E2` „minden sorban javaslat” próbája nem állna meg (`lang/{hu,en}/questions.md`, `shared/questions.md#questions-form`, `cycle-artifacts.md` 12.). **A kiinduló állapotok újragenerálása** (`make_states.py --from 02-write-spec`, mindkét nyelven) valódi LLM-futás, ezért a Felhasználó döntése (2026-10-12: T2/T3 és a teljes futás a munka végén) szerint a záró közös futás elé kerül; addig a `T0/states/after-02/{hu,en}` jogosan piros (az állapotban nincs `Kapu:` sor). Az `E2`, `E3`, `E4`, `E10` mérése ezzel együtt. A `--auto --dry-run` hatóköre most 998 eset (a 990 + az új eset nyolc sora), becsült ~50 perc. T0: a jegyzék szándékolt eltérése → `--accept`; a többi T0 zöld.
- 2026-10-12 — `P11` kész: a 9. szakasz sorai a csomagjaikban átvezetve (`cycle-artifacts.md` 10./12./13., `full-flow.md` 4.7 — itt a `03b` sora is —, `lightweight-flow.md`, `quality-gates.md` 20., `skills-and-agents.md`, `ale-spec-directory-structure.md`, a meta-prompt); a meta-prompt „A promptok aktuális állapota” szakaszába a kör bekezdése. A „nem érintett” sorok mérése áll (a `process-diagram`, `quick-start`, `self-healing-loops`, `conventions`, `centralized-ci`, a nyitólapok és a `framework-development.md` 6.7/6.8 — az utóbbinál a `Step` `variant` mezőjét a `t3core.py` írja le). Elfogadási próbák most: `E1` (régi horgony nincs; a 20 beemelő fájl; a telepített `as-02-write-spec`-ben `Miért számít` ×4, `mind ok` ×5), `E5`, `E6` (`P6`), `E7`, `E8` (`P8`), `E9` (`P9`), `E11` zöld. **Nyitva:** `E2`, `E3`, `E4`, `E10` és a kör tesztje — a kiinduló állapotok újragenerálásával (`make_states.py --from 02-write-spec`, mindkét nyelven) a munka végi közös futásban; addig a `T0/states/after-02/{hu,en}` piros (elavult állapot), a többi T0 zöld. A kör `Végrehajtás alatt` marad.
- 2026-10-12 — `Végrehajtás alatt` → `Végrehajtás kész` a Felhasználó döntésére: a kör a tesztek nélkül zárul, a kiinduló állapotok újragenerálása (`make_states.py --from 02-write-spec`, hu + en), az `E2`, `E3`, `E4`, `E10` és a kör `--auto --plan` futása a négy kör végén, egyben fut. Addig a `T0/states/after-02/{hu,en}` piros (elavult állapot).
- 2026-10-13 — **`main`-be olvasztva** a `speckit-adoption` ággal, a négy körrel együtt, a Felhasználó kifejezett döntésére **a `can-merge` kapu megkerülésével**: a kör nyitott tesztsorai (élő T2/T3, a teljes `--auto --plan` futás) nem futottak le, mert a Felhasználó token-kerete (főleg a többi platformon) nem engedte. Ami lefutott: T0 + T1 + T1′ teljesen, minden platformon (`tests/results/20261013T071536Z-dev`, 507 pass), és egy célzott T3-futás `claude`-on, hu-hu (`tests/results/20261012T223548Z-dev`, 19 eset; a két piros hibája javítva, a `08` a fiók-keret miatt kimaradt). A nyitott tesztsorok nyitva maradnak; a lefedetlen rész: az en és a vegyes nyelvpárok élő esetei, a többi platform T2/T3-ja, a kiinduló állapotok újragenerálása.

## 8. Végrehajtási utasítás

Sorrend: `P1` → `P2` → `P3` → `P4` → `P5` → `P6` → `P7` → `P8` → `P9` → `P10` → `P11`. Csomagonként commit (`feat|fix|docs: list-speckit-02 Pk — …`), mindkét nyelvi fán egyszerre; minden commit előtt a `framework-development.md` 1. szakaszának kötelező ellenőrzései (`lang-parity-check.py` alap és `--strict`, `docs-tree-check.py`, `product-text-check.py --check`, a quick-flow mérete, `improvement-status.py --check`) és a T0. Új szekció- vagy mezőnév előbb a `status-keys.json`-ba, csak utána tokenként a promptba. A `P9` után, és minden olyan csomag után, amely a quick-flow-ba beemelt blokkot érint, a telepített `as-quick-flow` mérete; ha 445 fölé menne, megáll. A `P10` kiinduló állapotai valódi keret-futással készülnek (`make_states.py --from 02-write-spec`, mindkét nyelven), a T2/T3 a munka végi közös futásban. Megállás: ha egy csomag döntést kíván, amely a 3. szakaszból nem következik.

## 9. Dokumentáció

Grep-méréssel (2026-10-12): `spec-questions`, `plan-questions`, `questions-tasks`, `cycle-status`, Feltevés/assumption, interjú/interview, `Kockázatok és döntési`, terminológia, `Kapu:`/`Gate:` a `docs/{hu,en}`, a nyitólapok, az `ale-spec-directory-structure.md`, a `framework-development.md` és a meta-prompt fájljaiban.

| Oldal | Szakasz | Változás | Döntés |
|---|---|---|---|
| `docs/{hu,en}/cycle-artifacts.md` | 10. tábla: `spec.md` (`:11`), `plan.md` (`:13`) sora | a spec Feltevések szakasza és `Kapu:` sora; a plan döntés-táblája | `D3`, `D7`, `D9` |
| `docs/{hu,en}/cycle-artifacts.md` | 12. Kérdéskezelés (`:225–265`) | az új kérdés-sablon (`Miért számít`, opciók, javaslat), `ok` / `mind ok`, a sorrend és a puha plafon, a Feltevések jóváhagyása, az elavult mondat cseréje | `D1`–`D5` |
| `docs/{hu,en}/cycle-artifacts.md` | 13. (`:271`, a ciklus állapota) | a `cycle-status.md` „Eredmény” része | `D10` |
| `docs/{hu,en}/full-flow.md` | 4.7 példa: `02` (`:234`), `03a`/`03b` (`:239–245`), `09` (`:282`) | „kérdések egyenként” → legfeljebb öt kérdés javaslattal + a feltevések egy jóváhagyásban; a `cycle-status.md` eredménye | `D1`–`D4`, `D10` |
| `docs/{hu,en}/lightweight-flow.md` | `:9`, a diagram `:24`, a példa `:114` | az interjú: kérdések javaslattal, ≤ 5, Feltevések a `spec-plan.md`-ben | `D11` |
| `docs/{hu,en}/quality-gates.md` | 20. A terv kapui (`:146–`) | a döntés-tábla gépi meglét-ellenőrzése (az új check-azonosítóval) | `D7` |
| `docs/{hu,en}/skills-and-agents.md` | `as-analyzer` sora (`:46`); `/as-cycle-status` sora (`:31`) | a terminológiai pont; a DoD nélküli követelmény célfázissal; az „Eredmény” rész | `D6`, `D8`, `D10` |
| `ale-spec-directory-structure.md` | a közös blokkok táblája (`:116`); a ciklus fájljai (`:303–305`, `:357`) | `questions-tasks.md` → `questions.md`, a beemelők listája; a kérdésfájlok leírása | `D1` |
| `improvements/meta-improve-prompts.md` | a közös blokkok táblája (`:215`, `:220`); a `02`/`03a` sora a prompt-fájlok táblájában; az `as-cycle-status` leírása (`:23`) | az új blokk-név és a beemelők; a Feltevések, a döntés-tábla, a spec `Kapu:` sora; az „Eredmény” rész | `D1`, `D3`, `D7`, `D9`, `D10` |
| `docs/{hu,en}/process-diagram.md` | `:32`, `:38` | nem érintett — a „Vannak még kérdések?” döntés igaz marad (mérve) | — |
| `docs/{hu,en}/quick-start.md` | `:21–22` | nem érintett — a fájlnevek nem változnak (mérve) | — |
| `docs/{hu,en}/self-healing-loops.md` | `:81` (a fixer kérdése) | nem érintett — a fixer továbbra sem kérdez közvetlenül; az alak a 12. szakaszban (mérve) | — |
| `docs/{hu,en}/conventions.md` | `:130` (`még nincs kitalálva` sor) | nem érintett — az `as-cycle-status` fejlécének emlékeztetője nem változik (mérve) | — |
| `docs/{hu,en}/centralized-ci.md` | `:132` (`CE7/b`) | nem érintett — a `cycle-status.md` commitja a PR-körben változatlan; az „Eredmény” rész a generált fájl tartalma (mérve) | — |
| `README.md`, `README-HU.md` | — | nem érintett (mérve: nincs kérdés-alak, összefoglaló vagy analyzer-kategória) | — |
| `improvements/framework-development.md` | 6.7, 6.8 | nem érintett — az új T3-eset a meglévő `Step`/`PREPARE` mintát követi; a változat-mezőt a `t3core.py` docstringje írja le (mérve) | — |
