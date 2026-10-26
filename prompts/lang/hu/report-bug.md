<!--
  A `report-bug` PROJEKT-NYELVI blokkjai (9.4 kiemelés).
  Ezt a fájlt a telepítő build-time emeli be az INCLUDE markerek helyére, a
  választott PROJEKT-nyelv (`PROJECT_LANG`) szerint; a marker alakja
  `lang/report-bug.md#<horgony>`.
  Az ANCHOR sorok NEM részei a beemelt szövegnek, csak határolók (8.9).
  FIGYELEM: ebbe a vezető jegyzetbe ne kerüljön komment-lezáró szekvencia.
-->

<!-- ANCHOR:bug-report-sablon -->
# Hibajegy XX — <rövid cím>

**Státusz:** Rögzítve
**<field:f_bug_verdict>:** <<status:bug_verdict_real> | <status:bug_verdict_expected> | <status:bug_verdict_duplicate>: <hivatkozás>> — <egy mondat indok, forrással>
**<field:f_bug_severity>:** <<status:bug_sev_blocker> | <status:bug_sev_high> | <status:bug_sev_medium> | <status:bug_sev_low>>
**<field:f_bug_suspect_path>:** <`fájl:sor` — a kódút, ahol a hibás viselkedés valószínűleg keletkezik, vagy `—`>
**Észlelve:** <kiadás, pl. `0.30.0` — vagy `—`, ha nem kiadásban jött elő>
**Érintett ciklus:** <egy vagy több ciklus — `cycle-MM[, cycle-KK]` —, amelyik a hibás viselkedést bevezette, vagy `—`>
**Felfüggesztett ciklus:** <cycle-NN-<név> · `feature/…` ág · a fázis, ahol állt — csak külön hibajavító ciklusnál, egyébként `—`>
**<field:f_repro_test_name>:** <a reprodukáló teszt neve, ahogy a teszt-eredményben áll (`<osztály> > <név>`, osztály nélkül csak a név), vagy `—`, ha még nincs>

## Várt viselkedés

<mit kellene csinálnia a rendszernek — eldönthető állításként>

## Tapasztalt viselkedés

<mit csinál ehelyett — a hibaüzenet, státuszkód, log-részlet szó szerint>

## Reprodukálhatóság és repró-lépések

<mindig / néha / egyszer — és a lépések számozva, a konkrét bemenettel>

## Reprodukáló teszt

<a teszt, amely MOST bukik és a javítás után zöld lesz — ebből lesz a javítás `[RED]`-je (RED1). Ha még nincs, a viselkedés-szintű leírása: bemenet → elvárt kimenet>

## Hibaanyag

<Jira-jegy, logok, képernyőképek — a fájlok ebben a mappában, relatív linkkel>

## Irányítás

<a futó ciklus fázisa, a skill ajánlása és a felhasználó választása — egy-egy sor>
<!-- ANCHOR:felfuggesztes-jelolo -->
# Felfüggesztve — ez a ciklus áll

**Mikor:** <ÉÉÉÉ-HH-NN ÓÓ:PP>
**Melyik fázisnál állt:** <pl. `06-implement`, a `tasks.md` 5/12 taskjánál>
**Miért:** a `<cycle-NN.M_bugfix_slug>` hibajavító ciklus fut előbb (`/as-report-bug`)
**<field:f_bugfix_cycle>:** `<cycle-NN.M_bugfix_slug>`

Amíg ez a fájl itt áll, a fázis-skillek **megállnak**. Visszatéréskor — a hibajavító ciklus beolvasztása után — először: `/as-synchronize-cycle input: @specs/<ez a ciklus>`. A szinkron végén ez a fájl commitolva törlődik.
<!-- ANCHOR:hianyzo-adat-kerdes -->
*„Egy dolog hiányzik még a hibajegyből: <a hiányzó adat — pl. a repró-lépések / az érintett kiadás / a várt viselkedés>. <egyetlen, konkrét kérdés>"*
<!-- ANCHOR:itelet-kerdes -->
*„Az ítéletem: **<valódi hiba | elvárt viselkedés | duplikátum: <hivatkozás>>**, súlyosság: **<súlyosság>**, mert <egy mondat indok, a forrással (spec, doksi, teszt, `fájl:sor`)>. A gyanús kódút: `<fájl:sor>`. Egyetértesz? (Ha nem: mi az ítéleted?)"*
<!-- ANCHOR:iranyitas-kerdes -->
*„A hiba súlyossága: **<súlyosság>**. Az érintett ciklus(ok) (amelyik a hibát bevezette): `<cycle-MM-név[, cycle-KK-név]>`. A futó ciklus (`<cycle-NN-név>`) a `<fázis>` fázisban áll. Az ajánlásom: <**a futó ciklus része legyen** — a spec és a plan rendesen betervezi | **külön hibajavító ciklus**, ami a futó ciklus előtt landol a fő ágon>, mert <indok: még a tervezésben tart, és a hiba a futó ciklusé | már túl van a tervezésen | a hiba egy korábbi, kiadott ciklusé — a futó ciklusban a funkcióval együtt, PATCH-lépés nélkül menne ki>. Külön ciklusnál az ajánlásom: <`quick-flow` — kis, egy komponensre szorítkozó javítás | teljes flow — több komponenst érint, vagy a spec szerinti viselkedést változtatja>. Melyiket választod?"*
<!-- ANCHOR:zaro-uzenet-futo -->
*„A hibajegy rögzítve: `specs/<cycle-NN-név>/bugfix-XX/bug-report.md` (Rögzítve). <Ha az olvasó fázis (`02`, csak megvalósítást érintő hibánál `03a`) még nem zárt le: Az a fázis bemenetként olvassa — folytasd a ciklust a szokásos módon. | Ha az olvasó fázis már lezárt, vagy a ciklus a tervezésen túl van: a ciklust az olvasó fázistól kell újrajárni — futtass egy `/clear`-t, majd:>*

Utána a `phase-commit.py` kimenete (ez a hívás commitol is, a *Fázis-záró commit* szerint), **szó szerint** (a parancsot a script a ciklus fázis-státuszaiból választja); utána semmi:

```bash
python3 <platform-scripts-mappa>/phase-commit.py --phase report-bug-fix --cycle specs/<cycle-NN-név> --bugfix XX
```

_Ha a script nem futtatható, a link a parancs előtt:_
*<doc-link:`/as-synchronize-cycle`|skills-and-agents#as-synchronize-cycle>*
```
/as-synchronize-cycle input: @specs/<cycle-NN-név>
```
*"*
<!-- ANCHOR:zaro-uzenet-nem-hiba -->
*„A bejelentés nem hiba (<elvárt viselkedés | duplikátum: <hivatkozás>>): <egy mondat indok, a forrással>. A hibajegy `specs/<cycle-NN-név>/bugfix-XX/bug-report.md` (Lezárva — nem hiba) — a fázisok nem olvassák be, a futó ciklust nem függeszti fel. A ciklus a szokásos módon folytatódik:*

Utána a `phase-commit.py` kimenete (ez a hívás commitol is), **szó szerint**; utána semmi:

```bash
python3 <platform-scripts-mappa>/phase-commit.py --phase report-bug-fix --cycle specs/<cycle-NN-név> --bugfix XX
```
*"*
<!-- ANCHOR:zaro-uzenet-kulon -->
*„<A futó ciklus (`<cycle-NN-név>`) felfüggesztve és commitolva a saját ágára (`suspended.md` jelölővel) | A futó ciklus (`<cycle-NN-név>`) már felfüggesztve állt | Nincs futó ciklus>. A hibajavító ciklus elindult: `specs/<cycle-NN.M_bugfix_slug | cycle-NN_bugfix_slug>/` <(a futó ciklus elé: a száma jelzi, hogy időben megelőzi) | (új fő sorszám)>, ág `<feature/…>`, a hibajegy a `bugfix-01/` alatt. A következő lépés — előtte futtass egy `/clear` parancsot:*

Utána a `phase-commit.py` kimenete (ez a hívás commitol is, a *Fázis-záró commit* szerint), **szó szerint** (a parancsot a script a ciklus fázis-státuszaiból választja); utána semmi:

```bash
python3 <platform-scripts-mappa>/phase-commit.py --phase report-bug-new --cycle specs/<cycle-NN.M_bugfix_…slug>
```

_Ha a script nem futtatható, a link a parancs előtt:_
*<doc-link:hibajavító út|full-flow#bugfix-route>*
```
<teljes flow: /as-write-spec input: @specs/<cycle-NN.M_bugfix_slug> | quick-flow: /as-quick-flow input: @specs/<cycle-NN.M_bugfix_quick-flow_slug>/bugfix-01/bug-report.md>
```
*<Ha felfüggesztett ciklus áll:> A hibajavító ciklus beolvasztása után válts vissza a felfüggesztett ágra, és futtasd: `/as-synchronize-cycle input: @specs/<cycle-NN-név>`."*
