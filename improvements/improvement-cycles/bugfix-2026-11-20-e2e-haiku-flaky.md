# `bugfix e2e-haiku-flaky` — a végigfutás Haikuval ingadozik

> **Állapot:** `Master merge kész` (2026-11-20) — a végigfutás lépés-ismétlése külön 1 USD-s kerettel a `main`-en
> **Branch:** `bugfix/e2e-haiku-flaky`
>
> **A hiba** (a Felhasználó, 2026-11-20, az `improve-list26` záró tesztje után): a keret tesztjének végigfutása
> (`E2E`, Haiku, `effort: low`) egy változatlan keretre is többször piros, mindig más fázisban — egy `type: e2e`
> tervű kör lezárása így rendre több fizetős futást kér. A helyes viselkedés: változatlan keretre egy futás nagy
> valószínűséggel zöld, egy valódi regresszió pedig piros marad. A kör a `main` `7fbec5c`-ről indul.

## 1. Hatókör

**Benne van:** a végigfutás stabilitása — a `tests/lib/e2e.py` (a lépés futása, a lépés-ismétlés, a költségkeret), a
`tests/lib/config.py` (az ismétlési keret), a futás összegzése (`tests/run-framework-test.py:181-229`:
`summary.json` / `summary.md`), a hozzájuk tartozó leírás (`framework-development.md` 6.), és a lépés-ismétlés
T0-esete (hamis `claude`-dal, token nélkül).

**Nincs benne:** az előszó, a válaszlapok, a modell és az effort (a `Q1` (b)–(d) nem választva); a termék skilljei
(`03a`, `05`, `07` …) és kapui — a mért bukások egy olcsó modell pontatlanságai
egyébként helyes szabályokon; a termék modell-beosztása (`prompts/models.json`); az `improve-list26` (annak a zárása
ennek a javításnak a beolvasztására vár).

## 2. A mért állapot (2026-11-20, `main` `7fbec5c`)

**A reprodukció — mérés, futtatás nélkül** (a Felhasználó döntése, 2026-11-20: „a) elég a mérés”). Az
`improve-list26` záró tesztje háromszor futott változtatás nélkül, mindháromszor a T0 / T1 / T1′ zöld, a
végigfutás piros, mindig más fázisban:

| futás | eredmény | a végigfutás | bukott | mi történt |
|---|---|---|---|---|
| `20261120T102243Z-e2e` (`5232d73`) | 814 pass, 8 fail | 1,13 USD | `05-analyze` | a hurok mindhárom iterációt elhasználta: a 3.-ban új `Must fix` (AC-01: a DoD-09 `__all__`-exportjára nincs teszt — a Haiku saját tervének hiánya), és a riport szerkezete hiányos (`[RC5]` nincs `##### Executability checks` tábla, `[RC4]` hiányzó részletes blokk, `[RC6]` bizonyíték nélküli `Must fix`; a Haiku: „I didn't have budget to rebuild it fully”) |
| `20261120T103717Z-e2e` (`ffc66d0`) | 816 pass, 6 fail | 1,59 USD | `07-validate` | a beültetett hibát az 1. kör megtalálta, a javító kijavította, a 2. kör zöld; a 3. körben a kódreview valódi ellentmondást talált a Haiku saját anyagaiban (a spec szerint a kisbetűsítés előbb fut, így a Kelvin-jel `k` lesz; a teszt és a kód `k-o`-t vár) — a skill szerint helyesen felhasználói döntést kért, a kör nem zárult |
| `20261120T114454Z-e2e` (`089eb00`) | 811 pass, 11 fail | 0,47 USD | `03a-write-code-plan` | a Haiku a kötelező `analyze-gate-check.py --plan-code-only` kaput nem futtatta („nem futott”), és a gépi `Verzió-lépés` mezőbe magyarázatot írt (`_(elmarad — nem MAJOR)_`) — a végigfutás ellenőrzése a kaput lefuttatta: `[VS1]` `Must fix` |

A három bukott fázis skillje (`prompts/skills-{hu,en}/03a-write-code-plan.md`, `05-analyze.md`, `07-validate.md`), az
ágensek (`prompts/agents-{hu,en}/`), a közös blokkok (`prompts/shared-{hu,en}/`), a terv-kapu
(`prompts/scripts/analyze-gate-check.py`), a végigfutás kódja (`tests/lib/e2e.py`, `tests/lib/config.py`) és a
válaszlapok (`tests/answers/`) **bájtra azonosak** a `main` és az `improve-list26` között (`git diff --stat main
improve-list26 -- …`: üres); a két ág skill-szövegei csak a `00`, a `09a` és a `09b`-ben térnek el; a többi eltérés
(a GitLab-út: `prompts/ci/`, `install-helper.py`, a telepítők, a `status-keys.json` CI-kulcsai, a `00` / `09-merge`
nyelvi töredékei) a `03a`, `05`, `07` fázist nem érinti.

**A minta nem új:** a `list24.2` záró végigfutása ötször volt piros, a 6. lett zöld (a Napló: `20261022T100300Z`,
`…102551Z`, `…105251Z`, `…111048Z`, `20261023T060423Z`, majd `20261023T062100Z-e2e` zöld; a végigfutások 1,35 + 1,79 +
1,35 + 1,08 + 1,12 + 1,57 = 8,26 USD — a Napló: „A hat végigfutás együtt 8,26 USD”). A pirosak: az 1. a `07`-ben a
beültetett teszt alakja miatt (a teszt hibája) és egy elfogadatlan referencia-jegyzék (a T0); a 2. a `07`
többlet-körében (a Haiku hibázott); a 3. egy termékhiba (a `.gitignore` a review-diffben — javítva); a 4. a `05`-ben
(az első iteráció `FAIL` nélkül — a Napló: „Modell-ingadozás”); az 5. a `06`-ban (a Haiku megállt a `TB1` kapun —
modell-ingadozás). A `list24.2` óta végigfutással záró kör nem volt.

**A forrás:**

- `tests/lib/config.py:32-40` — `E2E_MODEL = "haiku"`, `E2E_MODEL_ID = "claude-haiku-5-5"`, `E2E_EFFORT = "low"`,
  `E2E_BUDGET_USD = 2.0` (a Felhasználó döntése, 2026-10-19); `framework-development.md` 6.4: „Ha egy lépés Haikuval
  piros, a futás piros — nagyobb modellre nem vált”.
- `tests/lib/e2e.py:448` (a subagent-frontmatterek átírása Haikura, `low`-ra), `:471` (a fő munkamenet `claude -p …
  --model haiku --effort low --max-budget-usd <maradék>`).
- **Az újrapróbálás ma csak átmeneti hibára fut:** `tests/lib/e2e.py:58-60` (`TRANSIENT`: `No route to host`,
  `overloaded`, `status 5xx`, `rate limit` …, `TRANSIENT_TRIES = 3`), `:491-499` (a hívás: `call_claude`, `:481-502`) — egy lépés, amely lefutott, de az
  ellenőrzése modell-pontatlanság miatt piros, nem ismétlődik; a lánc a következő lépéseket „nem futott le: előtte
  bukott” jelöléssel kihagyja. A futtató általános eset-ismétlése (`Case.retry`, `tests/lib/cases.py:37`;
  `runner.py:128-138`) ma egy esetnél sincs bekapcsolva, és a végigfutás lépéseire nem alkalmas: a `_step_case`
  `finally`-ja (`e2e.py:818-819`) az első bukás után a gyerek-lépéseknek jelez, és a munkaterület nem áll vissza.
- **Az előszó** (`tests/lib/e2e.py:46-55`): „ne kérdezz … ha valami nincs benne, válaszd a keret alapértelmezését”.
  **A válaszlapok** (`tests/answers/`) a három helyzetből egyet sem fednek le: a `03a-write-code-plan.hu.md` a kötelező
  kaput nem említi; a `05-analyze.hu.md` csak a `Must fix`-ek javítását kéri; a `07-validate.hu.md` a spec-ütközést
  nem dönti el előre.
- **Lépés előtti pillanatkép nincs:** a fő lánc lépései helyben, ugyanabban a munkaterületen futnak
  (`tests/lib/e2e.py:824`, `run.proj(step.workspace)`); másolat csak az elágazási ponton készül, és csak zöld szülő
  után (`:811-814`, `run.fork` `:384-388`). Egy bukott kísérlet a munkaterületet (a projekt és az `origin.git`, a
  commitok, az ágak, a `sync_main` pusholása, `:766-773`) és a lépés `meta`-ját (`:856`) már módosította — egy lépés
  újraindításához ma nincs mire visszaállni.
- **Az összegzést a futtató írja:** `tests/run-framework-test.py:181` (`summary.json`) és `:201-229` (a végigfutás
  költség-táblája, `summary.md`); az `e2e.py` a lépés `details`-ét adja (`:839-841`).
- **A költségkeret** (`E2E_BUDGET_USD = 2.0`): a futtató minden hívásnak a maradékot adja (a párhuzamos lépések
  között egyenlően osztva, `e2e.py:334-337`), és a keret elfogyásakor a
  futás piros (`e2e.py:858-859`, `:889-891`). Egy kísérlet ára mérve: a `05-analyze` 0,36–0,44 USD, a `07-validate`
  0,39–0,52 USD; a `20261120T103717Z-e2e` 1,59 USD-nél tartott, amikor a `07` bukott (a `08`, `09`, `09a`, `09b` még
  hátra volt); a `list24.2` zöld futása 1,57 USD.

## 3. Döntések

**`BF-D1` — Lépés-szintű ismétlés, egyszer** (`Q1` → (a), 2026-11-20). A végigfutás egy lépése, amelynek hívása
lefutott, de az ellenőrzése piros (`e2e.py:857-874`), **egyszer** újra fut: a lépés előtt készült másolatról
visszaállítva — a lépés **munkaterület-mappája egészében** (`run.ws(step.workspace)`, ahogy a `run.fork` másol,
`e2e.py:386`: a projekt, az `origin.git` és a `gh`-csonk mellette álló állapotfájljai, `tests/tools/gh:56-57`) és a
lépés `meta`-ja; a másolat a `run.root` alatt áll (pl. `<munkaterület>.before`), a visszaállítás ugyanarra az útra
megy (a projekt `origin`-je abszolút út, `:441`); az előkészítés (`PREPARE`) és a beültetett hiba (`INJECT`) újra
lefut (`:828-832`), a hívás ugyanazzal a prompttal megy. A másolat a sikeres első és a második kísérlet után is
törlődik. **Nem ismétlődik:** az előkészítés bukása (`:833-834`), a keret elfogyása (`:842-844`, `:858-859`), a `skip`
(`:846-847`) és az időtúllépés (`TimeoutError` — a 60 perces határidő miatt). Az ismétlés a `_step_case`-en belül
történik, nem a futtató `Case.retry`-jával. Ha a második kísérlet is piros, **a lépés és a futás piros** — egy
determinisztikus regresszió így piros marad; egy csak néha bukó lépés a második kísérlettel zöld lehet, ezt a
`BF-D2` jelölése mutatja. A termék skilljeihez és kapuihoz a kör nem nyúl (a mért bukások helyes szabályokon egy
olcsó modell pontatlanságai). Az átmeneti hiba meglévő ismétlése (`TRANSIENT`, a `call_claude`-on belül) változatlan,
a lépés-ismétlésen belül is.

**`BF-D2` — Átlátható összegzés.** A lépés `details`-e kapja a kísérleteket a futtató meglévő alakja szerint
(`attempts`, kísérletenként a költség és az idő), a `cost_usd` és a `seconds` a kísérletek összege; a
`summary.md` végigfutás-táblája az ismételt lépést jelöli (a két kísérlet költségével), a `summary.json` a lépés
adataiban tartja — egy zöld futás ne takarja el, hogy egy lépés csak másodszorra ment át. A `--dry-run` sora a két
keretet írja ki. A `summary.md` **összesen** sora a futás teljes költségét adja (`cost_usd` +
`retry_cost_usd`), mellette az ismétlési keret részét (pl. `1.84 (ebből ismétlés 0.41)`). **A tartós nyom a kör Naplója** (`Q3` → (ii), 2026-11-20): a `tests/results/` gitignore-olt, ezért a
Napló szabálya általánosan bővül — `e2e`-nél a zöld futás azonosítója és a futott rétegek mellé a költség, az idő
**és az ismételt lépések** (melyik lépés, a két kísérlet költsége) kerülnek; a szabály négy helyen áll
(`framework-development.md` 5. `:110` és 6.5 `:179`, a meta-prompt „Feladatod” `:531-532`, az
`improvements/improvement-prompts/skills/asdev-impl-improvement-from-spec/SKILL.md:98-99`).

**`BF-D3` — Külön ismétlési keret: legfeljebb +1 USD** (`Q1` → (a), a Felhasználó döntése, 2026-11-20). Az első
kísérletek kerete marad 2 USD (`E2E_BUDGET_USD`, a 2026-10-19-es döntés); az ismétlések egy külön, legfeljebb
1 USD-s keretből mennek (új érték: `config.E2E_RETRY_BUDGET_USD = 1.0`). Az ismétlési keret egy második
`Budget(E2E_RETRY_BUDGET_USD)` példány: a párhuzamos ismétlések között ugyanúgy osztva (`e2e.py:334-337`) kapja az
ismétlés `--max-budget-usd`-ként; ha elfogy, az ismétlés nem indul, a lépés piros marad; a második kísérlet
keret-ellenőrzése az ismétlési keretet nézi. Egy futás így legfeljebb 3 USD; a futtató a két keret költését
külön-külön méri, és bármelyik túllépése piros. Az összesítő (`_total_case`, `:878-899`) a két keret költését és
keretét külön adja (`cost_usd`, `retry_cost_usd`, `budget_usd`, `retry_budget_usd`); a modul leírása (`:14-15`) és a
`config.py:39` kommentje a két kerettel.

## 4. Kérdések

| # | kérdés | állapot | válasz → hová |
|---|---|---|---|
| `Q1` | **A javítás iránya.** (a) lépés-szintű újrapróbálás (egy piros lépés egyszer újra fut, a valódi regresszió piros marad); (b) `E2E_EFFORT` `low` → `medium`; (c) a válaszlapok és az előszó bővítése a látott helyzetekre; (d) nagyobb modell nagyobb kerettel. A validálás (2. lelet) mérte: a `05` / `07` egy kísérlete 0,36–0,52 USD, egy ismétlés a mai 2 USD-s keretbe jellemzően nem fér, ezért az (a) kerete is döntés: marad 2 USD, a teljes keret nő, vagy külön ismétlési keret. | lezárva (2026-11-20) | **(a), külön +1 USD-s ismétlési kerettel** — „a) legyen, külön +1 USD ismétlési kerettel” → `BF-D1`, `BF-D2`, `BF-D3`, P1, P2, E2, 8., 9. |
| `Q2` | **Az elfogadás.** Az ingadozás egy futásból nem mérhető. (a) két egymás utáni zöld végigfutás a `bugfix` ágon + a T0-esetek; (b) egy zöld + a T0-esetek; (c) három zöld. Egy futás az új keret szerint legfeljebb 3 USD (`BF-D3`); mindhárom lehetőség végigfutást kér, ezért a kör `type: e2e`-vel zár. | lezárva (2026-11-20) | **(a), két egymás utáni zöld** — „a) legyen, két zöld” → E3, 6.1 (`type: e2e`), 8. |
| `Q3` | (validálás, 2. kör, 10. lelet) **Az ismétlés tartós nyoma.** A `BF-D2` jelölése a gitignore-olt `tests/results/`-ban él, más gépen és klónban nem látszik; a kör tartós nyoma a Napló, amelynek szabálya `e2e`-nél ma csak a költséget és az időt kéri. (i) csak ez a kör írja a Naplóba az ismételt lépéseket; (ii) általános szabály: a három helyen (`framework-development.md:179`, a meta-prompt `:531-532`, az `asdev-impl-improvement-from-spec` `SKILL.md:98-99`) „a költség, az idő és az ismételt lépések” — **ajánlás**: kevés munka, és minden későbbi `e2e` zárás megmutatja a csak ismétléssel zöld lépést | lezárva (2026-11-20) | **(ii)** — „ii) legyen, általános szabály” → `BF-D2`, P2, 9. |

## 5. Végrehajtási csomagok

| csomag | tartalom | döntés |
|---|---|---|
| **P1** — a javítás | `tests/lib/e2e.py`: a lépés előtti másolat (a munkaterület-mappa egésze és a `meta`, `BF-D1`) a `_step_case`-en belül, piros lépésnél visszaállítás és egy ismétlés (`PREPARE` / `INJECT` újra), a kísérletek a `details`-ben (`attempts`); a `Budget` második példánya (`BF-D3`), a `_total_case` két kerete, a modul leírása. `tests/lib/config.py`: `E2E_RETRY_BUDGET_USD = 1.0` (kommenttel: a Felhasználó döntése, 2026-11-20; a `:39` kommentje a két kerettel). `tests/run-framework-test.py:201-229`: a `summary.md` végigfutás-táblájának sorait egy külön függvény adja (pl. `e2e_table(records)`, a `write_results` hívja, a mai `:201-211` helyén) — az ismétlés jelölése és az összesen sor két kerete (`BF-D2`); a `--dry-run` sora (`e2e.py:959`) a két keretet. **A T0-eset:** `T0/e2e-retry/first-red-then-green`, `T0/e2e-retry/twice-red` és `T0/e2e-retry/no-retry-budget`, a `tests/lib/t0.py` `cases()`-ában, a `--accept` nélküli ágban (`:695-704`); a végigfutás futtatóját egy két lépéses, mesterséges lánccal hívja, a régi kódban is meglévő felületen (`Run(lang, model)`, `_step_case`, `_total_case`); a `summary.md` tábláját a `tests/run-framework-test.py` új függvényéből méri, amelyet `importlib.util.spec_from_file_location`-nel tölt be (a `tests/lib/matrix.py:23-24` mintája). A `tests/lib/t0.py` modul-leírásának „Esetek:” listájába: `T0/e2e-retry/<eset>` — a végigfutás lépés-ismétlése egy hamis `claude`-dal, token nélkül. **A hamis `claude`** az eset `ctx.workdir`-jében jön létre, és az eset a saját `ctx`-csomagolóján át adja: a csomagoló `run`-ja a `claude` nevű hívást (`argv[0]`) a csonk abszolút útjára írja át — a lépés minden hívása a `ctx.run`-on megy (`e2e.py:492`); az `os.environ` és a `tests/tools/` érintetlen (a T0 esetei párhuzamos szálakon futnak, `runner.py:148-149`; a `tests/tools/` a végigfutás lépéseinek `PATH`-ján áll, `e2e.py:477`, ott a valódi `claude`-ot is elfogná); a csonk állapotfájlja a csonk mellett, a visszaállított munkaterületen kívül | `BF-D1`–`BF-D3` |
| **P2** — a leírás | `framework-development.md` 6.1 (a T0 és az E2E sora), 6.4 (a modell, az ismétlés és a költségkeret szabálya), 6.5 (az összegzés), 6.6; a 9. szakasz többi sora. A 6.6 új mondata **külön bekezdésben** a `:183`-as bekezdés után, és a 6.7 script-sorához a kör nem nyúl — az `improve-list26` ugyanezt a bekezdést módosította, így a későbbi `git merge main` ütközés nélkül megy | `BF-D1`–`BF-D3` |

## 6. Elfogadási próbák

| # | próba | mérés |
|---|---|---|
| E1 | **A hibát reprodukáló próba** | a 2. szakasz mérése (a Felhasználó döntése: futtatás nélkül): három piros futás bájtra azonos fázisokon — a javítás előtti állapot |
| E2 | **A választott mód tokenmentesen** | a P1 T0-esetei zöldek: a `first-red-then-green` (első kísérlet piros → a lépés a második kísérlettel zöld, a `details` és a `summary.md` jelöli, a két költség összeadva), a `twice-red` (a csonkot kétszer hívja, a lépés és a `total` piros); a `first-red-then-green`-ben a csonk naplózza a kapott `--max-budget-usd`-t: az első hívás a fő keretből (`2.00`), a második az ismétlési keretből (`1.00`), a `total` `details`-ében `cost_usd` = az első, `retry_cost_usd` = a második kísérlet költsége, `budget_usd` = 2,0, `retry_budget_usd` = 1,0, és a `summary.md` táblája az ismétlést és a két keretet mutatja; a `no-retry-budget` (kimerített ismétlési keret) az első piros után a csonkot nem hívja újra, a lépés piros; a `--dry-run` keret-sora mindkét keretet kiírja; **és ugyanez a `first-red-then-green` a `main` `7fbec5c` `tests/lib/e2e.py`-jával (egy scratch-másolatban) piros, **és az oka a lépés bukása az első kísérlet után** (a hamis `claude` egyszer hívva, a lépés `fail`-je), nem kivétel — az eset a változást méri (a `framework-development.md` 6.7 mintájára); a két futás kimenete a Naplóba |
| E3 | **A végigfutás a javítás után** (`Q2` → (a)) | **két egymás utáni zöld** `--auto --plan` futás a `bugfix` ágon (`type: e2e`, a második a kör záró futása); egy közbülső piros futás a számlálót nullázza; az azonosítók, a költségek (a két keret szerint), az idők és az ismételt lépések a Naplóba; legfeljebb 2 × 3 USD |
| E4 | **Kapuk** | `lang-parity-check.py` (+ `--strict`), `docs-tree-check.py`, `product-text-check.py --check`, `improvement-status.py --check` zöld; a teljes `--type auto` zöld |

### 6.1 Tesztelés

A kör a végigfutás saját kódját írja; a hibát csak a végigfutás méri, a választott mód logikáját a T0 tokenmentesen.
A kör **`type: e2e`**-vel zár (`Q2` → (a), a Felhasználó kérése, 2026-11-20: két egymás utáni zöld végigfutás, a
második a záró futás; egy futás legfeljebb 2 + 1 USD, `BF-D3`). Felmentett skip nincs.

```framework-test
type: e2e
skip_exemptions: []
```

A `type: e2e` csak a Felhasználó kérésére: a végigfutás tokenbe kerül (legfeljebb 2 USD, egy lépés ismétlésére
további legfeljebb 1 USD, ~20 perc), ezért a kör alapból a tokenmentes rétegekkel zár.

A `python3 tests/run-framework-test.py --auto --dry-run --plan improvements/improvement-cycles/bugfix-2026-11-20-e2e-haiku-flaky.md`
kimenete (2026-11-20, a `Q2` után):

```
Keret-teszt — típus: e2e; terv: improvements/improvement-cycles/bugfix-2026-11-20-e2e-haiku-flaky.md (type: e2e)
  rétegek: T0; T1; T1′; végigfutás (E2E)
  mátrix (T0, T1): 6 platform × 2 prompt-nyelv × 2 projekt-nyelv × (izolált + 5 CI-ágens) = 144
  esetek: 781; becsült idő: 32.5 perc
  végigfutás: hu-hu · modell: haiku, effort: low (a subagentek is) · keret: 2.00 USD a teljes futásra
    1. fő lánc: 00-project-setup → run-tests → 01-add-cycles → 02-write-spec → 03a-write-code-plan → 03b-write-test-plan → 04-write-tasks → 05-analyze → 06-implement → 07-validate → 08-doc-sync → 09-merge-deploy-test
    ág `pr` (a `08-doc-sync` után): 09a-create-pr → 09b-merge
    ág `qf` (a `00-project-setup` után): quick-flow → validate-quick-flow
    ág `sc` (a `00-project-setup` után): small-change
    ág `sc-size` (a `00-project-setup` után): small-change.size
```

A „keret” sora a javítás után a két keretet írja (`BF-D2`). A becslés korábbi futásidők nélkül, az alapértékekkel
számol; ugyanezen a gépen az `improve-list26` három végigfutása 7,8–14,6 perc volt (a T0 / T1 / T1′-gyel együtt), a
`list24.2` zöld futása 20,0 perc. Két egymás utáni zöld futás tehát ~30–45 perc és ~3,2–4 USD (legfeljebb 2 × 3 USD).

## 7. Napló

- 2026-11-20 — felvétel (`/asdev-report-bug`) az `improve-list26` záró tesztjének három piros végigfutása után; a
  reprodukció a Felhasználó döntésével mérés (a három futás és a `list24.2` öt piros futása, a bukott fázisok
  bájtra azonosak a `main`-nel). Nyitott kérdés: `Q1`, `Q2`.
- 2026-11-20 — `Q1` lezárva: (a), külön +1 USD-s ismétlési kerettel („a) legyen, külön +1 USD ismétlési kerettel”) →
  `BF-D1`–`BF-D3`; `Q2` lezárva: (a), két egymás utáni zöld („a) legyen, két zöld”) → `type: e2e`; `Q3` (a validálás 2.
  körének 10. leletéből) lezárva: (ii), általános Napló-szabály („ii) legyen, általános szabály”) → `BF-D2`, 9.
- 2026-11-20 — validálás (`improvement-validator`), három kör: 1. kör 16 lelet (14 javítható, 2 döntés kell → `Q1`,
  `Q2`); 2. kör 15 lelet (14 javítható, 1 → `Q3`); 3. kör 6 lelet (mind javítható). Összesen 37 lelet: 34 javítva, 3
  kérdésből döntés. A legfontosabb javítások: lépés előtti pillanatkép ma nincs (a P1 vezeti be, a munkaterület-mappa
  egészével, a `gh`-csonk állapotával); a `list24.2` hat futása (öt piros, 8,26 USD); az összegzést a
  `run-framework-test.py` írja; a hamis `claude` a T0-eset `ctx`-csomagolóján át, nem a `tests/tools/`-ban (a végigfutás
  `PATH`-ján állna); a két keret párhuzamos osztása és az összesen sora; mi nem ismétlődik (időtúllépés, keret,
  előkészítés). A P1 végrehajthatóságát a validátor a `main` `7fbec5c` klónján scratch-próbával mérte (a régi kóddal
  az ellenpróba a lépés bukásával, kivétel nélkül piros), és a 6.6 új bekezdésének ütközésmentes `git merge
  improve-list26`-jét is. Állapot: `Végrehajtásra kész`.
- 2026-11-20 — **P1** (`fix: bugfix-e2e-haiku-flaky P1`): a `tests/lib/e2e.py`-ban a lépés előtti másolat (`<munkaterület>.before` a `run.root` alatt + a `meta`), piros ellenőrzésnél visszaállítás és egy ismétlés az ismétlési keretből (`_attempts`, `_snapshot`, `_restore`; a `_run_step` (eredmény, ismételhető-e) párt ad — nem ismétlődik az előkészítés bukása, a keret elfogyása, a `skip`, és a kivételként jövő időtúllépés); `Run.retry_budget`, a `_total_case` két kerete (`cost_usd`, `retry_cost_usd`, `budget_usd`, `retry_budget_usd`, `retried`), a `--dry-run` sora; `config.E2E_RETRY_BUDGET_USD = 1.0`; a `run-framework-test.py` új `e2e_table(records)` függvénye (az ismételt lépés `↻ ismételve`, a két kísérlet költsége, az összesen sor `… (ebből ismétlés …)` a két kerettel, alatta az „ismételt lépések” sora). A T0-esetek a `tests/lib/t0.py`-ban (`T0/e2e-retry/first-red-then-green`, `twice-red`, `no-retry-budget`), a hamis `claude` az eset munkamappájában, a `ctx`-csomagolón át; a piros kísérlet `junk.txt`-t hagy, az ellenőrzés ezt tiltja — a második kísérlet csak visszaállított munkaterületen zöld. **E2:** mind a három zöld; a csonk kapott keretei `2.00`, `1.00`, `1.70` (a 2. lépés a fő keret maradékából); a `twice-red`-ben a lépés és a `total` piros (az ismétlés nem takarja el a determinisztikus hibát — megállásra nincs ok). **Az ellenpróba** (a repó scratch-másolata, benne a `7fbec5c` `e2e.py`-ja és `config.py`-ja): `first-red-then-green: fail — az első lépés fail (a csonk 1× hívva): 2 ellenőrzés bukott — ok.txt: hiányzik` — a lépés bukása, kivétel nélkül. A T0 (`--type auto --level 0`) zöld: 454 pass (`20261120T131406Z-dev`); a referencia-jegyzék nem változott. `lang-parity-check` (+ `--strict`), `docs-tree-check`, `product-text-check --check` zöld. **E1** a 2. szakasz mérése (futtatás nélkül, a Felhasználó döntése) — pipálva.
- 2026-11-20 — **P2** (`docs: bugfix-e2e-haiku-flaky P2`): a 9. szakasz minden „P2” sora átvezetve — `framework-development.md` 5. (az `asdev-impl…` sora), 6.1 (a T0 sora a `T0/e2e-retry/<eset>`-tel, az E2E sora a két kerettel), 6.4 (a lépés-ismétlés, az ugyanazzal a modellel ismétlés, a két keret és a `summary.md` összesen sora), 6.5 (a `summary` jelölése; „A kör végén”: a költség, az idő és az ismételt lépések), 6.6 új bekezdés a meglévő után (a lépés előtti másolat és az ismétlés; a meglévő bekezdéshez és a 6.7-hez nem nyúl); a meta-prompt „Feladatod” tesztelés-blokkja (a keret és a Napló-szabály); az `asdev-impl-improvement-from-spec` `SKILL.md` 5.4; az `asdev-common.md` 6. sablonja. A nem érintett sorok (6.4 mért értékek, `ale-spec-directory-structure.md`, `docs/`, nyitólapok) nem változtak. `lang-parity-check` (+ `--strict`), `docs-tree-check`, `product-text-check --check` zöld; a P2 a `tests/`-hez és a `prompts/`-hoz nem nyúl, így a T0-t nem futtattam újra (a P1 után zöld).
- 2026-11-20 — **E3, 1. futás: piros** (`20261120T131756Z-e2e`, `b8bde03`, 17,2 perc; 758 pass, 26 fail; a végigfutás 1,73 USD, ebből ismétlés 0,01). A lépés-ismétlés élesben működött: a `small-change.size` visszaállított munkaterületen újra futott (0,01 + 0,01 USD), és kétszer piros maradt. **Két ok:** (1) a 24 `T1/selftest/*/copilot` eset — „a(z) 'copilot' parancs nem található a PATH-on”: ez a munkamenet nem tölti be az `nvm`-et (a `copilot` a `~/.nvm/versions/node/v26.13.0/bin`-ben; a `20261120T114454Z-e2e`-ben ugyanezek zöldek) — környezeti ok, a következő futás a `PATH` kiegészítésével indul; (2) a `small-change.size` ellenőrzése (`e2e.py:253`) a `00` merge-commitjának szövegét várja (`^Merge branch 'feature/project-setup'`), ennek a futásnak a `00`-ja `Merge feature/project-setup: 00-project-setup`-ot írt — a lépés helyesen viselkedett (nincs commit, a `README.md` a munkafában, `HEAD` = `origin/main`), de az ellenőrzés a szülő lépés modell-választotta szövegén bukik; ezen az ismétlés nem segít (a `:248`-as párja ilyenkor üresen igaz). A számláló nullázva (0 zöld). **Megállás** (a végrehajtó skill 4. szakasza): a `:248` / `:253` ellenőrzés javítása a lista hatókörén túlmegy — a Felhasználó dönt.
- 2026-11-20 — a Felhasználó döntése a megállás után: „Javítsuk a körben” → **P1′** (`fix: bugfix-e2e-haiku-flaky P1′`): a `small-change` és a `small-change.size` ellenőrzése (`e2e.py:248`, `:253`) a `00` merge-commitjának szövege helyett a `HEAD` és az `origin/main` viszonyát nézi (a lépés előtt a `sync_main` pusholja a `main`-t, a `small-change`-nek a push tilos — a skill táblája: „Push ⛔ TILOS”): elfogadott változásnál eltér, a méret-őrnél egyezik. Mérve a megtartott `/tmp/alespec-e2e-hu-86cjbblt` mappán: `sc` eltér (`d5d6cc4` ≠ `271080e`), `sc-size` egyezik. A T0 zöld (454 pass, `20261120T135709Z-dev`); a négy kapu zöld. Az E3 számlálója nulláról indul; a további futások a `PATH` elején a `~/.nvm/versions/node/v26.13.0/bin`-nel.
- 2026-11-20 — **E3, 2. futás: piros** (`20261120T135911Z-e2e`, `b9bb60e`, 15,0 perc; 777 pass, 7 fail; a végigfutás 1,17 USD, ebből ismétlés 0,04). A T1 `copilot`-esetei (a `PATH`-tal) és a `small-change.size` (a P1′-vel) zöldek. A `06-implement` kétszer piros (0,04 + 0,04 USD): mindkét kísérlet a TB2 kapun helyesen megállt — a `tasks.md` három `[CHECK]` szelektora (`NormalizeSpaceTest.test_collapses_runs`, `…test_empty`, `WordCountTest.test_empty`; T012, T013, T015) nem létezik a projekt tesztjei között; ezeket a `03b` / `04` írta, és a `05` nem fogta meg. **A mérés:** a lépés-ismétlés a lépés saját ingadozását fogja, a szülő lépés pontatlanságát nem — ez a futás és az 1. futás `small-change.size`-a is ilyen volt. Az E3 eddig 1,73 + 1,17 = 2,90 USD; a két zöldhöz legalább még két futás kell (egyenként legfeljebb 3 USD), így a 6 USD-s határ túlléphető. **Megállás** (a lista 8.3 és a végrehajtó skill 4. szakasza): a Felhasználó dönt.
- 2026-11-20 — a Felhasználó döntése a 2. megállás után: „Egy zöld elég (Q2 → b)” — **az E3 elfogadása egy zöld végigfutásra szűkül** (a T0-esetekkel együtt; a `Q2` (b) lehetősége); a további futás legfeljebb 3 USD. A lista E3 sora és a 6.1 „két egymás utáni zöld” mondata ennek a döntésnek a fényében olvasandó (a lista szövege a végrehajtás alatt nem változik). A `framework-test` blokk változatlan (`type: e2e`).
- 2026-11-20 — **E3, 3. futás: zöld** — **a kör záró futása** `20261120T142317Z-e2e` (`56ef708`, tiszta munkafa; `--auto --plan`, `type: e2e`): a futott rétegek T0 (454), T1 (222), T1′ (87), végigfutás (21) — 784 pass, 0 fail, 0 skip; 18,0 perc (a becslés 20,1). **A végigfutás költsége 1,71 USD** (az első kísérletek kerete 2,00 USD-ből 1,71; az ismétlési kerete 1,00 USD-ből 0,00), a lépések ideje együtt 21,9 perc; **ismételt lépés nem volt**. A drága lépések: `07-validate` 0,44, `05-analyze` 0,39, `validate-quick-flow` 0,27. Az E3 három futása együtt 1,73 + 1,17 + 1,71 = 4,61 USD (a 6 USD-s határon belül). A futás a `PATH` elején a `~/.nvm/versions/node/v26.13.0/bin`-nel indult (a T1 `copilot`-selftestjéhez; ld. az 1. futást).
- 2026-11-20 — **E4:** `lang-parity-check` (+ `--strict`), `docs-tree-check`, `product-text-check --check`, `improvement-status.py --check` zöld (a P1, a P1′ és a P2 után), a teljes `--type auto` rétegei (T0, T1, T1′) a záró futásban zöldek. **Végrehajtás kész:** a lépés-ismétlés (`BF-D1`) élesben kétszer futott (az 1. futás `small-change.size`-a, a 2. futás `06-implement`-je), mindkétszer helyesen piros maradt — mindkét esetben a szülő lépés kimenete volt hibás, amit a lépés ismétlése nem javíthat (a `small-change.size`-nál ez az ellenőrzés hibája volt, a P1′ javította). **Nyitva marad** (nem tétel, a következő körnek jelzés): a szülő lépés ingadozása (pl. a `03b`/`04` nem létező `[CHECK]` szelektora) a végigfutást továbbra is pirosra viheti — ha ez gyakori, a következő lépés az ismétlés kiterjesztése a szülőre vagy az elágazási pontra.
- 2026-11-20 — beolvasztás a `main`-be (`/asdev-merge-and-release`): a `can-merge` zöld (a záró futás `20261120T142317Z-e2e`, `56ef708`), a `git merge --no-ff` ütközés nélkül; a lista fejléce `Master merge kész`. Issue-forrás nincs (nincs `Forrás:` sor).

## 8. Végrehajtási utasítás

1. `can-implement` kapu; a sorrend **P1 → P2**, csomagonként egy commit (`fix: bugfix-e2e-haiku-flaky Pk — …`),
   benne a 9. szakasz csomaghoz tartozó sorai.
2. A P1 után a T0 (`--type auto --level 0`) zöld, köztük az új eset; a végigfutás csak a `Q2` szerinti E3-ban fut.
3. **Megállás:** ha az ismétlés egy determinisztikus regressziót eltakarna (a `twice-red` eset szerint), vagy ha az E3 futásai
   együtt 6 USD fölé mennének (E3: 2 × 3 USD; egy közbülső piros futás után ez már a harmadik futásnál megtörténhet)
   — kérdezz.
4. A kör végén a keret tesztje a kör tervével; a futás azonosítója, költsége és ideje a Naplóba; piros futással nincs
   zárás.
5. **Jelzés, nem tétel:** a beolvasztás után az `improve-list26` a `git merge main` után a saját E10-ével zár — az a
   list26 `-tasks.md`-jének dolga, nem ennek a körnek.

## 9. Dokumentáció

Mérés (2026-11-20, `main` `7fbec5c`): `grep -rnE 'végigfutás|E2E_EFFORT|E2E_MODEL|Haiku|haiku'`, a validálás után
`'újrapróbál|retry|átmeneti hib|TRANSIENT|max-budget|2 USD|E2E_BUDGET|summary\.(md|json)'` is, a `docs/hu`,
`docs/en`, `README.md`, `README-HU.md`, `ale-spec-directory-structure.md`, `improvements/framework-development.md`,
a meta-prompt és az `improvements/improvement-prompts/` fájlokon (a `Q3` után: `'költség és az idő'` és `'Naplóba|Naplójába'` is).

| oldal | szakasz | változás | döntés | csomag |
|---|---|---|---|---|
| `improvements/framework-development.md` | 6.4 „Idő, ütemezés, költség” (`:165` az átmeneti hiba ismétlése, `:167` a modell, `:169` a keret) | `:165`: az átmeneti hiba ismétlése mellé a lépés-ismétlés (egyszer, a lépés előtti másolatról; a második bukás a futás bukása); `:167`: a „nagyobb modellre nem vált” mellé, hogy ugyanazzal a modellel egyszer ismétel; `:169`: a keret 2 USD + a külön, legfeljebb 1 USD-s ismétlési keret (`E2E_RETRY_BUDGET_USD`), és a `summary.md` összesítése a két keret költését együtt és külön is mutatja | `BF-D1`, `BF-D3` | P2 |
| `improvements/framework-development.md` | 6.5 „Az eredmény és a kör lezárása” (`:175`) | a `summary` jelölése: a kísérletek száma és költsége lépésenként | `BF-D2` | P2 |
| `improvements/framework-development.md` | 6.1 a rétegek táblája, az E2E sora (`:130`) | „legfeljebb 2 USD” → „legfeljebb 2 USD, egy lépés ismétlésére további legfeljebb 1 USD” | `BF-D3` | P2 |
| `improvements/framework-development.md` | 6.1 a rétegek táblája, a T0 sora (`:127`) | a végigfutás lépés-ismétlése egy hamis `claude`-dal, token nélkül (`T0/e2e-retry/<eset>`, `tests/lib/t0.py`) | `BF-D1` | P2 |
| `improvements/framework-development.md` | 6.4 mért értékek (`:171`) | nem érintett, mérve (mért adat, nem szabály) | — | — |
| `improvements/framework-development.md` | 6.6 „A végigfutás” (`:181`, a `:183`-as bekezdés) | egy új bekezdés a `:183`-as után (a lépés előtti másolat és az ismétlés; a meglévő bekezdéshez nem nyúl — a 14. lelet) | `BF-D1` | P2 |
| `ale-spec-directory-structure.md` | a `tests/` sora (`:26`) | nem érintett, mérve (a modell nem változik; a hamis `claude` a T0-eset ideiglenes mappájában él, nem a `tools/`-ban) | — | — |
| `improvements/meta-improve-prompts.md` | „A promptok aktuális állapota” | nem érintett, mérve (az összefoglalót a végrehajtó skill csak fő körnél kéri, `asdev-impl-improvement-from-spec` 5.2) | — | — |
| `improvements/meta-improve-prompts.md` | „Feladatod”, a tesztelés blokkja (`:524-526`: „legfeljebb 2 USD”) | „legfeljebb 2 USD, egy lépés ismétlésére további legfeljebb 1 USD” | `BF-D3` | P2 |
| `improvements/meta-improve-prompts.md` | „Feladatod”, a tesztelés blokkja (`:531-532`: „`e2e`-nél a költség és az idő is”) | „`e2e`-nél a költség, az idő és az ismételt lépések is” | `BF-D2`, `Q3` | P2 |
| `improvements/framework-development.md` | 6.5 „A kör végén” (`:179`) | ugyanígy: a végigfutásnál a költség, az idő és az ismételt lépések a Naplóba | `BF-D2`, `Q3` | P2 |
| `improvements/framework-development.md` | 5. a fejlesztői skillek táblája, az `asdev-impl-improvement-from-spec` sora (`:110`) | „`e2e`-nél a költsége a Naplóba” → „`e2e`-nél a költsége és az ismételt lépések a Naplóba” | `BF-D2`, `Q3` | P2 |
| `improvements/improvement-prompts/skills/asdev-impl-improvement-from-spec/SKILL.md` | 5. pont, 4. lépés (`:98-99`) | „`e2e`-nél a végigfutás költsége, ideje és az ismételt lépések is — a Naplóba” | `BF-D2`, `Q3` | P2 |
| `improvements/improvement-prompts/asdev-common.md` | 6. a lista sablonja (`:153`: „legfeljebb 2 USD, ~20 perc”) | ugyanígy | `BF-D3` | P2 |
| `docs/{hu,en}/model-selection.md` | `:18-19`, `:46-48`, `:74`, `:96` | nem érintett, mérve (a termék modell-beosztása) | — | — |
| `docs/{hu,en}/installation.md` | hu `:138`, en `:137` | nem érintett, mérve (a Copilot munkamenet-modellje) | — | — |
| `README.md`, `README-HU.md` | — | nem érintett, mérve (nincs találat) | — | — |
