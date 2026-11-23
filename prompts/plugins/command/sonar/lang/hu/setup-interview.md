# A Sonar-plugin beállítása — az `/as-project-setup` interjúja

_Az `/as-project-setup` olvassa be, amikor a projekt kódelemzője a Sonar, és a `sonar` szakasz újrafuttatásakor. A kérdések a közös kérdés-alakban mennek. A válaszok helye: a `conventions.md` `## Sonar minőségellenőrzés` szakasza (a plugin szakasz-sablonja szerint), a `.alespec-env/sonar.env` (az adatok) és a `.alespec-secrets/` (a token — ezt a fejlesztő írja be); a `## Statikus és biztonsági ellenőrzések` táblába egy sor: `| sonar | <a scanner parancsa> | plugin: sonar | validate |`; a `## Kódelemzés` szakasz `Kódelemző` mezőjébe: `sonar`._

## A szerver és a mód

*„A Sonarról egyenként kérdezek: (1) **Ki kezeli a Sonar szervert?** Ha van **központi szerver**, vagy a gépeden tartósan fut egy saját, tokenes Sonar, az `remote`: kérem a címét (host, port, `http` / `https`) és a token env-változójának nevét — a token értékét a `.alespec-secrets/`-be teszed, nem nekem mondod. Ha nincs ilyen, **a keret kezeli** (`local`): a projektnek saját, címkés konténere lesz, tartós tárral, csak a gépedről elérhetően, token nélkül — a validálás indítja és állítja le. Ha kifejezetten egy tartós, tokenes helyi Sonart kérsz, amelyet nem a keret indít, azt most létrehozom, és `remote`-ként vesszük fel. (2) Hol élnek a **scanner-beállítások** (`build.gradle` `sonar { }`, `sonar-project.properties`, `pom.xml`, vagy a scanner-parancs kapcsolói)? (3) Van-e **speciális beállítás** — kizárás, a lefedettségi riport útvonala (enélkül az új kód lefedettségi feltétele bukik), Quality Gate / profil, nyelvi beállítás?"*

_`local` módban a válasz után: `python3 <platform-scripts-mappa>/plugins/command/sonar/hooks/sonar_common.py init-local --project-key <kulcs>` (szabad port, a `.alespec-env/sonar.env`), majd `python3 <platform-scripts-mappa>/plugins/command/sonar/hooks/sonar_common.py ensure-local conventions.md` próbaként (a végén `stop-local`). Ha a gépen már áll egy **címke nélküli** Sonar-konténer (például egy régi, kézzel indított `sonarqube`), azt a keret soha nem indítja, nem állítja le és nem törli — legfeljebb felajánlod, hogy `remote`-ként, tokennel használjuk. Ha a projekt **címkés** konténere hitelesítést követel, `local` módban nem használható: kérdezd meg, törölheted-e (a kötettel együtt), vagy legyen `remote`. Ha a választott port foglalt, a `init-local` másikat választ. **A régi alak** (`Sonar mode: central`, a Sonar címe a `conventions.md`-ben, a régi `secrets/` mappa) átvezetése ugyanitt: `central` → `remote`, az adatok a `.alespec-env/sonar.env`-be, a titokfájlok a `.alespec-secrets/`-be — a titkok tartalmát nem olvasod._

## A szakasz kitöltése

A szakasz a Sonar bekötésével **kötelező**. Ha nincs központi szerver, és a felhasználó nem kér tartós, tokenes helyi Sonart, a `Sonar mode in cycle` **`local`** — ezt nem kérdezed, hanem kimondod: **a keret kezeli** a projekt saját, címkés konténerét (tartós tár, `127.0.0.1`, token nélkül; a scanner-parancs nem kap `-Dsonar.token`-t), és a válasz után lefuttatod az `init-local`-t és az indítás próbáját (fent). Minden más szerver — a központi, vagy a felhasználó kérésére a gépén tartósan futó, tokenes Sonar — `remote`: a címe a `.alespec-env/sonar.env`-be, a token a `.alespec-secrets/`-be kerül; ha egy `remote` szerver a helyi gépen fut, és nem fut, amikor kellene, az elindítását felajánlod (kérdéssel, nem magadtól). **A `none` mód nem ajánlat:** csak a felhasználó kifejezett utasítására írod be, és a mező rögzíti, ki és mikor mondta ki (`none — <a felhasználó utasítása, dátum>`); a plugin ilyenkor a futásban nem fut (a riport kimondja), a `Kódelemző` mező ettől még `sonar` maradhat. **Saját Sonar-riport generátor nincs:** ha a projektben ilyen scriptet találsz (például egy örökölt `generate_sonar_report.py`-t), kérdezz rá a kivezetésére — a Sonar-riportot a plugin állítja elő, a riport-tábla `Kódminőség` sora erre a kimenetre mutat. A scanner parancsában a cím és a kulcs mindig a `{sonar_url}` és a `{sonar_key}` helyőrző. A lezáró kapu (`python3 <platform-scripts-mappa>/static-checks.py --check`) a `remote` hiányzó adatát a nevével és a helyével jelzi.

## Sonar a központi CI-ben

_Csak `SDD mode: centralized` mellett kérdezed — minden más esetben a `Sonar mode in CI` mező `n/a`._

*„A PR köre a központi CI-ben fut. Milyen Sonar fusson ott? (a) **`remote`** — egy távoli szerver (SonarCloud vagy céges SonarQube): a címét, a projekt-kulcsát és a tokenjét **a CI-platformon** állítod be, nem a repóban; a CI a PR-t elemzi, a fő ág elemzése érintetlen. (b) **`local`** — a CI a keret Sonar-konténerét indítja a futtatón (podman vagy docker-in-docker és hálózat kell; a friss konténeren az alap-scan minden futásban lefut). (c) **`none`** — a PR körében a Sonar kimarad. Az ajánlásom: <ha van távoli szerver — a ciklus-mező `remote`-ja, vagy egy SonarCloud-projekt —, `remote`; ha nincs, és a ciklus-mező `local`, `local`; különben `none`>."*

A válasz helye: a szakasz `Sonar mode in CI` mezője (`remote` · `local` · `none`, vagy `undecided`) — független a `Sonar mode in cycle`-tól. Az `undecided` helyben nem állít meg semmit, a központi CI-ben futó PR-kör viszont ezen megáll (a pótlása `/as-project-setup sonar`). A CI paraméterei (cím, kulcs, szervezet, token) nem kerülnek a `conventions.md`-be és a `.alespec-env/`-be: a repóba csak a mező értéke kerül.

_`remote` válasznál a teendő a CI-platformon (a tokent nem kéred el, nem írod és nem olvasod). GitHubon: *Settings → Secrets and variables → Actions* — a **Variables** fülön a `SONAR_HOST_URL` (például `https://sonarcloud.io`), a `SONAR_PROJECT_KEY` és, ha a szerver kéri (SonarCloud), a `SONAR_ORGANIZATION`; a **Secrets** fülön a `SONAR_TOKEN`. A workflow job `env:` blokkjába ezt a négy sort kell tenni (a minta-pipeline már tartalmazza):_

```yaml
      SONAR_HOST_URL: ${{ vars.SONAR_HOST_URL }}
      SONAR_PROJECT_KEY: ${{ vars.SONAR_PROJECT_KEY }}
      SONAR_ORGANIZATION: ${{ vars.SONAR_ORGANIZATION }}
      SONAR_TOKEN: ${{ secrets.SONAR_TOKEN }}
```

_A SonarCloud-projekten az automatikus elemzést ki kell kapcsolni (a CI-ből futó elemzés mellett nem mehet). A hiányzó változót a CI-belépő a drága ágens-futás előtt a nevével és a helyével jelzi._
