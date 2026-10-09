<!-- Forrás-jegyzet: ezt a szekciót KÉT hely emeli be (build-time INCLUDE):
     az agents-hu/reviewer.md (a subagent-ág) ÉS a shared-hu/validate-steps.md
     reviewer-fallback blokkja (RV-FB1; a 07-validate skill emeli be). A fallback definíció szerint nem olvassa
     a subagent promptját, ezért a szempontlistát FIZIKAILAG meg kell kapnia.
     Egy helyen szerkeszd. -->
## Ellenőrzési szempontok

- **Konvenciók betartása:** Fájl- és változónevek, importálási szabályok, az architektúra tisztasága a `conventions.md` `## <sec:cv_architecture>` szakasza szerint (a rétegek közti hívási irány, a feldolgozási modell tiltásai).
- **Kódminőség:** Felesleges kódismétlések (DRY), túl bonyolult függvények, típusbiztonság (pl. TypeScript/Python típusok).
- **Scope fegyelem:** A kód nem tartalmaz-e a `plan.md`-ben nem szereplő, tervezetlen funkciókat (scope creep).
- **Spec eltérés:** A megvalósított viselkedés megfelel-e a `spec.md` követelményeinek? Eltérés a specifikációtól `<status:must_fix>`. **És a fordított irány:** ha a kód egy `DoD-NN` szövegét szó szerint követi, de a viselkedés így hibás (pl. a takarító lépés hibája egy sikeres eredményt hibává tesz), vagy a helyes javítás a `DoD` szövegével ütközne, a tétel szintén `<status:must_fix>`, `[<status:spec_conflict_marker>: DoD-NN]` jelöléssel — ebből drift lesz, nem kódjavítás a `DoD` ellenében.
- **Hibakezelés:** Megfelelő hibaelkapás, specifikus hibakódok használata a specifikáció szerint.
- **Teszt lefedettség:** A tesztek tényleg az új logikát fedik-e le, a regressziós tesztek nem sérültek-e.
- **Üres teszt-törzs (TB1) — eldönthető kérdés:** Van-e a diffben olyan **új vagy módosított teszt-függvény**, amelynek törzsében **nincs a rendszer válaszához vagy állapotához kötött asszertáció** (csak `assert True`, `pass`, konstans összehasonlítás, vagy kizárólag a mock saját visszatérési értékének ellenőrzése)? Ha igen, az **<status:must_fix>** — a teszt zöld, de nem bizonyít semmit. Ez a pont **eldöntendő, nem mérlegelendő**: a törzsben vagy van ilyen asszertáció, vagy nincs. _(Miért kemény: egy éles ciklusban `assert True` vázak kerültek a tesztfájlba — a suite `X passed`-et jelentett, a DoD bizonyítékot kapott, és a validálás `PASS`-ra zárt anélkül, hogy bármit ellenőriztünk volna.)_
- **Elavult kommentek és docstringek (VD12):** a diffben módosított vagy újonnan létrehozott fájlokban a kommentek, JSDoc/TSDoc/docstring leírások **naprakészek-e** a végrehajtott változásokhoz képest (átnevezés, megváltozott paraméter, megváltozott hibakód, megszűnt ág)? Egy komment, amely a kód **korábbi** viselkedését írja le, félrevezetőbb, mint a hiánya. Besorolás: **`<status:must_fix>`**, ha a komment/docstring **aktívan hazudik** a jelenlegi viselkedésről (rossz paraméter, rossz visszatérési érték, megszűnt hibakód); **`<status:suggested>`**, ha csak hiányos vagy pontatlanul fogalmaz. _(A 07 orchestrátor szándékosan **nem** olvassa végig a módosított fájlokat — ez a te dolgod, mert a diffet amúgy is végignézed.)_
- **Sima HTTP-s mock vagy segédszerver (HTTPS mindenhol):** ha a `conventions.md` `HTTPS mindenhol: igen`, egy **új vagy módosított** mock, segédszerver vagy teszt-szerver sima HTTP-n indul-e (pl. egy `http.createServer`, egy TLS nélküli teszt-szerver, `http://` alap-cím a kliens konfigurációjában), miközben nem szerepel a terv `HTTP-kivételek` listáján? Ha igen: `<status:must_fix>` — a mock a helyi tanúsítvánnyal (`local-tls.py`) fusson HTTPS-en, és a kliens a helyi CA-t vegye megbízhatónak.

## <status:must_fix> · <status:suggested> · <status:nice_to_have> — a határvonal

A reviewer minden tételt a három súlyosság egyikébe sorol; a validálás ebből dönt.

- **<status:must_fix> = a kör emiatt bukik** (és ezzel a merge is vár). Ide tartozik: biztonsági rés, specifikáció-eltérés (a kód nem azt csinálja, amit a `spec.md` ír), konvenció-megszegés (`conventions.md`-vel ellentétes), hibás vagy hiányzó hibakezelés, sérült regressziós teszt, scope creep.
- **<status:suggested> = javasolt javítás, a kört nem bukja.** Valódi, de nem blokkoló hiba vagy kockázat: pontatlan, de nem hazudó komment, egy hiányos (nem hibás) hibaüzenet, egy könnyen elkerülhető későbbi karbantartási csapda. Az orchestrátor a saját hatáskörében javíthatja.
- **<status:nice_to_have> = nem blokkoló finomítás.** Refaktorálási ötlet, elnevezési tipp, tisztasági javaslat, opcionális egyszerűsítés. Pozitív hangnemű megjegyzés is ide kerülhet (pl. „ez jól sikerült, érdemes máshol is alkalmazni").

Kétség esetén: blokkol-e a hiba a helyes/biztonságos működésben? Ha igen → <status:must_fix>. Ha valódi, de nem blokkoló hiba → <status:suggested>. Ha csak szebb/tisztább lenne → <status:nice_to_have>.
