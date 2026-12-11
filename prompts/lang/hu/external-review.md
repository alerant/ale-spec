<!--
  A külső review (PR / MR) eredményfájljának (`<spec|plan>-pr-result-<N>.md`) PROJEKT-NYELVI blokkjai.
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
# PR review eredménye — PR #<N> (<spec | plan>)

**<field:f_status>:** <status:er_waiting>
**<field:f_er_pr>:** <a PR / MR URL-je> (#<N>)
**<field:f_er_subject>:** <spec | plan>
**<field:f_er_phase>:** <02 | 03b>
**<field:f_er_branch>:** `<a ciklus ága>--review-<02 | 03b>`
**<field:f_er_commit>:** `<a review-ág feje a PR megnyitásakor>`
**<field:f_er_previous>:** <— | `<spec | plan>-pr-result-<M>.md` (<status:er_rejected>)>

A <spec | teljes terv> külső review-ja: amíg tart, a ciklus csak az `/as-external-review-process`-szel (interjú a megjegyzésekről → a lenti körök) és a tételek bedolgozásával megy tovább, a review-ágon. A kör akkor zárul, amikor egy kolléga a review-ág utolsó commitja után jóváhagyta a PR-t, és minden tétel be van dolgozva: ekkor az `/as-external-review-process` beolvasztja a PR-t, és lezárja a fázist.
<!-- ANCHOR:kor-blokk -->
## <sec:round> <N> — <ÉÉÉÉ-HH-NN>

**<field:f_er_pr_state>:** <nyitott | nyitott, jóváhagyva | lezárva beolvasztás nélkül>
**<field:f_er_processed>:** `<azonosító>`, `<azonosító>`

### <sec:er_digest>

- <ki> — <`fájl:sor` | általános> — <egy mondat: mit kifogásol vagy kér> → <`Rnn` | nem módosítunk: <miért, a felhasználóval eldöntve>>

### <sec:er_items>

- [ ] R01 — <mit módosítsunk, eldönthetően> (← <ki>)
<!-- ANCHOR:felulbiralas-kerdes -->
*„A PR-t (#<N>) a szerzője (<ki>) maga olvasztotta be, és más nem hagyta jóvá — a review így nincs elfogadva, a fázis nem zárhat. Felülbírálod? Ha igen: ki dönt így, és miért (a te szavaiddal kerül az eredményfájlba és a fázis-záró commitba). Ha nem: a kiút egy új review-kör (`/as-external-review-create`)."*
