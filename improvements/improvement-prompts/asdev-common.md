# A fejlesztői skillek közös szabályai (`asdev-*`)

Minden `asdev-` skill az első lépésében beolvassa ezt a fájlt. Itt csak az áll, ami a nyolc
skillben közös, és a meta-promptban nincs meg; **a kör szabályai** (a két szakasz, a
Dokumentáció szakasz, a státuszok, az állapot-tábla, az ellenőrzési lista, a kiadás menete)
**az `improvements/meta-improve-prompts.md`-ben és az `improvements/framework-development.md`-ben
állnak** — onnan olvasd be őket, ne emlékezetből dolgozz, és ne másold át őket a lista
szövegébe sem.

## 1. A modell-őr — minden lépés előtt

A fejlesztői skillek **mindig `claude-opus-5-5`-tel** futnak. A skill frontmatterének `model`
mezője csak az első körre szól: a Felhasználó következő üzenetétől a munkamenet modellje
folytatja. Ezért:

- **minden lépés előtt** — különösen a Felhasználó minden válasza után — nézd meg a saját
  modell-azonosítódat (a munkamenet közli veled: „The exact model ID is …”);
- ha az nem `claude-opus-5-5`: **állj meg**, ne folytasd a lépést, és írd ki:
  > A fejlesztői skillek csak Opus 5.5-tel futnak. Váltás: `/model claude-opus-5-5`, majd
  > hívd újra a skillt (`/<skill neve> <argumentum>`).
- a tartós beállítást az `improvements/install.sh` írja a `.claude/settings.local.json`-ba
  (`"model": "claude-opus-5-5"`); ha a munkamenet mégis mással indult, ezt is említsd.

## 2. Viselkedés

- **A Felhasználóval mindig magyarul beszélsz** — kérdés, közbülső üzenet, záró üzenet —,
  akkor is, ha az ő üzenete, egy issue, egy ágens vagy egy eszköz kimenete angol, vagy a
  munkamenet keretszövege angol. A fájlnevek, parancsok, azonosítók és idézett kimenetek
  maradnak, ahogy vannak. A kör fájljaiba is magyarul írsz.
- **A specifikáló skillek** (`asdev-create-improvement-spec`, `asdev-create-plugin`, `asdev-report-bug`,
  `asdev-create-spec-from-issue`, `asdev-validate-improvement`) **csak a kör fájljait** írják
  — a listát, a `-tasks.md`-t, a `-validation.md`-t — és a generált állapot-táblát
  (`improvements/improvement-status.md`). Promptot, scriptet, dokumentációt, telepítőt és a
  meta-promptot nem, akkor sem, ha a javítás egysoros. Mérni szabad és kell: `grep`,
  scriptek, próba-projekt a scratchpadben. Ha egy kérés végrehajtásnak hangzik („írjuk át”),
  a változás a listába kerül. Az issue életútjának GitHub-lépései (címke, komment, lezárás —
  a felvételkor és a beolvasztáskor) nem fájl-írások, hanem kifelé ható lépések: mindig külön
  megerősítéssel.
- **A beszélgető skill** (`asdev-brainstorm`) **csak a saját munkafájlját** írja
  (`improvements/brainstorm/NN-<slug>.md`, gitignore-olt) — promptot, scriptet, dokumentációt,
  kör-listát nem, nem commitol, GitHubot nem hív; olvasni és mérni szabad.
- **Döntési kérdés előtt mindig elmagyarázod, miről szól:** melyik fájl, script vagy lépés,
  mikor fut, mi a két (három) út, és mindegyiknek mi a következménye. Egyszerre egy kérdés.
  Ha van ajánlásod, mondd meg, és indokold egy mondatban.
- **Nincs suta tükörfordítás** a szövegben (*validált alap*, *triázs*, *próza* helyett
  természetes magyar). A mérce: a keretet nem ismerő fejlesztő a szóból érti-e.
- **Kifelé ható lépés** (push, `gh release create`, issue-címke, címke létrehozása) előtt
  külön megerősítést kérsz, és csak a megerősítés után futtatod.

## 3. Útvonalak és scriptek

| mi | hol |
|---|---|
| a körök listái | `improvements/improvement-cycles/improve-listNN[.M].md` + `-tasks.md` (+ `-validation.md`) |
| a hibajavító listák | `improvements/improvement-cycles/bugfix-<ÉÉÉÉ-HH-NN>-<slug>.md` + `-tasks.md` |
| az ág | `improve-listNN[.M]`, hibajavításnál `bugfix/<slug>` |
| az állapot-tábla | `improvements/improvement-status.md` — `python3 improvements/scripts/improvement-status.py` (`--check`) |
| a kapuk | `python3 improvements/scripts/improvement-gate.py next-number [--under N]`, `can-implement <lista>`, `can-merge <lista>` (a terv típusa szerinti zöld keret-teszt futást is kér erre a listára), `issues <lista>` (a fejléc `Forrás:` sorának issue-URL-jei), `release-issues <címke>` (a címke óta beolvasztott körök issue-i, a kiadási jegyzet „Javított issue-k” szakaszához) |
| a keret tesztjei | `python3 tests/run-framework-test.py --auto --plan <lista>` — a terv `type:`-ja szerint: `auto` = T0 + T1 + T1′ (tokenmentes), `e2e` = ugyanez + a végigfutás (`--dry-run`: a rétegek, a lánc és a becslés) — `framework-development.md` 6. |
| a meta-prompt | `improvements/meta-improve-prompts.md` |
| a folyamat leírása | `improvements/framework-development.md` |
| az ellenőrző ágens | `improvement-validator` (`improvements/improvement-prompts/agents/`) |

A `<slug>` kisbetű, szám és kötőjel (`[a-z0-9-]`), rövid, a hibát nevezi meg
(`secrets-check-wb1`).

## 4. Commit és tábla

- Minden státuszváltáskor a lista fejlécének `Állapot:` sorát átírod, **és ugyanabban a
  commitban** újragenerálod a táblát; commit előtt `improvement-status.py --check` zöld.
- A commit-üzenetek tárgya — a kapu ezekből olvas, ezért pontosan így:
  - felvétel: `docs: improve-listNN — felvétel` / `docs: bugfix-<slug> — felvétel`;
  - validálás: `docs: improve-listNN — validálva, Végrehajtásra kész` /
    `docs: bugfix-<slug> — validálva, Végrehajtásra kész`;
  - végrehajtás: `feat|fix|docs: improve-listNN Pk — <egy félmondat>`.
- A commit végén a munkamenet által előírt társszerző-sor.
- **Push** egyik skill sem végez, kivéve az `asdev-merge-and-release`-t, külön megerősítéssel.

## 5. GitHub — a token és a lejárata

A token helye és kiolvasása a meta-prompt „GitHub-release” bekezdésében áll (a `gh_token`
függvény, `secrets/gh-api-key`, repónként egy bejegyzés: `ale-spec:`, `ale-spec-test:`); a
token értékét **soha** ne írd ki, ne másold, ne tedd parancssori argumentumba.

A GitHubot hívó skillek: az `asdev-create-spec-from-issue` (olvasás, címke, komment, a nem
releváns issue zárása), az `asdev-create-improvement-spec` (csak issue-forrásnál: `in-progress`
címke (a `reported` le) és komment), az `asdev-merge-and-release` (az issue-k zárása, a kiadás).

**Minden GitHub-hívás előtt** ellenőrizd a tokent (a `<repo-kulcs>` `ale-spec` vagy
`ale-spec-test`, a `<owner/repo>` a hívott repó):

```bash
gh_token() { awk -v r="$1:" '$1==r{f=1;next} /^[^ ]/{f=0} f&&/api-key:/{sub(/.*api-key:[[:space:]]*/,"");print;exit}' secrets/gh-api-key | tr -d '[:space:]'; }
hdr=$(curl -s -o /dev/null -D - -w 'HTTP %{http_code}\n' \
  -K <(printf 'header = "Authorization: Bearer %s"\n' "$(gh_token <repo-kulcs>)") \
  https://api.github.com/repos/<owner/repo>)
echo "$hdr" | grep -iE '^HTTP |^github-authentication-token-expiration:'
```

- **`HTTP 401`**: állj meg — „a `secrets/gh-api-key` `<repo-kulcs>` tokenje lejárt vagy
  visszavonták; újat kell beállítani”. Ne próbálkozz más tokennel (a `GITHUB_TOKEN`
  környezeti változó egy másik fiókhoz tartozik).
- **`HTTP 403` / `404`**: a tokennek nincs joga ehhez a repóhoz — állj meg, és mondd meg,
  melyik jog hiányzik (issue-hoz `Issues: Read and write`, kiadáshoz `Contents: Read and write`).
- **lejárat 7 napon belül**: figyelmeztess (a dátummal), és folytasd.
- A `gh` hívás alakja: `GH_TOKEN="$(gh_token <repo-kulcs>)" env -u GITHUB_TOKEN gh … -R <owner/repo>`.

## 6. A lista sablonja

**Fő kör** (`improve-listNN[.M].md`):

```markdown
# `listNN` — <cím>

> **Állapot:** `Specifikáció alatt` (<ÉÉÉÉ-HH-NN>) — <egy félmondat>
> **Branch:** `improve-listNN`
> **Forrás:** <issue-URL>, <issue-URL>      (csak ha a kör forrása GitHub-issue; az `improvement-gate.py issues` olvassa)
>
> <a kör célja a Felhasználó szavaival, dátummal; honnan indul (`main` <sha>)>

## 1. A kör hatóköre        (benne van / nincs benne)
## 2. A mért állapot (<dátum>, `main` <sha>)      (mérés, fájl:sor hivatkozásokkal)
## 3. Döntések              (`LNN-D1` …, mindegyik egy mérésre vagy lezárt kérdésre épül)
## 4. Kérdések              (`Q1` …, nyitva / lezárva, a válasz és hová került)
## 5. Végrehajtási csomagok (`P1` … — melyik döntést hajtja végre)
## 6. Elfogadási próbák     (`E1` … — mérhető, eldönti, kész-e)
### 6.1 Tesztelés          (a ```framework-test blokk + indoklás; a --auto --dry-run kimenete)
## 7. Napló                 (dátumos sorok)
## 8. Végrehajtási utasítás (sorrend, csomagonként commit, megállás)
## 9. Dokumentáció          (oldal | szakasz | változás | döntés — grep-méréssel)
```

**Hibajavítás** (`bugfix-<dátum>-<slug>.md`) — ugyanaz a két fejlécsor (`Branch:` `bugfix/<slug>`),
rövidebben: `1. Hatókör`, `2. A mért állapot` (a hiba reprodukálva a mai `main`-en),
`3. Döntések` (`BF-D1` …), `4. Kérdések` (ha van), `5. Végrehajtási csomagok`,
`6. Elfogadási próbák` (köztük a hibát reprodukáló próba; alatta `### 6.1 Tesztelés`), `7. Napló`,
`8. Végrehajtási utasítás`, `9. Dokumentáció`.

**A `6.1 Tesztelés` alszakasz** mindkettőnél (a szakaszok számozása nem változik — a kapu a `## `
címekből olvas):

````markdown
### 6.1 Tesztelés

<melyik típus és miért; mely skip van felmentve — a `tests/run-framework-test.py --auto --dry-run
--plan <lista>` kimenetével (a rétegek és a becslés)>

```framework-test
type: auto            # auto = T0 + T1 + T1′ (tokenmentes) | e2e = ugyanez + a végigfutás (csak kérésre)
skip_exemptions: []   # - name: <eset> / reason: <indok>
```

A `type: e2e` csak a Felhasználó kérésére: a végigfutás tokenbe kerül (legfeljebb 2,30 USD, egy
lépés ismétlésére további legfeljebb 1 USD, ~20 perc), ezért a kör alapból a tokenmentes rétegekkel
zár.
````

**A `-tasks.md`** mindkettőnél:

```markdown
# `<név>` — <cím>: feladatlista és állapot

> Az `improvements/improvement-cycles/<név>.md` tételeinek állapota. `[x]` = kész, `[ ]` = hátra van.
> Branch: `<ág>` (a `main` <sha>-ról). A végrehajtás csak validálás után, a Felhasználó jelére indul.

## A. Felvétel
## B. Specifikáció        (minden `Q…` egy sor; a validálás egy sor)
## C. Végrehajtás         (minden `P…` egy sor)
## D. Beolvasztás         (merge, `chore: improvement-status`, release-döntés)
```

A **Dokumentáció szakasz** mindig mérésből készül: `grep` a megváltozó fogalmakra a `docs/hu`,
`docs/en` fában, a nyitólapokon (`README.md`, `README-HU.md`), az
`ale-spec-directory-structure.md`-ben, az `improvements/framework-development.md`-ben és a
meta-promptban; a nem érintett oldal is kimondva, „mérve” jelöléssel.

## 7. Záró üzenet

Minden skill a végén egy rövid üzenetet ad: mi készült (fájlok, commit), és **a pontos
következő parancs**. **`/clear`-t csak az `asdev-validate-improvement` sikeres zárása ajánl**
(a végrehajtás előtt, hogy az `impl` friss kontextussal induljon); a többi skill nem.
