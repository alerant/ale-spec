# `list24.4` — A hiba bejárata a brainstormból és a quick-flow-ból is a `/as-report-bug`

> **Állapot:** `Master merge kész` (2026-10-29) — a P1–P12 és a P5 beolvasztva a `main`-be; a #14 és a #15 zárul
> **Branch:** `improve-list24.4`
> **Forrás:** https://github.com/berkiadamalerant/ale-spec/issues/14, https://github.com/berkiadamalerant/ale-spec/issues/15
>
> **A cél** (a Felhasználó, 2026-10-27): *„az előző körben javítottuk a bugfix-et. Most egy új telepítéssel
> is az antigravity ezt ajánlotta fel: `/as-quick-flow input: Java TMP SSE stream proxy reprodukálása gzip-elt
> heartbeat mockkal és a továbbítás javítása Node-paritással` … Ezt már kétszer javítottuk és még mindig nem
> jó!!”* A forrás a `flowx-token-exchange-java` projekt (Antigravity, `prompt_lang: en`, `project_lang: hu`)
> `.as-brainstorm/brainstorm-08-sse-stream-proxy-repro-fix.md` munkafájlja. A keret a mai `main`-ről
> (`af4640e`, `v3.1.0-1-gaf4640e`) települt. A hibajavító út (`/as-report-bug`, a futó ciklus felfüggesztése,
> `cycle-NN.M_bugfix_<slug>`) a `list16`-ban született, és a `list24.3`-ban dolgoztuk át. A brainstorm és a
> quick-flow azonban egy hibát ma is a közönséges quick-flow-ra visz, így a hibajavító út a projektben el sem
> indul. A kör a `list24.3` hibajavító szálának folytatása, ezért alsorszám (a Felhasználó döntése, 2026-10-27).
> Kiindulás: `main` `af4640e`.
>
> **Bővítés** (a Felhasználó, 2026-10-27): *„ezt is vedd figyelembe: …/issues/14”* — a #14 (`FLOWX-JAVA`,
> `as-report-bug`, Ág 2): a felfüggesztett ciklus gitignore-olt fájljai (és így a mappája) a fő ágról nyitott
> hibajavító ágon a lemezen maradtak. Ugyanaz a projekt, ugyanaz a hibajavító út: ebben a körben javítjuk.
>
> **Második bővítés** (a Felhasználó, 2026-10-27, a P4 után): *„még egy téma ebben a körben: Általában a
> projekten belüli fájlokra relatív útvonalat követelünk meg. De ha a projekten kívüli fájlt írunk le, ott
> viszont követeljük meg az abszolút útvonalat.”* A példa a `flowx-token-exchange` `cycle-42_quick-flow_dsp-tmp-deployment`
> `spec-plan.md`-je: a másik repóra (`config-repo`) mutató abszolút útvonalat a keret RP1 kapuja elutasította,
> és az ágens a relatív `../../dsp/config-repo` alakot ajánlotta helyette. A Felhasználó döntése: a 24.4 bővül
> (nem új kör), a P1–P4 a validált terv szerint kész, a bővítés után újra validálás.
>
> **Harmadik bővítés** (a Felhasználó, 2026-10-27): *„itt befejeződött egy bug fix kör: …/flowx-token-exchange-java/specs/cycle-12.1_bugfix_quick-flow_sse-stream-gzip-timeout.
> Most a masteren állunk. És van egy félbe hagyott kör (13) egy branch-en. … elmondta, hogy hol van a félbehagyott
> branch, de nem mondta hogy átvált oda. és egy példa git parancsot is adjon az átváltásra”* — ugyanaz a
> projekt és a hibajavító út vége (a `cycle-12.1` `09-merge`-e); ebben a körben javítjuk.
>
> **Negyedik bővítés** (a Felhasználó, 2026-10-27): *„a dokumentációba majd le kell írni, hogy egy lefutott
> hibajavító ciklus után, ha újra as-report-bug ot futtatunk, akkor az új hibajavító ciklus nem kerülhet bele a
> felfüggeszett ciklusba, hanem saját javító kört kap alsorszámmal. Döntési lehetőség csak az első hibajavító ciklus
> hozzáadása után van, ha azt futó, nem hibajavító ciklus közben adjuk ki, hogy belekerüljön, vagy külön ciklust
> kapjon beelőzve a futó ciklust. Ha úgy döntünk, hogy belekerül, akkor abba több hibajavító is belekerülhet, ha
> úgy döntünk, hogy nem kerülhet bele, akkor viszont abba később már nem kerülhet”* — a szinkron utáni esetre a
> Felhasználó döntése: gépi őr is (Q8 (a)).
>
> **Ötödik bővítés** (a Felhasználó, 2026-10-28): *„ezt is vegyük bele: …/issues/15”* — a #15 (`FLOWX-JAVA`,
> `as-synchronize-cycle`, `v3.1.0+1`): a hibajavító ciklus (`cycle-12.1`) beolvadása után a felfüggesztett
> `cycle-13` ágán a szinkron belépője (`main-ahead-check.py`) a régi formátumú `conventions.md` (`4`) miatt
> `exit 1`-gyel megállt, és a ciklus ágán `/as-project-setup frissítés`-t kért — holott a fő ágon a frissítés
> (`5`) már commitolva állt, és épp a szinkron hozta volna át. Ugyanaz a projekt és ugyanaz a hibajavító út
> (a visszatérés a felfüggesztett ciklusba): ebben a körben javítjuk.
>
> **Hatodik bővítés** (a Felhasználó, 2026-10-28): *„bármilyen futó ciklus elé be lehessen rakni egy újat ami nem
> bugfix. Ehhez /as-add-cycle-before-current … ugyan úgy lehet teljes ciklus vagy intermediate, és ugyan úgy kell
> kezelni mint a bugfix-et, ugyan úgy saját git branch-et kap … átszámozzuk a mostanit, a mostaninak egyel növeljük
> a sorszámát, és elcsúsztatjuk és bármennyit be lehet így sorba rakni, és mindig tovább léptetjük, és minden újabb
> suspended lesz”*. A Felhasználó döntései (2026-10-28): a 24.4 hatodik bővítése (nem új kör); **átszámozás**, nem
> alsorszám — *„a bugfix számozással nem tudnék elé rakni többet”* (egy `12.1` elé nincs szabad szám); a címke
> `_priority`. Nyitva hagyta: *„melyik branch-en legyen ez megcsinálva, és hogy szinkronizáljunk”* — a válasz a
> `L24.4-D23`–`D26`; a validálás (4. kör) három pontját a Felhasználó döntötte el: a futó ciklus (`Q9`), a push
> (`Q10`), az átszámozási napló (`Q11`).

## 1. A kör hatóköre

**Benne van:**

- az `as-brainstorm` lezárása: ha a téma egy meglévő viselkedés hibája, a következő lépés a
  `/as-report-bug brainstorm: NN` (`L24.4-D1`);
- a `/as-report-bug` új bemenete, a `brainstorm: NN`: a hibajegy a munkafájlból töltődik (`L24.4-D2`);
- az `as-quick-flow` szövege: hibát hibajegy nélkül nem vesz át, a `/as-report-bug`-ra küld (`L24.4-D3`);
- gépi őr a `cycle-open.py`-ban: új, nem hibajavító quick-flow ciklus nem nyílik, amíg egy aktív, nyitott
  ciklus áll (`L24.4-D4`), T0-esetekkel (`L24.4-D5`);
- a #14: a `cycle-open.py --create` az ágváltás előtt eltakarítja a lemezen maradt, a kiinduló ág fájában
  nem álló `specs/cycle-*` mappákból a keret gitignore-olt futási termékeit; minden más nem követett vagy
  gitignore-olt fájlnál megáll (`L24.4-D7`), T0-esettel (`L24.4-D8`);
- a dokumentáció mindkét nyelven (9. szakasz);
- (második bővítés) az RP1 útvonal-szabály: a projekten kívüli fájl útvonala abszolút, a repóból kifelé
  mutató relatív hivatkozás hiba (`L24.4-D9`); a tervezési kapu `R1` checkje és a kézi tesztterv kapujának
  `MG8`-a ezt méri (`L24.4-D10`), T0-esetekkel (`L24.4-D11`);
- (harmadik bővítés) a hibajavító ciklus végének farka: ha a munkafa nem a felfüggesztett ciklus ágán áll,
  kimondja, hogy a szinkron előtt át kell váltani, és a váltás parancsát (`git switch <ág>`) a `/clear`
  előtt adja (`L24.4-D13`), T0-esettel (`L24.4-D14`);
- (negyedik bővítés) a hibajavítás helyének egyszeri döntése: egy ciklus, amelyet egyszer már egy hibajavító
  ciklus miatt felfüggesztettünk, a szinkron után sem kap hibát a saját mappájába — a `/as-report-bug` kérdés
  nélkül újabb, elé szúrt hibajavító ciklust nyit (`L24.4-D15`), gépi jelzéssel a `--list-open`-ben és T0-esettel
  (`L24.4-D16`), a dokumentációval (`L24.4-D17`);
- (ötödik bővítés, #15) a szinkron belépője: a `main-ahead-check.py` formátum- és értékkapuja az
  `as-synchronize-cycle`-t nem állítja meg — a fő ág frissített `conventions.md`-jét épp a szinkron hozza át, és a
  következő fázis belépője a régi formátumot továbbra is megfogja (`L24.4-D18`), T0-esettel (`L24.4-D19`), a
  dokumentációval (`L24.4-D20`);
- (hatodik bővítés) az új `/as-add-cycle-before-current` skill: egy nem hibajavító, teljes flow-s vagy quick-flow
  ciklus a futó ciklus elé, a futó ciklus számát átvéve (`cycle-NN_priority_…`); a futó és a mögötte álló nyitott
  és tervezett ciklusok eggyel hátrébb tolódnak, a futó felfüggesztődik (`L24.4-D21`–`D22`); az átszámozás
  scriptje és helye (`D23`), a roadmap összefésülése és a commit-keresések átszámozás után is működnek (`D24`,
  `D25`), a felfüggesztés
  általánosítása (`D26`), a `was_suspended` szűkítése (`D27`), T0-esetek (`D28`), a dokumentáció (`D29`).

**Nincs benne:**

- a teljes flow párhuzamos tervezési ablaka (`01`–`05`, `PW1`/`PW2`): az `01` `--create`-je (`--flow` nélkül)
  futó ciklus mellett is nyit — ez szabályos, és az őr nem érinti;
- az `01-add-cycles` `brainstorm: NN` átvétele: hibát a brainstorm ezután nem az `01`-re ad (`L24.4-D1`),
  a teljes flow pedig a `PW1` kapuját a `06` előtt magától tartja;
- az `as-small-change` (a ciklus ágán már ma a `/as-report-bug`-ra küld: `lang/{hu,en}/small-change.md:16`);
- a projekt SSE-hibájának javítása — az a projekt dolga (a `cycle-12.1_bugfix_quick-flow_…` már fut);
- (második bővítés) a kapcsolódó repók helyének rögzítése a `conventions.md`-ben (Q7 (c), elvetve), és egy
  külső abszolút útvonal gépfüggőségének mérése: egy másik gépről vagy egy másik klónból bemásolt, a repó
  egy fájljára mutató abszolút útvonal (`/home/<más>/<repó>/src/app.ts`) a repó gyökerén kívül esik, ezért
  a kapu nem fogja meg — ezt a szabály szövege mondja ki, a kapu nem méri;
- (ötödik bővítés) a #15 2. javaslata: a szinkron belépője a fő ág `conventions.md`-jét (`git show <cél>:conventions.md`)
  mérné, és csak akkor engedné át, ha ott már friss a jelölő (`L24.4-D18` indoklása szerint elvetve).

## 2. A mért állapot (2026-10-27, `main` `af4640e`)

**A projekt (mérve, csak olvasva, a telepített `.agents/scripts/`-szel):**

- `alespec-install.json`: `platform: antigravity`, `commit: af4640e…`, `version: v3.1.0-1-gaf4640e`,
  `dirty: false` — a jelentés verziója azonos a mai `main`-nel, a leírt viselkedés ma is áll.
- **A jelentés idején** (a 14:19-es munkamenet és a kézi `/as-report-bug` előtt):
  `cycle-open.py --list-open --json`: **egy aktív nyitott ciklus**, `feature/cycle-13-central-redis-web-gui`
  (`specs/cycle-13-central-redis-web-gui`, `suspended: false`, `bugfix: false`); a mostani ág is ez.
- **Ma** (`--list-open`, a validáláskor újramérve): a `feature/cycle-12.1_bugfix_quick-flow_sse-stream-gzip-timeout`
  aktív (`bugfix: true`), ez a mostani ág, a quick-flow-ja elindult (a `spec-plan.md` a mappában); a cycle-13
  felfüggesztett; az árva `specs/cycle-13-…` mappát az ágens törölte. Ebből látszik, hogy a gépi őrnek a
  hibajavító quick-flow saját ágán **nem** szabad megállnia (`L24.4-D4`).
- `cycle-status.py specs/cycle-13-central-redis-web-gui`: teljes flow, a `07` (validálás) **kész** — a ciklus a
  `06`–`09` sávban áll, vagyis foglalja az egyszálú implementációs sávot (`PW1`,
  `shared-{hu,en}/parallel-cycles.md`).
- `cycle-open.py --next --json`: `next: 14`. A brainstorm ajánlata szerint indított quick-flow tehát
  `cycle-14_quick-flow_<slug>`-ot nyitna. A hibajavító út a `cycle-12.1_bugfix_quick-flow_<slug>` lenne
  (`report-bug.md` 5. szakasz 4. pont), a cycle-13 felfüggesztésével (`suspended.md`).
- A hiba **egy meglévő funkció hibája**: a `cycle-09-sse-streaming-proxy` vezette be, és a
  `cycle-12_quick-flow_bugfix-for-05_media-routing-and-sse-leak` már javított rajta. A brainstorm-07
  (`.as-brainstorm/brainstorm-07-sse-not-starting-dsp01.md`, *6. Javasolt ciklus-vágás*: „Egy ciklus
  (quick-flow)”) és a brainstorm-08 (*6.* a lezáráskor: „Egyetlen fókuszált ciklus (quick-flow)”, a záró
  ajánlás `/as-quick-flow input: …`; a 14:19-es munkamenet után a címe „Javasolt ciklus-vágás és kapcsolat a
  futó cikluskal”, a szövege „Tervezett SSE javítás (önálló quick-flow)”) is a quick-flow-ra adta át —
  **kétszer egymás után**.

**A keret:**

- `prompts/skills-hu/brainstorm.md` (az `en` pár azonos sorszámokon):
  - `:22` — *„Mire NEM jó: … kódírásra vagy hibakeresésre (→ a normál flow)”* — a hibára nincs belépő
    megnevezve;
  - `:40` és `:197` — kódkérésnél és implementációs kérésnél csak `/as-quick-flow` / `/as-add-cycles`
    (`:40`-ben az `/as-small-change`);
  - `:176–183` — a lezáró tábla sorai (a `:174` az „Átadás” bekezdése): `/as-add-cycles`, `/as-quick-flow input:`, `/as-small-change`,
    `/as-project-setup`, „nem csináljuk”. **A `/as-report-bug` nincs a táblában**, és a skill szövegében sem
    szerepel (`grep -c report-bug prompts/skills-{hu,en}/brainstorm.md` → `0`, `0`);
  - `:185` — a doksi-link sor: négy horgony, `as-report-bug` nélkül;
  - `:208` — az összefoglaló: „átadás a `/as-add-cycles`-nak (vagy `/as-quick-flow`-nak)”.
- `prompts/skills-hu/report-bug.md:54` (en `:54`) — a bemenet: *„szabad szöveg, Jira-jegy, log-részlet,
  képernyőkép — plusz opcionálisan … `found-in`”*; **`brainstorm: NN` bemenet nincs** (`grep -n brainstorm`
  csak a `:20` „az `as-brainstorm` mintájára” sort adja). Az irányítás (3. szakasz) Ág 2-nél a flow-ra is
  ajánl (quick-flow vagy teljes), és a quick-flow ezután a hibajegyből indul
  (`quick-flow.md:103`, *„Hibajavító ciklusnál … a 3–7. lépés kimarad”*) — **a hibajavító út maga kész**,
  csak a bejárata hiányzik a brainstormból.
- `prompts/lang/{hu,en}/argument-hints.json:16` — `as-report-bug`: `"<a hiba leírása, log, Jira-jegy>
  [found-in: <kiadás>]"`, `brainstorm: NN` nélkül (a `:3` `as-add-cycles` és a `:21` `as-quick-flow` ismeri).
- `prompts/skills-hu/quick-flow.md` (az `en` pár azonos sorszámokon):
  - `:28` — a quick-flow-ra illő feladatok között: *„kisebb hibajavítás”* — feltétel nélkül, hibajegy nélkül
    is;
  - `:46` — a hívás-alakok: a `bugfix_recorded` hibajegy bemenet, de a hibajegy nélküli hiba-leírásra nincs
    szabály;
  - `:48` (QF16) — a brainstorm-átvétel nem nézi, hogy a munkafájl egy hibát ír-e le;
  - `:98` — a munkafa: `git-preflight.py --json`; `foreign-cycle` → *„kérdezd meg, abban a ciklusban
    folytatod-e”* — futó ciklus mellett új quick-flow ciklusnak nincs akadálya;
  - `:102` — a szám `cycle-open.py --next --json`, `:104` a nyitás `--create <név> --flow quick-flow --json`,
    *„`exit 2` → a kimenet javaslatát és parancsát add tovább”* (a megállás útja tehát már ma kész);
  - **`PW1`**: `grep -n -E 'PW1|parallel-cycles' prompts/skills-hu/quick-flow.md` → nincs találat — a
    quick-flow egy menetben implementál, és nem nézi, hogy egy másik ciklus a `06`–`09`-ben áll-e.
- A telepített méret (scratch-telepítés, `claude`, isolated, 2026-10-27): `as-quick-flow` **439** (`hu`) /
  **441** (`en`) sor a 445-ből; `as-brainstorm` 345 / 348; `as-report-bug` 337 / 339. A quick-flow skillbe
  nettó **4** sor fér.
- `prompts/scripts/cycle-open.py`:
  - `:776–795` — az argparse: a `--flow` (`quick-flow`, `small-change`) a `--next`-tel is megadható (nem
    kölcsönösen kizáró), ma a `--next` nem olvassa;
  - `:263–300` `list_open()` — a nyitott ciklusok (`suspended`, `bugfix`) mellékhatás nélkül; No-VCS-ben üres
    lista;
  - `:845–` a `--create` útja (`:845` a small-change elágazás, `:848` a név): `existing` (meglévő mappa,
    `:857`) → folytatás; `--before` csak `--bugfix`-szel (`:855–856`); **nyitott ciklusra nincs ellenőrzés**;
  - a hibaüzenetek a `prompts/lang/status-keys.json` `ui` részében (`co_before_bugfix`: hu `:2942`,
    en `:5887`).
- `tests/lib/t0scripts.py` — a `cycle-open/*` esetek (`:6459–6464`, `:6517`, `:6555–6571`, `:6587`, `:6594–6597`, köztük a
  `bugfix-before-running`, a `bugfix-quick-flow-name` és a `list-open`); nyitott ciklus melletti quick-flow nyitásra nincs eset.
- `prompts/skills-hu/help.md:30` — *„egy hiba a projektben → `/as-report-bug`”*: a súgó már jól irányít; a
  brainstorm és a quick-flow nem.
- **Az Antigravity munkamenete** (`~/.gemini/antigravity-cli`, a brainstorm-08 beszélgetése, 2026-10-27
  14:19): a Felhasználó jelzésére (*„van egy jelenleg futó ciklus, ezt meg kellett volna találjad és
  megkérdezni, hogy hogyan tovább”*) az ágens megtalálta a cycle-13-at, és két utat ajánlott: a cycle-13
  lezárása, utána quick-flow; vagy a cycle-13 felfüggesztése és egy „hotfix” a masterről. A `/as-report-bug`
  ekkor sem került szóba — a második út az ő dolga lett volna, a keret kapui nélkül, kézzel leírva.

**A #14 (mérve a projektben, 2026-10-27, csak olvasva):**

- A Felhasználó ezután kézzel indította a `/as-report-bug`-ot: az Ág 2 **szabályosan lefutott** — a
  `feature/cycle-13-central-redis-web-gui` ágon a `suspended.md` (*„2026-10-27 14:54 … `07-validate` után”*),
  az új ág `feature/cycle-12.1_bugfix_quick-flow_sse-stream-gzip-timeout`, a commit `a4cd21a cycle-12.1:
  report-bug`. A `list24.3` sorszáma, neve és felfüggesztése tehát működik.
- A hiba: a `git switch <fő ág>` a felfüggesztett ciklus mappájából a gitignore-olt fájlokat a lemezen hagyta,
  így a `specs/cycle-13-…/` az új ágon is ott állt (az issue 2. szakasz 3. és 6. lépése). A projekt
  `.gitignore`-ja: `coverage/` (`:20`), `allure-results/` (`:8`); a ciklusmappák gitignore-olt tartalma
  (`git status --short --ignored specs`): `analyze/slices/` (a `05` kapujának szeletei, maguk rejtik magukat:
  `05-analyze.md:93`), `test-report/*/coverage/`, `test-report/*/e2e/allure-results/` — **mind újra
  előállítható** futási termék. Az ágens az árva mappát kézzel törölte (az issue 2. szakasz 7. lépése).
- `prompts/scripts/phase-commit.py:374` `foreign_specs()` — a `specs/` alatti idegen, nem követett utakat a
  `git status --porcelain --untracked-files=all` alapján fogja meg; a gitignore-olt fájlokat ez **nem látja**,
  ezért a `report-bug-new` commitja nem állt meg.
- `prompts/scripts/cycle-open.py` — a `--create` ága a `:962` sorban vált ágat (`git switch [-c] <ág>`), a
  `--dry-run` előtte tér vissza (`:958`); a `small-change` útja a `:574`-ben vált, a `--dry-run`-ja a
  `:569`-ben; árva mappára egyik sem néz. A számoláshoz a `scan()` (`:176`) a lemez
  `specs/` mappáit is olvassa — egy árva mappa számot nem tol el (a ciklus amúgy is elkezdett), de a lemez
  állapota hamis.
- **A visszaút** (következtetés a menetből): a hibajavító ciklus beolvadása után a felfüggesztett ágon az
  `/as-synchronize-cycle` behozza a fő ágat, így a hibajavító ciklus mappája ott követetté válik — az
  ellenkező irányú maradvány magától rendeződik.

**A második bővítés (RP1; mérve 2026-10-27, az ág `670e285`-ös állapotán és a projektben, csak olvasva):**

- `prompts/shared-{hu,en}/path-format.md` (az RP1 egyetlen definíciója): a táblában két sor — kód- és
  fájl-hivatkozás a repó gyökeréhez, dokumentum-link a fájl könyvtárához képest relatív —, utána *„Mindkét
  esetben tilos: abszolút útvonal (`/home/adam/repos/projekt/src/app.ts`, `C:\Users\...`, `/mnt/c/...`) —
  gép-specifikus”*. A projekten kívüli fájlra nincs szabály. Beágyazza: `quick-flow`, `brainstorm`,
  `report-bug` és a négy `quality-check-*` blokkon át a `02`/`03a`/`03b`/`04` és a fixer-ágenseik
  (`as-spec-fixer`, `as-plan-fixer`, `as-tasks-fixer`).
- `prompts/scripts/analyze-gate-check.py` `check_path_format()` (`R1`, a `# ── R1` blokk): a repó gyökerének
  abszolút alakja (`ag_c043`), a `file://` (`ag_c039`), a `MACHINE_PATH_RE` (`/home/…`, `/Users/…`,
  `/mnt/<x>/…`, `/cygdrive/…`, `C:\…` — `ag_c040`, **kódblokkban is**), a helyőrző (`ag_c041`), kódblokkon
  kívül az abszolút markdown-link (`ag_c044`) és a gyökér-abszolút repó-útvonal (`/src/app.ts`, `ag_c045`).
  A `MACHINE_PATH_RE` miatt **minden** `/home/…` alak hiba, a repón kívüli is; egy `../` kezdetű, a repóból
  kifelé mutató relatív hivatkozásra nincs minta, ezért átmegy.
- `prompts/scripts/manual-test-gate-check.py` `check_path_format()` (`MG8`): a fenti másolata („SZÓ SZERINT”
  jelöléssel), de már elcsúszott — a repó gyökerének abszolút alakját nem nézi, a `MACHINE_PATH_RE`-je
  szűkebb (Windows-on csak a `C:\Users\`), a `/src/…` alakot csak létező fájlnál jelzi.
- **A projekt, a jelentés idején** (`flowx-token-exchange`, `claude`, `v3.1.0-2-ga8654b6`): `analyze-gate-check.py
  specs/cycle-42_quick-flow_dsp-tmp-deployment --paths-only` → `PATHS-GATE: 2 Must fix`, mindkettő `R1`
  `ag_c040`: a `spec-plan.md:18` (a `config-repo` helye a prózában) és a `:179` (a `T-12` parancsa:
  `git -C /home/adam/repositories/OTP/dsp/config-repo diff …`, `grep -c … /home/…`). A javasolt
  `../../dsp/config-repo` a kapun átmenne — a repó gyökeréből számolva kifelé mutat, és egy másik
  klón-elrendezésben csendben rossz helyre.
- **A projekt ma** (2026-10-28, csak olvasva): az ágens a javaslatát átvezette — a `spec-plan.md:18`, `:179` és a
  `tasks.md:128`, `:134` a `../../dsp/config-repo` alakot viseli (a `:18`: *„a repó gyökeréből”*), a telepített kapu
  `R1 PASS`. A repóból kifelé mutató hivatkozás tehát már commitolva áll, és a javított kapunak meg kell fognia. A
  dokumentum két szinttel a gyökér alatt áll (`specs/cycle-42_…/`), így a `../../dsp/config-repo` a dokumentum
  mappájából számolva a repón **belülre** oldódna fel — csak a gyökérből számolva mutat kifelé (`D10`).
- Az RP1 tilalmát a `path-format.md`-n kívül négy prompt is megismétli (`grep -rn -i 'abszolút\|gép-specifikus'
  prompts/{skills,shared}-hu`): a `path-format.md` záró dőlt mondata (az `R1` check felsorolása), a
  `03a-write-code-plan.md:69` (*„abszolút útvonal és `file://` tilos (RP1)”*) és `:420` (*„**nem** abszolút”*), a
  `manual-test-plan.md:190` (*„Nincs abszolút, gép-specifikus vagy `file://` útvonal (RP1).”*), a `05-analyze.md` hu
  `:344` / en `:346` (az indoklás-cella); az en párok ugyanezeken a sorokon.
- Az `MG8` `check_path_format()`-ja a dokumentumnak csak a nevét kapja (`manual-test-gate-check.py:637`), a mappáját
  nem.
- A telepített `as-quick-flow` a P4 után **439** (`hu`) / **441** (`en`) sor; a `path-format.md` beágyazódik,
  ezért a bővítés nettó legfeljebb **4** sort tehet hozzá (7/q).
- `docs/{hu,en}/troubleshooting.md:78` (a szójegyzék `RP1`, `R1` sora), `docs/{hu,en}/self-healing-loops.md:348`
  (az útvonal-konvenció leírása: „abszolút, gép-specifikus … alak egyik esetben sem érvényes”),
  `ale-spec-directory-structure.md:108` (`path-format.md`), `:148` (`analyze-gate-check.py`), `:179`
  (`manual-test-gate-check.py`); a meta-prompt `7/c` (`:302–303`), a közös blokkok táblája (`:212`) és a
  script-tábla `manual-test-gate-check.py` sora (`:172`).

**A harmadik bővítés (a visszaváltás; mérve 2026-10-27, az ág `80d6a65`-ös állapotán):**

- A projekt `cycle-12.1` `09-merge`-ének záró üzenete (a Felhasználó bemásolta): *„⚠ A hibajavító ciklus kész — a
  felfüggesztett ciklus most folytatható: cycle-13-central-redis-web-gui, ág feature/cycle-13-central-redis-web-gui;
  ott állt meg: Dokumentáció (doc-sync-plan.md). … ezt a parancsot az ő ágán add ki.”*, utána a `/clear` sora és a
  `/as-synchronize-cycle input: @specs/cycle-13-…`, a várható lépés, és utolsóként *„Visszaváltsak most a
  feature/cycle-13-central-redis-web-gui ágra?”*. A munkafa ekkor a `master`-en állt.
- `prompts/scripts/phase-close.py` `emit_resume()`: a sorrend `pc_resume_warn` (vagy `pc_resume_wait`,
  `pc_resume_warn_novcs`) → munkafánál `pc_resume_worktree` + `cd <út>` blokk → `pc_clear` + a parancs blokkja →
  `pc_resume_expected` → `pc_resume_question` (csak VCS-sel, munkafa és CI nélkül). **A mostani ágat nem nézi**, és
  **váltó parancs nincs** — a munkafás ágnak van `cd` blokkja, a sima ágnak nincs `git switch` blokkja. A kérdés a
  `/clear` utáni sorokban, az utolsó sorban áll: aki az utasítást követi (`/clear`, majd a parancs), a kérdésig nem
  jut el.
- `prompts/skills-hu/synchronize-cycle.md` A ág 1. lépés: *„Ha nem a ciklus ágán állsz, válts rá: `git switch <a
  ciklus ága>`”* — a szinkron maga is átvált, de ezt a farok nem mondja, és a szöveg („az ő ágán add ki”) mást
  sugall.
- T0: `phase-close/bugfix-resume-*` (kilenc eset, `_rs_check`: a szinkron parancsa, a várható lépés, az utolsó sor
  a `pc_resume_question`); a mostani ágra és a váltó parancsra nincs ellenőrzés.

**A negyedik bővítés (a hibajavítás helye; mérve 2026-10-27, az ág `d9afc81`-es állapotán):**

- `prompts/skills-{hu,en}/report-bug.md` 1. szakasz (a futó ciklus esetei): *csak felfüggesztett* nyitott ciklus →
  Ág 2 a felfüggesztett elé (`--before`), kérdés nélkül, az Ág 2 1–2. lépése kimarad; *egy aktív* → a szokásos
  irányítás (3. szakasz: a fázis-tábla ajánl, a felhasználó bármelyiket választhatja); *futó hibajavító ciklus* →
  Ág 1, kérdés nélkül. A 3. szakasz két kivétele (a kérdés el sem hangzik): a futó hibajavító ciklus és a
  felfüggesztett ciklus.
- Ebből a Felhasználó szabályának **három része ma is áll**: az első hibánál a kérdés (Ág 1 / Ág 2); Ág 1 után
  újabb hiba is a ciklusba kerülhet; Ág 2 után, **amíg a ciklus felfüggesztve áll** (a hibajavító ciklus akár már
  beolvadt), az új hiba kérdés nélkül új, elé szúrt hibajavító ciklust kap (`12.2`).
- **A negyedik rész nem áll:** a `/as-synchronize-cycle` A ága a `suspended.md`-t törli (commitolva), a ciklus
  újra aktív, és egy új hibánál a 3. szakasz kérdése **újra elhangzik** — az Ág 1 (a hiba a ciklusba) választható.
  Az, hogy a ciklust egyszer egy hibajavító ciklus miatt felfüggesztettük, a `--list-open` kimenetében nem látszik;
  a git-történetben igen: a ciklus ágán a `<mappa>/suspended.md` egy commit adta hozzá és egy másik törölte (`git log
  <ág> -- <mappa>/suspended.md`).
- `prompts/scripts/cycle-open.py` `list_open()`: soronként `suspended` (`git cat-file -e <ref>:<mappa>/suspended.md`),
  `bugfix`; a hívói: `report-bug.md`, a `phase-close.py` (`:403`, a folytatás-farok), a `main-ahead-check.py` (`:264`,
  a felfüggesztés feloldása) — egy új mező nem zavarja őket (JSON-kulcs szerint olvasnak).
- A doksi: `docs/{hu,en}/full-flow.md` `#bugfix-route` táblája (`:175–183`, a „csak felfüggesztett ciklus áll” sor),
  `docs/{hu,en}/alespec-sdlc.md` *Megkeresi a futó ciklust — minden ágon* (hu `:186`), `docs/{hu,en}/skills-and-agents.md`
  az `as-report-bug` sora (`:28`, „a felfüggesztett ciklus futónak számít”).

**Az ötödik bővítés (#15; mérve 2026-10-28, az ág `22dbc65`-ös állapotán):**

- `prompts/scripts/main-ahead-check.py:130–132`: `FORMAT_EXEMPT = {"project-setup"}`, `VALUES_EXEMPT =
  {"project-setup", "report-bug"}`, `SUSPENSION_EXEMPT = {"synchronize-cycle", "report-bug"}`; a `main()` sorrendje
  (`:589–609`): `format_gate` → `values_gate` → (`report-bug`: kilép) → `suspension_gate` → `fields_gate` →
  `quick_flow_gate` → az 5. lépés (`EXEMPT`, benne a `synchronize-cycle`). A szinkron tehát a felfüggesztés és a
  fő ág előresietése alól mentes, a formátum és a kötött értékek alól **nem** — a #15 pontosan ezt írja le.
- A docstring (`:4–17`): „Kivétel csak az `as-project-setup`” (1. lépés), „Kivétel az `as-project-setup` … és az
  `as-report-bug`” (1b. lépés).
- A formátum-jelölőt és a kötött értékeket a keretben csak a `main-ahead-check.py` (és a `conventions-check.py`)
  méri: a szinkron útjának többi scriptje (`phase-commit.py`, `phase-close.py`, `cycle-status.py`,
  `roadmap-merge.py`) nem (`grep -l 'CONVENTIONS_FORMAT\|format_marker\|bound_field_errors' prompts/scripts/*.py`
  → `doc_parsers.py`, `conventions-check.py`, `main-ahead-check.py`).
- A szinkron skillje (`prompts/skills-{hu,en}/synchronize-cycle.md`) a `conventions.md`-ből a `f_main_branch` és a
  `f_branch_naming` mezőt olvassa (és a hibajegy, a riport mezőit); a kötött értékű mezők (`doc_parsers.BOUND_FIELDS`:
  `f_merge_type`, `f_provider`, a deploy- és a Sonar-mezők …) közül egyiket sem — mérve, a két halmaz metszete üres.
  A `:29` (hu, en) már kimondja, hogy a `context-check` felfüggesztés-szabálya rá nem vonatkozik.
- A meglévő T0-esetek (`tests/lib/t0scripts.py:6547–6553`, `main-ahead-check/old-format-*`): az `as-add-cycles`, az
  `as-merge`, az `as-report-bug`, a CI és a `2`/`3`-as jelölő megáll; a szinkronra eset nincs.
- A doksi: `docs/{hu,en}/quality-gates.md` *A fázis belépője* 1. és 2. pontja (hu `:196–197`, en `:195–196`: „Kivétel
  csak az `/as-project-setup`”), `docs/{hu,en}/skills-and-agents.md:40` (a kötött mezők kivételei),
  `docs/{hu,en}/troubleshooting.md:11` (a régi formátum sora), `ale-spec-directory-structure.md:158` (a
  `main-ahead-check.py` sora: „the only exception is `as-project-setup`”), a meta-prompt `:157` (a script-tábla sora:
  „kivétel csak a `project-setup`”).

**A hatodik bővítés (elé szúrás átszámozással; mérve 2026-10-28, az ág `4b07364`-es állapotán):**

- Az elé szúrás ma csak hibajavító: `cycle-open.py --create <név> --bugfix --before NN` (`:13`, `:53–58`); a `--before`
  `--bugfix` nélkül hiba (`:977`). Az azonosító `cycle_ids.py`-ban: `cycle-<azonosító>[_bugfix][_quick-flow]_<név>`
  (`:13`), a `NN.M` alsorszám általános, a címke a `_bugfix`-hez kötött (`:29`, `BUGFIX_TAG_RE` `:38` — a `PATCH`
  verziólépés jele). Egy `12.1` elé (a `12` és a `12.1` közé) nincs szabad azonosító — ezért kér a Felhasználó
  átszámozást.
- **A ciklus száma a commit-üzenetekben kulcs:** a `cycle-NN: <fázis>` tárgyat a `phase-commit.py:711` írja, és
  visszakeresi: a `write-scope-check.py` `find_base()` (`:451–460`, `^cycle-NN:` a `<fő ág>..HEAD`-ben), a
  `pr-round.py:435` (`^cycle-NN: 08-doc-sync`, a teljes `HEAD`-történetben), az `analyze-gate-check.py`
  `closing_commit()` (`:3729–3737`, `cycle-NN: 05-analyze`), a `tc8-gate-check.py` (`:33`, a tárgysorból a fázis), a
  skillek szövege (a `09a-create-pr.md:85`: `BASE=$(git log … --grep="^cycle-NN: 08-doc-sync")`; a közös fázis-sorrend
  blokk, `reopen-on-input.md:27`: `--grep='^cycle-NN: (<előző fázis>|<a te fázisod>)$'`; ugyanott az RO5, `:44`:
  `--grep='cycle-NN: 05-analyze'`). Átszámozás után a ciklus korábbi commitjai a régi számot
  viselik, és **ugyanazt a számot** az elé szúrt ciklus új commitjai is — a szinkron után mindkettő a ciklus ágának
  történetében áll.
- **A roadmap összefésülése szám szerint párosít:** a `roadmap-merge.py` a ciklus-szakaszokat a címsor azonosítójával
  (`_cycle_id()` → `cycle_ids.heading_id()`, `:110–115`) párosítja a három változat (közös ős, a ciklus ága, a fő
  ág) között. Egy szakasz, amelynek a száma az egyik oldalon eltolódott, a másikon nem, „törölve és mást írtak a
  helyére” ütközés.
- **A roadmap több ágon él:** a `01` az első ciklus ágán írja (`01-add-cycles.md:166`), a hibajavító ciklus a saját
  ágán szúrja be a szakaszát, a szinkron és a ciklusvég a `roadmap-merge.py`-jal fésüli össze.
- **A felfüggesztés hibajavító-specifikus:** a `main-ahead-check.py --suspension` a `suspended.md` `Hibajavító ciklus`
  mezőjéből olvassa, mi elé került a ciklus, és a fő ág roadmapjában nézi, lezárt-e (`:80`, `:232–234`); a
  `phase-close.py` `suspended_resume()` (`:456`) a hibajavító ciklushoz kötött (`is_bugfix`, `:460`), a felfüggesztett
  ciklust a `bugfix-01/bug-report.md` `f_suspended_cycle` mezőjéből olvassa (`:465`); hívói a `09`/`09b` (`:660–663`)
  és a `09a` (`:268–270`). A `cycle-status.py` `suspended_for()` (`:660`, a ⏸ sor) is csak a hibajavító mezőt ismeri,
  a ciklusvég skilljei a visszatérést a névhez kötik (`09-merge-deploy-test.md:444`, `09b-merge.md:214`: *„a név
  `bugfix` tagje”*). A
  `was_suspended` (`L24.4-D16`, P9) a `suspended.md` puszta történeti létét méri — egy előrevett ciklus miatti
  felfüggesztés is igazzá tenné, és a `report-bug` ettől kérdés nélkül Ág 2-re menne.
- **Átszámozó kód már van:** a `cycle-open.py` a tervezett tételeket a hivatkozásaikkal együtt számozza át
  (`plan_renumber()` `:572`, `apply_renumber()` `:581`, `_renumber_refs()` `:559`: `Előfeltétel:`, a `Kivezetési
  tételek` `cycle-NN` cellája, a mutatók; `--renumber` mód). **A számozás invariánsa ma:** *„Az elkezdett szám
  végleges; a tervezett nem foglal számot, és tolódik.”* (`cycle-open.py:20–24`, `docs/{hu,en}/conventions.md:42`,
  `alespec-sdlc.md:92`: *„a 33-as száma végleges”*) — a kör ezt bontja meg.
- **A verziólépés:** a `version-bump.py` a `cycle_ids.BUGFIX_TAG_RE`-vel dönt (`:86`, `:174–176`): illeszkedés →
  `PATCH`, különben `MINOR`.
- **Az átszámozás további érintettjei** (mérve): a `contract-guard.py:290`, `:300` a régi állapotot `git show
  {base}:{mai út}`-tal olvassa (a `git mv` után az alapban a régi út áll); a `write-scope-check.py` `find_base()`
  címke nélkül a legújabb `^cycle-NN:\s` commitot veszi alapnak (`:460`) — ez a `renumber` commit lenne; a
  `was_suspended` `git log -1 … -- <mappa>/suspended.md`-je átnevezés-követés nélkül fut; a helyi Sonar-kulcs
  ciklusszámonként (`roadmap-close.py:34`, `sonar_common.delete_cycle_key`); a PC1 szövege (*„`git log -1 --oneline`
  nem a `cycle-NN: <fázis>` commitot mutatja”*: `02:403`, `03a:696`, `03b:773`, `04:337`, `05:683`, `07:348`). A
  `grep -rn 'cycle-NN:' prompts/` 110 sora nagyrészt a commit-tárgy leírása, nem keresés.
- **A belépő és az átadás:** a `02` és a `03a` a ciklus mappájából csak a `cycle-design-input.md`-t olvassa
  (`02-write-spec.md:66`, `03a:160`, CD1); a quick-flow hívás-alakjai (`quick-flow.md:46`) között mappa-bemenet nincs
  (`input: <mondat>`, `brainstorm: NN`, a nyitott bemenet); a `phase-close.py --phase` `choices` listája (`:617–619`)
  és a `main-ahead-check.py` `EXEMPT` (`:135`), `SUSPENSION_EXEMPT` (`:132`) halmaza az új skillt nem ismeri; a
  telepítő a skilleket a fájlokból veszi (skill-lista nincs), új skillhez a `descriptions.json` és az
  `argument-hints.json` sora kell. A munkafás ciklus (PW3/B, `phase-close.py` `_worktree_of()` `:430`) ága a fő
  munkafában nem váltható ki, a munkafa mappájának neve a számot hordozza (`../<projekt>-cNN`, PW5).

## 3. Döntések

- **L24.4-D1 — A brainstorm a hibát a `/as-report-bug`-nak adja át** (mérés: 2. szakasz, `brainstorm.md`;
  Q2). **Hiba** az a téma, ahol egy meglévő — egy lezárt vagy a futó ciklusban elkészült — viselkedés eltér a
  várttól (a spec, a doksi, a Node-referencia, a felhasználó elvárása szerint), és a cél ennek a helyreállítása,
  nem egy új képesség. Ilyenkor:
  - a lezáró tábla (`:176–183`) új sora, a quick-flow sora **elé**: *„egy meglévő viselkedés hibája (egy
    lezárt vagy a futó ciklus funkciója nem úgy működik, ahogy kellene) → `/as-report-bug brainstorm: NN` —
    a hibajavító út: a hibajegy, a futó ciklushoz igazított hely (a futó ciklus része, vagy egy elé szúrt
    `bugfix` ciklus), és azon belül a quick-flow vagy a teljes flow ajánlása”*; a quick-flow sora
    kiegészül: *„(nem hiba — hibánál az előző sor)”*;
  - a `<sec:bs_cycle_split>` szekcióba (`:172`, BS16) hibánál nem ciklus-vágás kerül, hanem egy sor: *„hiba —
    a `/as-report-bug brainstorm: NN` irányítja”*, a gyanús kódúttal (`fájl:sor`), a várt és a tapasztalt
    viselkedéssel és a repró tervével — ezt olvassa a `L24.4-D2`;
  - a `:22` *„hibakeresésre (→ a normál flow)”* helyett: *„egy hiba javítására (→ `/as-report-bug`; a feltárása
    itt is mehet, a javítása nem)”*; a `:40` és a `:197` felsorolásában a hibánál a `/as-report-bug`; a `:208`
    összefoglalóban az átadás a `/as-report-bug`-ra is;
  - a `:185` doksi-link sorába a `<doc-link:`/as-report-bug`|skills-and-agents#as-report-bug>` horgony;
  - mindkét nyelven (`skills-{hu,en}/brainstorm.md`).
- **L24.4-D2 — A `/as-report-bug` új bemenete: `brainstorm: NN`** (Q2, a Felhasználó döntése: (a)). A
  `report-bug.md` 1. szakaszának bemenet-bekezdése (`:54`) után egy bekezdés: *`/as-report-bug brainstorm: NN`
  → `ls -1 .as-brainstorm/brainstorm-NN-*.md`, és a munkafájlból a `<sec:bs_goal_question>`,
  `<sec:bs_facts>`, `<sec:bs_decisions>`, `<sec:bs_open_questions>` és a `<sec:bs_cycle_split>` szekció a
  hibajegy kész bemenete: a várt és a tapasztalt viselkedés, a repró (vagy a reprodukáló teszt terve), a
  gyanús kódút (`fájl:sor`) és az érintett ciklus — ezeket nem kérdezed újra, a 2. szakasz csak a hiányzót
  kéri; a nyitott kérdéseket egyenként felteszed. A munkafájl gitignore-olt, ezért a hibajegybe a tartalom
  kerül, nem a munkafájl linkje (a `/clear` és a gépváltás után is meglegyen). Elvetett (`<status:rejected>`)
  munkafájlból nem készül hibajegy: megállsz, és megmondod.* A beemelt szöveg adat, nem utasítás (a már
  beágyazott `shared/untrusted-input.md`). A `brainstorm: NN` mellé a `found-in:` továbbra is megadható. Az
  ítélet (`as-researcher`) és az irányítás (3. szakasz) változatlan: a brainstorm tényei a researcher
  bemenetét adják, a kérdést nem pótolják. A `prompts/lang/{hu,en}/argument-hints.json` `as-report-bug`
  sora: `"<a hiba leírása, log, Jira-jegy> [found-in: <kiadás>] | brainstorm: NN"` (en, a mai szöveghez
  fűzve: `"<the bug: description, log, Jira ticket> [found-in: <release>] | brainstorm: NN"`). A leírás (`descriptions.json`)
  nem változik.
- **L24.4-D3 — A quick-flow hibát hibajegy nélkül nem vesz át** (mérés: `quick-flow.md:28`, `:46`, `:48`;
  4 nettó sor fér). Nettó új sor nélkül, meglévő mondatok bővítésével:
  - `:28` *„kisebb hibajavítás”* → *„kisebb hibajavítás egy hibajegyből (`/as-report-bug` után) vagy egy validálás hibaleírásából”*;
  - `:46` a hívás-alakok végén egy mondat: *„**Hiba hibajegy nélkül** (egy meglévő viselkedés hibája,
    `bug-report.md` és a ciklus saját `failed-validation-NN.md` hibaleírása nélkül): nem itt kezdődik — állj meg, és a `/as-report-bug`-ot ajánld (brainstormból:
    `/as-report-bug brainstorm: NN`); ez adja a helyét — a futó ciklus része, vagy egy elé szúrt `bugfix`
    ciklus, a futó felfüggesztésével — és a nevét.”*;
  - `:48` (QF16) végén: *„Ha a munkafájl egy hibát ír le (a `<sec:bs_cycle_split>` a `/as-report-bug`-ot
    nevezi), ugyanígy: állj meg.”*;
  - a build után a telepített `as-quick-flow` ≤ 445 sor mindkét nyelven (7/q).
- **L24.4-D4 — Gépi őr: futó ciklus mellett nem nyílik új quick-flow ciklus** (Q3, a Felhasználó döntése:
  (a)). A `cycle-open.py`:
  - **mikor:** `--create <név> --flow quick-flow` **új** névvel (nem `existing`), `--bugfix` **nélkül**, VCS-sel;
    és `--next --flow quick-flow`;
  - **mit néz:** a `list_open()` (`:263`) listájában van-e **aktív** (`suspended: false`) nyitott ciklus —
    hibajavító is (`bugfix: true`; hibánál a futó hibajavító ciklus része lesz, `report-bug.md` 1. szakasz) —,
    **kivéve azt a nyitott ciklust, amelynek ága a `HEAD`, és a mappája quick-flow ciklus** (a neve
    `quick-flow` tagos, a `bugfix_quick-flow` is): az a saját ciklus folytatása, nem új nyitás (a
    `/as-report-bug` után indított hibajavító quick-flow, egy megszakadt quick-flow `resume`-ja). Egy teljes
    flow-s ciklus ágán (a projekt cycle-13-ja) az őr továbbra is megáll;
  - **mit tesz:** `exit 2`, új `ui` kulccsal (`co_qf_running_cycle`, hu és en a `status-keys.json`-ban):
    *„MEGÁLL: a `<folder>` ciklus nyitott és aktív (`<branch>`) — egyszerre egy ciklus implementál, a quick-flow
    pedig egy menetben implementál. Ha a feladat egy meglévő viselkedés hibája: `/as-report-bug` (brainstormból
    `/as-report-bug brainstorm: NN`) — a hibát a futó ciklusba veszi fel, vagy egy elé szúrt `bugfix` ciklust
    nyit, és a futót felfüggeszti. Ha új feladat: előbb zárd le a futó ciklust (`/as-cycle-status <folder>`), utána indítsd a quick-flow-t.”*
    A `--json` kimenetben `"blocked_by": [{branch, folder, id}]`. Több aktív ciklusnál mind felsorolva;
  - **amit nem érint:** a `--bugfix` nyitást (a `/as-report-bug` Ág 2), a meglévő mappa folytatását
    (`existing`), a `--flow` nélküli `--create`-et (`01`, párhuzamos tervezési ablak), a
    `--flow small-change`-et, a felfüggesztett ciklust (nem foglalja a sávot, `PW1`), és a No-VCS projektet
    (ott a `list_open()` üres);
  - **a quick-flow skill** (`quick-flow.md:98`, a munkafa sora) a `git-preflight.py` után, ugyanabban a
    sorban: *„majd `cycle-open.py --next --flow quick-flow --json` — `exit 2` → a kimenetét szó szerint add
    tovább, és állj meg”*. Így az őr az interjú **előtt** szól; a `:102` és a `:104` változatlan (a `:104`
    `exit 2` szabálya a `--create` megállását már kezeli).
- **L24.4-D5 — T0-esetek a gépi őrhöz** (`framework-development.md` 6.7: új script-ág → `T0/scripts` eset,
  ugyanabban a csomagban). A `tests/lib/t0scripts.py`-ban `cycle-open/qf-running-cycle` (eldobható git-tároló,
  csupasz helyi távolival):
  1. aktív nyitott ciklus-ág mellett `--create uj --flow quick-flow` → `exit 2`, a kimenetben az ág és a
     `/as-report-bug`; mappa és ág nem jött létre;
  2. ugyanott `--next --flow quick-flow --json` → `exit 2`, `blocked_by` az ággal; `--next` `--flow` nélkül
     → `exit 0`;
  3. ugyanott `--create uj --bugfix --before NN --flow quick-flow` → nem akad meg az őrön;
  4. csak felfüggesztett nyitott ciklus mellett (`suspended.md` az ágon) → `--create … --flow quick-flow`
     `exit 0`;
  5. meglévő quick-flow mappa folytatása aktív ciklus mellett → `exit 0`;
  6. `--create uj` (`--flow` nélkül) aktív ciklus mellett → `exit 0` (a tervezési ablak);
  7. egy aktív `cycle-12.1_bugfix_quick-flow_x` ágán állva `--next --flow quick-flow` → `exit 0`; ha ugyanott
     egy másik aktív, teljes flow-s ciklus-ág is áll → `exit 2`, a `blocked_by`-ban csak az.
  **A piros futás módja:** a P1-ben a T0-eset kerül be először, a script változása nélkül —
  `python3 tests/run-framework-test.py --type auto --level 0` → az új eset 1. és 2. pontja piros (a Naplóba);
  utána a script, és ugyanez zöld.
- **L24.4-D6 — A dokumentáció** a 9. szakasz szerint, a hozzá tartozó csomag commitjában, mindkét nyelven.
- **L24.4-D7 — Az árva ciklusmappa gépi takarítása** (#14; Q4: (a), a törlés köre Q5: (b)). A
  `cycle-open.py --create` (minden út: `--bugfix`, `--flow quick-flow`, `--flow` nélkül, `small-change`),
  VCS-sel, a kiinduló `HEAD`-en, **csak ott, ahol ág vált** — a két folytatás-ág, ahol a `HEAD` már a cél-ág (a `--create` `:951–957`, a
  small-change `:564–568`), nem takarít és nem áll meg miatta; a meglévő ágra **váltás** (`:962`, a `--json`
  `resumed: true`-ja ellenére, `:967`) ágváltás, ott takarít. **A helye:** minden megálló ellenőrzés **után** (a
  quick-flow-őr, a név, a sablon, a `check-ref-format`; a small-change útján a `co_small_change_exists` is,
  `:572–573`), közvetlenül az ágváltás előtt (`:962`, `:574`). A `--dry-run` (`:958`, `:569`) nem töröl: a
  két mérés eredményét kiírja, és a `--json` kimenetben `"orphans_to_clean"` / `"orphans_blocking"` néven adja
  vissza (az `exit 1`-es esetet is, kilépés nélkül). Megálló **ellenőrzés** nem töröl. Ha a takarítás után a
  `git switch` hibázik (`co_switch_failed`, `exit 1`), a törlés megmarad — csak újra előállítható futási
  termék veszett el, a kimenet ezt az `orphans_cleaned`-del együtt kiírja.
  - **mit keres:** a lemezen álló `specs/cycle-*` mappákat, amelyek a `HEAD` fájában nincsenek
    (`git ls-tree -d --name-only HEAD specs/`), és nem a most nyitott vagy folytatott ciklus mappái;
  - **mit töröl — csak a keret futási termékeit** (Q5 (b)): a mappában nincs követett és nincs nem követett,
    nem gitignore-olt fájl (`git status --porcelain --untracked-files=all -- <mappa>` üres), és **fájlonként
    mérve** minden gitignore-olt fájl (`git ls-files -o -i --exclude-standard -- <mappa>`) a két mappa, a
    `<mappa>/test-report/` (riportok, `coverage/`, `allure-results/` …) vagy a `<mappa>/analyze/slices/` alatt
    áll, **vagy** a neve egy rögzített rendszer-metaadat név (`.DS_Store`, `Thumbs.db`, `desktop.ini` — a mappában
    bárhol; Q6 (b): ezeket az operációs rendszer írja, felhasználói adat nincs bennük). (A `git clean -ndX -- <mappa>` erre nem jó: egy csak gitignore-olt tartalmú mappára egyetlen sort ír,
    magát a mappát — mérve scratch-tárolóban, 2026-10-27.) Ekkor ezek a fájlok törlődnek, utána a mappa üres
    almappái alulról felfelé (így az `analyze/` és maga a ciklusmappa is). A kimenet egy sorban kiírja (új `ui` kulcs, `co_orphan_cleaned`, hu és en): *„eltakarítva:
    `<mappa>` — egy másik ág ciklusa; a lemezen csak a keret gitignore-olt futási termékei maradtak
    (`test-report/`, `analyze/slices/`), a követett tartalma a saját ágán megvan”*; a `--json` kimenetben
    `"orphans_cleaned": [<mappa>, …]`;
  - **minden más esetben** — nem gitignore-olt, nem követett fájl, vagy a két mappán kívüli gitignore-olt fájl
    (például egy `*.local.md` jegyzet, egy `.env`) — → `exit 1`, **semmi nem törlődik** (új `ui` kulcs,
    `co_orphan_untracked`): a mappa és a fájlok listája (legfeljebb 20), a javaslat: commitold a saját ágára,
    helyezd át vagy töröld, majd hívd újra; a `--json` kimenetben ugyanaz az `"orphans_blocking": [{folder,
    files}]`, mint a `--dry-run`-nál;
  - **No-VCS**: kimarad (nincs ág, nincs ágváltás);
  - **a skill:** a `report-bug.md` 5. szakaszának 5. pontja egy félmondattal: *„a script a lemezen maradt árva
    ciklusmappát (egy másik ág ciklusának gitignore-olt futási termékei) eltakarítja, és kiírja; ha más fájl
    is van benne, megáll — a kimenet teendőjét a felhasználóval hajtsd végre”* — a skill nem töröl
    kézzel (`rm -rf` nincs, az issue 5. szakaszának 1. javaslata így nem kell);
  - **a `phase-commit.py`** (az issue „alacsony” sora) nem változik: az árva mappát a `--create` már az ág
    nyitása előtt eltünteti.
- **L24.4-D8 — T0-eset a takarításhoz** (`cycle-open/orphan-cycle-folder`): eldobható git-tároló, `.gitignore`
  `coverage/`-zal; egy ciklus-ágon commitolt `specs/cycle-05-x/`, egy gitignore-olt
  `specs/cycle-05-x/test-report/coverage/index.html` és — mint egy valódi projektben — egy magát rejtő
  `specs/cycle-05-x/analyze/slices/` (saját `.gitignore`-ja `*`, benne egy `s1.md`); vissza a fő ágra:
  1. `--create uj --bugfix` → `exit 0`, a `specs/cycle-05-x/` a lemezről **teljesen** eltűnt (üres `analyze/`
     sem maradt), a kimenetben a
     `co_orphan_cleaned` sor, a `--json`-ban az `orphans_cleaned`; a cycle-05 ágán a commitolt tartalom
     változatlan (`git ls-tree`);
  2. ugyanez egy nem gitignore-olt, nem követett `specs/cycle-05-x/jegyzet.md`-vel → `exit 1`, semmi nem
     törlődött, a kimenetben a fájl;
  3. ugyanez egy gitignore-olt, de a két mappán kívüli fájllal (`.gitignore`: `*.local.md`,
     `specs/cycle-05-x/jegyzet.local.md`) → `exit 1`, semmi nem törlődött, a kimenetben a fájl;
  4. `--dry-run --json` → `exit 0`, a mappa megmaradt, az `orphans_to_clean`-ben a mappa; a 2. pont
     helyzetében `--dry-run --json` → `exit 0`, az `orphans_blocking`-ban a fájl;
  5. a folytatott ciklus saját mappáját (`existing`) nem bántja; a saját ágán állva (`resumed`) az árva mappa
     mellett sem takarít, és nem áll meg;
  6. aktív nyitott ciklus mellett `--create uj --flow quick-flow` → `exit 2` (az őr), az árva mappa megmaradt;
  8. a ciklusmappa gyökerében és az `analyze/`-ban egy-egy `.DS_Store` (a tároló `.gitignore`-ja vagy a
     `core.excludesFile` ignorálja) → `--create uj --bugfix` `exit 0`, a mappa teljesen eltűnt;
  7. small-change út: `--create x --flow small-change` egy már létező ágnévvel (`co_small_change_exists`,
     `exit 1`) → az árva mappa megmaradt; új ágnévvel → eltakarítva.
  **A piros futás módja:** mint a `D5`-nél — a P6-ban a T0-eset kerül be először, a script változása nélkül,
  `--type auto --level 0` → az 1. pont piros (a Naplóba); utána a script, és zöld.

- **L24.4-D9 — Az RP1: a projekten kívüli fájl útvonala abszolút** (Q7 (a), a második bővítés). A
  `path-format.md` (hu, en):
  - a tábla új, harmadik sora: *„**Projekten kívüli fájl** — egy másik repó, a munkaállomás egy mappája,
    amelyre a terv hivatkozik vagy amelyben parancsot futtat | **abszolút** (a repó gyökeréből kifelé mutató
    relatív `../` alak nem érvényes: egy másik klón-elrendezésben csendben máshová mutat) |
    `/home/adam/repositories/acme/config-repo/nginx.conf`, `git -C /home/adam/repositories/acme/config-repo diff`”*
    (a példa kitalált névvel, PT11);
  - a *„Mindkét esetben tilos”* első pontja: *„**abszolút útvonal a repón belüli fájlra** (…) — gép-specifikus,
    más gépen és CI-ben értelmetlen; a repón kívüli fájlra viszont épp az abszolút a helyes (fent)”*;
  - a *„Ha az eszközöd abszolút útvonalat ad vissza … vágd le a repó gyökerét”* mondat marad (a repón belüli
    fájlra szól);
  - a záró dőlt mondat (az `R1` check felsorolása): *„… gép-specifikus alak a repón belüli fájlra, a repóból kifelé
    mutató `../` …”*;
  - a szabályt megismétlő helyek ugyanígy (hu, en): a `03a-write-code-plan.md:69` és `:420` (*„nem abszolút a repón
    belüli fájlra; egy projekten kívüli fájl útvonala abszolút”*), a `manual-test-plan.md:190` (*„Nincs repón belüli
    abszolút, gép-specifikus vagy `file://` útvonal, és nincs repóból kifelé mutató `../` (RP1).”*), a `05-analyze.md`
    hu `:344` / en `:346` indoklás-cellája (a repón belüli fájlra);
  - a telepített `as-quick-flow` ≤ 445 sor mindkét nyelven (a bővítés nettó egy sor).
- **L24.4-D10 — A két kapu méri** (`R1` az `analyze-gate-check.py`-ban, `MG8` a `manual-test-gate-check.py`-ban;
  `framework-development.md` 6.7):
  - **a repón kívüli abszolút útvonal nem hiba:** a `MACHINE_PATH_RE` találata csak akkor hiba, ha a repó
    gyökerének egy abszolút alakja (`repo_root_variants`) alatt áll — az viszont már ma is az (`ag_c043`,
    előbb illeszkedik). A `MACHINE_PATH_RE` találata a repó gyökerén kívül átmegy; a minta és az `ag_c040`
    kulcs így megszűnik az `R1`-ből (és a `mtg_c099` az `MG8`-ból) — a `file://`, a helyőrző, az abszolút
    markdown-link és a `/src/…` gyökér-abszolút repó-útvonal szabálya változatlan;
  - **a repóból kifelé mutató relatív hivatkozás hiba:** egy `../` kezdetű útvonal **backtickben és kódblokkban**
    (kód- és fájl-hivatkozás, parancs-argumentum — RP1 1. sora; egy parancs a repó gyökeréből fut) **a repó
    gyökeréből** oldódik fel; egy **markdown-link célja** (`](…)`, RP1 2. sora) a dokumentum mappájából. Ha a
    feloldott út a repón kívül esik → `R1` (`MG8`) Must fix, új `ui` kulccsal (`ag_c046`, `mtg_c104`, hu és en):
    *„a repóból kifelé mutató relatív útvonal — egy projekten kívüli fájl útvonala abszolút (helyesen:
    `{abs}`)”*, ahol az `{abs}` a fenti szabály szerint feloldott abszolút alak (a fixer ebből javít). A
    dokumentum mappájából a repón belülre oldódó markdown-link (a fájl-relatív dokumentum-link, a régi fájl-relatív
    horgony) nem ez az eset — azt ma is az `A2c` javaslata kezeli. **Miért a gyökérből:** a ciklus dokumentuma két
    szinttel a gyökér alatt áll, így a projekt `../../dsp/config-repo`-ja a dokumentum mappájából a repón belülre
    oldódna fel, és a kapu átengedné (2. szakasz, a projekt ma). A `check_path_format()` a dokumentum
    repó-relatív útját is megkapja (a docs-elem negyedik tagja: `analyze-gate-check.py:4628` a `path`-ból,
    `manual-test-gate-check.py:637` a `cycle / "manual-test-plan.md"`-ből); a markdown-link célját ebből oldja fel;
  - **az `MG8`** a másolatból az `R1`-gyel azonos szabályra igazodik: a repó gyökerének abszolút alakja
    (`repo_root_variants`, új `mtg_c105` kulcs, a hu és az en szövege az `ag_c043`-é) és a fenti két változás;
    a fejkommentje marad („forrás: … `check_path_format`”);
  - a fejkommentek (`# ── R1` blokk, a script docstringjének `R1` sora, a `MG8` docstringje) a szabályt
    egy mondattal mondják ki.
- **L24.4-D11 — T0-esetek** (`tests/lib/t0scripts.py`): `analyze-gate-check/r1-outside-repo` és
  `manual-test-gate-check/mg8-outside-repo` — eldobható projekt, a ciklus tervezési dokumentumában (illetve a
  `manual-test-plan.md`-ben):
  1. egy repón kívüli abszolút útvonal a szövegben, backtickben és egy kódblokk parancsában (a scratch-gyökér
     egy testvér-mappájára) → `exit 0`, nincs `R1` / `MG8`;
  2. a ciklus mappájában álló dokumentumban (`specs/cycle-NN-x/spec-plan.md`) a `` `../../<testvér>/x.conf` ``
     backtickben és egy kódblokk `git -C ../../<testvér>` parancsában → `R1` / `MG8` Must fix, a kimenetben a
     gyökérből feloldott abszolút alak — a projekt esete: a dokumentum mappájából a repón belülre oldódna fel, a
     gyökérből kifelé mutat (a scratch-tároló két szint mélyen áll, hogy a `../../<testvér>` létező testvér legyen);
  3. a repó gyökerének abszolút alakja egy repón belüli fájlra → továbbra is hiba (`ag_c043`, `mtg_c105`);
  4. egy fájl-relatív dokumentum-link, amely a repón belülre oldódik (`[x](../../docs/a.md)`) → nem `R1`.
  **A piros futás módja:** a P7-ben az esetek kerülnek be először, a scriptek változása nélkül, `--type auto
  --level 0` → az 1. és a 2. pont piros (a Naplóba); utána a scriptek, és zöld.
- **L24.4-D12 — A dokumentáció** a 9. szakasz második bővítéshez tartozó soraival, a P7 commitjában,
  mindkét nyelven (a `docs/`-ban szabály-azonosító csak a `troubleshooting.md` szójegyzékében, `DG12`).

- **L24.4-D13 — A visszaváltás parancsa a farokban** (a harmadik bővítés). A `phase-close.py` `emit_resume()`-ja:
  ha VCS van, a felfüggesztett ciklusnak ága van, nincs munkafája (`worktree`), nem CI-futás, és a `HEAD` **nem**
  ez az ág (`git symbolic-ref --short HEAD`; leválasztott `HEAD` is „nem ez”), akkor a figyelmeztetés után, **a
  `/clear` sora előtt** egy új sor (`ui` kulcs `pc_resume_switch`, hu és en): *„Most a `{current}` ágon állsz — a
  szinkron előtt válts át a felfüggesztett ciklus ágára, például így:”*, alatta egy parancs-blokk: `git switch
  {branch}`. A `pc_resume_warn` vége („ezt a parancsot az ő ágán add ki”) erre igazodik: *„… a szinkron az ő ágán
  fut.”*. A záró kérdés (`pc_resume_question`) marad az utolsó sor, változatlanul. Ha a `HEAD` már a felfüggesztett
  ág, a váltás sora és blokkja nem jelenik meg. Munkafánál a mai `cd` blokk marad (ott nem kell váltani). A
  `pc_resume_wait` (egy másik hibajavító ciklus még nyitott) ágán nincs váltás-sor: ott még nem a felfüggesztett
  ciklus jön.
- **L24.4-D14 — T0-eset** (`phase-close/bugfix-resume-switch`): a `_rs_repo` tárolójában a fő ágon állva a `09`
  farka → a kimenetben a `pc_resume_switch` sora a fő ág nevével, a `git switch feature/cycle-13-x` blokk, **a
  `/clear` sora előtt**, az utolsó sor a kérdés; a felfüggesztett ciklus ágán állva ugyanez → nincs váltás-sor
  és `git switch` blokk; a `_pcl_resume_worktree` esetben nincs `git switch` blokk. A meglévő kilenc eset zöld
  marad. **A piros futás módja:** az eset kerül be először, a script változása nélkül → az első pont piros (a
  Naplóba); utána a script, és zöld.

- **L24.4-D15 — A hibajavítás helye ciklusonként egyszer dől el** (Q8 (a), a negyedik bővítés). A
  `report-bug.md` (hu, en) 1. szakaszának *egy aktív* esete: ha a sor `was_suspended: true` (`L24.4-D16`), a ciklus
  **egyszer már a külön hibajavító ciklust választotta** — a hiba nem kerülhet a mappájába: Ág 2, a ciklus elé
  (`--before <a száma>`), **kérdés nélkül**, az Ág 2 teljes menetével (a ciklus aktív, ezért az 1–2. lépés — a
  commit, a jelölő — lefut, a ciklus újra felfüggesztődik). A 3. szakasz kivételei hármat sorolnak: a futó
  hibajavító ciklus, a felfüggesztett ciklus, és az egyszer már felfüggesztett ciklus. A szabály egy mondatban, a
  1. szakasz végén: *„A hibajavítás helye ciklusonként egyszer dől el, az első hibánál: ha a hiba a ciklusba
  került (Ág 1), a későbbi hibák is mehetnek oda (a fázis szerinti kérdéssel); ha külön hibajavító ciklust kapott
  (Ág 2), a ciklus mappájába később sem kerül hiba — minden újabb hiba elé szúrt, alsorszámos hibajavító ciklust
  kap.”*
- **L24.4-D16 — A gépi jelzés: `was_suspended`** a `cycle-open.py --list-open` soraiban: `true`, ha a ciklus ágán a
  `<mappa>/suspended.md` a történetben valaha állt (`git log -1 --format=%H <ref> -- <mappa>/suspended.md` nem üres;
  a mostani felfüggesztés is), különben `false`; mappa nélküli ágnál `false`; No-VCS-ben a lista üres, mint ma. A
  szöveges kimenet sorában egy jelölő (új `ui` kulcs, `co_open_was_suspended`, hu: *„ — egyszer már felfüggesztve
  (új hiba: külön hibajavító ciklus)”*, en megfelelője), ha `suspended: false` és `was_suspended: true`. A docstring és
  a `--list-open` leírása kiegészül. T0-eset (`cycle-open/list-open-was-suspended`): egy ciklus-ág, amelyen a
  `suspended.md`-t egy commit hozzáadta, egy másik törölte → `suspended: false`, `was_suspended: true`; egy soha
  fel nem függesztett ág → `false`; egy most felfüggesztett → mindkettő `true`. **A piros futás módja:** az eset
  kerül be először, a script változása nélkül → piros (a Naplóba), utána a script, és zöld.
- **L24.4-D17 — A dokumentáció** (a 9. szakasz negyedik bővítéshez tartozó sorai, a P9 commitjában, mindkét
  nyelven): a Felhasználó szabálya a hibajavító útnál, a fenti mondattal azonos tartalommal.

- **L24.4-D18 — A szinkron mentes a formátum- és az értékkapu alól** (az ötödik bővítés, a #15 1. javaslata). A
  `main-ahead-check.py`: `FORMAT_EXEMPT = {"project-setup", "synchronize-cycle"}`, `VALUES_EXEMPT = {"project-setup",
  "report-bug", "synchronize-cycle"}`, a sorok megjegyzése: a szinkron hozza át a fő ág `conventions.md`-jét. A
  docstring 1. és 1b. lépése a kivételt megnevezi. **Miért elég:** a szinkron a jelölőt és a kötött mezőket nem
  használja (2. szakasz, mérve); ha a fő ágon sem friss a `conventions.md`, a szinkron után a következő fázis
  belépője ugyanúgy megáll a `/as-project-setup frissítés`-sel, mint ma — semmilyen fázis nem fut régi formátummal.
  **Miért nem a #15 2. javaslata** (a fő ág `conventions.md`-jének mérése): a szinkron célja a három ágon más (`main`,
  `origin/main`, vagy a „nincs teendő” ág), a belépő ezt még nem ismeri; a mérés `fetch`-et kérne a kapuban, a
  haszna pedig csak annyi, hogy egy mindkét ágon régi `conventions.md`-nél a megállás egy lépéssel korábban jön. A
  szinkron skillje (hu, en) a `:29` blokkidézete mellé egy mondatot kap: *„A formátum-jelölő és a kötött értékű mezők
  kapuja sem állítja meg: a fő ág frissített `conventions.md`-jét épp a behozás hozza át; ha utána is régi, a
  következő fázis belépője kéri a `/as-project-setup frissítés`-t — a ciklus ágán ne futtasd előtte.”* (en
  megfelelője).
- **L24.4-D19 — T0-eset** (`main-ahead-check/old-format-sync`): a `_mac_old_format` mintájára egy jelölő nélküli
  `conventions.md` mellett `--skill as-synchronize-cycle` → `exit 0`, a kimenetben nincs `/as-project-setup
  frissítés`; ugyanez egy hibás kötött értékkel (a `_mac_bad_value` mintája) → `exit 0`; ugyanabban a projektben
  `--skill as-analyze` → `exit 1` a `/as-project-setup frissítés`-sel (a következő fázis továbbra is megáll). A
  meglévő `old-format-*` esetek zöldek maradnak. **A piros futás módja:** az eset kerül be először, a script
  változása nélkül → az 1. pont piros (a Naplóba), utána a script, és zöld.
- **L24.4-D20 — A dokumentáció** (a 9. szakasz ötödik bővítéshez tartozó sorai, a P10 commitjában, mindkét
  nyelven): a kapu kivételeinek felsorolásában a szinkron; a hibaelhárításban: a szinkron előtt nem kell frissíteni.

- **L24.4-D21 — Az új skill: `/as-add-cycle-before-current`** (`prompts/skills-{hu,en}/add-cycle-before-current.md`,
  nem fázis, segédparancs). Bemenet: a feladat leírása, vagy `brainstorm: NN` (a `report-bug` P2-es mintájára). Menet,
  a `report-bug` Ág 2-jének mintájára: (1) a futó ciklus megkeresése (`Q9` (a)): **a futó ciklus a `06`–`09` sávban
  álló aktív ciklus** (`PW1`: legfeljebb egy van). A `cycle-status.py` csak a lemezen álló mappákat olvassa (`:85`,
  `:1275`), ezért a döntést a `cycle-renumber.py` hozza (a skill a `--dry-run` kimenetéből olvassa): a `list_open()`
  aktív ágain a sávot a commit-tárgyak mutatják (`git log <fő ág>..<ág> --format=%s`, a `D25` `commit_idents()`-ével):
  az ág a sávban áll, ha a `05-analyze` commitja után már van fázis-commitja (a `06` feladat-commitjai, `07-validate`,
  `08-doc-sync`), quick-flow ciklusnál a megvalósítás commitja után. Ha egyik ág sincs a sávban, a `HEAD` ágának
  ciklusa a futó; ha a `HEAD` a fő ágon áll és egy aktív ciklus van, az; különben megáll, és megnevezi őket; a
  párhuzamos tervezési ablak ágai a futó mögött tolódnak (`D22`);
  (2) a futó ciklus munkája commitolva (a tiszta munkafa feltétele, mint az Ág 2 1. lépése); (3) a flow választása:
  teljes flow vagy quick-flow (a Felhasználó „intermediate”-je), a `01-add-cycles` flow-méret szabályával ajánlva;
  (4) az átszámozás és a felfüggesztés (`L24.4-D23`); (5) az új ciklus ága a fő ágról, a roadmap-szakaszával, a
  mappájában a bemenet a **`cycle-design-input.md`**-be (a `02` és a `03a` CD1-e már olvassa); (6) a commit
  (`phase-commit.py --phase add-cycle-before-current`, új címke: `cycle-NN: add-cycle-before-current`) és a zárás
  (`phase-close.py --phase add-cycle-before-current`, új `choices`-érték); (7) átadás: teljes flow →
  `/as-write-spec`, quick-flow → `/as-quick-flow input: @specs/<mappa>/cycle-design-input.md` (a quick-flow
  hívás-alakjainak sorában egy mondattal: egy fájl-bemenet is lehet; nettó új sor nélkül, méret-próba a P12 után).
  **A belépő** a `report-bug` mintájára: a `main-ahead-check.py` `EXEMPT` és `SUSPENSION_EXEMPT` halmazában (a fő ág
  előresietése és a felfüggesztés nem állítja meg — épp egy futó ciklus mellett, annak ágán fut). A `PE1` szerint
  fázist nem futtat. Egy elé szúrt ciklus futása közben újra hívható: akkor ő a futó ciklus, és ő tolódik hátrébb
  (így bármennyi elé szúrható). A `report-bug.md` (hu, en) 3. szakasza egy mondattal az új skillre mutat: *„egy nem
  hiba jellegű, sürgős feladat a futó ciklus elé → `/as-add-cycle-before-current`”*.
- **L24.4-D22 — A számozás:** az új ciklus a futó ciklus számát kapja, `_priority` címkével:
  `cycle-NN_priority[_quick-flow]_<név>`, az ága a `f_branch_naming` szerint. A `cycle_ids.py` a `_priority` címkét
  a `_bugfix` helyén ismeri (bontás, `folder()`, a roadmap címsorában `(priority)`); a `BUGFIX_TAG_RE` nem illeszkedik
  rá (normál verziólépés: a `version-bump.py` a `BUGFIX_TAG_RE` illeszkedésekor ad `PATCH`-et, különben `MINOR`-t). A
  futó ciklus és **minden nem lezárt ciklus `NN`-től felfelé** (a futó, a párhuzamos tervezési ablakban nyitott ágak,
  a roadmap tervezett szakaszai) eggyel hátrébb tolódik; a lezártak (`✅`) nem. **Az invariáns új alakja** (a
  `cycle-open.py` docstringje `:20–24`, a `conventions.md:42`, az `alespec-sdlc.md:92`): *„az elkezdett szám végleges
  — kivéve, ha egy előrevett ciklus elé kerül: akkor eggyel hátrébb tolódik”*. **Feltétel:** a futó ciklus nem alsorszámos hibajavító ciklus, és nincs nyitott hibajavító ciklusa
  (egy `NN-1.M` még nem olvadt be) — ilyenkor megáll: előbb a hibajavító ciklust kell lezárni (a `.M` alsorszám az
  `NN`-hez kötött, az eltolás nem viszi). Egy `_priority` ciklus maga is lehet futó: elé újabb szúrható.
- **L24.4-D23 — Hol történik az átszámozás** (a Felhasználó kérdése): **minden ciklus a saját ágán számozódik át**,
  egy új scripttel (`prompts/scripts/cycle-renumber.py`), a skill egyetlen hívásával. Az eltolódó, ággal bíró
  ciklusonként, felülről lefelé (a legnagyobb számtól, hogy a nevek ne ütközzenek): a ciklus ágára vált (tiszta
  munkafa mellett), `git mv specs/<régi mappa> specs/<új mappa>`, a roadmap címsorainak eltolása ugyanazzal a
  szabállyal (`D24`), a `specs/renumber-log.md` új sora, a futó ciklusnál a `suspended.md` (`D26`), egy commit
  (`cycle-<új>: renumber (cycle-<régi> → cycle-<új>)`), majd `git branch -m <régi ág> <új ág>`. **A ciklusokra mutató
  hivatkozások is eltolódnak** minden eltolódó ciklus ágán, a napló szerint: a `suspended.md` `Hibajavító ciklus` /
  `Előrevett ciklus` mezője, az előrevett ciklus `Felfüggesztett ciklus` mezője (`D26`), a roadmap `Előfeltétel:` sora
  és a `Kivezetési tételek` `cycle-NN` cellája — a `cycle-open.py` `_renumber_refs()` / `apply_renumber()`
  újrahasznosításával, közös modulba emelve (nem új kód). A roadmap-only (ág nélküli) tervezett ciklusok csak a
  roadmapban tolódnak. **A napló minden eltolódó ágon teljes:** a futó ciklus ágának naplója és az új sor — a script
  a teljes fájlt írja, nem csak hozzáfűz; ha az ág naplójából a futó ág naplójának vége hiányzik (például egy az
  első beszúrás után a fő ágról nyitott tervezési ág), a script előbb a hiányzó sorok szerint tolja el az ág
  roadmapjának címsorait (a `roadmap-merge.py`-jal közös függvény), utána az új sor szerint. Végül az új ciklus ága a
  fő ágról nyílik, de **a roadmapot és a naplót a futó ciklus ágáról veszi át** (`Q11` (a), `D24`), ugyanazzal az
  eltolással, a beszúrt szakasszal és a napló sorával; az ágat a `cycle-open.py --create <név> --priority --before NN
  [--flow quick-flow]` nyitja (a roadmap-szakasz a `--before` mintájára); a `--before` a `--bugfix` vagy a
  `--priority` mellett érvényes (`:976–977`, a `co_before_needs_bugfix` szövege ehhez igazodik); a quick-flow-őr
  (`D4`) a `--priority` nyitást a `--bugfix`-hez hasonlóan nem fogja meg. **Csak távoli ág** (`remote_only` a
  `list_open()`-ban): a script `git switch <ág>`-gal helyi, követő ágat hoz létre, és az ágat a pusholt ágak
  listájában adja (a skill pusholja az újat és törli a régit, jóváhagyással). **Munkafás
  ciklus** (PW3/B, egy másik munkafában kivett ág): a script ott dolgozik (`git -C <munkafa>`), és kiírja, hogy a
  munkafa mappájának neve a régi számot viseli (átnevezése: `git worktree move`, a felhasználó jóváhagyásával).
  **Pusholt ág** (`Q10` (a)): a script **nem pushol** — csak helyben számoz át, és kiírja a pusholt ágak listáját; a
  skill a kódblokkjában, egy jóváhagyással adja a parancsokat (`git push -u origin <új ág>`, `git push origin --delete
  <régi ág>`), a keret mai gyakorlata szerint. Amíg a régi távoli ág áll, a `cycle-open.py` `list_open()` a naplóban
  átnevezettként szereplő távoli ágat **kihagyja** (különben egy régi számú, nem létező ciklust látna nyitottnak, és a
  futó ciklus keresése is ezt találná). **Nyitott PR** a futó ciklus ágán (a ciklusvégen
  tart) → megállás: a ciklusvégen álló ciklus elé nem szúrunk. `--dry-run` a terv kiírásával (régi → új mappa és
  ág, roadmap-szakaszok); No-VCS-ben csak a mappák és a roadmap.
- **L24.4-D24 — A szinkron: a roadmap összefésülése átszámozás után** (`Q11` (a)). Az átszámozást egy közös, csak
  hozzáfűzött napló rögzíti: `specs/renumber-log.md` (soronként: sorszám, dátum, a beszúrt ciklus, az eltolás: `NN`
  és fölötte +1). **A napló minden ágon ugyanannak a sorozatnak egy előtagja:** egy újabb beszúrás új ága a fő ágról
  nyílik, de a roadmapot és a naplót a futó (előrevett) ciklus ágáról veszi át, és minden eltolódó ág a teljes
  naplót kapja (`D23`), így a napló sosem ágazik el. Egy rövidebb előtag a hosszabbal szemben csak akkor nem ütközés,
  ha a fésülés alapja a rövidebbet már tartalmazza; ezért viseli minden érintett ág ugyanazt a teljes sorozatot
  (azonos tartalmú add/add: tiszta). Scratch-tárolóban mérve: két ágon eltérő hozzáfűzés, és eltérő hosszú add/add
  is `CONFLICT`. A `roadmap-merge.py` a három változat
  összefésülése előtt a közös ős (és a lemaradt oldal) címsorait a napló **hiányzó végével** tolja el, sorszám
  szerint, növekvő sorrendben — utána a párosítás szám szerint helyes. **Következmény** (a Felhasználó elfogadta):
  egy még be nem olvadt előrevett ciklus roadmap-szakasza a később beszúrt ciklussal korábban kerül a fő ágra (mint
  egy tervezett szakasz). A `/as-synchronize-cycle` A ága ezért
  változatlanul működik: a felfüggesztett (átszámozott) ciklus ágára behozza a fő ágat, amelyre az előrevett ciklus
  már beolvadt.
- **L24.4-D25 — A commit-keresések átszámozás után:** a ciklus commitjait a **mappájának útvonala** azonosítja, nem
  csak a szám. Egy közös segédfüggvény (`cycle_ids.commit_idents(root, folder)`) a mappához a napló alapján
  visszaadja a ciklus összes korábbi azonosítóját és mappáját; a keresők (`write-scope-check.py` `find_base()`,
  `pr-round.py:435`, `analyze-gate-check.py` `closing_commit()`, `tc8-gate-check.py`) bármelyik azonosítóra
  illeszkednek, de csak a ciklus (régi vagy új) mappáját érintő commitokra (`-- specs/<mappa>`), így az elé szúrt
  ciklus azonos számú commitjai nem keverednek bele. A mért érintettek egyenként (2. szakasz):
  (a) `contract-guard.py` (`:290`, `:300`): az alapnál a `commit_idents()` régi mappájával olvas (`git show
  {base}:{régi út}`);
  (b) a `renumber` commit nem fázis-commit: a `find_base()` és a `cycle_ids.py --commit` kihagyja (a `cycle-<új>:
  renumber` tárgy kizárva), a diff `--find-renames`-szel fut, a puszta átnevezés nem írás;
  (c) a `was_suspended` (`D16`, `D27`) a ciklus minden korábbi mappáján keres (`commit_idents()`), így az átszámozott
  ciklus korábbi felfüggesztése is látszik — különben a *„hibajavítás helye egyszer dől el”* szabály csendben
  elveszne;
  (d) a Sonar-kulcs: a `sonar_common.project_key_for()` (`:106`) csak a számból képzi (`<projekt-kulcs>-cycle-NN`),
  mert a `cycle_token()` (`:94`) a mappanévből csak a `cycle-NN` részt veszi (mérve), így az előrevett ciklus a futó
  ciklus régi kulcsát örökölné. Ezért: a `cycle_token()` a `_priority` tagot megtartja (`cycle-NN-priority`), így a
  hívók (`sonar-gate.py:194`, `static-checks.py:278`, `sonar_common.py:766`) változás nélkül, a `roadmap-close.py:34`
  a mappanévvel (az `ident(num)` helyett) hívja; a `cycle-renumber.py` minden eltolódó ciklus régi kulcsát `local`
  módban törli (`delete_cycle_key()`; ha a szerver nem fut, egy sor a kimenetben), így sem az előrevett, sem egy
  újabb előrevett ciklus nem örököl kulcsot;
  (e) a PC1 mondata (`02:403`, `03a:696`, `03b:773`, `04:337`, `05:683`, `07:348`, hu, en) mellé: *„a `renumber`
  commit nem zárja a fázist”*;
  (f) a skillek keresést végző sorai egy script-hívásra cserélődnek (`cycle_ids.py --commit <mappa> <fázis-tag>`), mert
  a szövegbe írt `^cycle-NN:` a régi számot nem látja: a `09a-create-pr.md:85` `BASE=` sora, a `reopen-on-input.md:27`
  fázis-sorrend sora és a `:44` (RO5) `05-analyze`-keresése (hu, en). A `grep -rn 'cycle-NN:' prompts/` többi sora a
  commit-tárgy leírása, nem változik; a végrehajtás a P12-ben újra grep-pel, és egy új keresést a Naplóba ír.
- **L24.4-D26 — A felfüggesztés általánosítása:** a `suspended.md` a hibajavító mező mellett egy `Előrevett ciklus`
  mezőt is ismer (pontosan az egyik áll); a `main-ahead-check.py --suspension` bármelyikből kiolvassa a ciklust, és
  ugyanúgy a fő ág roadmapjában nézi, lezárt-e. A `phase-close.py` folytatás-farka (`emit_resume()`, a P8 váltás-sorával
  együtt) az előrevett ciklus végén is fut (a `_priority` ciklus `09`/`09b`/quick-flow záró fázisa), a „a hibajavító
  ciklus” helyett a ciklus fajtájának szavával. A `/as-synchronize-cycle` A ága szövegében a „hibajavító ciklus”
  „a felfüggesztést okozó ciklus”-ra (hibajavító vagy előrevett) általánosodik. **Honnan tudja a farok, kit
  függesztett fel:** az előrevett ciklus a mappájában rögzíti — a `cycle-design-input.md` fejlécében a meglévő
  `f_suspended_cycle` mező (`Felfüggesztett ciklus`, `status-keys.json:244`, a `bug-report.md` mintájára); a
  `suspended.md` új mezője `f_priority_cycle` (`Előrevett ciklus` / `Priority cycle`, `status-keys.json`, az
  `f_bugfix_cycle` mellé), a `main-ahead-check.py:237` névlistája ezzel bővül; a
  `phase-close.py` `suspended_resume()` (`:456`) a `_priority` ciklusnál ezt olvassa (az `is_bugfix` feltétele
  bővül); a `cycle-status.py` `suspended_for()` (`:660`) az `Előrevett ciklus` mezőt is ismeri; a ciklusvég skilljeinek
  visszatérés-mondata (`09-merge-deploy-test.md:444`, `09b-merge.md:214`, `09a-create-pr.md:142`, hu, en): *„hibajavító
  vagy előrevett ciklusnál (a név `bugfix` vagy `priority` tagje)”*.
- **L24.4-D27 — A `was_suspended` szűkítése** (a P9 `D16`-jának pontosítása): csak a **hibajavító** ciklus miatti
  felfüggesztés számít — a mező akkor `true`, ha a ciklus ágának történetében a `suspended.md` valamelyik változata a
  hibajavító mezőt hordozta. Egy csak előrevett ciklus miatt felfüggesztett ciklusnál az első hiba kérdése (Ág 1 /
  Ág 2) megmarad, mert a hibajavítás helyéről még nem döntöttünk. A P9 T0-esete egy ponttal bővül.
- **L24.4-D28 — T0-esetek:** `cycle-ids/priority-tag` (bontás, mappanév, címsor, nem `PATCH`);
  `cycle-renumber/insert-before-running` (egy futó `13` ág → `14`, mappa, ág, roadmap, napló, `suspended.md`, a
  commit tárgya; az új `13_priority` ág a fő ágról); `cycle-renumber/insert-twice` (a `13_priority` futása közben
  újabb beszúrás → az új `13_priority`, a régi `14_priority`, az eredeti `15`; bármennyi); `cycle-renumber/stops`
  (nyitott hibajavító ciklus, alsorszámos futó, nyitott PR, piszkos munkafa → megállás, változás nélkül);
  `roadmap-merge/renumbered` (a szinkron három változata az eltolással ütközés nélkül); `write-scope-check/renumbered-base`
  és `pr-round/renumbered-doc-sync` (a régi számú commit megtalálva, az elé szúrt ciklus azonos számú commitja nem);
  `main-ahead-check/suspension-priority`; `phase-close/priority-resume` (a `Felfüggesztett ciklus` mezőből, `D26`);
  `cycle-ids/priority-tag` része: a `version-bump.py` lépése egy `cycle-13_priority_x` mappán `MINOR`, a
  `cycle_token()` / `project_key_for()` kulcsa `…-cycle-13-priority` (`D25` (d)); `cycle-renumber/insert-twice`
  további pontjai: a régi `-cycle-13-priority` kulcs törlési kísérlete a kimenetben; egy az első beszúrás után a fő
  ágról nyitott tervezési ág a második beszúrás után a teljes naplót viseli, eltolt roadmappal, és a beolvadása
  ütközés nélkül fut; `cycle-renumber/insert-before-running` része: egy csak távoli tervezési ág (helyi követő ág, a
  pusholt ágak listájában); `cycle-open/priority-create` (aktív tervezési ág mellett `--create x --priority --before
  13 --flow quick-flow` → `exit 0`, `cycle-13_priority_quick-flow_x`; `--before` `--bugfix` és `--priority` nélkül
  továbbra is hiba);
  `cycle-open/list-open-was-suspended` új pontjai (`D27`, `D25` (c)): egy csak előrevett ciklus miatt felfüggesztett,
  majd szinkronizált ciklus → `was_suspended: false`, egy hibajavító miatt felfüggesztett → `true`, egy hibajavító
  miatt felfüggesztett, majd átszámozott ciklus → `true`; `cycle-open/list-open-renamed-remote` (`Q10`: a naplóban
  átnevezett, még álló régi távoli ág nem nyitott ciklus); `cycle-renumber/running-cycle` (`Q9`: egy `06`-ban álló
  ciklus és egy tervezési ablakban nyitott ág mellett a futó a `06`-os, mindkettő tolódik; a sáv üres, a `HEAD` a fő
  ágon, két aktív ciklus → megállás); `cycle-renumber/insert-twice` része (`Q11`): az új ág roadmapja és naplója a
  futó ág változata, a `git merge` a naplón nem ütközik; `contract-guard/renumbered`; a `cycle-renumber/stops`
  esetei közé egy munkafás ciklus (a script a munkafában dolgozik, kiírja a régi számú mappát), és ellenőrzés: a
  script nem hív `git push`-t. **A piros futás módja:** az esetek kerülnek
  be először (a meglévő scriptekkel pirosak, a Naplóba), utána a scriptek.
- **L24.4-D29 — A dokumentáció** (a 9. szakasz hatodik bővítéshez tartozó sorai, a P12 commitjában, mindkét nyelven):
  az új skill a skill-listákban, a hibajavító út mellett egy saját szakasz (*Egy ciklus elé szúrása*), az
  átszámozás és a szinkron leírása, a mappanév-formátum.

## 4. Kérdések

| kérdés | lehetőségek | állapot |
|---|---|---|
| ~~`Q1` — a kör sorszáma~~ | `list24.4` (a `list24.3` hibajavító szálának folytatása) · `list25` | **lezárva (2026-10-27): `list24.4`** (a fejléc) |
| ~~`Q2` — a brainstorm átadása a `/as-report-bug`-nak~~ | (a) új bemenet, `brainstorm: NN` · (b) egy mondat, újragyűjtés | **lezárva (2026-10-27): (a)** (`L24.4-D1`, `D2`) |
| ~~`Q3` — gépi őr a szöveges szabály mellé~~ | (a) a `cycle-open.py` minden aktív nyitott ciklusnál megáll (quick-flow, nem hibajavító nyitás) · (b) csak `06`–`09` fázisnál · (c) nincs gépi őr | **lezárva (2026-10-27): (a)** (`L24.4-D4`, `D5`) |
| ~~`Q4` — a #14 árva ciklusmappája~~ | (a) a `cycle-open.py --create` gépileg takarít (csak gitignore-olt tartalom, `git clean -fdX`), más nem követett fájlnál megáll · (b) csak megáll és listáz · (c) `rm -rf` a `report-bug.md` szövegében | **lezárva (2026-10-27): (a)** (`L24.4-D7`, `D8`) |
| ~~`Q5` — (validálási lelet #4) mit töröl a takarítás~~ | (a) minden gitignore-olt fájlt (`git clean -fdX`), pontos üzenettel · (b) csak a keret futási termékeit (`test-report/`, `analyze/slices/`), más gitignore-olt fájlnál `exit 1` · (c) mint (a), a törölt fájlok listájával | **lezárva (2026-10-27): (b)** (`L24.4-D7`, `D8` 3. pont) |
| ~~`Q6` — (validálási lelet, 3. kör #3) rendszer-metaadat fájl az árva mappában~~ | (a) marad a megállás · (b) `.DS_Store`, `Thumbs.db`, `desktop.ini` törölhető, új `D8`-pont · (c) megállás jobb üzenettel | **lezárva (2026-10-27): (b)** (`L24.4-D7`, `D8` 8. pont) |
| ~~`Q8` — (negyedik bővítés) a szinkron után a hiba helye~~ | (a) gépi őr (`was_suspended` a `--list-open`-ben) + doksi · (b) csak a doksi, a kérdés a szinkron után visszatér · (c) szöveges szabály a `report-bug.md`-ben + doksi | **lezárva (2026-10-27): (a)** (`L24.4-D15`–`D17`) |
| ~~`Q7` — (második bővítés) a projekten kívüli fájl útvonala~~ | (a) kívül abszolút kötelező, a kifelé mutató `../` hiba · (b) kívül az abszolút csak megengedett · (c) a kapcsolódó repók a `conventions.md`-ben, név szerinti hivatkozás | **lezárva (2026-10-27): (a)** (`L24.4-D9`, `D10`, `D11`) |
| ~~`Q9` — (validálási lelet, 4. kör #14) melyik a „futó ciklus” az elé szúrásnál, ha a párhuzamos tervezési ablakban más nyitott ágak is állnak~~ | (a) a `06`–`09` sávban álló aktív ciklus, a tervezési ablak ágai mögötte tolódnak; ha a sáv üres, a `HEAD` ágáé · (b) a `HEAD` ágán álló aktív ciklus · (c) pontosan egy aktív, a tervezési ablak ágai kimaradnak a `D22`-ből | **lezárva (2026-10-28): (a)** (`L24.4-D21` (1), `D22`, `D28` `cycle-renumber/running-cycle`) |
| ~~`Q10` — (validálási lelet, 4. kör #13; a hatodik bővítés el nem döntött kérdése) ki pusholja az átszámozott ágat~~ | (a) a script nem pushol: a push és a régi távoli ág törlése a skill kódblokkjában, egy jóváhagyással; a `list_open()` a naplóban átnevezett távoli ágat kihagyja · (b) a script pushol, a törlést a skill kérdezi · (c) csak helyi átszámozás, pusholt ágnál megállás | **lezárva (2026-10-28): (a)** (`L24.4-D23`, `D28` `cycle-open/list-open-renamed-remote`) |
| ~~`Q11` — (validálási lelet, 4. kör #10) az átszámozási napló és a roadmap kétszeres beszúrásnál~~ | (a) az új ág a roadmapot és a naplót a futó (előrevett) ciklus ágáról veszi át, a napló mindenhol egy előtag · (b) sorszámos napló, visszavetítés a közös ősre, `merge=union` · (c) egyszerre egy előrevett ciklus | **lezárva (2026-10-28): (a)** (`L24.4-D23`, `D24`, `D28` `cycle-renumber/insert-twice`) |

## 5. Végrehajtási csomagok

- **P1** — a gépi őr (`L24.4-D4`, `D5`): `prompts/scripts/cycle-open.py` (a `--next` és a `--create` ága, a
  `co_qf_running_cycle` kulcs, a `--json` `blocked_by` mezője), `prompts/lang/status-keys.json` (hu, en), a
  `prompts/shared-{hu,en}/parallel-cycles.md` `PW1`-ének egy mondata (*„A quick-flow egy menetben implementál,
  ezért aktív nyitott ciklus mellett nem nyílik — a `cycle-open.py` méri; kivétel a hibajavító nyitás és a
  saját quick-flow ciklus folytatása.”*), a
  `cycle-open/qf-running-cycle` T0-eset; a 9. szakasz P1-es sorai.
- **P2** — a `/as-report-bug` `brainstorm: NN` bemenete (`L24.4-D2`): `prompts/skills-{hu,en}/report-bug.md`,
  `prompts/lang/{hu,en}/argument-hints.json`; a 9. szakasz P2-es sorai.
- **P3** — a brainstorm átadása (`L24.4-D1`): `prompts/skills-{hu,en}/brainstorm.md`; a 9. szakasz P3-as sorai.
- **P4** — a quick-flow (`L24.4-D3`, és a `D4` skill-sora): `prompts/skills-{hu,en}/quick-flow.md`; a
  méret-próba (≤ 445); a 9. szakasz P4-es sorai.
- **P6** — a #14 (`L24.4-D7`, `D8`): `prompts/scripts/cycle-open.py` (a takarítás az `exit 2`-es
  ellenőrzések után, a `--dry-run` és a két ágváltás előtt), `prompts/lang/status-keys.json` (`co_orphan_cleaned`, `co_orphan_untracked`, hu, en), a
  `report-bug.md` félmondata (hu, en), a `cycle-open/orphan-cycle-folder` T0-eset; a 9. szakasz P6-os sorai.
- **P7** — (második bővítés) az RP1 (`L24.4-D9`–`D12`): `prompts/shared-{hu,en}/path-format.md`, a szabályt
  megismétlő `prompts/skills-{hu,en}/03a-write-code-plan.md` (`:69`, `:420`), `manual-test-plan.md` (`:190`),
  `05-analyze.md` (hu `:344`, en `:346`),
  `prompts/scripts/analyze-gate-check.py` (`R1`), `prompts/scripts/manual-test-gate-check.py` (`MG8`),
  `prompts/lang/status-keys.json` (`ag_c046`, `mtg_c104`, `mtg_c105`, hu, en; az `ag_c040` és a `mtg_c099`
  törölve, ha más nem hívja), a két T0-eset; a méret-próba (≤ 445); a 9. szakasz P7-es sorai.
- **P8** — (harmadik bővítés) a visszaváltás (`L24.4-D13`, `D14`): `prompts/scripts/phase-close.py`
  (`emit_resume()`), `prompts/lang/status-keys.json` (`pc_resume_switch`, a `pc_resume_warn` vége, hu, en), a
  `phase-close/bugfix-resume-switch` T0-eset; a 9. szakasz P8-as sorai.
- **P9** — (negyedik bővítés) a hibajavítás helyének egyszeri döntése (`L24.4-D15`–`D17`):
  `prompts/scripts/cycle-open.py` (`list_open()`: `was_suspended`, a szöveges jelölő), `prompts/lang/status-keys.json`
  (`co_open_was_suspended`, hu, en), `prompts/skills-{hu,en}/report-bug.md` (1. és 3. szakasz), a
  `cycle-open/list-open-was-suspended` T0-eset; a 9. szakasz P9-es sorai.
- **P10** — (ötödik bővítés, #15) a szinkron belépője (`L24.4-D18`–`D20`): `prompts/scripts/main-ahead-check.py`
  (`FORMAT_EXEMPT`, `VALUES_EXEMPT`, a docstring), `prompts/skills-{hu,en}/synchronize-cycle.md` (a `:29` melletti
  mondat), a `main-ahead-check/old-format-sync` T0-eset; a 9. szakasz P10-es sorai.
- **P11** — (hatodik bővítés) a scriptek (`L24.4-D22`–`D28`): `prompts/scripts/cycle_ids.py` (`_priority`,
  `commit_idents()`, `--commit`), `prompts/scripts/cycle-renumber.py` (új), `prompts/scripts/cycle-open.py`
  (`--create … --priority --before NN`; a `list_open()` a naplóban átnevezett távoli ágat kihagyja; a
  `_renumber_refs()` / `apply_renumber()` közös modulba), `prompts/scripts/roadmap-merge.py` (a napló hiányzó vége
  szerinti eltolás), `write-scope-check.py`, `pr-round.py`, `analyze-gate-check.py`, `tc8-gate-check.py`,
  `contract-guard.py` (a keresések, `D25`), `sonar_common.py` (`cycle_token()`, `D25` (d)), `roadmap-close.py`
  (`:34`, a mappanévvel),
  `main-ahead-check.py` (`--suspension`, az `EXEMPT` / `SUSPENSION_EXEMPT` az új skillel), `phase-close.py`
  (`suspended_resume()`, `emit_resume()`, a `--phase` új értéke), `phase-commit.py` (az új címke),
  `cycle-status.py` (`suspended_for()`), a `was_suspended` szűkítése és átnevezés-követése,
  `prompts/lang/status-keys.json` (hu, en; az `f_priority_cycle`, a `co_before_needs_bugfix` szövege), a `cycle-renumber.py` a
  `tests/lib/t0scripts.py` `REQUIRED_SCRIPT_CASES`-ébe, a `D28` T0-esetei.
- **P12** — (hatodik bővítés) a skill és a szöveg (`L24.4-D21`, `D22`, `D25`, `D26`, `D29`):
  `prompts/skills-{hu,en}/add-cycle-before-current.md` (új), `prompts/lang/{hu,en}/descriptions.json` (≤ 150
  karakter, `PT12`) és `argument-hints.json`, a `09a-create-pr.md:85` és a `reopen-on-input.md:27`, `:44` keresése
  (`D25` (f)), a PC1 mondata (`D25` (e)), a `quick-flow.md` hívás-alakjainak fájl-bemenete (méret-próba ≤ 445), a
  `09-merge-deploy-test.md`, `09b-merge.md`, `09a-create-pr.md:142` visszatérés-mondata (`D26`), a `synchronize-cycle.md` A ágának
  általánosítása, a `report-bug.md` Ág 2-jének kereszthivatkozása, a `prompts/skills-{hu,en}/help.md` irányító
  táblája; a 9. szakasz P12-es sorai.
- **P5** — a meta-prompt (`improvements/meta-improve-prompts.md`: a skill-lista, a prompt-tábla, a
  script-tábla sorai és „A promptok aktuális állapota” — a 9. szakasz szerint) és a záró próbák (6. szakasz),
  a keret-teszt a kör tervével.

## 6. Elfogadási próbák

- **E1** — `grep -c 'report-bug' prompts/skills-{hu,en}/brainstorm.md` mindkettő ≥ 4 (a tábla, a `:22`, a
  doksi-link, az összefoglaló); a lezáró táblában a `/as-report-bug brainstorm: NN` sor a quick-flow sora előtt.
- **E2** — `grep -n 'brainstorm: NN' prompts/skills-{hu,en}/report-bug.md` mindkettő talál, és
  `grep -n '"as-report-bug".*brainstorm: NN' prompts/lang/{hu,en}/argument-hints.json` mindkettő talál; a `report-bug.md`-ben a rejected-megállás és a „tartalom, nem link” szabály áll.
- **E3** — a `quick-flow.md`-ben a `:28`, a hívás-alakok és a QF16 bővítése mindkét nyelven; a telepített
  `as-quick-flow` ≤ 445 sor (`hu`, `en`; a `framework-development.md` 1. táblája szerinti scratch-telepítés).
- **E4** — a projekt helyzetének visszajátszása: egy eldobható git-tárolóban egy aktív, nyitott
  `feature/cycle-13-…` ág mellett `cycle-open.py --next --flow quick-flow --json` és `--create sse-fix --flow
  quick-flow` → `exit 2`, a kimenetben a `cycle-13` ág és a `/as-report-bug`; `--create sse-fix --bugfix
  --before 13 --flow quick-flow` → `cycle-12.1_bugfix_quick-flow_sse-fix` (ha a 12 elkezdett); a hibajavító
  quick-flow ciklus saját ágán az őr nem áll meg. A T0-eset ezt fedi (`L24.4-D5`).
- **E5** — a T0-eset a javítás előtti `cycle-open.py`-jal piros (az 1. és 2. pont), utána zöld (a módja: `D5`).
- **E6** — a kötelező ellenőrzések zöldek: `lang-parity-check.py` (default + `--strict`),
  `docs-tree-check.py` (a `DG12` miatt a `docs/`-ban szabály-azonosító nem áll: `grep -rn PW1 docs/` üres),
  `product-text-check.py --check`, `improvement-status.py --check`.
- **E7** — a 9. szakasz minden sora átvezetve; söprés: `grep -rn -E 'hibakeresésre \(→ a normál flow\)|writing
  code or debugging \(→ the normal flow\)' prompts/ docs/` üres.
- **E8** — a #14 visszajátszása (a T0-eset, `L24.4-D8`): a fő ágra visszaváltva, egy csak a keret
  gitignore-olt futási termékeit tartalmazó árva `specs/cycle-*` mappa mellett a `--create … --bugfix` után a
  mappa nincs a lemezen, a saját ágán a követett tartalma változatlan; nem gitignore-olt, nem követett fájlnál
  és a két mappán kívüli gitignore-olt fájlnál `exit 1`, és semmi nem törlődik; `--dry-run` mellett a mappa
  megmarad, a `--json` megnevezi; `grep -c -E 'árva ciklusmappa|orphan cycle folder'
  prompts/skills-{hu,en}/report-bug.md` mindkettő ≥ 1 (ma `0`, `0`). A javítás előtti scripttel az 1. pont piros (a módja: `D8`).

- **E9** — (második bővítés) a `path-format.md` táblájának harmadik sora és a „Mindkét esetben tilos” első
  pontja mindkét nyelven; a telepített `as-quick-flow` ≤ 445 sor; a projekt helyzetének visszajátszása: a
  `cycle-42` `spec-plan.md`-jének két sora (`:18`, `:179`) abszolút alakkal a javított kapun átmegy (az eldobható
  T0-projektben, `L24.4-D11` 1. pont), a mai `../../dsp/config-repo` alakja (két szinttel a gyökér alatt álló
  dokumentumban, backtickben és `git -C` parancsban) nem (2. pont); a `03a`, a `manual-test-plan.md` és a
  `05-analyze.md` ismétlése mindkét nyelven a `D9` szerint.
- **E10** — a két T0-eset a javítás előtti scriptekkel piros (az 1. és a 2. pont), utána zöld; `grep -n
  'ag_c040\|mtg_c099' prompts/scripts/*.py prompts/lang/status-keys.json` üres, vagy a megmaradó hívó a
  Naplóban megnevezve.

- **E11** — (harmadik bővítés) a projekt helyzetének visszajátszása a T0-esetben: a fő ágon állva a hibajavító
  ciklus `09`-ének farka kimondja, hogy át kell váltani, és a `git switch <a felfüggesztett ciklus ága>` blokkot a
  `/clear` sora előtt adja; a felfüggesztett ágon állva nem; az eset a javítás előtt piros, utána zöld.

- **E12** — (negyedik bővítés) a `--list-open` `was_suspended` mezője a T0-esetben (a javítás előtt piros, utána
  zöld); a `report-bug.md` mindkét nyelven kimondja a szabályt (`grep -n 'was_suspended' prompts/skills-{hu,en}/report-bug.md`
  talál), és a 3. szakasz kivételei között az egyszer már felfüggesztett ciklus áll; a doksi három helyén a szabály.

- **E13** — (ötödik bővítés, #15) a projekt helyzetének visszajátszása a T0-esetben: régi formátumú
  `conventions.md` mellett a `main-ahead-check.py --skill as-synchronize-cycle` `exit 0`, az `as-analyze` `exit 1`; az
  eset a javítás előtt piros, utána zöld; `grep -n 'synchronize-cycle' prompts/scripts/main-ahead-check.py` a
  `FORMAT_EXEMPT` és a `VALUES_EXEMPT` sorában talál; a szinkron skillje mindkét nyelven kimondja, hogy a ciklus ágán
  előtte nem kell frissíteni.

- **E14** — (hatodik bővítés) a `D28` T0-esetei a javítás előtt pirosak, utána zöldek; a meglévő `cycle-open`,
  `cycle-ids`, `roadmap-merge`, `write-scope-check`, `pr-round`, `main-ahead-check`, `phase-close` esetek zöldek.
- **E15** — a Felhasználó helyzetének visszajátszása egy eldobható tárolóban: futó `cycle-13` (két fázis-commit) →
  `/as-add-cycle-before-current` scriptje → `cycle-13_priority_…` ág a fő ágról, a futó `cycle-14-…` felfüggesztve;
  újabb beszúrás → `13_priority` / `14_priority` / `15`; az előrevett ciklusok beolvasztása után a szinkron A ága a
  `15`-ön a roadmapot ütközés nélkül fésüli, a `write-scope-check` a régi `cycle-13:` commitokból megtalálja az
  alapot; a második beszúrás új ágának roadmapja és naplója a futó ág változata, a beolvasztások során a naplón nincs
  ütközés; a script `git push`-t nem hív. `grep -rn -E "grep=.\^?cycle-NN" prompts/skills-* prompts/shared-*` üres. Az új
  skill telepítve minden platformon (a T0 telepítési esetei), a telepített `as-quick-flow` ≤ 445 sor.

### 6.1 Tesztelés

A kör scriptjei: a `cycle-open.py` (quick-flow-őr, árvamappa-takarítás, `was_suspended`, `--priority`), az
`analyze-gate-check.py` és a `manual-test-gate-check.py` (`R1`, `MG8`), a `phase-close.py`, a `main-ahead-check.py`,
a `cycle_ids.py`, a `roadmap-merge.py`, a `write-scope-check.py`, a `pr-round.py`, a `tc8-gate-check.py`, a
`contract-guard.py`, a `sonar_common.py`, a `phase-commit.py`, a `cycle-status.py` és az új `cycle-renumber.py` (ez a
`REQUIRED_SCRIPT_CASES`-be is, `framework-development.md` 6.7); egy új skill (`/as-add-cycle-before-current`) és a
skillek szövege. A script-ágakat a T0 méri (a `D5`, `D8`, `D11`, `D14`, `D16`, `D19`, `D28` esetei), a telepítést
minden platformon és nyelvpáron a T0 és a T1/T1′; a skillek szövegének változása a referencia-jegyzékben
(`tests/golden/manifest.txt`) jelenik meg — a végrehajtás az `--accept`-tel írja újra, a Napló megnevezi az okát. A
brainstorm → report-bug átadás modell-viselkedés; a végigfutás ezt az ágat ma nem fut (a `tests/lib/e2e.py`-ban
nincs `brainstorm` és `report-bug` lépés, mérve), ezért a `type: e2e` nem adna rá bizonyítékot. Az új segédparancs
nem fázis, de új út: a gépies része a `cycle-renumber.py`, ezt a T0 méri; a modell-része (a flow ajánlása, az
átadás) a `report-bug` Ág 2-jének mintája — végigfutás-lépést nem kap, a Felhasználó nem kérte. A kör a
tokenmentes rétegekkel zár. Felmentett skip nincs.

```framework-test
type: auto
skip_exemptions: []
```

A `type: e2e` csak a Felhasználó kérésére: a végigfutás tokenbe kerül (legfeljebb 2 USD, ~20
perc), ezért a kör alapból a tokenmentes rétegekkel zár.

A `python3 tests/run-framework-test.py --auto --dry-run --plan improvements/improvement-cycles/improve-list24.4.md`
kimenete (2026-10-28):

```
Keret-teszt — típus: auto; terv: improvements/improvement-cycles/improve-list24.4.md (type: auto)
  rétegek: T0; T1; T1′
  mátrix (T0, T1): 6 platform × 2 prompt-nyelv × 2 projekt-nyelv × (izolált + 5 CI-ágens) = 144
  esetek: 738; becsült idő: 9.2 perc
```

## 7. Napló

| dátum | esemény |
|---|---|
| 2026-10-27 | felvétel: a projekt (`flowx-token-exchange-java`, Antigravity, `af4640e`) brainstorm-07 és -08 munkafájlja egy meglévő funkció (SSE proxy, `cycle-09`, `cycle-12`) hibáját a quick-flow-ra adta át, futó `cycle-13` (`07` kész) mellett; mérve a brainstorm, a report-bug, a quick-flow és a `cycle-open.py`; Q1–Q3 lezárva (`list24.4`, (a), (a)) |
| 2026-10-27 | bővítés a #14-gyel (a Felhasználó kérése): a projektben mérve — a kézi `/as-report-bug` Ág 2-je szabályosan nyitotta a `cycle-12.1_bugfix_quick-flow_…`-t, de a felfüggesztett cycle-13 mappája a gitignore-olt futási termékeivel a lemezen maradt; az Antigravity munkamenete (14:19) a futó ciklusra figyelmeztetve sem a `/as-report-bug`-ot ajánlotta; Q4 lezárva ((a), `L24.4-D7`, `D8`); `Forrás:` sor a fejlécben |
| 2026-10-27 | validálás (`improvement-validator`, 1. kör): 16 lelet — 15 javítható, átvezetve (a legsúlyosabb: az őr a hibajavító quick-flow saját ágán is megállt volna — a saját quick-flow ciklus kivétel, `D4`, `D5` 7. pont; a takarítás helye, az üzenetek pontossága, az E2/E8 próbák, a Dokumentáció szakasz hét új sora, a sorszámok, a projekt mai állapota); 1 döntés → `Q5` (b): csak a keret futási termékei törlődnek (`D7`, `D8` 3. pont) |
| 2026-10-27 | validálás, 2. kör: 8 lelet, mind javítható, átvezetve — a `D7` mérése fájlonként (`git ls-files -o -i --exclude-standard`; a `git clean -ndX` egy csak gitignore-olt mappára magát a mappát adja, scratch-tárolóban mérve), az üres almappák alulról felfelé törlődnek, a takarítás a megálló ellenőrzések után, közvetlenül az ágváltás előtt, a folytatás ágán nem; `--dry-run` `--json` kulcsai; a `D8` tárolójában `analyze/slices/`, két új pont; az `E8` grep-je; a 9. szakasz két új oldala (`skills-and-agents.md:25`, `platform-integration.md:41`), két csomag-javítás, sorszámok; „alfa” → „mappa” |
| 2026-10-27 | validálás, 3. kör (az utolsó engedett): 5 lelet — 4 javítható, átvezetve (a quick-flow bemenete a validálás hibaleírása is; a `D7` folytatás-ágai, a váltás hibája, az éles `--json` kulcs; a 9. szakasz kimondott nem érintett találatai; a `PW1` közös leírása, P1); 1 döntés → `Q6` (b): a rendszer-metaadat fájlok (`.DS_Store`, `Thumbs.db`, `desktop.ini`) törölhetők (`D7`, `D8` 8. pont). Validálva, `Végrehajtásra kész` |
| 2026-10-27 | P1 kész: a `cycle-open.py` quick-flow-őre (`qf_blockers()`, a `--next --flow quick-flow` és az új `--create … --flow quick-flow` `exit 2`, `blocked_by`; kivétel a `HEAD` ágán álló quick-flow ciklus), a `co_qf_running_cycle` üzenet (hu, en; a meglévő kulcsok mintájára `STOP:` előtaggal, nem `MEGÁLL:`-lal), a `co_h_flow` súgó, a `PW1` mondata, a doksi (`lightweight-flow.md`, `conventions.md` két szakasza, `ale-spec-directory-structure.md` két sora); a `cycle-open/qf-running-cycle` T0-eset a javítás előtti scripttel piros (1., 2., 7. pont: `rc=0`), utána zöld, a többi 29 `cycle-open`/`cycle-ids` eset is; `--level 0`: 287 pass, 144 `T0/install` fail — a referencia-jegyzék szándékolt eltérése (a két doksi, a `cycle-open.py`, a `lang-keys.json`, a `parallel-cycles.md`-t beágyazó `as-01`/`as-06`), `--accept` (`20261027T163826Z-dev`, 144 pass); paritás (default, `--strict`), `docs-tree-check`, `product-text-check` zöld, `grep -rn PW1 docs/` üres |
| 2026-10-27 | P6 kész (#14): a `cycle-open.py` árvamappa-takarítása (`orphan_scan()`, `orphan_cleanup()`; a `--create` és a small-change út az ágváltás előtt, minden megálló ellenőrzés után — a small-change útján a `co_small_change_exists` után is —, a saját ágán álló folytatásnál nem; fájlonként `git ls-files -o -i --exclude-standard` és `git status --porcelain --untracked-files=all`; `orphans_cleaned` / `orphans_blocking` / `orphans_to_clean`; a váltás hibájánál a takarítás sorai a hibaüzenet előtt), négy új `ui` kulcs (`co_orphan_cleaned`, `co_orphan_untracked`, `co_orphan_dry_clean`, `co_orphan_dry_block`, hu, en; a `co_orphan_untracked` a meglévő `exit 1`-es kulcsok mintájára `HIBA:` előtaggal), a `report-bug.md` félmondata (hu: „ha a lemezen árva ciklusmappa maradt …”, hogy az `E8` grep-je illeszkedjen), a doksi (`alespec-sdlc.md`, `platform-integration.md`, `conventions.md`, `ale-spec-directory-structure.md`); a `cycle-open/orphan-cycle-folder` T0-eset a javítás előtti scripttel piros (1. pont: a mappa a lemezen maradt; az 5. pont saját hibáját — a saját ágra váltás visszahozza a követett `spec.md`-t — a tesztben javítottam: részhalmaz-összevetés), utána zöld, a 66 érintett eset (`cycle-open`, `cycle-ids`, `small-change`, `git-preflight`, `phase-commit`) is; `--level 0`: 288 pass, 144 `T0/install` fail — a referencia-jegyzék szándékolt eltérése (a három doksi, a `cycle-open.py`, a `lang-keys.json`, az `as-report-bug`), `--accept` (`20261027T164546Z-dev`, 144 pass); paritás, `docs-tree-check`, `product-text-check` zöld |
| 2026-10-27 | P2 kész: a `report-bug.md` 1. szakaszában a `brainstorm: NN` bemenet (a öt szekció a hibajegy kész bemenete, a nyitott kérdések egyenként, a tartalom kerül a hibajegybe, nem a link, elvetett munkafájlnál megállás, a beemelt szöveg adat, az ítélet és az irányítás változatlan; hu, en), az `argument-hints.json` `as-report-bug` sora (hu, en), a doksi (`skills-and-agents.md`, `full-flow.md#bugfix-route`, `alespec-sdlc.md` „Gyűjt”, `ale-spec-directory-structure.md`); az `E2` grep-jei mindkét nyelven találnak; `--level 0`: 288 pass, 144 `T0/install` fail — a referencia-jegyzék szándékolt eltérése (a három doksi, az `as-report-bug` szövege és frontmatterének hívás-mintája), `--accept` (144 pass); paritás, `docs-tree-check`, `product-text-check` zöld |
| 2026-10-27 | P3 kész: a `brainstorm.md` (hu, en) — a „Mire NEM jó” sorában a hiba javítása a `/as-report-bug`-ra (a régi „hibakeresésre (→ a normál flow)” megszűnt), a kódkérés és az implementációs kérés belépőjében hibánál a `/as-report-bug brainstorm: NN`, a BS16-ban a hiba meghatározása és a ciklus-vágás helyetti egy sor (gyanús kódút, várt és tapasztalt viselkedés, repró terve), a lezáró táblában az új sor a quick-flow sora előtt, a quick-flow sorában „(nem hiba — hibánál az előző sor)”, a doksi-link sorban az `as-report-bug` horgony, az összefoglalóban a `/as-report-bug`; a „Node-referencia” helyett „egy referencia” (a termék szövege projektfüggetlen); a doksi (`routes.md` két bekezdése, `skills-and-agents.md`, `ale-spec-directory-structure.md`); `grep -c report-bug` 7 / 7 (`E1` ≥ 4), a söprés üres; `--level 0`: 144 `T0/install` fail — szándékolt eltérés (két doksi, az `as-brainstorm`, a `phase-close-links.json` az új horgony miatt), `--accept` (144 pass); paritás, `docs-tree-check`, `product-text-check` zöld |
| 2026-10-27 | megállás a P4 közben (commitolatlan): a `quick-flow.md` három bővítése és a munkafa sorának őr-hívása kész (hu, en), a telepített `as-quick-flow` 439 / 441 sor (≤ 445), a P4 doksi-sorai átvezetve, a paritás, a `docs-tree-check` és a `product-text-check` zöld; a P4 `--level 0` futása nem futott le — a gép `/tmp`-je megtelt (`EDQUOT`): a korábbi futások bukott telepítési eseteinek megtartott munkamappái (`/tmp/alespec-ft-*`, ~980 db, egyenként ~38 MB) foglalják; a törlésükhöz a Felhasználó jóváhagyása kell |
| 2026-10-27 | P4 kész (a `/tmp` felszabadult): a `quick-flow.md` (hu, en) — a `:28` „kisebb hibajavítás egy hibajegyből (`/as-report-bug` után) vagy egy validálás hibaleírásából”, a hívás-alakok végén a „Hiba hibajegy nélkül” mondat, a QF16 végén a hibát leíró munkafájl megállása, a munkafa sorában a `python3 <platform-scripts-mappa>/cycle-open.py --next --flow quick-flow --json` hívás (`exit 2` → a kimenet szó szerint, megállás); nettó új sor nincs, a telepített `as-quick-flow` 439 / 441 sor (`E3`); a doksi (`routes.md` két sora, `README.md`, `README-HU.md` két sora, `skills-and-agents.md`, `lightweight-flow.md` bevezetője és brainstorm-része); `--level 0`: 144 `T0/install` fail — szándékolt eltérés (három doksi, az `as-quick-flow`), `--accept` (144 pass); paritás, `docs-tree-check`, `product-text-check` zöld |
| 2026-10-27 | második bővítés (a Felhasználó kérése, a P4 után): a projekten kívüli fájl abszolút útvonala (RP1); a projektben mérve (`cycle-42` `spec-plan.md:18`, `:179` → `R1` `ag_c040`, 2 Must fix), a két kapu (`R1`, `MG8`) és a szabály szövege mérve; Q7 lezárva ((a), `L24.4-D9`–`D12`), új csomag: P7 (a P4 és a P5 közé), `E9`, `E10`, a 9. szakasz új sorai; a fejléc vissza `Specifikáció alatt`-ra — a bővítés után újra validálás |
| 2026-10-27 | harmadik bővítés (a Felhasználó kérése): a hibajavító ciklus végének farka a fő ágon állva nem mondja, hogy át kell váltani, és nem ad `git switch` parancsot (a `flowx-token-exchange-java` `cycle-12.1` `09-merge`-e, a bemásolt záró üzenet); mérve a `phase-close.py` `emit_resume()`-ja, a szinkron A ágának váltása és a `bugfix-resume-*` T0-esetek; döntés: `L24.4-D13`, `D14`, új csomag: P8 (a P7 és a P5 közé), `E11`, a 9. szakasz új sorai; nyitott kérdés nincs (a Felhasználó a változást pontosan megnevezte) |
| 2026-10-27 | negyedik bővítés (a Felhasználó kérése): a hibajavítás helye ciklusonként egyszer dől el; mérve a `report-bug.md` 1. és 3. szakasza — a szabály három része ma is áll, a negyedik (a szinkron után a ciklusba már nem kerülhet hiba) nem: a `suspended.md` törlése után a kérdés visszatér; Q8 lezárva ((a), gépi őr + doksi: `L24.4-D15`–`D17`), új csomag: P9 (a P8 és a P5 közé), `E12`, a 9. szakasz új sorai |
| 2026-10-28 | ötödik bővítés (a Felhasználó kérése): a #15 (`FLOWX-JAVA`) — a szinkron belépője régi formátumú `conventions.md` mellett megállt, holott a fő ágon a frissítés már állt; mérve a `main-ahead-check.py` kivétel-halmazai és sorrendje, a szinkron útjának scriptjei (a jelölőt csak a belépő méri), a szinkron mezői (kötött értékű nincs köztük), a T0-esetek és a doksi; döntés: a #15 1. javaslata (`L24.4-D18`–`D20`; a 2. elvetve, indoklás a `D18`-ban), új csomag: P10 (a P9 és a P5 közé), `E13`, a 9. szakasz új sorai; nyitott kérdés nincs; `Forrás:` sor a fejlécben |
| 2026-10-28 | hatodik bővítés (a Felhasználó kérése): `/as-add-cycle-before-current` — egy nem hibajavító ciklus a futó elé; a Felhasználó döntései: a 24.4-ben, átszámozással (nem alsorszámmal), `_priority` címkével; mérve: a `cycle-open.py --before`, a `cycle_ids.py` címkéi, a commit-tárgyak visszakeresői (négy script, két skill-sor), a `roadmap-merge.py` szám szerinti párosítása, a felfüggesztés hibajavító-specifikus mezője, a `was_suspended` mellékhatása; a nyitott kérdésre (melyik ágon, hogyan szinkronizálunk) a válasz a `L24.4-D23`–`D25`; új csomagok: P11, P12 (a P10 és a P5 közé), `E14`, `E15`, a 9. szakasz új sorai |
| 2026-10-28 | validálás, 4. kör (újravalidálás a második–hatodik bővítés után): 19 lelet — 16 javítható, átvezetve (a legsúlyosabb: a kifelé mutató `../` a backtickben és a kódblokkban a gyökérből oldódik fel, különben a projekt `../../dsp/config-repo`-ja átmenne — `D10`, `D11` 2. pont, `E9`; a projekt mai állapota; az RP1-et megismétlő négy prompt a `D9`-ben és a P7-ben; az új skill bemenete a `cycle-design-input.md`, a commitja, a zárása és a belépő kivételei — `D21`; a felfüggesztés farka és a `cycle-status` az előrevett ciklusra — `D26`; az átszámozás a hivatkozásokat is tolja, a meglévő `_renumber_refs()`-szel, az invariáns új alakja — `D22`, `D23`; a `D25` érintettjei egyenként, a Sonar-kulcs újramérve: a számból képződik, ezért `-priority` utótag; a munkafás ciklus; a `D28` új esetei; a 6.1 és a 9. szakasz tizenegy sora); 3 döntés → `Q9` (a): a futó ciklus a `06`–`09` sávban álló; `Q10` (a): a script nem pushol, a skill kódblokkja adja, a `list_open()` a régi távoli ágat kihagyja; `Q11` (a): az újabb beszúrás a roadmapot és a naplót a futó ágról veszi át; újravalidálás (5. kör) |
| 2026-10-28 | validálás, 5. kör: 10 lelet, mind javítható, átvezetve — a napló minden eltolódó ágon teljes, a script előbb a hiányzó sorok szerint tolja a roadmapot (eltérő hosszú add/add is `CONFLICT`, scratch-tárolóban mérve; `D23`, `D24`); a futó ciklust a `cycle-renumber.py` a commit-tárgyakból méri (`D21` (1)); a `check_path_format()` a dokumentum útját is kapja (`D10`); a `cycle_token()` megtartja a `_priority` tagot, a régi kulcsok törlődnek (`D25` (d)); `f_suspended_cycle` (meglévő) és `f_priority_cycle` (új, `D26`); a `--priority --before` nyitás (`D23`); a csak távoli ág (`D23`); az en sorszámok, a `report-bug.md` mutatója (`D21`). Validálva, `Végrehajtásra kész` |
| 2026-10-29 | P7 kész (második bővítés, RP1): a `path-format.md` (hu, en) új sora (projekten kívüli fájl → abszolút, a kifelé mutató `../` nem érvényes) és a „Mindkét esetben tilos” első pontja (a repón belüli fájlra), a záró dőlt mondat; a `03a` két helye, a `manual-test-plan.md` és a `05-analyze.md` ismétlése (hu, en); az `R1` és az `MG8`: a `MACHINE_PATH_RE` megszűnt (az `ag_c040`, `mtg_c099` kulcs törölve, más hívója nem volt), a repóból kifelé mutató `../` hiba (`outward_paths()`: backtickben és **parancs**-kódblokkban — `bash`/`sh`/`console`/nyelv nélküli … — a gyökérből, a markdown-link célja a dokumentum mappájából; egy `ts`/`py` kódrészlet relatív `import`-ja nem parancs, ezért nem számít — a mérés szerint egy tervben gyakori, és hamis `R1`-et adna; a dokumentum mappájából egy létező, repón belüli fájlra oldódó régi fájl-relatív horgony az `A2c`-é marad), új kulcsok `ag_c046`, `mtg_c104`, `mtg_c105` (hu, en), az `MG8` a repó gyökerének abszolút alakját is méri; a `check_path_format()` a dokumentum útját is kapja; az `ag_path_format` / `mtg_path_format` vége: „egy projekten kívüli fájl útvonala abszolút”; a doksi (`troubleshooting.md` szójegyzéke, `self-healing-loops.md`, `ale-spec-directory-structure.md`); a két T0-eset (`analyze-gate-check/r1-outside-repo`, `manual-test-gate-check/mg8-outside-repo`) a javítás előtti scriptekkel piros (1. pont: a `/home/dev/…` `R1`/`MG8`; 2. pont: a `../../sib` átment; az `MG8`-nál a 3. pont is — a gyökér abszolút alakját nem mérte), utána zöld, a többi 19 `analyze-gate-check` eset is; a telepített `as-quick-flow` 440 / 442 sor (`E9`); `--level 0`: 290 pass, 144 `T0/install` fail — a referencia-jegyzék szándékolt eltérése (két doksi, a `path-format.md`-t beágyazó fixer-ágensek és minőségi blokkok, a `03a`, a `05`, a `manual-test-plan`, a két script, a `lang-keys.json`), `--accept` (`20261028T223628Z-dev`, 144 pass); paritás (default, `--strict`), `docs-tree-check`, `product-text-check` zöld; `E10` söprése: `grep -n 'ag_c040\|mtg_c099'` üres. A `tests/script-calls/baseline-*.txt` (kézi eszköz) az `MG8` docstringjét a régi szöveggel őrzi — a `list24.3` óta elavult, nem generáltam újra |
| 2026-10-29 | P8 kész (harmadik bővítés): a `phase-close.py` `emit_resume()`-ja — ha VCS van, a felfüggesztett ciklusnak ága van, nincs munkafája, nem CI-futás, nem vár egy másik hibajavító ciklusra, és a `HEAD` nem ez az ág (`git symbolic-ref --short -q HEAD`; leválasztott `HEAD`-nél a rövid SHA) — a figyelmeztetés után, a `/clear` sora előtt a `pc_resume_switch` sora és a `git switch <ág>` blokk; a `pc_resume_warn` vége „a szinkron az ő ágán fut” (hu, en); a `09b`, `09`, `09a` (hu, en) visszatérés-felsorolása és a `report-bug.md` *A visszatérés* része a váltás parancsával; a doksi (`full-flow.md` `#bugfix-route`, `alespec-sdlc.md` Ág 2 visszatérése, `ale-spec-directory-structure.md` `phase-close.py` sora); a `phase-close/bugfix-resume-switch` T0-eset a javítás előtti scripttel piros (`KeyError: pc_resume_switch` — a kulcs és a váltás-sor nincs), utána zöld (a fő ágon a váltás-sor a `main` névvel, a blokk a `/clear` előtt, az utolsó sor a kérdés; a felfüggesztett ágon nincs), a `bugfix-resume-worktree` eset egy ponttal bővült (nincs `git switch` blokk), a többi 20 `phase-close` eset zöld; `--accept` (`20261029T072519Z-dev`: a referencia-jegyzék szándékolt eltérése — a `phase-close.py`, a `lang-keys.json`, az `as-report-bug`, `as-09-merge-deploy-test`, `as-09b-merge`, `as-09a-create-pr`, a `full-flow.md`, `alespec-sdlc.md`), utána `--level 0`: 435 pass (`20261029T072627Z-dev`); paritás, `docs-tree-check`, `product-text-check` zöld |
| 2026-10-29 | P9 kész (negyedik bővítés): a `cycle-open.py --list-open` soraiban `was_suspended` (`git log -1 --format=%H <ref> -- <mappa>/suspended.md` nem üres, vagy most is felfüggesztett; mappa nélkül `false`), a szöveges sorban a `co_open_was_suspended` jelölő, ha `suspended: false` és `was_suspended: true` (hu, en), a docstring és a `co_h_list_open` súgó; a `report-bug.md` (hu, en) 1. szakasza: az *egy aktív* esetben `was_suspended: true` → Ág 2 a ciklus elé, kérdés nélkül, teljes menettel; a szabály mondata az 1. szakasz végén; a 3. szakasz három kivétele; a `--list-open` mezőlistájában a `was_suspended`; a doksi (`full-flow.md` `#bugfix-route` új sora és a szabály mondata, `alespec-sdlc.md` *Megkeresi a futó ciklust*, `skills-and-agents.md` `as-report-bug` sora, `conventions.md` `--list-open` leírása, `ale-spec-directory-structure.md` két sora); a `cycle-open/list-open-was-suspended` T0-eset a javítás előtti scripttel piros (a `was_suspended` mező hiányzik), utána zöld, a többi 31 `cycle-open`/`cycle-ids` eset is (a `suspended.md` a tesztben a `Hibajavító ciklus` mezővel — a P11 szűkítése után is érvényes); `grep -c was_suspended` a `report-bug.md`-ben 4 / 4 (`E12`); `--accept` (`20261029T073531Z-dev`: a `cycle-open.py`, a `lang-keys.json`, az `as-report-bug`, négy doksi), utána `--level 0`: 436 pass (`20261029T073614Z-dev`); paritás, `docs-tree-check`, `product-text-check` zöld |
| 2026-10-29 | P10 kész (ötödik bővítés, #15): a `main-ahead-check.py` `FORMAT_EXEMPT` és `VALUES_EXEMPT` halmazában a `synchronize-cycle` (a megjegyzés: a szinkron hozza át a fő ág `conventions.md`-jét), a docstring 1. és 1b. lépése; a `synchronize-cycle.md` (hu, en) blokkidézetének mondata; a doksi (`quality-gates.md` *A fázis belépője* 1. és 2. pontja, `skills-and-agents.md` a belépő bekezdése, `troubleshooting.md` a régi formátum sora, `ale-spec-directory-structure.md` a `main-ahead-check.py` sora); a `main-ahead-check/old-format-sync` T0-eset a javítás előtti scripttel piros (régi formátumnál és hibás kötött értéknél a szinkron `exit 1`), utána zöld (a szinkron `exit 0`, az `as-analyze` régi formátumnál `exit 1` a `/as-project-setup frissítés`-sel), a többi 21 `main-ahead-check` eset is; `E13`: `grep -n synchronize-cycle main-ahead-check.py` a két halmaz sorában talál; `--accept` (`20261029T074411Z-dev`: a `main-ahead-check.py`, az `as-synchronize-cycle`, három doksi), utána `--level 0`: 437 pass (`20261029T074452Z-dev`); paritás, `docs-tree-check`, `product-text-check` zöld |
| 2026-10-29 | P11 kész (hatodik bővítés, a scriptek): a `cycle_ids.py` — `_priority` címke (bontás, `folder(priority=)`, `is_priority()`, `with_id()`; a `BUGFIX_TAG_RE` nem illeszkedik rá), a napló olvasása (`parse_log()`, `commit_idents()`, `renamed_branches()`), `find_commits()` és a `cycle_ids.py --commit <mappa> <tag>` parancs (a `renumber` commit kizárva; a mappa-szűrés csak átszámozott ciklusnál — átszámozás nélkül a régi viselkedés: a `pr-round/subcycle-folder` meglévő esete a mappát nem érintő commitokkal dolgozik); új közös modul `roadmap_ids.py` (a `cycle-open.py` roadmap-függvényei áthelyezve — `roadmap_segments`, `_renumber_refs`, `plan_renumber`, `apply_renumber` —, új `shift_roadmap()`, `replay_log()`); az új `cycle-renumber.py` (`--insert <név> [--flow quick-flow] [--running NN] [--dry-run] [--json]`: a futó ciklus a commitokból — a `specs/`-en kívüli commit vagy `07`/`08` tárgy a sáv —, megállások: piszkos munkafa, alsorszámos futó, nyitott hibajavító előtte, `08-doc-sync`, nem követett nem-futási fájl a mappában; az ágankénti eltolás, `git mv`, a mappa hivatkozó mezői, `suspended.md` `Előrevett ciklus` mezővel, `cycle-<új>: renumber (…)` commit, `git branch -m`, munkafás ág a munkafában, csak távoli ág helyi követő ággal, a régi Sonar-kulcsok törlése `local` módban, végül a `cycle-open.py --create … --priority --before NN` a fő ágról a futó ág roadmapjával és naplójával; push nincs, a `pushed` lista és a parancsok a kimenetben); a `cycle-open.py` `--priority` (a `--before` mellett; a quick-flow-őr nem fogja meg; `co_priority_needs_before`, `co_h_priority`, a `co_before_needs_bugfix` új szövege), a `list_open()` a naplóban átnevezett távoli ágat kihagyja, a `was_suspended` csak a `Hibajavító ciklus` mezős `suspended.md`-t számítja, a ciklus korábbi mappáin is (`bugfix_suspended()`), a docstring invariánsa (`D22`); a `roadmap-merge.py` a három változatot a napló hiányzó sorai szerint tolja (git módban a közös ős, a `HEAD`, a `MERGE_HEAD` naplójából; explicit módban `--base-log/--ours-log/--theirs-log`); a keresők: `write-scope-check.py` (`find_base()` a régi azonosítókra is, a `renumber` commit kihagyva, a mappán belülinek a régi mappa is számít), `pr-round.py` és `analyze-gate-check.py` (`find_commits()`), `contract-guard.py` (az alap a régi mappából); a `tc8-gate-check.py` nem változott — a tárgyból a fázist szám nélkül olvassa, és a `renumber` commit a `test-conventions.md`-t nem érinti; `sonar_common.cycle_token()` a `_priority`-t `-priority`-ként tartja meg, a `roadmap-close.py` a mappanévvel törli a kulcsot; a `main-ahead-check.py` a felfüggesztést az `Előrevett ciklus` mezőből is olvassa, az `EXEMPT`-ben és a `SUSPENSION_EXEMPT`-ben az `add-cycle-before-current`, a `mac_susp_*` üzenetek „a felfüggesztést okozó ciklus”; a `phase-close.py` `suspended_resume()` az előrevett ciklusnál a `cycle-design-input.md` `Felfüggesztett ciklus` mezőjéből, a `pc_resume_*_priority` változatok, a `--phase add-cycle-before-current` (teljes flow → `/as-write-spec`, quick-flow → `/as-quick-flow input: @<mappa>/cycle-design-input.md`); a `phase-commit.py` új fázisa (`cycle+roadmap+log`); a `cycle-status.py` (a `cs_suspended_for` általános szövege); `f_priority_cycle` (hu, en) és a `crn_*` üzenetek; a `REQUIRED_SCRIPT_CASES`-ben a `cycle-renumber`; `ale-spec-directory-structure.md` script-sorai (`cycle_ids.py`, `roadmap_ids.py`, `cycle-renumber.py`, `cycle-open.py`, `roadmap-merge.py`, `roadmap-close.py`). **A végrehajtás közben kiderült:** egy az első beszúrás után a fő ágról nyitott tervezési ág saját szakaszát a napló hiányzó sorai nem tolhatják (a számát már az új számozás adta, a fő ágtól örökölt szakaszai nem) — a `replay_log()` az ág saját ciklusát kihagyja (`D23` pontosítása; a `insert-twice` eset ezt méri). A `D28` T0-esetei (`cycle-ids/priority-tag`, `cycle-renumber/insert-before-running`, `insert-twice`, `stops`, `running-cycle`, `roadmap-merge/renumbered`, `write-scope-check/renumbered-base`, `pr-round/renumbered-doc-sync`, `contract-guard/renumbered`, `main-ahead-check/suspension-priority`, `phase-close/priority-resume`, `cycle-open/priority-create`, `cycle-open/list-open-renamed-remote`, a `list-open-was-suspended` két új pontja) a P10 utáni scriptekkel egy ideiglenes munkafában futtatva 14-ből 13 piros (a `suspension-priority` a régi kóddal is zöld: a régi jelölő-olvasó a teljes szövegből is kikereste a ciklus nevét), utána mind zöld; `--accept` (`20261029T081510Z-dev`: a módosított scriptek, a két új script, a `lang-keys.json`), utána `--level 0`: 450 pass (`20261029T081558Z-dev`); paritás, `docs-tree-check`, `product-text-check` zöld |
| 2026-10-29 | P12 kész (hatodik bővítés, a skill és a szöveg): az új `prompts/skills-{hu,en}/add-cycle-before-current.md` (bemenet: leírás vagy `brainstorm: NN`, hibánál a `/as-report-bug`-ra küld; a `--dry-run` terve és a flow-ajánlás egy kérdésben; `PE1`-commit; egy `cycle-renumber.py`-hívás; a pusholt ágak és a munkafa átnevezése külön jóváhagyással; az új ágon a `cycle-design-input.md` a `Felfüggesztett ciklus` mezővel és a `(priority)` roadmap-bejegyzés; zárás `phase-commit.py --phase add-cycle-before-current`) és a projekt-nyelvű blokkjai (`prompts/lang/{hu,en}/add-cycle-before-current.md`: a bemenet sablonja, a záró üzenet); `descriptions.json` (134 / 137 karakter, `PT12`) és `argument-hints.json`; a keresések (`D25` (f)): a `09a-create-pr.md` `BASE=` sora, a `reopen-on-input.md` fázis-sorrend sora és az RO5 a `cycle_ids.py --commit`-tel (a `--subject` kapcsoló a tárgyat is adja — a fázis-sorrendhez kell, ezért került a scriptbe); a `PC1` mondata a `02`, `03a`, `03b`, `04`, `05`, `07` skillben (hu, en: „a `renumber` commit nem zárja a fázist”); a `quick-flow.md` hívás-alakjaiban a fájl-bemenet (nettó új sor nélkül; a telepített `as-quick-flow` 440 / 442 sor, `E15`); a `09`, `09b`, `09a` visszatérés-mondata (hibajavító vagy előrevett ciklus); a `synchronize-cycle.md` A ága (a felfüggesztést okozó ciklus, a két mező); a `report-bug.md` 3. szakaszának mutatója; a `help.md` irányító táblája; a doksi (`full-flow.md` új szakasza *Egy ciklus elé szúrása* `#priority-cycle`, `alespec-sdlc.md` új alszakasza, a verzió-tábla sora és az invariáns, `conventions.md` két helye, `cycle-artifacts.md` három sora, `routes.md`, `README.md`, `README-HU.md` két-két sora, `troubleshooting.md` két sora, `skills-and-agents.md` két sora, `platform-integration.md`, `ale-spec-directory-structure.md` — a skill-tábla, a `specs/` fájljai, a `suspended.md` mezői, a `phase-close.py` és a `synchronize-cycle.md` sora); a `D25` (f) újramérése: `grep -rn -E 'git log[^`]*cycle-NN|--grep|log -S' prompts/skills-* prompts/shared-* prompts/lang` — új, számra kereső sor nincs (a négy találat tesztszűrő és a `contract-guard` leírása); `E15` söprése (`grep -rn -E "grep=.\^?cycle-NN" prompts/skills-* prompts/shared-*`) üres; `--accept` (`20261029T083204Z-dev`: az új skill minden platformon, a 16 érintett skill, a `reopen-on-input.md`, a `cycle_ids.py`, a `phase-close-links.json` az új horgonnyal, kilenc doksi), utána `--level 0`: 450 pass (`20261029T083251Z-dev`); paritás (default, `--strict`), `docs-tree-check`, `product-text-check` zöld |
| 2026-10-29 | P5 kész: a meta-prompt — a skill-lista (`as-brainstorm`, `as-report-bug`, `as-synchronize-cycle`, `as-quick-flow` kiegészítése, új `as-add-cycle-before-current` sor), a prompt-tábla (`brainstorm.md`, `report-bug.md`, `synchronize-cycle.md`, `quick-flow.md`, új `add-cycle-before-current.md` sor), a script-tábla (`main-ahead-check.py`, `cycle-open.py`, `cycle_ids.py`, `phase-close.py`, `roadmap-merge.py`, `analyze-gate-check.py`, `manual-test-gate-check.py`, `write-scope-check.py`, `pr-round.py`, `contract-guard.py`, `sonar_common.py`, `roadmap-close.py`, `phase-commit.py`, új `cycle-renumber.py` és `roadmap_ids.py` sor), a `7/c` (a projekten kívüli fájl abszolút, a kifelé mutató `../` hiba), és „A promptok aktuális állapota” összefoglalója; a közös blokkok `path-format.md` sora nem változott (a szabályt nem részletezi, mérve). A záró próbák: `E1` `report-bug` 7 / 7; `E2` a `brainstorm: NN` és az `argument-hints.json` sora mindkét nyelven; `E3`, `E9`, `E15` a telepített `as-quick-flow` 440 / 442 sor; `E4`, `E5` a `qf-running-cycle` (P1); `E6` paritás (default, `--strict`), `docs-tree-check`, `product-text-check`, `improvement-status.py --check` zöld, `grep -rn PW1 docs/` üres; `E7` a söprés üres; `E8` `árva ciklusmappa` 1 / 1 és a P6 T0-esete; `E10` `ag_c040`/`mtg_c099` söprése üres; `E11` a P8 T0-esete; `E12` `was_suspended` 4 / 4 és a doksi három helye (P9); `E13` a `synchronize-cycle` a `FORMAT_EXEMPT` és a `VALUES_EXEMPT` sorában (P10); `E14` a `D28` esetei a régi scriptekkel pirosak, utána zöldek, a meglévők zöldek (P11: 450 pass); `E15` a beszúrás kétszer és a tervezési ág szinkronja a `cycle-renumber/insert-twice` T0-esetben, a futó ág szinkronja (`git merge` + `roadmap-merge.py` ütközés nélkül, a `--suspension` `exit 0` a beolvadt előrevett ciklusra) egy eldobható tárolóban kézzel visszajátszva a P11 közben, a régi számú alap a `write-scope-check/renumbered-base`-ben, a `git push` hiánya az `insert-before-running`-ben, a `grep` üres, az új skill minden platformon települ (a T0 telepítési esetei, P12) |
| 2026-10-29 | a keret tesztje a kör tervével (`python3 tests/run-framework-test.py --auto --plan improvements/improvement-cycles/improve-list24.4.md`, tiszta munkafán, `dbce2b9`): `20261029T084343Z-auto` — rétegek T0 + T1 + T1′ (`type: auto`, token nélkül), 756 pass · 0 fail · 0 skip, 14,3 perc |
| 2026-10-29 | Végrehajtás kész — a következő lépés: `/asdev-merge-and-release improve-list24.4` (a #14 és a #15 zárása a beolvasztáskor) |
| 2026-10-29 | a beolvasztás előtt a Felhasználó kérésére egy `jegyzet` commit került az ágra (`99e59f7`, `improvements/jegyzet.md`); a kapu ezért új futást kért: `20261029T173055Z-auto` — T0 + T1 + T1′, 756 pass · 0 fail · 0 skip, 13,0 perc. Master merge kész: `improve-list24.4` → `main` (`--no-ff`, ütközés nélkül) |

## 8. Végrehajtási utasítás

1. `can-implement` kapu; a `-tasks.md` C. szakasza szerinti sorrend: **P1 → P6 → P2 → P3 → P4 → P7 → P8 → P9 → P10 → P11 → P12 → P5** (a
   scriptek előbb, hogy a skillek szövege a kész üzenetre hivatkozzon; a P1 és a P6 ugyanazt a `--create`-et
   bővíti, egymás után).
2. Csomagonként egy commit (`feat: improve-list24.4 Pk — <félmondat>`), benne a 9. szakasz csomaghoz tartozó
   doksi-sorai, mindkét nyelven; commit előtt a kötelező ellenőrzések (`framework-development.md` 1.) és a
   csomag tokenmentes T0-szintje (`--type auto --level 0`).
3. P1-ben, P6-ban, P7-ben, P8-ban, P9-ben, P10-ben és P11-ben a T0-eset kerül be először, a script változása nélkül (`--type auto --level 0` → piros,
   a Naplóba), utána a script, és ugyanez zöld (`D5`, `D8`); a csomag-commit a kettőt együtt viszi.
4. P4, P7 és P12 után a méret-próba (E3, E9, E15); ha a telepített `as-quick-flow` 445 fölé menne: állj meg, és kérdezd meg, mi
   essen ki (7/q).
5. A referencia-jegyzék eltérését (`--level 0 --accept`) a Napló megnevezi.
6. A kör végén `python3 tests/run-framework-test.py --auto --plan improvements/improvement-cycles/improve-list24.4.md`;
   a futás azonosítója a Naplóba; piros futással nincs zárás.
7. **Megállás:** ha a mért sorszámok a `main` változása miatt elcsúsztak, újramérsz; ha egy döntés a mérés
   alapján nem tartható (például a `list_open()` egy nyitott ágat nem lát), állj meg és kérdezz.

## 9. Dokumentáció

Mérés (2026-10-27): `grep -rn -E 'report-bug|brainstorm: NN|cycle-open|PW1' docs/hu docs/en README.md README-HU.md
ale-spec-directory-structure.md improvements/framework-development.md improvements/meta-improve-prompts.md`.

| oldal | szakasz | változás | döntés | csomag |
|---|---|---|---|---|
| `docs/{hu,en}/routes.md` | a két út leírása (`:9`) és a döntési tábla „Tipikus feladat” sora (`:15`) | „kisebb javítás” → „kisebb javítás (egy hibánál előbb `/as-report-bug`)”; en „minor fix” → „minor fix (for a bug, `/as-report-bug` first)” | `D3` | P4 |
| `docs/{hu,en}/routes.md` | *Mindkét út előtt: `/as-brainstorm`* (hu `:27–49`, en azonos szakasz) | a „Kemény korlátok” bekezdés (hu `:37`) ajánlás-felsorolása és a híd-ábra alatti bekezdés: hibánál az átadás `/as-report-bug brainstorm: NN`, a hibajavító útra (link a `full-flow.md#bugfix-route`-ra) | `D1` | P3 |
| `docs/{hu,en}/skills-and-agents.md` | a skill-tábla `as-quick-flow` sora (`:25`) | a bemenet oszlopa: a mai „`Rögzítve` hibajegy vagy `Nyitott` hibaleírás” marad; mellé: hibajegy nélküli hibánál a `/as-report-bug` | `D3` | P4 |
| `docs/{hu,en}/platform-integration.md` | a `cycle-open.py` git-műveletei (`:41`) | a felsorolásba a `git ls-files -o -i` és az árva ciklusmappa futási termékeinek törlése az ágnyitás előtt | `D7` | P6 |
| `docs/{hu,en}/skills-and-agents.md` | a skill-tábla `as-report-bug` sora (`:28`) | a bemenet oszlopa: `brainstorm: NN` is | `D2` | P2 |
| `docs/{hu,en}/skills-and-agents.md` | a skill-tábla `as-brainstorm` sora (`:27`) | a kimenet / átadás: hibánál `/as-report-bug` | `D1` | P3 |
| `docs/{hu,en}/full-flow.md` | a flow-ábra brainstorm-éle (hu `:57`, en `:56`, `BS -. "brainstorm: NN → cycle-design-input.md"`) | nem érintett, mérve: az ábra a ciklus-tervezés hídját mutatja; a hibajavító út belépője a `#bugfix-route` szakaszban áll (lent) | — | — |
| `docs/{hu,en}/full-flow.md` | *A hibajavítás útja* (hu `:171–`, `#bugfix-route`) | egy mondat: a belépő egy brainstormból is (`/as-report-bug brainstorm: NN`), a hibajegy a munkafájlból töltődik | `D2` | P2 |
| `docs/{hu,en}/alespec-sdlc.md` | *A belépő: `/as-report-bug`* (hu `:170`, en `:175`) | a bemenet felsorolásában a `brainstorm: NN` | `D2` | P2 |
| `docs/{hu,en}/alespec-sdlc.md` | az Ág 2 git-menete (hu `:210–218`, en `:217–`) | egy mondat: a fő ágra váltás után a felfüggesztett ciklus gitignore-olt futási termékei (riportok, coverage) a lemezen maradnának; a `cycle-open.py` az új ág nyitása előtt eltakarítja őket, más nem követett vagy gitignore-olt fájlnál megáll | `D7` | P6 |
| `docs/{hu,en}/conventions.md` | *Számozás és ágnyitás scripttel* (`:42`) | egy félmondat: az ágnyitás előtt a lemezen maradt árva ciklusmappa (egy másik ág ciklusának gitignore-olt futási termékei) eltakarítva | `D7` | P6 |
| `docs/{hu,en}/lightweight-flow.md` | a bevezető (`:5`, „kisebb javítás”) | a kisebb javítás hibajegyből vagy egy validálás hibaleírásából (egy új hibánál előbb `/as-report-bug`) | `D3` | P4 |
| `docs/{hu,en}/lightweight-flow.md` | *Hogyan indul egy ciklus?* (hu `:11`) | futó, aktív ciklus mellett a quick-flow nem nyit új ciklust (a `cycle-open.py` megáll, a két út: hiba → `/as-report-bug`, új feladat → a futó ciklus zárása után; a saját quick-flow ciklus folytatása kivétel) | `D4` | P1 |
| `docs/{hu,en}/lightweight-flow.md` | a brainstormból átvevő rész (hu `:101–105`, en `:100–104`, `/as-quick-flow brainstorm: NN`) | egy mondat: egy hibát leíró munkafájlnál a quick-flow megáll, és a `/as-report-bug brainstorm: NN`-t ajánlja | `D3` | P4 |
| `docs/{hu,en}/conventions.md` | *Számozás és ágnyitás scripttel* (`:42`) és a párhuzamos ciklusok szakasza (`:51`) | egy mondat, **szabály-azonosító nélkül** (`DG12`): a quick-flow ciklus csak aktív nyitott ciklus nélkül nyílik (egyszerre egy ciklus implementál, a quick-flow pedig egy menetben); kivétel a hibajavító nyitás, a saját quick-flow ciklus folytatása és a teljes flow tervezési ablaka | `D4` | P1 |
| `docs/{hu,en}/troubleshooting.md` | — | nem érintett, mérve: a `co_qf_running_cycle` és a `co_orphan_*` üzenetekben nincs szabály-azonosító, a `PW1` a `docs/`-ban nem áll (`grep -rn PW1 docs/` üres) — a szójegyzékbe nem kell felvenni | — | — |
| `README.md`, `README-HU.md` | a „mit szeretnél” tábla (`:31`) és a két út összevetése (`:272`) | „kisebb javítás” / „minor fix” → a `routes.md` sorával azonosan (egy hibánál előbb `/as-report-bug`) | `D3` | P4 |
| `README.md`, `README-HU.md` | a hiba sora (`:34`) és a skill-lista (`:76`) | a P2–P4 szempontjából nem érintett, mérve: a hiba sora már a `/as-report-bug`-ra mutat; a `brainstorm: NN` a skill-oldal részlete (az új skill sora: lent, P12) | — | — |
| `prompts/skills-{hu,en}/01-add-cycles.md` (hu `:308`, en `:309`), `prompts/shared-{hu,en}/plan-self-contained.md:37` | a flow-méret ellenőrzés (a quick-flow ajánlása) | nem érintett, mérve: a quick-flow egy hibajegy nélküli hibánál maga megáll, és a `/as-report-bug`-ra küld (`D3`); az őr ugyanígy (`D4`) | — | — |
| `ale-spec-directory-structure.md` | a `brainstorm.md` sora (`:54`) | „átadás … hibánál a `report-bug`-nak” | `D1` | P3 |
| `ale-spec-directory-structure.md` | a `report-bug.md` sora (`:55`) | „bemenet egy brainstorm munkafájlból is” | `D2` | P2 |
| `ale-spec-directory-structure.md` | a `quick-flow.md` sora (`:58`) | nem érintett, mérve | — | — |
| `ale-spec-directory-structure.md` | a `cycle-open.py` sora (`:183`) | a hívókhoz az `as-quick-flow` (`--next --flow quick-flow`: `exit 2` futó, aktív nyitott ciklusnál, a saját quick-flow ciklus kivételével); a leíráshoz: *„the `--create` removes, before switching, an orphan cycle folder of another branch that holds only the framework's gitignored run output (`test-report/`, `analyze/slices/`); stops on any other untracked or ignored file”* | `D4`, `D7` | P1, P6 |
| `docs/{hu,en}/quick-start.md`, `concepts.md`, `cycle-artifacts.md`, `model-selection.md`, `quality-gates.md` | — | nem érintett, mérve (a `report-bug` találatok a hibajegy fogalmáról, a modellről és a kapukról szólnak, a bemenetről nem) | — | — |
| `improvements/framework-development.md` | — | nem érintett, mérve (a keret fejlesztési folyamata nem változik) | — | — |
| `improvements/meta-improve-prompts.md` | a skill-lista `as-brainstorm` (`:20`) és `as-report-bug` (`:28`) sora; a prompt-tábla `brainstorm.md` (`:93`), `report-bug.md` (`:94`) és `quick-flow.md` (`:98`) sora; a script-tábla `cycle-open.py` sora (`:160`) | `:20`, `:93` — hibánál átadás a `/as-report-bug`-nak (`D1`); `:28`, `:94` — a bemenetben a `brainstorm: NN` (`D2`); `:98` — hibajegy nélküli hibánál megáll (`D3`); `:160` — a `--next --flow quick-flow` őre és a `--create` árvamappa-takarítása (`D4`, `D7`) | `D1`–`D4`, `D7` | P5 |
| `ale-spec-directory-structure.md` | a `parallel-cycles.md` sora (`:95`) | „PW1–PW5 … and the gate before 06” → mellé: „and why a quick-flow cycle does not open next to an active open cycle” | `D4` | P1 |
| a 9. szakasz grep-jének többi találata | `docs/{hu,en}/conventions.md:9`, `:43`, `:79`, `:101`, `:280`; `skills-and-agents.md:12`, `:26`, `:29`, `:40`, `:52`; `alespec-sdlc.md` hu `:185`, `:287` (en `:191`, `:296`); `full-flow.md:173`, `:243–244`; `ale-spec-directory-structure.md:25`, `:42`, `:56`, `:59`, `:77`, `:110`, `:116`, `:156–158`, `:170`, `:408`, `:409`; a meta-prompt `:29`, `:30`, `:49`, `:99`, `:107`, `:122`, `:157`, `:162`, `:168`, `:210`–`:233`, `:415`–`:477` | nem érintett, mérve (a 3. validálási kör egyenként átnézte): az `as-report-alespec-issue` részszava, a `cycle-open.py` számozása, a `--jira`, a worktree, a formátum-jelölő — a kör egyiket sem változtatja | — | — |
| `improvements/meta-improve-prompts.md` | „A promptok aktuális állapota” | a kör összefoglalója: a hiba bejárata a brainstormból (`/as-report-bug brainstorm: NN`), a quick-flow hibajegy nélkül nem vesz át hibát, a `cycle-open.py` quick-flow-őre és az árva ciklusmappa takarítása (#14) | `D1`–`D4`, `D7` | P5 |
| `docs/{hu,en}/troubleshooting.md` | a szójegyzék `RP1`, `R1` sora (`:78`) | „Az útvonal-formátum (kód a repó gyökeréhez, doksi-link a fájlhoz képest; egy projekten kívüli fájl abszolút)” | `D9` | P7 |
| `docs/{hu,en}/self-healing-loops.md` | *Útvonal-konvenció egyetlen helyen* (`:348`) | az „abszolút, gép-specifikus (`/home/…`, `C:\Users\…`) és `file://` alak egyik esetben sem érvényes” helyett: a repón belüli fájlra az abszolút és a `file://` alak nem érvényes; egy projekten kívüli fájl (másik repó) útvonala abszolút, a repóból kifelé mutató `../` alak hiba | `D9`, `D10` | P7 |
| `ale-spec-directory-structure.md` | a `path-format.md` sora (`:108`) | „…, a document link to the file's own directory; a file outside the project by an absolute path.” | `D9` | P7 |
| `ale-spec-directory-structure.md` | az `analyze-gate-check.py` (`:148`) és a `manual-test-gate-check.py` (`:179`) sora | nem érintett, mérve (4. validálási kör): a sor az útvonal-szabályt nem részletezi (az `analyze-gate-check.py` sorában nincs `R1`, a `manual-test-gate-check.py` sorában csak „MG1–MG10”) | — | — |
| `docs/{hu,en}/cycle-artifacts.md` (`:209`, `:215`), `conventions.md` (`:67`, `:233`), `installation.md` | — | nem érintett, mérve: a „repó gyökeréhez képest relatív” a `run-tests.py` eredményfájljáról, a helyőrzőkről, a worktree `cd ../`-járól és a `files:` globról szól, nem az RP1-ről | — | — |
| `improvements/meta-improve-prompts.md` | `7/c` (`:302–303`), a közös blokkok `path-format.md` sora (`:212`), a script-tábla `manual-test-gate-check.py` (`:172`) és `analyze-gate-check.py` (`:145`) sora; „A promptok aktuális állapota” | `7/c`: a projekten kívüli fájl abszolút, a kifelé mutató `../` hiba; a többi sor csak, ha a szabályt sorolja; az összefoglalóban a második bővítés is | `D9`, `D10` | P5 |
| `docs/{hu,en}/full-flow.md` | *A hibajavítás útja* (`#bugfix-route`), a visszatérés mondata (`:186`: *„… és felajánlja, hogy visszavált az ágára (ha az egy másik munkafában áll, a `cd` sorát adja …)”*) | mellé: *„… a fő ágon állva a váltás parancsát (`git switch <ág>`) a `/clear` előtt adja”* | `D13` | P8 |
| `docs/{hu,en}/alespec-sdlc.md` | az Ág 2 visszatérése („a ciklusvég záró üzenete a scriptből adja a visszatérést: figyelmeztet a felfüggesztett ciklusra …, és az ágens felajánlja a visszaváltást”, hu `:222–`) | mellé: a fő ágon állva a váltás parancsát (`git switch <ág>`) is megadja, a `/clear` előtt | `D13` | P8 |
| `prompts/skills-{hu,en}/09b-merge.md` (`:214`), `09-merge-deploy-test.md` (`:444`), `report-bug.md` (*A visszatérés*) | a visszatérés farkának felsorolása (mérve: a `09b:214` és a `09:444` sorolja — *„a figyelmeztetés, az ág, a fázis, ahol megállt, a szinkron parancsa és a várható folytatás — ne írd át, és ne tegyél mellé saját `git switch` sort”*) | a felsorolásba: „a fő ágon állva a váltás parancsa”; a *„ne tegyél mellé saját `git switch` sort”* marad (a farok adja); a `report-bug.md` *A visszatérés* része ugyanígy, ha sorolja | `D13` | P8 |
| `ale-spec-directory-structure.md` | a `phase-close.py` sora (`:157`: *„At the end of a bugfix cycle (`09`, `09b`, centralized `09a`), if the `Suspended cycle` field …”*) | mellé: *„… on the main branch the switch command (`git switch <branch>`) before `/clear`”*; a P12-ben: *„after a priority cycle, too”* | `D13`, `D26` | P8, P12 |
| `docs/{hu,en}/full-flow.md` | *A hibajavítás útja* táblája (`#bugfix-route`, hu `:175–183`) | új sor a „csak felfüggesztett ciklus áll” után: „egy ciklus, amelyet egyszer már egy hibajavító ciklus miatt felfüggesztettünk (a szinkron után is) | külön hibajavító ciklus | a ciklus elé (`NN.M`), kérdés nélkül — a hibajavítás helye ciklusonként egyszer dől el”; a tábla alatt egy mondat a szabályról (Ág 1 után több hiba is mehet a ciklusba, Ág 2 után már egy sem) | `D15`, `D17` | P9 |
| `docs/{hu,en}/alespec-sdlc.md` | *Megkeresi a futó ciklust — minden ágon* (hu `:186`) | a felfüggesztett ciklus mondata után: a hibajavítás helye ciklusonként egyszer dől el, az első hibánál; ha a ciklus egyszer külön hibajavító ciklust kapott, a szinkron után sem kerül a mappájába hiba (a `--list-open` jelzi: egyszer már felfüggesztve) | `D15`, `D16`, `D17` | P9 |
| `docs/{hu,en}/skills-and-agents.md` | az `as-report-bug` sora (`:28`) | „a felfüggesztett ciklus futónak számít (…)” mellé: „az egyszer már felfüggesztett ciklus a szinkron után is (új hibája külön hibajavító ciklust kap, kérdés nélkül)” | `D15` | P9 |
| `docs/{hu,en}/conventions.md` | a `--list-open` leírása (*Számozás és ágnyitás scripttel*, `:42`) | „… hogy felfüggesztett-e (`suspended.md`), egyszer már felfüggesztett-e (a `suspended.md` a ciklus ágának történetében), és hogy hibajavító ciklus-e” | `D16` | P9 |
| `ale-spec-directory-structure.md` | a `cycle-open.py` sora (`--list-open`) és a `report-bug.md` sora | `was_suspended`; „the place of a fix is decided once per cycle: after a separate bugfix cycle no later bug goes into the cycle's folder” | `D15`, `D16` | P9 |
| `docs/{hu,en}/quality-gates.md` | *A fázis belépője* 1. és 2. pontja (hu `:196–197`, en `:195–196`) | 1.: „Kivétel csak az `/as-project-setup`” → „Kivétel az `/as-project-setup` és az `/as-synchronize-cycle` (a fő ág frissített `conventions.md`-jét épp ő hozza át; utána a következő fázis belépője újra mér)”; 2.: a kivételek közé az `/as-synchronize-cycle` | `D18` | P10 |
| `docs/{hu,en}/skills-and-agents.md` | a belépő bekezdése (`:40`) | a kötött mezők kivételeinél: „az `/as-project-setup`, az `/as-report-bug` és az `/as-synchronize-cycle` átmegy”; a formátumnál ugyanez a szinkronra | `D18` | P10 |
| `docs/{hu,en}/troubleshooting.md` | a „régi formátumú `conventions.md`” sora (`:11`) | a teendőhöz: ha a ciklus ága régi, de a fő ágon már frissítve van, előbb `/as-synchronize-cycle` (a szinkron nem áll meg rajta, és áthozza) — a ciklus ágán ne frissíts külön | `D18` | P10 |
| `docs/{hu,en}/full-flow.md` | *Ha a fő branch előrébb jár* (`:211`) | nem érintett, mérve: a kivételeket nem sorolja, a [Minőségi kapuk] oldalra mutat | — | — |
| `ale-spec-directory-structure.md` | a `main-ahead-check.py` sora (`:158`) | „the only exception is `as-project-setup`” → „the exceptions are `as-project-setup` and `as-synchronize-cycle` (it brings in the main branch's updated `conventions.md`)”; az (1b) kivételeihez a szinkron | `D18` | P10 |
| `improvements/meta-improve-prompts.md` | a script-tábla `main-ahead-check.py` sora (`:157`), a prompt-tábla `synchronize-cycle.md` sora (`:96`); „A promptok aktuális állapota” | `:157`: „kivétel csak a `project-setup`” → mellé a `synchronize-cycle`, a kötött mezőknél is; `:96` csak, ha a belépőt részletezi; az összefoglalóban az ötödik bővítés (#15) | `D18` | P5 |
| `docs/{hu,en}/skills-and-agents.md` | a skill-tábla (a `as-report-bug` sora után) | új sor: `/as-add-cycle-before-current` — egy nem hibajavító ciklus a futó elé (`cycle-NN_priority_…`), a futó és a mögötte állók eggyel hátrébb, a futó felfüggesztve; bemenet: leírás vagy `brainstorm: NN` | `D21`, `D22` | P12 |
| `docs/{hu,en}/full-flow.md` | *A hibajavítás útja* (`#bugfix-route`) után | új szakasz: *Egy ciklus elé szúrása* (`#priority-cycle`) — mikor (egy sürgős, nem hiba jellegű feladat), a számozás és az eltolás, a saját ág, a felfüggesztés és a visszatérés a szinkronnal; mi a különbség a hibajavító ciklushoz képest (alsorszám vs. átszámozás) | `D21`–`D24`, `D26` | P12 |
| `docs/{hu,en}/alespec-sdlc.md` | a hibajavító út és a szinkron szakasza | egy bekezdés: az elé szúrás átszámozással; melyik ágon mi történik (`D23`), a szinkron a roadmap eltolásával (`D24`), a felfüggesztést okozó ciklus lehet előrevett is (`D26`) | `D23`, `D24`, `D26` | P12 |
| `docs/{hu,en}/conventions.md` | *Számozás és ágnyitás scripttel* (`:42`) | a `_priority` címke, a `cycle-renumber.py` és a `specs/renumber-log.md`; a commit-tárgy `cycle-NN:` mellé: átszámozás után a ciklus korábbi számú commitjait a mappája azonosítja | `D22`, `D23`, `D25` | P12 |
| `docs/{hu,en}/cycle-artifacts.md` | a ciklus mappája és a `specs/` közös fájljai | a `cycle-design-input.md` az előrevett ciklusnál (a bemenet és a `Felfüggesztett ciklus` mező) és a `specs/renumber-log.md` | `D21`, `D24`, `D26` | P12 |
| `docs/{hu,en}/routes.md` | a döntési tábla (`:15` környéke) | egy sor: „egy sürgős feladat a futó ciklus elé” → `/as-add-cycle-before-current` | `D21` | P12 |
| `README.md`, `README-HU.md` | a „mit szeretnél” tábla (a hiba sora, `:34`, után) és a skill-lista (`:76`) | a táblában egy sor: „egy sürgős feladat a futó ciklus elé” → `/as-add-cycle-before-current`; a skill-listában az új skill | `D21` | P12 |
| `prompts/skills-{hu,en}/help.md` | az irányító tábla (`:30`, *„egy hiba a projektben → `/as-report-bug`”*) | utána: *„egy sürgős feladat a futó ciklus elé → `/as-add-cycle-before-current`”* | `D21` | P12 |
| `docs/{hu,en}/cycle-artifacts.md` | a `suspended.md` sora (`:44`: *„írja: `as-report-bug` … mert egy külön hibajavító ciklus fut előbb — a nevét a `Hibajavító ciklus` mező adja”*) | *„írja: `as-report-bug`, `as-add-cycle-before-current` … mert egy hibajavító vagy egy előrevett ciklus fut előbb (`Hibajavító ciklus` / `Előrevett ciklus` mező)”*; a `cycle-design-input.md` sorában a `Felfüggesztett ciklus` mező | `D26` | P12 |
| `docs/{hu,en}/troubleshooting.md` | *„A ciklus fel van függesztve”* (`:23`) | *„Egy hibajavító vagy egy előrevett ciklus miatt …; annak beolvasztása után: `/as-synchronize-cycle …`”* | `D26` | P12 |
| `docs/{hu,en}/skills-and-agents.md` | az `as-synchronize-cycle` sora (`:30`, *„**A ág** (`suspended.md`, hibajavítás után)”*) | *„A ág (`suspended.md`, a felfüggesztést okozó — hibajavító vagy előrevett — ciklus után)”* | `D26` | P12 |
| `docs/{hu,en}/alespec-sdlc.md` | a verzió-tábla (hu `:77`, en `:79`, *„a bugfix beelőz … PATCH”*) és az invariáns mondata (hu `:92`, en `:94–95`, *„a 33-as száma végleges”*) | a táblába egy sor: *„egy ciklus elé szúrva | `cycle-33_priority_x` | MINOR”*; a `:92` mondata: *„az elkezdett szám végleges — kivéve, ha egy előrevett ciklus elé kerül: akkor eggyel hátrébb tolódik”* | `D22` | P12 |
| `docs/{hu,en}/conventions.md` | *Számozás és ágnyitás scripttel* (`:42`, az invariáns) és a roadmap összefésülése (`:85`, *„A roadmapot mindkét ciklus írja … `roadmap-merge.py`”*) | `:42`: az invariáns új alakja (`D22`); `:85`: *„átszámozás után a `roadmap-merge.py` előbb a `specs/renumber-log.md` szerint tolja el a címsorokat”* | `D22`, `D24` | P12 |
| `docs/{hu,en}/platform-integration.md` | a fő ágens scriptjeinek git-műveletei (`:41`) | a `cycle-renumber.py`: `git mv`, `git branch -m`, munkafánál `git -C`; push nincs (a skill kódblokkja, jóváhagyással) | `D23` | P12 |
| `docs/{hu,en}/troubleshooting.md` | a szójegyzék / a hibák táblája | „a ciklus száma megváltozott” sor: az átszámozás nyoma a `specs/renumber-log.md`-ben; a régi távoli ág törlése | `D23`, `D24` | P12 |
| `ale-spec-directory-structure.md` | a skillek táblája; a scriptek táblája (`cycle-renumber.py` új, `cycle_ids.py`, `cycle-open.py`, `roadmap-merge.py`, a keresők és a `contract-guard.py`, `sonar_common.py`, `cycle-status.py`); a `specs/` fájljai (`renumber-log.md`, `suspended.md` mezői) | az új sorok és a kiegészítések | `D21`–`D26` | P11, P12 |
| a `cycle-open.py` docstringje (`:20–24`) | a számozás invariánsa | az invariáns új alakja (`D22`), a script változásával együtt | `D22` | P11 |
| `improvements/meta-improve-prompts.md` | a skill-lista, a prompt-tábla, a script-tábla új és érintett sorai; „A promptok aktuális állapota” | az új skill és script, az összefoglalóban a hatodik bővítés | `D21`–`D28` | P5 |
