<!--
  A `input-from-prev` PROJEKT-NYELVI blokkjai (9.4 kiemelés).
  Ezt a fájlt a telepítő build-time emeli be az INCLUDE markerek helyére, a
  választott PROJEKT-nyelv (`PROJECT_LANG`) szerint; a marker alakja
  `lang/input-from-prev.md#<horgony>`.
  A blokkok SZÓ SZERINT kerültek ide — ne fogalmazd át, ne egységesítsd.
  Az ANCHOR sorok NEM részei a beemelt szövegnek, csak határolók (8.9).
  FIGYELEM: ebbe a vezető jegyzetbe ne kerüljön komment-lezáró szekvencia.
-->

<!-- ANCHOR:IP1-tetel-formatum -->
# Cycle NN: <cím> — <célfázis> bemenet korábbi fázisból

- [ ] I01 — [az átadott információ] _(forrás: 02-write-spec)_
- [x] I02 — [az átadott információ] _(forrás: 01-add-cycles)_ → beépítve: plan.md „Tervezett módosítások"
- [x] I03 — [az átadott információ] _(forrás: 02-write-spec)_ → elvetve: a ciklus scope-ján kívül (out of scope)
<!-- ANCHOR:IP5-kesobbi-ciklus-formatum -->
### Input from prev cycle

- [ ] [a tétel] — **miért:** <egy mondat> _(forrás: cycle-NN · 03a-write-code-plan · ÉÉÉÉ-HH-NN)_
- [x] [a tétel] — **miért:** <egy mondat> _(forrás: cycle-NN · 07-validate · ÉÉÉÉ-HH-NN)_ → beépítve: spec.md, <szakasz>

## Input for future cycles

- [ ] [a tétel] — **ciklus:** <cycle-MM-név | új ciklus: <téma>> — **miért:** <egy mondat> _(forrás: cycle-NN · 06-implement · ÉÉÉÉ-HH-NN)_
- [x] [a tétel] — **ciklus:** új ciklus — **miért:** <egy mondat> _(forrás: cycle-NN · 02-write-spec · ÉÉÉÉ-HH-NN)_ → beosztva: `cycle-KK-<név>`
<!-- ANCHOR:IP8-kovetkezo-ciklus-formatum -->
# Cycle NN: <cím> — a következő ciklus bemenete

- [ ] U01 — [a tétel egy sorban] _(forrás: cycle-NN · 03a-write-code-plan · ÉÉÉÉ-HH-NN)_
  [a részletek: mezőlista, hibaesetek, példa kérés / válasz, a felhasználó szó szerinti megkötései]
- [x] U02 — [a tétel egy sorban] _(forrás: cycle-NN · 07-validate · ÉÉÉÉ-HH-NN)_ → átvéve: cycle-KK-<név>

A roadmap-mutató (a `### Input from prev cycle` alszakaszban vagy az `## Input for future cycles` szakaszban):

- [ ] <a téma egy sorban> — részletek: cycle-NN-<név>/spec-input-for-upcoming.md _(forrás: cycle-NN · 03a-write-code-plan · ÉÉÉÉ-HH-NN)_
- [x] <a téma egy sorban> — részletek: cycle-NN-<név>/spec-input-for-upcoming.md _(forrás: …)_ → átvéve: cycle-KK-<név>
