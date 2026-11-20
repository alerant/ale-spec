# `bugfix e2e-haiku-flaky` — a végigfutás Haikuval ingadozik

> **Állapot:** `Specifikáció alatt` (2026-11-20) — felvétel; Q1–Q2 nyitva
> **Branch:** `bugfix/e2e-haiku-flaky`
>
> **A hiba** (a Felhasználó, 2026-11-20, az `improve-list26` záró tesztje után): a keret tesztjének végigfutása
> (`E2E`, Haiku, `effort: low`) egy változatlan keretre is többször piros, mindig más fázisban — egy `type: e2e`
> tervű kör lezárása így rendre több fizetős futást kér. A helyes viselkedés: változatlan keretre egy futás nagy
> valószínűséggel zöld, egy valódi regresszió pedig piros marad. A kör a `main` `7fbec5c`-ről indul.

## 1. Hatókör

**Benne van:** a végigfutás stabilitása — a `tests/lib/e2e.py` (a lépés futása, az újrapróbálás, az előszó), a
`tests/lib/config.py` (modell, effort, keret), a válaszlapok (`tests/answers/`), a futás összegzése
(`summary.md` / `summary.json`), és a hozzájuk tartozó leírás (`framework-development.md` 6.); a választott javítás
T0-esete (hamis `claude`-dal, token nélkül).

**Nincs benne:** a termék skilljei (`03a`, `05`, `07` …) és kapui — a mért bukások egy olcsó modell pontatlanságai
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
improve-list26 -- …`: üres); a két ág csak a `00`, a `09a` és a `09b` szövegében tér el.

**A minta nem új:** a `list24.2` záró végigfutása négyszer volt piros, az 5. lett zöld (a Napló: `20261022T100300Z`,
`…102551Z`, `…105251Z`, `…111048Z`, majd `20261023T062100Z-e2e` zöld; a végigfutások 1,35 + 1,79 + 1,35 + 1,08 + 1,57 =
7,14 USD). A pirosak: kétszer a `07-validate` (a Haiku a többlet-körben hibázott), egyszer a `05-analyze` (az első
iterációt `FAIL` nélkül írta; a Napló: „Modell-ingadozás”), egyszer egy elfogadatlan referencia-jegyzék (a T0) és
egy termékhiba (a `.gitignore` a review-diffben — javítva). A `list24.2` óta végigfutással záró kör nem volt.

**A forrás:**

- `tests/lib/config.py:32-40` — `E2E_MODEL = "haiku"`, `E2E_MODEL_ID = "claude-haiku-5-5"`, `E2E_EFFORT = "low"`,
  `E2E_BUDGET_USD = 2.0` (a Felhasználó döntése, 2026-10-19); `framework-development.md` 6.4: „Ha egy lépés Haikuval
  piros, a futás piros — nagyobb modellre nem vált”.
- `tests/lib/e2e.py:448` (a subagent-frontmatterek átírása Haikura, `low`-ra), `:471` (a fő munkamenet `claude -p …
  --model haiku --effort low --max-budget-usd <maradék>`).
- **Az újrapróbálás ma csak átmeneti hibára fut:** `tests/lib/e2e.py:58-60` (`TRANSIENT`: `No route to host`,
  `overloaded`, `status 5xx`, `rate limit` …, `TRANSIENT_TRIES = 3`), `:489-499` — egy lépés, amely lefutott, de az
  ellenőrzése modell-pontatlanság miatt piros, nem ismétlődik; a lánc a következő lépéseket „nem futott le: előtte
  bukott” jelöléssel kihagyja.
- **Az előszó** (`tests/lib/e2e.py:46-56`): „ne kérdezz … ha valami nincs benne, válaszd a keret alapértelmezését”.
  **A válaszlapok** (`tests/answers/`) a három helyzetből egyet sem fednek le: a `03a-write-code-plan.hu.md` a kötelező
  kaput nem említi; a `05-analyze.hu.md` csak a `Must fix`-ek javítását kéri; a `07-validate.hu.md` a spec-ütközést
  nem dönti el előre.
- A futás egy lépés-szintű pillanatképből indul: egy ág „az elágazási pontjának másolatán” fut
  (`framework-development.md` 6.6) — egy lépés ugyanarról a kiinduló állapotról újraindítható.

## 3. Döntések

**`BF-D1` — A cél és a határ.** A javítás a végigfutás modell-ingadozását kezeli úgy, hogy **egy valódi regresszió
továbbra is piros maradjon**: ami egy lépésben kétszer (vagy a választott mód szerint ismételten) bukik, az a
futás bukása. A termék skilljeihez és kapuihoz a kör nem nyúl (a mért bukások helyes szabályokon egy olcsó modell
pontatlanságai). Az irány (`Q1`) és az elfogadás (`Q2`) a Felhasználó döntése.

**`BF-D2` — Átlátható összegzés.** Bármelyik irány után a `summary.md` és a `summary.json` lépésenként kimondja, ami a
zöldhöz kellett (például az újrapróbálás tényét és a két kísérlet költségét) — egy zöld futás ne takarja el, hogy egy
lépés csak másodszorra ment át.

## 4. Kérdések

| # | kérdés | állapot | válasz → hová |
|---|---|---|---|
| `Q1` | **A javítás iránya.** (a) **lépés-szintű újrapróbálás**: egy lefutott, de az ellenőrzésén piros lépés **egyszer** újra fut ugyanarról a kiinduló állapotról (a szülő lépés pillanatképéről), a meglévő 2 USD-s keretből; ha másodszor is piros, a futás piros; a `summary` jelzi — **ajánlás**: a mért bukások mind más helyen, véletlenszerűen jöttek, egy ismétlés olcsó (csak a bukott lépés fizet), a valódi regressziót nem takarja el; (b) `E2E_EFFORT` `low` → `medium`: minden lépés pontosabb, de drágább (a 2 USD-be férése mérendő), és az ingadozást csak csökkenti; (c) a válaszlapok és az előszó bővítése a három látott helyzetre (a kötelező kapu lefuttatása, a gépi mezők, a spec-ütközés előre eldöntött válasza): olcsó, de csak a már látott helyzeteket fedi, és a skill helyett a teszt mondaná meg a teendőt; (d) nagyobb modell (Sonnet) nagyobb kerettel: a 2026-10-19-es döntés felülírása, többszörös költség. A lehetőségek kombinálhatók. | nyitva | — |
| `Q2` | **Az elfogadás.** Az ingadozás egy futásból nem mérhető. (a) a javítás után **két egymás utáni zöld végigfutás** a `bugfix` ágon (legfeljebb 2 × 2 USD), plusz a választott mód tokenmentes T0-esete — **ajánlás**: két zöld már különbség a mostani háromból nulla és a `list24.2` ötből egy zöldhöz képest, és a kör `type: e2e`-vel zár; (b) egy zöld végigfutás + a T0-eset; (c) három zöld (legfeljebb 6 USD). | nyitva | — |

## 5. Végrehajtási csomagok

| csomag | tartalom | döntés |
|---|---|---|
| **P1** — a javítás | a `Q1` szerint: `tests/lib/e2e.py` (és szükség szerint `config.py`, `tests/answers/`), a `summary` jelölése (`BF-D2`); a T0-eset hamis `claude`-dal (egy lépés első kísérlete piros, a második zöld → zöld, jelölve; kétszer piros → piros) | `BF-D1`, `BF-D2`, `Q1` |
| **P2** — a leírás | `framework-development.md` 6.4 (a modell / az újrapróbálás szabálya), 6.5 (az összegzés), 6.6; a 9. szakasz többi sora | `BF-D1`, `BF-D2` |

## 6. Elfogadási próbák

| # | próba | mérés |
|---|---|---|
| E1 | **A hibát reprodukáló próba** | a 2. szakasz mérése (a Felhasználó döntése: futtatás nélkül): három piros futás bájtra azonos fázisokon — a javítás előtti állapot |
| E2 | **A választott mód tokenmentesen** | a P1 T0-esete zöld (hamis `claude`: első kísérlet piros → második zöld → a lépés zöld, a `summary` jelöli; kétszer piros → a futás piros) |
| E3 | **A végigfutás a javítás után** | a `Q2` szerint (ajánlás: két egymás utáni zöld `--auto --plan` futás a `bugfix` ágon); az azonosítók, a költségek és az idők a Naplóba |
| E4 | **Kapuk** | `lang-parity-check.py` (+ `--strict`), `docs-tree-check.py`, `product-text-check.py --check`, `improvement-status.py --check` zöld; a teljes `--type auto` zöld |

### 6.1 Tesztelés

A kör a végigfutás saját kódját írja; a hibát csak a végigfutás méri, a választott mód logikáját a T0 tokenmentesen.
A típus a `Q2` válaszától függ: az ajánlott (a) / (b) válasznál a kör `type: e2e`-vel zár (a Felhasználó kérése), a
lenti blokk addig `auto`. Felmentett skip nincs.

```framework-test
type: auto
skip_exemptions: []
```

A `type: e2e` csak a Felhasználó kérésére: a végigfutás tokenbe kerül (legfeljebb 2 USD, ~20
perc), ezért a kör alapból a tokenmentes rétegekkel zár.

A `python3 tests/run-framework-test.py --auto --dry-run --plan improvements/improvement-cycles/bugfix-2026-11-20-e2e-haiku-flaky.md`
kimenete (2026-11-20):

```
Keret-teszt — típus: auto; terv: improvements/improvement-cycles/bugfix-2026-11-20-e2e-haiku-flaky.md (type: auto)
  rétegek: T0; T1; T1′
  mátrix (T0, T1): 6 platform × 2 prompt-nyelv × 2 projekt-nyelv × (izolált + 5 CI-ágens) = 144
  esetek: 760; becsült idő: 4.4 perc
```

(A becslés a `main` esetszámán; a `list25` záró `auto` futása mért időkkel 7,1 perc volt — `type: e2e`-nél ehhez a
végigfutás ~20 perce és legfeljebb 2 USD-je adódik.)

## 7. Napló

- 2026-11-20 — felvétel (`/asdev-report-bug`) az `improve-list26` záró tesztjének három piros végigfutása után; a
  reprodukció a Felhasználó döntésével mérés (a három futás és a `list24.2` négy piros futása, a bukott fázisok
  bájtra azonosak a `main`-nel). Nyitott kérdés: `Q1`, `Q2`.

## 8. Végrehajtási utasítás

1. `can-implement` kapu; a sorrend **P1 → P2**, csomagonként egy commit (`fix: bugfix-e2e-haiku-flaky Pk — …`),
   benne a 9. szakasz csomaghoz tartozó sorai.
2. A P1 után a T0 (`--type auto --level 0`) zöld, köztük az új eset; a végigfutás csak a `Q2` szerinti E3-ban fut.
3. **Megállás:** ha a választott mód egy valódi regressziót eltakarna (a T0-eset szerint), vagy ha az E3 futásai a
   2 USD-s kereten túlmennének — kérdezz.
4. A kör végén a keret tesztje a kör tervével; a futás azonosítója, költsége és ideje a Naplóba; piros futással nincs
   zárás.

## 9. Dokumentáció

Mérés (2026-11-20, `main` `7fbec5c`): `grep -rnE 'végigfutás|E2E_EFFORT|E2E_MODEL|Haiku|haiku'` a `docs/hu`,
`docs/en`, `README.md`, `README-HU.md`, `ale-spec-directory-structure.md`, `improvements/framework-development.md` és a
meta-prompt fájlokon.

| oldal | szakasz | változás | döntés | csomag |
|---|---|---|---|---|
| `improvements/framework-development.md` | 6.4 „Idő, ütemezés, költség” (`:167` a modell, `:169` a keret) | a `Q1` szerinti szabály (az újrapróbálás vagy az effort / a modell), kimondva, hogy a valódi regresszió piros marad | `BF-D1`, `Q1` | P2 |
| `improvements/framework-development.md` | 6.5 „Az eredmény és a kör lezárása” (`:175`) | a `summary` új jelölése | `BF-D2` | P2 |
| `improvements/framework-development.md` | 6.6 „A végigfutás” (`:181`) | ha a `Q1` az előszót / a válaszlapokat érinti: egy mondat | `Q1` | P2 |
| `ale-spec-directory-structure.md` | a `tests/` sora (`:26`) | ha a `Q1` a modellt érinti („on Haiku”): egy félmondat; különben nem érintett | `Q1` | P2 |
| `improvements/meta-improve-prompts.md` | „A promptok aktuális állapota” | a hibajavítás egy mondata (a fő kör összefoglalója nem kell; ha a skill a zárást kéri) | — | P2 |
| `docs/{hu,en}/model-selection.md` | `:18-19`, `:46-48`, `:74` | nem érintett, mérve (a termék modell-beosztása) | — | — |
| `docs/{hu,en}/installation.md` | `:138` | nem érintett, mérve (a Copilot munkamenet-modellje) | — | — |
| `README.md`, `README-HU.md` | — | nem érintett, mérve (nincs találat) | — | — |
