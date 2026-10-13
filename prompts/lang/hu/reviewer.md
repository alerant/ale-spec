<!--
  Az `as-reviewer` PROJEKT-NYELVI blokkjai (9.4 kiemelés).
  Ezt a fájlt a telepítő build-time emeli be az INCLUDE markerek helyére, a
  választott PROJEKT-nyelv (`PROJECT_LANG`) szerint; a marker alakja
  `lang/reviewer.md#<horgony>`.
  A blokkok SZÓ SZERINT kerültek ide — ne fogalmazd át, ne egységesítsd.
  Az ANCHOR sorok NEM részei a beemelt szövegnek, csak határolók (8.9).
  FIGYELEM: ebbe a vezető jegyzetbe ne kerüljön komment-lezáró szekvencia.
-->

<!-- ANCHOR:RV1-code-review-formatum -->
# Kódreview — cycle-NN-<cycle-name>, N. kör

**Review állapota:** folyamatban | befejezve
**Kör:** N — teljes kör | gyors kör
**Mit nézett:** a teljes diff (`<target>...HEAD`) | az előző kör nyitott tételei (`round-NN/code-review.md`) és a javítás diffje

## Összefoglaló

_Két-három mondat kódok nélkül: mit csinál a változás, rendben van-e, és ha nem, mi a legfontosabb baj. Részleges review esetén ide kerül, mit nem néztél át._

## Az előző kör tételei

_(csak gyors körben)_
- **MF-01** — lezárult: <mi változott, amitől a baj megszűnt>
- **MF-02** — nyitva maradt: <miért nem szűnt meg> — a tétel a `Must fix` szakaszban is szerepel, ugyanezzel az azonosítóval

## Must fix

- **MF-01** — `<fájl>:<sor>` — <mi a baj, érthető mondatban, és miért akadályozza a helyes működést>
- **MF-02** — `<fájl>:<sor>` — <mi a baj — a kód a DoD szövegét szó szerint követi, de így hibás> [spec-ütközés: DoD-NN]

## Suggested

- **SG-01** — `<fájl>:<sor>` — <a javasolt javítás és az oka>

## Nice to have

- **NH-01** — `<fájl>:<sor>` — <a finomítás>
