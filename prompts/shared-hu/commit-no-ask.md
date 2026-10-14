<!-- Forrás-jegyzet: a fázis-záró commit kérdés nélkül — a szabály (PC2) és a fázis eleji
     munkafa-ellenőrzés (PC3). Mindkét horgony EGYETLEN bekezdés, hogy soron belül is
     beemelhető legyen (a quick-flow a méretkorlátja miatt így emeli be). A `#commit-rule`
     horgonyt a `phase-commit.md` és minden saját commit-lépéssel záró skill beemeli
     (`00`, `01`, `06`, `08`, `09`, `09a`, `09b`, quick-flow, `validate-quick-flow`,
     `report-bug`, `synchronize-cycle`, `manual-test-plan`); a `#worktree-check` horgonyt a
     fázis eleji munkafa-ellenőrzés (`02`, `03a`, `03b`, `05`, `06`, `07`, `08`, `09`,
     `09a`, `validate-quick-flow`). Egy helyen szerkeszd. -->
<!-- ANCHOR:commit-rule -->
**A fázis-záró commitra nem kérdezel rá (PC2).** A fázis lezárásának jóváhagyása — vagy a determinisztikus `PASS` — a commit jóváhagyása is: a commit nélküli fázis nincs lezárva. Ha a platformod alapszabálya szerint csak kérésre commitolhatsz: a keret telepítése és a fázis jóváhagyása a felhasználó kifejezett kérése a fázis-záró commitra. Kivétel csak a fő branch-en állás (ott a fázis szabálya szerinti STOP) és a verziókezelő nélküli projekt.
<!-- ANCHOR:worktree-check -->
**Commitálatlan változás a fázis elején (PC3).** Ha a változás **a ciklus mappáján belül** van, és egy korábbi fázisé (megszakadt fázis, generált `cycle-status.md`), **kérdés nélkül** commitolod (`git add specs/cycle-NN-<cycle-name>/` és `git commit -m "cycle-NN: <az előző fázis tagje>"` — annak a fázisnak a tagje, amelyiknek a fájlja változott; ha csak a `cycle-status.md`, a ciklus utolsó `cycle-NN:` commitjáé), és egy sorban jelzed; ha a változás **a ciklus mappáján kívül** van (a felhasználó saját munkája, idegen fájl), listázod, és egy körben megkérdezed, commitáld-e most vagy folytasd — egy idegen változás automatikus commitja a felhasználó munkáját keverné a ciklusba. **Kivétel — visszaküldés:** amíg a ciklusban egy `*-input-from-next.md` nyitott `[ ]` tételt hordoz (egy későbbi tervezési fázis visszaküldött), a ciklus mappájának commitolatlan változásait — a tétel fájlját és a küldő félkész dokumentumát — nem commitolod, hanem a munkafában hagyod, és egy sorban jelzed; a fogadó fázis-záró commitja viszi őket — különben egy le nem zárt fázis tagjével állna commit a történetben.
