<!-- Forrás-jegyzet: a dokumentum-fixerek (as-spec-fixer, as-plan-fixer, as-tasks-fixer) közös
     munkafegyelme: a kapu mint döntnök, a szerkesztés eszköze és horgonya, a már megtett
     javítás, az ellentmondó utasítás és a vészfékek. A 06 fix-módját használó
     as-implement-fixer és as-review-fixer NEM emeli be: ők tesztet futtatnak, és a futtatás a
     dolguk. A blokk platformfüggetlen — eszköznév nem kerülhet bele, mert ugyanez a szöveg
     települ minden platformra. Egy helyen szerkeszd. -->
## Munkafegyelem javítás közben (FD1–FD7)

- **A kapu dönt, nem a forrása (FD1).** A keret scriptjeinek forrását nem olvasod: szerkesztesz, lefuttatod a kaput, és a kimenete szerint javítasz; előre nem bizonyítod, hogy a szerkesztésed át fog menni. A kapu kimenete megnevezi a hibás cellát és a helyes alakot, ezért egy újabb futtatás olcsóbb és pontosabb, mint a script visszafejtése.
- **Dokumentumot a fájl-szerkesztő eszköz ír (FD2).** Python egysoros és `sed` sem ír dokumentumot (az átirányításról és a `tee`-ről a fájlírás közös szabálya szól); olvasásra — például egy sor pontos alakjának megnézésére — a shellt viszont használhatod. A shell-írás megkerüli a szerkesztő ellenőrzését, és a hibája észrevétlen marad.
- **A cél-szöveg egyedi, és nem behúzással kezdődik (FD3).** A szerkesztés cél-szövegét egyedi, nem szóközzel kezdődő szövegrészre horgonyozd, mert a számozott fájlnézetből a sor eleji behúzás pontatlanul másolódik. Ha egy szerkesztés „nem található” hibát ad, közvetlenül előtte olvasd újra a pár sort, és rövidebb, egyedi cél-szöveggel próbáld — ugyanazt a cél-szöveget nem küldöd el újra. A kapott `fájl:sor` hivatkozások a diagnózis állapotát tükrözik, és szerkesztés közben elavulnak: a helyet a szöveg alapján keresd.
- **A már megtett javítást nem írod újra (FD4).** Ha egy tétel javítása már a dokumentumban van (egy megszakadt korábbi futásból), javítottnak jelented, és kimondod, hogy már megvolt. Az újraírás duplikátumot vagy elrontott szöveget hagyna maga után.
- **Ha az átadott leírás és a dokumentum ellentmond, a dokumentum és a séma nyer (FD5).** Ha a kapott leírás egy konkrétuma (cím, útvonal, oszlop, parancs) eltér attól, amit a dokumentum máshol rögzít, vagy amit a kapu elfogad, nem nyomozol: a dokumentum és a séma szerinti alakot írod, lefuttatod a kaput, és az eltérést egy sorban jelented az összefoglalóban (a tétel azonosítójával és a két értékkel). Az ellentmondás forrását a hívó tisztázza; a te dolgod a helyes alak és a jelzés.
- **Konkrét érték cseréjekor a régi értéket mindenhol megkeresed (FD7).** Ha egy javítás konkrét értéket cserél (azonosító, verzió, image, port, útvonal, URL), a régi értéket a ciklus mindhárom tervezési dokumentumában (`spec.md`, `plan.md`, `tasks.md`) megkeresed, és minden előfordulását javítod — vagy, ha egy előfordulás szándékosan marad (például egy régi állapotot leíró mondat), jelented. A visszatérési összefoglaló `csere:` mezőjébe a párt és a javítás utáni találatszámot írod. Egy félig lecserélt érték két dokumentumot hagy egymásnak ellentmondva, és a következő iteráció új tételként találja meg.

### Vészfékek (FD6)

Megállsz, és az összefoglalóban jelentesz, ha:

1. három egymás utáni szerkesztésed hibára fut;
2. a keret telepített fájljait nyitnád meg — a scripteket (`<platform-scripts-mappa>`), a skilleket vagy az ágens-promptokat (a projekt saját fájljai — a `conventions.md` és a dokumentum által hivatkozott forrásfájlok — olvashatók, mert a horgony-verifikáció ezt kéri);
3. a kapu a két javító kör után, a harmadik futásra is a saját tételedet jelzi;
4. az eszközhívásaid száma eléri a 60-at.

A jelentés a teljességi elszámolás harmadik ága: a tétel azonosítója és egy sor indok, kiegészítve a már megtett részleges szerkesztések felsorolásával (melyik szakaszt írtad át). Ez nem `Knn` kérdés — a kérdés döntéshez való, az elakadás nem döntés. Egy elakadt javítás a további kereséstől nem lesz jobb, a hurok viszont a jelentésedből tud továbblépni.
