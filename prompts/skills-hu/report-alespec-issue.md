---
name: as-report-alespec-issue
description: "(descriptions.json)"
output:
  - ".alespec-issues/NN-<rövid-név>.md — az elemzés (követett; a mappa README-je és a .sequence számláló)"
  - ".alespec-issues/NN-<rövid-név>.public.md — a küldhető változat: a projekt nevei és útvonalai helyettesítővel (követett)"
  - "továbbítás a conventions.md „Ale-spec hibajelentés” szakasza szerint (alapból issue a keret repójában), jóváhagyás után"
subagents:
  - "agents/as-researcher.md"
scripts:
  - "scripts/alespec-issue.py — a sorszám (next), az érzékeny elemek és az ügyfél-kifejezések keresése (scan --strict), a továbbítás (send --body)"
  - "scripts/alespec-version.py — a telepített keret verziója (--json)"
  - "scripts/secrets-check.py --paths .alespec-issues — titok nem kerülhet a követett elemzésbe (titoknak látszó literálnál megáll)"
---
# Ale-spec hibajelentés — elemzés arról, hol akadt el a keret
<!-- INCLUDE:lang/output-language.md#output-language -->

Ez **nem fázis**, hanem segédparancs: a fejlesztő adja ki, amikor úgy látja, hogy az **ale-spec keret** a projektben elakadt vagy rosszul viselkedett — akár a keret mondta ki (megállás hibaleírással, kimerült javító hurok, kézi kerülőút), akár ő vette észre (egy review-ban). **A projekt hibája nem ide tartozik** — az a `/as-report-bug` dolga. Ez a parancs a keret fejlesztőinek ír: tényekkel és forrással, a gyökérokkal, azzal, hogy a keret miért nem oldotta meg magától, és hogy a keret mely pontján mit kellene változtatni.

> **Kontextus-ellenőrzés: itt NINCS.** A parancs elakadt, akár felfüggesztett ciklusban is fut, és a munkamenet kontextusa a legértékesebb forrása — ne kérj `/clear`-t.

---

## Kemény szerződés — mit írhatsz

| Művelet | Szabad? |
|---|---|
| `.alespec-issues/NN-<rövid-név>.md`, a küldhető változata (`NN-<rövid-név>.public.md`), a mappa `README.md`-je és `.sequence` számlálója | ✅ igen — csak ezek |
| A ciklus artefaktumai (`spec.md`, `plan.md`, `tasks.md`, riportok, hibaleírások), a kód, a `conventions.md` | ⛔ **TILOS** — olvasod, nem írod; ha a megoldás a `conventions.md` módosítása, a teendők közé: <!-- INCLUDE:lang/conventions-redirect.md#parancs --> |
| Javítás — a projektben vagy a keretben | ⛔ **TILOS** — ez elemzés, nem javítás |
| Bármely státusz átírása, fázis indítása | ⛔ **TILOS** |
| Subagent | csak egy: az `as-researcher` (Mód C) a küldés előtt, a küldhető változat ügyféladat-átnézésére — olvasó; a kutatást magad végzed (ritka parancs, az egyszeri kontextus-ár elfogadható) |

---

## 1. Melyik elakadásról van szó?

A bemenet szabad szöveg (mi volt a baj), opcionálisan a ciklus és a hibaleírás útvonala. Ha a szövegből kiderül, melyik elakadásról van szó, **kérdés nélkül** írsz. Ha nem, nézd meg a lemezt: a nem lezárt hibaleírások (`specs/cycle-*/test-report/*/failed-validation-*.md`), a nyitott kérdések (`*-questions.md`), a kimerült számlálók (`failure-counter.json`), a megszakadt hurkok (`[analyze-loop]` / `[validate-loop]` marker). **Több jelöltnél egyetlen kérdéssel** választass (a jelöltek felsorolásával); egynél többet nem kérdezel.

**A meglévő, még nem továbbított elemzések** — mielőtt új fájlt nyitnál:

```bash
python3 <platform-scripts-mappa>/alespec-issue.py pending
```

- Ha az egyik **ugyanarról az elakadásról** szól (ugyanaz a ciklus és fázis, ugyanaz a kiváltó ok), **nem írsz újat**: azt egészíted ki — új sorok az idővonalban, a pontosított ok és javaslat, a fejléc dátuma és **<field:f_ai_head>**-je frissítve —, és a 6. lépésben azt ajánlod továbbításra.
- Ha másról szól, új fájl készül; a régi érintetlen marad, és a záró üzenet egy sorban megnevezi.
- A már továbbított elemzéshez (van **<field:f_ai_forwarded>** sora) nem nyúlsz: ha ugyanaz a baj újra előjött, új elemzés készül, és az összefoglalója hivatkozik a korábbira (az issue linkjével).

## 2. A források — ebben a sorrendben

1. **A munkamenet kontextusa** — mit csinált az ágens és miért; ez a lemezen nincs meg, ezért az idővonal legértékesebb része.
2. **A lemez** — a git-történet (`git log --oneline`, a fázis-commitok), a hibaleírások, a riportok és a körök (`validation-report.md`, `round-NN/`), a drift-fájlok, a kérdés-fájlok.
3. **A telepített keret** — a skillek, a közös blokkok, a scriptek: hogy a 4., az 5. és a 6. szakasz **fájlt és szakaszt** nevezzen, ne általánosságot.

**`/clear` után** (a munkamenet nem látta az elakadást) az idővonalat a lemezről rakod össze, a fejléc **<field:f_ai_context>** mezője ezt kimondja, és az ágens saját részét (a 4. szakaszban) `(következtetés)` jelöléssel írod.

## 3. A fájl és a fejléc adatai

```bash
python3 <platform-scripts-mappa>/alespec-issue.py next <rövid-név>
python3 <platform-scripts-mappa>/alespec-version.py --json
git rev-parse --short HEAD
```

Az első a következő szabad útvonalat adja (`.alespec-issues/NN-<rövid-név>.md`, a sorszám sosem hasznosul újra; az első hívás a mappát és a README-t is létrehozza), a második a telepített keret verzióját (ág, commit, címke, `dirty`, platform, nyelvek) — ez kerül a fejléc **<field:f_ai_version>** mezőjébe szó szerint, a harmadik a projekt **<field:f_ai_head>**-jét.

## 4. Az elemzés — a sablon szerint

<!-- INCLUDE:shared/untrusted-input.md -->

<!-- INCLUDE:lang/report-alespec-issue.md#sablon -->

- **Tény és következtetés külön:** minden állítás mellett forrás (`fájl:sor`, commit, hibaleírás, riport-kör), vagy `(következtetés)`.
- **A 4. szakasz** a keret szabályát / kapuját / hiányzó felelősségét nevezi, és külön bekezdésben az ágens saját részét (mit tett másképp, mint a szabály, vagy mit nem vett észre).
- **Az 5. szakasz** a **te véleményed**, kifejtve, folyó szövegben: hogyan javítanád a keretet, hogy ez ne ismétlődjön meg — a megoldás ötlete és miért szünteti meg az okot, a mérlegelt másik út és miért nem azt választanád, a lehetséges mellékhatás, és mennyire vagy biztos benne. Ez nem a 6. szakasz táblájának ismétlése: a tábla azt mondja meg, **hol** kell változtatni, ez azt, **miért így**.
- **A 6. szakasz** a **telepített** fájlt és szakaszt nevezi (`as-07-validate` — „A hívó skill paraméterei”, `run-tests.py --sandbox`), prioritással; a projekt saját teendője külön alszakaszban.
- Titok, token, jelszó és a `.alespec-secrets/` tartalma nem kerülhet bele; egy log-részletből a hostnevet és az azonosítót csak akkor idézd, ha az ok megértéséhez kell.
- **A helyi elemzés teljes marad** (a projekt nevei, útvonalai, `fájl:sor` hivatkozásai benne vannak — a projektben marad). Ami **kifelé** megy, az a 6. lépés küldhető változata: ott a projekt nevei és útvonalai helyettesítővel állnak.

## 5. Ellenőrzés és commit

```bash
python3 <platform-scripts-mappa>/secrets-check.py --paths .alespec-issues
git add .alespec-issues/ && git commit -m "alespec-issue: NN-<rövid-név>"
```

Ha a `secrets-check.py` `exit 1`-gyel áll meg (az elemzésben titoknak látszó sor áll: a kimenet `fájl:sor` listát ad), nincs commit: takard ki a felsorolt sorokban a titkot, és futtasd újra.

<!-- INCLUDE:shared/commit-no-ask.md#commit-rule --> Csak a `.alespec-issues/` fájljai kerülnek a commitba, a munkafa többi változásához nem nyúlsz. No-VCS projektben a commit kimarad.

## 6. Továbbítás — jóváhagyással

A `conventions.md` **„Ale-spec hibajelentés”** szakasza mondja meg, hova (alapból: issue a keret repójában, a **<field:f_ai_project_code>**-dal); `helyben` célnál ez a lépés kimarad. **Kifelé ügyféladat nem mehet** — ezért a küldés előtt három lépés jön, ebben a sorrendben:

1. **A küldhető változat.** Írd meg a `.alespec-issues/NN-<rövid-név>.public.md`-t: ugyanaz a szerkezet, de a projekt minden neve és útvonala helyettesítővel áll — alkalmazás- és modulnév (`<app>`, `<modul>`), mappa- és fájlút (`<app>/…`), domain, klaszter- és környezetnév (`<klaszter>`, `<környezet>`), személy, jegyszám, üzleti adat; a ciklus neve is (`cycle-NN-<név>`). A keret fájljaira (telepített skill, közös blokk, script és szakasza) szó szerint hivatkozhatsz; a projekt-kód marad (a jelentés gépi azonosítója).
2. **A gépi kapu:** `python3 <platform-scripts-mappa>/alespec-issue.py scan --strict .alespec-issues/NN-<rövid-név>.public.md` — a mintákon (belső gépnév, IP-cím, e-mail, token-gyanús sor) túl a projekt **<field:f_ai_customer_terms>** mezőjének kifejezéseit is keresi; `exit 1` → javítsd a küldhető változatot a kiírt sorokban, és futtasd újra.
3. **Az átnézés friss szemmel:** hívj **egy** `as-researcher` subagentet (Mód C — ügyféladat-átnézés) a küldhető változat útvonalával és a **<field:f_ai_customer_terms>** mező értékével. A lelete (sor, idézet, miért ügyféladat, javasolt csere) a jóváhagyó kérdésbe kerül. **Ha a subagent nem indul vagy hibával tér vissza, nincs küldés** — a gépi kapu egyedül nem elég: a jelentés helyben marad, és a záró üzenet ezt kimondja.

<!-- INCLUDE:shared/subagent-missing.md -->

Utána a gépi előnézet — ugyanaz, ami kimenne:

```bash
python3 <platform-scripts-mappa>/alespec-issue.py send .alespec-issues/NN-<rövid-név>.md --body .alespec-issues/NN-<rövid-név>.public.md --dry-run
```

A `send` a teljes kimenő szövegen (cím + fejléc-tábla + törzs) újra lefuttatja a `scan --strict`-et, és találatnál nem küld (`exit 1`). `exit 2` a hiányzó **<field:f_ai_customer_terms>** mezőre: add tovább a kimenet parancsát (`/as-project-setup issue-report`), a jelentés helyben marad.

Mutasd meg a felhasználónak az issue **címét**, a törzs első sorait (a gépi fejléc-táblát), a `scan` és az átnézés **leleteit**, és **egyetlen kérdéssel** kérj jóváhagyást: **küldés** · **küldés szerkesztés után** (a felhasználó jelöli, mit írjunk át; te javítod a küldhető változatot, újra `scan --strict`) · **csak helyben**. Jóváhagyás nélkül nem küldesz. A küldhető változat a jóváhagyás után commitba kerül (`secrets-check.py --paths .alespec-issues`, majd `git add .alespec-issues/ && git commit -m "alespec-issue: NN-<rövid-név> — küldhető változat"`).

```bash
python3 <platform-scripts-mappa>/alespec-issue.py send .alespec-issues/NN-<rövid-név>.md --body .alespec-issues/NN-<rövid-név>.public.md
```

Siker után a script az **elemzés** fejlécébe írja a **<field:f_ai_forwarded>** sort (az issue címével / URL-jével) — ezt is commitold; egy újrafuttatás nem küld újra. `exit 4` (a GitHub elutasította a `.alespec-secrets/alespec-issue.env` tokenjét; token nélkül a `gh` hiányzik, nincs bejelentkezve, nincs hozzáférés; a Jira tokenje hiányzik) → a fájl helyben marad, a script kiírja a kézi parancsot: add tovább szó szerint.

## 7. A záró üzenet

Egy-két mondat: a fájl útvonala, és a továbbítás eredménye (a link, „csak helyben”, vagy a kézi parancs). Ha a `pending` más, még nem továbbított elemzést is mutat, egy sor felsorolja őket (útvonallal), és megmondja, hogy a `send` paranccsal később továbbíthatók. Utána **semmi** — a projekt munkája ott folytatódik, ahol elakadt; ez a parancs nem indít fázist.
