# `list31` — a következő körökre

> Ami az `improvements/improvement-cycles/improve-list31.md` körből kimondottan kimarad, de a modell már számol
> vele. Egy új kör felvételekor innen indul.
>
> **Előzmény:** a kör a `improve-list30-for-nextcycle.md` és a `improvements/brainstorm/12-sonar-remote-k8s-szerver.md`
> (gitignore-olt) kimaradt tételeiből indult (2026-11-28).

| tétel | honnan | megjegyzés |
|---|---|---|
| **a külső review (PR / MR) mint gyári plugin** — a szolgáltató-függő rész (`gh` / `glab`, a PR nyitása, a visszajelzések olvasása) kikerül a magból, és a `spec_review` / `plan_code_review` / `plan_test_review` ponton futó plugin lesz (első futás: PR nyitása; újrafuttatás: a visszajelzések `FAIL_FIXABLE` tételekként, a fázis bedolgozza; elfogadás: `PASS`) | a Felhasználó, 2026-11-28 (`L31-D14`) | nyitott kérdések: (1) a „várakozik” állapot a szerződésben (ma csak `PASS` · `SKIPPED` · `FAIL_FIXABLE` · `FAIL_FATAL`); (2) a piszkozat commitja és a review-ág — a plugin a szerződés szerint csak az `out_dir`-be ír, nem commitol és nem vált ágat; (3) a fázison belüli pontok 3 kísérletes korlátja egy több napos, több körös review-nál; (4) a mag mai részei: két skill, `external-review-check.py` (631 sor), a belépő 4b. lépése, a `can-close` zár, a CI korai kilépése, a `cycle-open.py` szűrője. Javasolt első lépés: `/asdev-brainstorm external review mint plugin` |
| pont a külső review két lépésére (például `after_external_review_create`) | `L31-D14` | csak ha a külső review a magban marad; plugin-ként fölösleges |
| a `sonar-remote` ciklus-projektjeinek automatikus törlése (`delete_cycle_project`) | `L31-D6` | csak ha egy fizetős szerveren a licenc vagy a lista gondot okoz |
| plugin-katalógus, keresés, külső plugin-forrás (`--from <git-cím>`) | `list30-for-nextcycle`, 1. hatókör | csak ha a „minden plugin gyári” szabály (`L30-D11`) változik |
