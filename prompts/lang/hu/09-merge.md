<!--
  A `09-merge` PROJEKT-NYELVI blokkjai (9.4 kiemelés).
  Ezt a fájlt a telepítő build-time emeli be az INCLUDE markerek helyére, a
  választott PROJEKT-nyelv (`PROJECT_LANG`) szerint; a marker alakja
  `lang/09-merge.md#<horgony>`.
  A blokkok SZÓ SZERINT kerültek ide — ne fogalmazd át, ne egységesítsd.
  Az ANCHOR sorok NEM részei a beemelt szövegnek, csak határolók (8.9).
  FIGYELEM: ebbe a vezető jegyzetbe ne kerüljön komment-lezáró szekvencia.
-->

<!-- ANCHOR:RD8-merge-megerosites -->
> *"A validálás és a review tiszta (07), a doc-sync kapu zöld. Készen állok a merge-re a `<szolgáltató>` stratégia szerint (`feature/cycle-NN-<cycle-name>` → `<target branch>`). Végrehajthatom?"*

_A dev-teszt kihagyásának ágán — ez a kérdés mindig elhangzik:_
> *"A validálás és a review tiszta (07), a doc-sync kapu zöld. **A dev-tesztet kihagytuk** — a te döntésed, környezeti hiba után: `<az ok>`; a hibaleírás: `test-report/dev-test/failed-validation-NN.md`, kiváltó ok: `<a Kiváltó ok sora>`. A ciklus **dev-teszt nélkül** olvad be a `<szolgáltató>` stratégia szerint (`feature/cycle-NN-<cycle-name>` → `<target branch>`). Végrehajthatom?"*

<!-- ANCHOR:zaro-uzenet -->
> *"A validálás és a kódreview a 07-ben sikeres volt, a doc-sync kapu zöld, és a ciklust lezártam a `conventions.md` Merge stratégiája szerint (`<lokális beolvasztás: squash | merge commit | rebase — a Merge típusa szerint` / `PR létrehozva>`). A ciklus sikeresen lezárult, és a `<X.Y.Z>` verziót állította elő (`VERSION`). A fő ág-ellenőrzés (`pr-round.py fresh`): `<a kimenet OK-sora>`. `<a dev-teszt kihagyásának ágán: „A dev-tesztet környezeti hiba miatt kihagytuk (<az ok>; test-report/dev-test/failed-validation-NN.md): a ciklus dev-teszt nélkül olvadt be.”>`"*
>
> *Segédkód-ciklusban (a léptetés `VERSION_STEP=NONE`) az első két mondat helyett: „A validálás segédkód-körrel zárt (csak a gyors tesztek — a ciklusban nincs termék-változás, ezért kódreview nem volt), a doc-sync kapu zöld, és a ciklust lezártam a `conventions.md` Merge stratégiája szerint. A verzió nem lépett (`<X.Y.Z>`), deploy és dev-teszt nem volt.”*

Utána a `phase-close.py` kimenete, **szó szerint** — a következő lépést a script a roadmapból választja (van-e következő, még nyitott ciklus; hibajavító ciklusnál, ha egy felfüggesztett ciklus vár rá, annak a folytatását). Ha a kimenet utolsó sora a visszaváltás kérdése, várd meg a választ — ez az egyetlen kivétel a „szó szerint, utána semmi” alól:

```bash
python3 <platform-scripts-mappa>/phase-close.py --phase 09 --result pass --cycle specs/cycle-NN-<cycle-name>
```

_Ha a script nem futtatható, a farok kézzel, ugyanebben a sorrendben — a parancs a roadmap szerint EGY:_
> `Commit: <azonosító> — <üzenet>`
> <a roadmapon van következő, nyitott ciklus: <doc-link:`/as-write-spec`|skills-and-agents#as-write-spec> | nincs: <doc-link:`/as-add-cycles`|skills-and-agents#as-add-cycles>>
> *Az új ciklus megkezdése előtt mindenképpen futtass egy `/clear` parancsot a kontextus kiürítéséhez, majd használd ezt a parancsot:*
> ```
> <van következő ciklus: /as-write-spec input: @specs/roadmap.md, ciklus: cycle-NN-<cycle-name> | nincs: /as-add-cycles>
> ```

_Hibajavító ciklusnál, ha a `bugfix-01/bug-report.md` `Felfüggesztett ciklus` mezője egy ciklust nevez meg, és az még felfüggesztve áll, a parancs helyett a folytatása:_
> `Commit: <azonosító> — <üzenet>`
> *<doc-link:`/as-synchronize-cycle`|skills-and-agents#as-synchronize-cycle>*
> ⚠ *A hibajavító ciklus kész — a felfüggesztett ciklus most folytatható: `<cycle-NN-név>`, ág `<ág>`; ott állt meg: <az első le nem zárt fázisa>.*
> *Előtte futtass egy `/clear` parancsot a kontextus kiürítéséhez:*
> ```
> /as-synchronize-cycle input: @specs/<cycle-NN-név>
> ```
> *Visszaváltsak most a `<ág>` ágra?*

<!-- ANCHOR:pr-kotelezo -->
> *"A `conventions.md` `## Review and merge` szekciója szerint ebben a projektben **PR feladás van** (`PR submission: yes`). Az `/as-merge-deploy-test` csak PR nélküli üzemmódban használható — PR mellett a ciklusvég két külön lépés:*
> ```
> /as-create-pr input: @specs/cycle-NN-<cycle-name>
> /as-merge     input: @specs/cycle-NN-<cycle-name>
> ```
> *Kezdd a `/as-create-pr`-rel."*

<!-- ANCHOR:pr-felesleges -->
> *"A `conventions.md` `## Review and merge` szekciója szerint ebben a projektben **nincs PR feladás** (`PR submission: no`) — a ciklus az `/as-merge-deploy-test` skillel zárul, egy lépésben. Mégis nyissak PR-t (pl. mert ennél a ciklusnál külső review kell), vagy váltsunk az `/as-merge-deploy-test`-re?"*

<!-- ANCHOR:gh-belepes -->
> *"A PR megnyitásához be kell lépned a `gh` CLI-vel — most nem vagy belépve (a `gh auth status` hibát adott). Nyiss egy **új terminált**, és futtasd:*
> ```
> gh auth login
> ```
> *Ha beléptél, futtasd újra:*
> ```
> /as-create-pr input: @specs/cycle-NN-<cycle-name>
> ```"

<!-- ANCHOR:glab-belepes -->
> *"A merge request megnyitásához be kell lépned a `glab` CLI-vel — most nem vagy belépve (a `glab auth status` hibát adott). Nyiss egy **új terminált**, és futtasd (saját üzemeltetésű GitLabnál a `--hostname <host>` kapcsolóval):*
> ```
> glab auth login
> ```
> *Ha beléptél, futtasd újra:*
> ```
> /as-create-pr input: @specs/cycle-NN-<cycle-name>
> ```"

<!-- ANCHOR:deploy-megerosites -->
> *"A ciklus a `<X.Y.Z>` verzióval (`<commit>`) készen áll a teszt-környezetre. **Mit:** a `feature/cycle-NN-<cycle-name>` ág csúcsa, `<csomag / image>:<X.Y.Z>`. **Hova:** `<cél-környezet>`. **Parancs:** `<a build és deploy parancs szó szerint>`. **Ha a dev-teszt bukik:** a diagnosztika után a javító hurok indul, emberi beavatkozás nélkül — a javított kódot a hurok körei a léptetett verzióval **újra telepítik** és dev-tesztelik, külön kérdés nélkül (ez a jóváhagyás a hurok köreire is szól); a `<visszaállító parancs>` csak a hurok megállásakor fut, a léptetés ilyenkor visszaáll, a `main` érintetlen marad. Telepíthetem?"*
>
> *Választás: **telepítés** · **nem** (megállás, a `main` érintetlen) · **a deploy kimarad, a dev-teszt a futó példányon fut** (futó verzió: `<a lekérdezés eredménye>`). `<Ha a terv <field:f_self_deploys> mezője igen: „A terv szerint a ciklus maga telepít: <a mező szövege> — ezért a kihagyást ajánlom.”>` `<Csak ha a failed-validation.py env-open exit 0: · **a dev-teszt kimarad, a ciklus dev-teszt nélkül olvad be** (kötelező okkal — a legutóbbi dev-teszt környezeti hiba miatt bukott: `failed-validation-NN.md`, kiváltó ok: <a Kiváltó ok sora>; az ajánlás a környezet javítása és a telepítés)>`*

<!-- ANCHOR:dev-teszt-riport-sablon -->
```markdown
# Dev-teszt riport — cycle-NN-<cycle-name>

- **Eredmény:** `<PASS | FAIL | kihagyva>`
- **Kísérletek:** <N>
- **Utolsó frissítés:** <ÉÉÉÉ-HH-NN ÓÓ:PP>

## Kísérlet <N> — <ÉÉÉÉ-HH-NN ÓÓ:PP> — <folyamatban | PASS | FAIL | kihagyva>

| | |
|---|---|
| **Mit** | ciklus ág: `feature/cycle-NN-<cycle-name>` · commit: `<SHA>` · verzió: `<X.Y.Z>` · címke: `<csomag / image>:<X.Y.Z>` |
| **Hova** | `<cél-környezet: név és elérés>` |
| **Parancs** | `<a build és deploy parancs szó szerint>` |
| **Mikor** | `<ÉÉÉÉ-HH-NN ÓÓ:PP>` |
| **Kilépő kód** | `<0 vagy a hiba kódja>` — a teljes kimenet: `deploy.log` |

### Fő ág-ellenőrzés

- **Eredmény:** `<a pr-round.py fresh kimenetének OK-sora>`

### Health-check

- **Parancs:** `<a health-check parancs>`
- **Eredmény:** `<zöld, az első zöld válasz <ÓÓ:PP:MM> / az időkorlát (<időkorlát>) lejárt, az utolsó kimenet: …>`
- **Futó verzió:** `<egyezik a címkével / eltér: …/ nincs lekérdezés>`

### Dev-teszt

- `<kategória>` (<környezet>) — <X> passed / <Y> failed / <Z> skipped — `<PASS | FAIL>`
- Kilépő kód: `<kód>` · [`results.json`](results.json)

### Riport-kapu

- `<a report-gate-check.py összegző sora szó szerint>`

### Visszaállítás

- Parancs: `<a visszaállító parancs>` · kilépő kód: `<kód>` · [`rollback.log`](rollback.log) · [`diagnostics.log`](diagnostics.log)

### Mi következett

- <Javító hurok — [validation-report.md](validation-report.md) | Megállás — [failed-validation-NN.md](failed-validation-NN.md)>
```

_A fejlécet és a `## Kísérlet` címsort a `--dev-test-attempt`, a **Dev-teszt** szakaszt a `--phase dev-test` futása, a **Visszaállítás** részt a `--deploy-failure` írja. Te a deploy-részt (a tábla, a Fő ág-ellenőrzés, a Health-check), a **Riport-kapu** sorát és — csak bukott kísérletnél — a **Mi következett** sort írod, a blokk végére. A deploy kihagyásánál a tábla helyén a `--deploy-skip` sora áll._

<!-- ANCHOR:fo-ag-stop -->
> **[CIKLUSVÉG · megállt · a fő ág]**
> *"A ciklusvég megállt a deploy és a beolvasztás előtt: <a pr-round.py fresh STOP-sora szó szerint>. A `main` érintetlen, a ciklus ágán nem változott semmi. A teendő, ebben a sorrendben — mindegyik előtt egy `/clear`:"*
> ```
> <a pr-round.py fresh kimenetének parancsai, sorrendben, szó szerint>
> ```
> *A szinkron behozza a friss fő ágat, a validálás a behozott kódot méri (teljes flow-ban utána a doc-sync a dokumentációt), és a ciklusvég újrafuttatása ugyanezzel az ellenőrzéssel indul: csak a mai fő ágon zölden validált ciklus megy tovább a deployra és a beolvasztásra."*
> *Ha a STOP-sor nem követett fájlokat nevez meg, a kimenet teendője nem parancs-lánc, hanem fájlonként a commit vagy a `.gitignore`-sor és a commitja, utána újra a ciklusvég — validálás nélkül: a validált kód a commit után egyezik a commitolttal.*

<!-- ANCHOR:dev-teszt-bukas-uzenet -->
> **[DEV-TESZT · bukott · `<a bukás oka egy szóval: deploy / health-check / teszt / riport-kapu>`]**
> *"A dev-teszt megbukott, és <a javító hurok <N> javítási kísérlet után sem hozta zöldre / a hiba a hurokban nem javítható / környezeti hiba — a javító hurok nem indult; ha a környezet nem javítható időben, a `/as-merge-deploy-test` újrafuttatásakor a dev-teszt okkal kihagyható, és a ciklus dev-teszt nélkül olvad be>; a `main` érintetlen. A bizonyíték a `test-report/dev-test/` mappában van (a hurok köreivel együtt). A teszt-környezet <az előző verzióra állt vissza / a visszaállítás is bukott — a környezet a hibás `<X.Y.Z>` verzión áll, ezt kézzel kell rendezni>, a verzió-léptetés visszaállt. A teendőt egy hibaleírás rögzíti: `test-report/dev-test/failed-validation-NN.md` — a hiba valószínűleg a(z) <javasolt fázis> fázisban van, mert <indok>. <egy-két mondat arról, mit kell a fogadó fázisban figyelembe venni>. A folyamat onnan a szokásos úton tér vissza ide: … → 07 → 08 → `/as-merge-deploy-test`; a léptetés újraszámolódik, a deploy és a dev-teszt újra fut."*

Utána a `phase-close.py` kimenete, **szó szerint** — a parancsot a script a hibaleírás `<field:f_fv_phase>` mezőjéből választja:

```bash
python3 <platform-scripts-mappa>/phase-close.py --phase 09 --result stop --cycle specs/cycle-NN-<cycle-name> --failure-description specs/cycle-NN-<cycle-name>/test-report/dev-test/failed-validation-NN.md
```

_Ha a script nem futtatható, a farok kézzel, ugyanebben a sorrendben:_
> `Commit: <azonosító> — <üzenet>`
> *<doc-link:megállási út|self-healing-loops#failed-validation>*
> *Futtass egy `/clear` parancsot, majd folytasd így:*
> ```
> /as-implement input: @specs/cycle-NN-<cycle-name>/test-report/dev-test/failed-validation-NN.md
> ```
>
> _A parancs a javasolt fázisé: kód, vagy a terv tartalmi hiánya → `/as-implement` (a terv hiányára driftet nyit) · quick-flow ciklusban (`spec-plan.md`, `tasks.md` vagy a kód) → `/as-quick-flow` · környezeti hiba → nincs fázis: a hiba elhárítása után `/as-merge-deploy-test input: @specs/cycle-NN-<cycle-name>` — ha a környezet nem javítható időben, ugyanez a parancs a dev-teszt kihagyását is felkínálja (okkal; a ciklus dev-teszt nélkül olvad be)._
> **A válasz végén: kattintható link a hibaleírásra és a `dev-test-report.md`-re.**

<!-- ANCHOR:zaro-uzenet-create-pr -->
> *"A PR megnyitva: `<PR link>`. A ciklus ága felküldve, a `cycle-status.md` frissítve. A ciklus még nyitott: a PR köre zárja — a fő branch behozása, a validálás a `test-report/pr-validate/` mappába, és a beolvasztás. Izolált SDD-ben ezt az `as-merge` végzi. Központosított SDD-ben a CI/CD indítja automatikusan a PR megnyitására, a beolvasztás nélkül: a zöld pipa után a PR-t te (vagy a PR elfogadója) olvasztod be a szolgáltatónál."*

Utána a `phase-close.py` kimenete, **szó szerint**. Ha az utolsó sora a visszaváltás kérdése (központosított úton egy felfüggesztett ciklus vár), várd meg a választ — ez az egyetlen kivétel a „szó szerint, utána semmi” alól:

```bash
python3 <platform-scripts-mappa>/phase-close.py --phase 09a --result pass --cycle specs/cycle-NN-<cycle-name>
```

_Ha a script nem futtatható, a farok kézzel, ugyanebben a sorrendben — a `conventions.md` `SDD mode` mezője szerint EGY:_

_Izolált SDD (`SDD mode: isolated`):_
> `Commit: <azonosító> — <üzenet>`
> *<doc-link:`/as-merge`|skills-and-agents#as-merge>*
> *Előtte futtass egy `/clear` parancsot a kontextus kiürítéséhez:*
> ```
> /as-merge input: @specs/cycle-NN-<cycle-name>
> ```

_Központosított SDD (`SDD mode: centralized`) — `/clear` és parancs nélkül:_
> `Commit: <azonosító> — <üzenet>`
> *<doc-link:a PR köre a központi CI-ben|centralized-ci>*
> <ui:pc_09a_centralized>

_Hibajavító ciklusnál, ha a `bugfix-01/bug-report.md` `Felfüggesztett ciklus` mezője egy ciklust nevez meg, és az még felfüggesztve áll, a parancs helyett a folytatása:_
> `Commit: <azonosító> — <üzenet>`
> *<doc-link:`/as-synchronize-cycle`|skills-and-agents#as-synchronize-cycle>*
> ⚠ *A hibajavító ciklus kész — a felfüggesztett ciklus most folytatható: `<cycle-NN-név>`, ág `<ág>`; ott állt meg: <az első le nem zárt fázisa>.*
> <ui:pc_resume_09a_centralized>
> *Előtte futtass egy `/clear` parancsot a kontextus kiürítéséhez:*
> ```
> /as-synchronize-cycle input: @specs/<cycle-NN-név>
> ```
> *Visszaváltsak most a `<ág>` ágra?*

<!-- ANCHOR:zaro-uzenet-merge -->
> *"A PR körének validálása zöld volt (vagy kimondottan kihagyva, mert a helyi validálás ugyanerre a kódra szólt), a bizonyítéka a `test-report/pr-validate/` mappában, és a ciklus beolvadt a fő branch-be — a ciklus lezárult, és a `<X.Y.Z>` verziót állította elő (`VERSION`)."*

Utána a `phase-close.py` kimenete, **szó szerint** — a következő lépést a script a roadmapból választja (hibajavító ciklusnál, ha egy felfüggesztett ciklus vár rá, annak a folytatását). Ha a kimenet utolsó sora a visszaváltás kérdése, várd meg a választ — ez az egyetlen kivétel a „szó szerint, utána semmi” alól:

```bash
python3 <platform-scripts-mappa>/phase-close.py --phase 09b --result pass --cycle specs/cycle-NN-<cycle-name>
```

_Ha a script nem futtatható, a farok kézzel, ugyanebben a sorrendben — a parancs a roadmap szerint EGY:_
> `Commit: <azonosító> — <üzenet>`
> <a roadmapon van következő, nyitott ciklus: <doc-link:`/as-write-spec`|skills-and-agents#as-write-spec> | nincs: <doc-link:`/as-add-cycles`|skills-and-agents#as-add-cycles>>
> *A következő ciklus megkezdése előtt futtass egy `/clear` parancsot:*
> ```
> <van következő ciklus: /as-write-spec input: @specs/roadmap.md, ciklus: cycle-NN-<cycle-name> | nincs: /as-add-cycles>
> ```

_Hibajavító ciklusnál, ha a `bugfix-01/bug-report.md` `Felfüggesztett ciklus` mezője egy ciklust nevez meg, és az még felfüggesztve áll, a parancs helyett a folytatása:_
> `Commit: <azonosító> — <üzenet>`
> *<doc-link:`/as-synchronize-cycle`|skills-and-agents#as-synchronize-cycle>*
> ⚠ *A hibajavító ciklus kész — a felfüggesztett ciklus most folytatható: `<cycle-NN-név>`, ág `<ág>`; ott állt meg: <az első le nem zárt fázisa>.*
> *Előtte futtass egy `/clear` parancsot a kontextus kiürítéséhez:*
> ```
> /as-synchronize-cycle input: @specs/<cycle-NN-név>
> ```
> *Visszaváltsak most a `<ág>` ágra?*
