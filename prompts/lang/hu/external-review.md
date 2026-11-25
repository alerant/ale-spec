<!--
  A külső review (PR / MR) kivonat-fájljának PROJEKT-NYELVI blokkjai.
  Ezt a fájlt a telepítő build-time emeli be az INCLUDE markerek helyére, a
  választott PROJEKT-nyelv (`PROJECT_LANG`) szerint; a marker alakja
  `lang/external-review.md#<horgony>`.
  A fejléc mezőit és a tételeket az `external-review-check.py` olvassa: a mezőnevek, az
  állapot-értékek és a `## Kör N` címsor a `status-keys.json`-ból jönnek — ne írd át őket
  szabad szövegre.
  Az ANCHOR sorok NEM részei a beemelt szövegnek, csak határolók.
  FIGYELEM: ebbe a vezető jegyzetbe ne kerüljön komment-lezáró szekvencia.
-->

<!-- ANCHOR:kivonat-fejlec -->
# Külső review — PR #<N> (<spec | plan>)

**<field:f_status>:** <status:er_waiting>
**<field:f_er_pr>:** <a PR / MR URL-je> (#<N>)
**<field:f_er_subject>:** <spec | plan>
**<field:f_er_phase>:** <02 | 03a | 03b>
**<field:f_er_branch>:** `<a ciklus ága>--review-<fázis>`
**<field:f_er_commit>:** `<a review-ág feje a PR megnyitásakor>`
**<field:f_er_previous>:** <— | `pr-<M>-<spec | plan>.md` (<status:er_rejected>)>

A piszkozat külső review-ja: a fázis addig nem zár, amíg a PR-t a szerzőn kívül valaki el nem fogadta (beolvasztotta, vagy jóváhagyta és beolvasztották). A kivonat köreit az `/as-external-review-process` írja; a tételeket a fázis dolgozza be.
<!-- ANCHOR:kor-blokk -->
## <sec:round> <N> — <ÉÉÉÉ-HH-NN>

**<field:f_er_pr_state>:** <nyitott | nyitott, jóváhagyva | lezárva beolvasztás nélkül>
**<field:f_er_processed>:** `<azonosító>`, `<azonosító>`

### <sec:er_digest>

- <ki> — <`fájl:sor` | általános> — <egy mondat: mit kifogásol vagy kér> → <`Rnn` | nem módosítunk: <miért, a felhasználóval eldöntve>>

### <sec:er_items>

- [ ] R01 — <mit módosítsunk, eldönthetően> (← <ki>)
<!-- ANCHOR:felulbiralas-kerdes -->
*„A PR-t (#<N>) a szerzője (<ki>) maga olvasztotta be, és más nem hagyta jóvá — a review így nincs elfogadva, a fázis nem zárhat. Felülbírálod? Ha igen: ki dönt így, és miért (a te szavaiddal kerül a kivonatba és a fázis-záró commitba). Ha nem: a kiút egy új review-kör (`/as-external-review-create`)."*
