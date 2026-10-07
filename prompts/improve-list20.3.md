# `list20.3` — 20.3 improvement

> **Állapot:** `Specifikáció alatt` (2026-10-07) — felvéve a `list20.2` körön kívüli leleteiből
> **Branch:** `improve-list20.3`
>
> A kör a `list20.2` végrehajtása közben talált **elavult szövegeket** javítja: a skillek és ágensek leírásai (amit a platform a `/` menüben és a skill-listában mutat) részben a korábbi körök állapotát írják le. Végrehajtás nem indult.
>
> | téma | állapot | döntések | kérdés |
> |---|---|---|---|
> | 1. **elavult skill- és ágens-leírások** (`descriptions.json`, az ágensek frontmattere) | mérve | `L20.3-D1`–`D3` (javaslat) | `Q1`, `Q2` nyitott |
> | 2. **a demó projekt elavult `conventions.md`-je** (`alespec-demo`, külön repó) | mérve | — | `Q3` nyitott |
>
> *(Források: a `list20.2` 7. szakaszának „Körön kívüli leletek” sora; a Copilot `copilot skill list` kimenete (2026-10-07); `prompts/lang/{hu,en}/descriptions.json`; `prompts/agents-{hu,en}/*.md`. Branch: `improve-list20.3` az `improve-list20.2`-ről, mert annak a végrehajtására épül. Pipálólista: `prompts/improve-list20.3-tasks.md`.)*

---

## 0.1 A kör hatóköre

1. **A skill- és ágens-leírások.** A telepítő a skillek és ágensek `description` mezőjét (ágensnél a `role`-t is) a `prompts/lang/<projekt-nyelv>/descriptions.json`-ból írja be. Ezt a szöveget látja a felhasználó a `/` menüben és a platform skill-listájában, és ezzel illeszti a modell a felhasználó kérését a skillhez — egy elavult leírás tehát nem csak dísz: rossz lépést ígér, és rossz illesztést okozhat.
2. **A demó projekt** (`alespec-demo`, a keret próbáinak bemenete) `conventions.md`-je a régi ciklusvég-nevet és merge-módot írja — nem a keret része, de minden élő próba ebből indul.

**Nem tartozik ide:** a `list21` és a `list22` témái; a `list20.2` eredményei (azok a saját körükben lezárulnak).

## 2. A mért állapot (2026-10-07)

### 2.1 Elavult leírások

A `descriptions.json` mindkét nyelvi szelete (`hu`, `en`) ugyanazt a tartalmat hordozza (a kulcsok egyeznek, mérve); az alábbi hibák mindkettőben megvannak.

| kulcs | mit ír ma | mi a valóság | súly |
|---|---|---|---|
| `as-merge-deploy-test` | „a fő branch behozása → **post-merge teszt-kör (VP2: tesztek + Sonar)** → beolvasztás … → roadmap-lezárás. PR-kötelezettség esetén … az **as-create-pr → as-review → as-merge** láncra irányít” | merge előtti tesztkör nincs (a helyi `07` a kapu); a lépések: a fő branch behozása → verzió-léptetés → (ha van deploy-szekció) megerősítés, deploy, health-check, dev-teszt → beolvasztás megerősítéssel → roadmap-lezárás; a PR-es lánc `as-create-pr → as-merge` (az `as-review` megszűnt) | **hibás** — a Copilot skill-listája élőben ezt mutatta |
| `test-runner` (ágens) | „A 07-validate — és **közvetve a 09 re-validate** — hívja.” | a `09` re-validate ága megszűnt; a `test-runner`-t a `07` hívja (fallback-ként) | **hibás** — és a forrás frontmattere (`agents-{hu,en}/test-runner.md`, 3. sor) is ezt írja |
| `as-manual-test-plan` | „Előfeltétel: az analyze-report.md státusza 'PASS'.” | két egyenértékű belépő (MT1): teljes flow-ban az `analyze-report.md` `PASS`-a, quick-flow ciklusban a `tasks.md` `Implementálásra kész` / `Kész` státusza | **hiányos** |
| `as-analyze` | „… automatikusan javítja az ellentmondásokat. Létrehozza az 'analyze-report.md'-t (PASS/FAIL).” | a riport helye `analyze/analyze-report.md`, mellette iterációnként `analyze/iter-NN/analyze-task.md`; automatikusan csak a `Must fix` javul, a `Suggested` / `Nice to have` tételekről a felhasználó dönt | **pontatlan** |
| `reviewer`, `analyzer` (ágensek) | „A 07-validate skill hívja.” / „Az 05-analyze skill hívja.” | a `called_by` szerint a `validate-quick-flow`, illetve a `quick-flow` is hívja | **hiányos** |

### 2.2 Ami nem elavult (megnézve, marad)

- A `docs/{hu,en}/installation.md` 9. sora az `as-review-and-merge`-t egy **frissítési figyelmeztetésben** nevezi meg (régi projekt frissítése) — szándékos történeti utalás.
- A `full-flow.md` és a `self-healing-loops.md` „re-validate” szava a `07` saját újravalidálását jelenti, nem a megszűnt `09`-ágat.

### 2.3 A demó projekt

Az `alespec-demo` `conventions.md`-je (a `list20.2` 7. próbájában mérve): a `## Review and merge` szekció leírása a régi `/as-review-and-merge` parancsra hivatkozik (101. sor), a `## Merge stratégia` pedig `git merge --no-ff`-et ír, miközben az `as-merge-deploy-test` `--squash`-sal olvaszt be. Az élő próbát futtató ágens mindkettőt jelezte.

## 3. Döntések (javaslatok — a Felhasználó jóváhagyására várnak)

- **`L20.3-D1` — a leírások javítása a valóság szerint, mindkét nyelven.** A 2.1 öt sora; a `test-runner` ágens forrás-frontmatterének `description`-je is (hogy a forrás és a telepített szöveg ne térjen el). A leírás a skill **mai** lépéseit és bemenetét nevezi meg; belső hivatkozás (kör, döntés-azonosító) nem kerül bele.
- **`L20.3-D2` — egy átnézés a teljes `descriptions.json`-on.** A 2.1 a `list20.2` próbáiban előkerült eseteket sorolja; a végrehajtás első lépése minden kulcsot összevet a skill / ágens törzsével (lépések, bemenet, kimenet, előfeltétel, hívók), és amit még talál, ugyanebben a csomagban javítja (napló-sorral).
- **`L20.3-D3` — a hívók listája gépből (javaslat, `Q1`).** Az ágensek leírásának „X hívja” mondata ugyanazt mondja, mint a frontmatter `called_by` listája — ami kétszer áll, az elcsúszik. Lehetőségek: (a) a mondat kikerül a leírásból (a `called_by` a forrás); (b) a `lang-parity-check.py` (vagy egy új ellenőrzés) összeveti a leírásban megnevezett hívókat a `called_by`-jal.

## 4. Kérdések

| kérdés | mi múlik rajta | javaslat |
|---|---|---|
| `Q1` — a hívók a leírásban | a `D3`: kivesszük a „X hívja” mondatot, vagy gép őrzi | **(a)**: a leírás a feladatot mondja, a hívókat a `called_by` — egy adat, egy hely |
| `Q2` — gépi őr az elavult leírásra | egy általános ellenőrzés (pl. a leírásban megnevezett skill-nevek létező skillek-e, megszűnt nevek — `as-review`, `09d`, `VP3` — tiltólistán) | igen, a `product-text-check.py` mintájára egy kis tiltólista a megszűnt nevekre — olcsó, és a 2.1 két hibáját megfogta volna |
| `Q3` — a demó projekt | az `alespec-demo` külön repó; ez a kör javítsa-e (a próbák bemenete), vagy csak jelezze | a Felhasználó döntése — a keret fájlhatárán kívül esik |

## 5. Végrehajtási csomagok (a kérdések lezárása után véglegesítendő)

| csomag | tartalom | fájlok |
|---|---|---|
| `P1` | a leírások javítása (`D1`) és a teljes átnézés (`D2`) | `prompts/lang/{hu,en}/descriptions.json`, `prompts/agents-{hu,en}/test-runner.md` (és amit az átnézés talál) |
| `P2` | a hívók (`D3`, `Q1` szerint) és a gépi őr (`Q2` szerint) | a `descriptions.json`, illetve a választott ellenőrző script |
| `P3` | a demó projekt (`Q3` szerint) | `alespec-demo/conventions.md` — csak a Felhasználó döntése után |
| `P4` | meta-prompt: a `list20.3` tartalmi bekezdése | `meta-improve-prompts.md` |

**Minden csomag végén:** `lang-parity-check.py` (default + `--strict`) · `docs-tree-check.py` · `product-text-check.py` · `improvement-status.py --check` · a telepített `as-quick-flow` ≤ 445 sor mindkét nyelven · napló-sor · commit.

## 6. Elfogadási próbák (vázlat)

1. **(D)** Telepítés után a `as-merge-deploy-test`, a `test-runner` és a többi javított leírás a telepített frontmatterben a mai lépéseket írja (HU és EN projekt-nyelvvel); a `copilot skill list` az új szöveget mutatja.
2. **(D)** Ha a `Q2` igen: egy megszűnt név (`as-review`) a `descriptions.json`-ba visszaírva → az őr hibát ad.

## 7. Napló

| dátum | mi történt |
|---|---|
| 2026-10-07 | a kör felvéve a `list20.2` körön kívüli leleteiből (a Felhasználó kérése); branch: `improve-list20.3` az `improve-list20.2`-ről; mérve: a `descriptions.json` öt elavult / hiányos sora (2.1), a két nem elavult találat (2.2), a demó `conventions.md`-je (2.3) |
