<!--
  Az `external-review-create` PROJEKT-NYELVI blokkjai.
  Ezt a fájlt a telepítő build-time emeli be az INCLUDE markerek helyére, a
  választott PROJEKT-nyelv (`PROJECT_LANG`) szerint; a marker alakja
  `lang/external-review-create.md#<horgony>`.
  A PR leírása a reviewernek szól (a projekt nyelvén); a „szerző ne olvassza be” mondata
  kötelező — a keret elfogadás-szabálya a szerzőn kívüli beolvasztót vagy jóváhagyót kér.
  Az ANCHOR sorok NEM részei a beemelt szövegnek, csak határolók.
  FIGYELEM: ebbe a vezető jegyzetbe ne kerüljön komment-lezáró szekvencia.
-->

<!-- ANCHOR:pr-cim -->
A PR címe: `cycle-NN: <spec | terv> review (<02 | 03a | 03b>)`.
<!-- ANCHOR:pr-leiras -->
## Külső review — <spec | kód-terv | teszt-terv>, cycle-NN

Ez a PR a(z) `<spec.md | plan.md>` **piszkozatát** küldi átnézésre, mielőtt a fázis lezárul. A PR célja a ciklus ága (`<a ciklus ága>`), a review-ág (`<a review-ág>`) a piszkozatot hordozza.

**Mit nézz:** <spec: az üzleti viselkedés, az elfogadási feltételek (`DoD-NN`) és a teszt-specifikáció | kód-terv: a tervezett módosítások, az érintett komponensek, a kockázatok és a döntések | teszt-terv: a teszt-forgatókönyvek, a teszt-adatlapok és a gépi futtatási tábla>.

**Hogyan jelezz:** kommentben vagy review-ban (változtatást kérő review, sor szintű megjegyzés). A szerző a kommentekből kivonatot készít, a módosítandókat eldönti, és a javítást erre az ágra pusholja — utána újranézed.

**Hogyan fogadd el:** hagyd jóvá, és olvaszd be a PR-t a ciklus ágára. **A szerző ne olvassza be a saját review-PR-jét:** az elfogadás attól érvényes, hogy a szerzőn kívül valaki beolvasztja vagy jóváhagyja — addig a fázis nem zár.

Ha a piszkozat így nem fogadható el, zárd le a PR-t beolvasztás nélkül, és írd meg az okát egy kommentben.
<!-- ANCHOR:zaro-uzenet -->
*„A külső review megnyitva: <a PR / MR URL-je> (#<N>), a review-ág `<a review-ág>` → a ciklus ága `<a ciklus ága>`. A kivonat-fájl: `specs/<a ciklus mappája>/external-review/pr-<N>-<spec | plan>.md` (Várakozik), commit: `<sha>`. **A fázis addig nem zár, amíg a PR-t valaki más el nem fogadta** (jóváhagyja és beolvasztja a ciklus ágára) — a saját review-PR-edet ne olvaszd be.*

*A további teendők:*
- *a reviewernek: a PR linkje fent — a leírása elmondja, mit nézzen és hogyan fogadja el;*
- *visszajelzés után (komment, változtatást kérő review, lezárás) — <doc-link:`/as-external-review-process`|skills-and-agents#as-external-review-process> —, futtass egy `/clear` parancsot, majd:*

  ```
  /as-external-review-process pr: <N>
  ```

- *elfogadás után a fázis lezárása — <doc-link:`/as-write-spec`|skills-and-agents#as-write-spec> · <doc-link:`/as-write-code-plan`|skills-and-agents#as-write-code-plan> · <doc-link:`/as-write-test-plan`|skills-and-agents#as-write-test-plan> közül a fázisé —, `/clear`, majd:*

  ```
  </as-write-spec cycle-NN-<név> | /as-write-code-plan input: @specs/cycle-NN-<név> | /as-write-test-plan input: @specs/cycle-NN-<név>>
  ```
*"*
