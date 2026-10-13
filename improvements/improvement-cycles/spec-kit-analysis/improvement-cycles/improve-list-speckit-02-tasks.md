# `list-speckit-02` — A tervezési fázisok szövege: kérdések egy szavas válasszal, feltevések, a terv vakfoltjai, ciklus-összefoglaló: feladatlista és állapot

> Az `improvements/improvement-cycles/spec-kit-analysis/improvement-cycles/improve-list-speckit-02.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `speckit-adoption` (a `main` `027bae3`-ról; a kör a `8c2cf16`-on indul). A végrehajtás csak validálás után, a Felhasználó jelére indul. A menetet a `../prompt.md` vezeti.

## A. Felvétel

- [x] vázlat a spec-kit elemzés roadmapjából (2026-10-11)
- [x] `P0`: a kapuk ismerik a spec-kit köröket (`d8f7a3b`)
- [x] `Vázlat` → `Specifikáció alatt`; felvételi commit (2026-10-12)

## B. Specifikáció

- [x] a 2. szakasz újramérése a `speckit-adoption` `8c2cf16`-on; új leletek: a `03b` sablon nélküli, a `01` kérdései a roadmapban, a fixture nem kérdez, a `validation-report.md` DoD-táblája, a quick-flow tartaléka 1 sor
- [x] `D1` → egy közös kérdés-horgony (`questions.md`)
- [x] `Q1` → puha plafon: a felhasználó mindent okézhet vagy elvethet, csak csoportosítunk (`D2`, `D3`, `D4`)
- [x] `Q2` → a `cycle-status.md` bővül, generált nézet marad (`D10`)
- [x] `Q3` → a DoD-lefedés minőségkapu-pont és `as-analyzer`-kérdés, gépi ellenőrzés nélkül (`D6`)
- [x] `D7` → döntés-tábla gépi meglét-ellenőrzéssel
- [x] `D8` → terminológia `Suggested`
- [x] `D9` → a spec `Kapu:` sora, csak nyom
- [x] `D11` → quick-flow: kérdés-alak, puha plafon, Feltevések egy átírt mondatban; méret nem nő
- [x] `D5` → elavult mondat cseréje, átnevezésnél „(korábban: X)”
- [x] `Q4` → új T3-eset hiányos bemenettel, `mind ok` válaszlappal, szerkezeti próba (`P10`, `E2`, `E3`)
- [x] a Dokumentáció szakasz grep-méréssel (9.)
- [x] a 6.1 Tesztelés: a `--auto --dry-run` hatóköre (teljes mátrix, 990 eset, ~33,5 perc)
- [x] validálás (`improvement-validator`, `-validation.md`, szűkített): 2 lelet, mindkettő javítva → `Végrehajtásra kész`

## C. Végrehajtás

- [x] `P1` — közös kérdés-sablon (`questions.md`), a beemelők, a fixerek szerződése (`D1`)
- [x] `P2` — sorrend és puha plafon (`D2`, `D4`)
- [x] `P3` — Feltevések: kulcs, spec-sablon, státusz-szabály, minőségkapu, plan-oldal (`D3`)
- [x] `P4` — elavult mondat (`D5`)
- [x] `P5` — DoD-lefedés: minőségkapu, `as-analyzer` (`D6`)
- [x] `P6` — döntés-tábla a `03a`-ban, gépi meglét-ellenőrzés (`D7`)
- [x] `P7` — terminológia; a spec `Kapu:` sora (`D8`, `D9`)
- [x] `P8` — a `cycle-status.md` „Eredmény” része (`D10`)
- [x] `P9` — quick-flow, méret ≤ 445 (`D11`)
- [ ] `P10` — új T3-eset, válaszlapok, kiinduló állapotok újragenerálása (`Q4`)
- [x] `P11` — dokumentáció a 9. szakasz szerint
- [x] `E1` közös horgony, nincs régi, paritás zöld
- [ ] `E2` az új T3-eset zöld — a munka végi közös futásban
- [ ] `E3` legfeljebb 2 felhasználói válasz — a munka végi közös futásban
- [ ] `E4` nyitott feltevéssel nincs `Tervezésre kész` — a munka végi közös futásban
- [x] `E5` DoD nélküli követelmény célfázissal
- [x] `E6` döntés-tábla: bukik / „nincs”-csel átmegy / új függőségnél csak „nincs”-csel bukik
- [x] `E7` terminológiai pont `Suggested`
- [x] `E8` „Eredmény” a `cycle-status.md`-ben, quick-flow-ban is
- [x] `E9` quick-flow ≤ 445 sor
- [ ] `E10` a spec `Kapu:` sora — a munka végi közös futásban
- [x] `E11` termék-szöveg, doksi-fa, állapot-tábla zöld
- [ ] a kör tesztjei: `python3 tests/run-framework-test.py --auto --plan improvements/improvement-cycles/spec-kit-analysis/improvement-cycles/improve-list-speckit-02.md` zöld (a munka végi közös futásban)
- [x] `Végrehajtás kész` (2026-10-12, a Felhasználó döntésére; a tesztek a munka végén, egyben)

## D. Lezárás (a közös ágon)

- [x] `can-merge` (a kör lezárhatósága a `speckit-adoption` ágon; `main`-merge és kiadás nincs)
- [x] `chore: improvement-status` — a tábla frissítve
- [x] a beolvasztás a `can-merge` megkerülésével, a Felhasználó döntésére (2026-10-13) — lásd a lista Naplóját
- [x] kiadás: `v2.0.0` (MAJOR), 2026-10-13
