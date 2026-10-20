---
name: asdev-merge-and-release
description: Egy végrehajtott fejlesztési kör beolvasztása a main-be (a kapu után), az állapot-tábla frissítése, majd a Felhasználó döntésére GitHub-release — verziószám-ajánlással (A.B.C) az előző címke óta beolvasztott körök alapján. Push és release csak külön megerősítéssel. Státusz → Master merge kész.
model: claude-opus-5-5
disable-model-invocation: true
argument-hint: "<lista, pl. improve-list23 vagy bugfix-2026-10-10-slug>"
---

# asdev-merge-and-release — beolvasztás és kiadás

**Minden lépés előtt — a Felhasználó minden válasza után is — a modell-őr**
(`improvements/improvement-prompts/asdev-common.md` 1.): ha nem `claude-opus-5-5` vagy, állj meg.

## 1. Beolvasás és a kapu

1. `improvements/improvement-prompts/asdev-common.md`; a meta-prompt
   (`improvements/meta-improve-prompts.md`) **„GitHub-release”** bekezdése (a kiadás menete,
   a verziószám szabálya, a kiadási jegyzet tartalma, a token) és a „kör státusza” bekezdés;
   `improvements/framework-development.md` 3–4. szakasza.
2. A lista: az argumentum, ennek hiányában a mostani ág neve.
3. A kapu:
   ```bash
   python3 improvements/scripts/improvement-gate.py can-merge <lista>
   ```
   `exit 1` → **állj meg**, az okkal (a kör nincs `Végrehajtás kész`-en, nyitott tétel van
   a Végrehajtás szakaszban, a tábla elavult, vagy nincs a terv típusa szerinti zöld
   keret-teszt futás erre a listára az ág mai állapotán — `type: e2e` tervnél a végigfutással —,
   akkor a futás a teendő:
   `python3 tests/run-framework-test.py --auto --plan <lista>`), és ajánld a teendőt.
4. A munkakönyvtár tiszta (`git status --porcelain` üres), különben állj meg.

## 2. A beolvasztás

```bash
git switch main && git pull --ff-only
git merge --no-ff --no-commit <ág>      # ütközésnél: állj meg, sorold fel az ütköző fájlokat
```

Ugyanebben a (még nyitott) merge commitban:

1. a lista fejléce: `` > **Állapot:** `Master merge kész` (<ma>) — <félmondat> ``;
2. a lista Naplójába egy sor; a `-tasks.md` D szakaszában a beolvasztás sora pipálva;
3. `python3 improvements/scripts/improvement-status.py` (a merge-oszlop még üres — a
   figyelmeztetés itt várt);
4. `git commit -m "Merge <ág> into main (<a kör egy mondatban>)"`.

Utána a tábla újra (a merge-oszlop most már a merge commitra mutat):

```bash
python3 improvements/scripts/improvement-status.py
python3 improvements/scripts/improvement-status.py --check
git commit -am "chore: improvement-status — <listNN | bugfix-<slug>> Master merge kész"
```

A `-tasks.md` D szakaszában a `chore: improvement-status` sor pipálva (ugyanebben a commitban).

### Az issue-k lezárása

```bash
python3 improvements/scripts/improvement-gate.py issues <lista>    # a fejléc Forrás: sorának URL-jei
```

Üres kimenet → nincs teendő. `ZÁR` (`exit 1`) → a `Forrás:` sor egy eleme nem issue-URL: állj
meg, és mondd meg, melyik. Különben a token ellenőrzése (`asdev-common.md` 5.), és **egy
megerősítés után** issue-nként: lezárás `completed` okkal, komment a merge-commit rövid SHA-jával,
és az `in-progress` címke levétele (ha nincs rajta, az nem hiba):

```bash
GH_TOKEN="$(gh_token ale-spec)" env -u GITHUB_TOKEN gh issue close <szám> -R berkiadamalerant/ale-spec --reason completed \
  --comment "Javítva: \`<lista>\`, beolvasztva a main-be: <merge-sha>."
GH_TOKEN="$(gh_token ale-spec)" env -u GITHUB_TOKEN gh issue edit <szám> -R berkiadamalerant/ale-spec --remove-label in-progress
```

Ha egy issue-nak csak egy része javult a körben, vagy egy része már korábban megszűnt, a komment
ezt is kimondja (a lista mért állapota szerint).

## 3. Legyen-e kiadás?

Magyarázd el a Felhasználónak: a kiadás egy `vA.B.C` címke a `main`-en és egy GitHub-release
a jegyzettel; a telepített projektek ezt a nevet látják (`/as-version`). Kérdezd meg, legyen-e
most kiadás.

**Ha igen — a verziószám ajánlása:**

1. az előző címke: `git describe --tags --abbrev=0 --match 'v*' main`;
2. az azóta beolvasztott körök: az állapot-tábla sorai, ahol van merge, de a release `—`
   (fő körök és hibajavítások);
3. minden ilyen kör listájából a **Döntések** és a **Dokumentáció** szakasz alapján, körönként
   egy sorban: van-e **törő változás** — új kötelező mező, tábla vagy kapu a célprojektben,
   újratelepítés vagy kézi `conventions.md`-igazítás kell → `A`; új képesség, visszafelé
   kompatibilisen → `B`; csak javítás → `C`;
4. az ajánlat a legerősebb szint szerinti léptetés (`A` → `(A+1).0.0`; `B` → `A.(B+1).0`;
   `C` → `A.B.(C+1)`), **az indokkal** (melyik kör melyik változása miatt). A Felhasználó dönt.

Ha a Felhasználó nem kér kiadást: kérdezd meg, pusholjon-e a `main` (`git push origin main`) —
kifelé ható lépés, csak megerősítés után. A skill itt véget ér.

## 4. A kiadás

A meta-prompt „GitHub-release” menete szerint, a választott `vX.Y.Z`-vel:

1. a token ellenőrzése (`asdev-common.md` 5.: `ale-spec`, `berkiadamalerant/ale-spec`) —
   `401`-nél vagy hiányzó jognál állj meg;
2. `git tag -a vX.Y.Z -m "vX.Y.Z — <egy mondat: mely körök, mi a lényeg>"`;
3. a tábla újragenerálása (a release-oszlopban megjelenik a címke),
   `git commit -am "chore: improvement-status — vX.Y.Z"`;
4. a kiadási jegyzet a scratchpadbe (magyarul, a végén rövid angol összefoglaló): a körök az
   előző címke óta; **frissítés meglévő projektben** (újratelepítés `--force`,
   `/as-project-setup` újrafuttatása, a futó ciklusok teendője); **törő változások**
   körönként (a mezőneveket a `status-keys.json`-ból, mindkét nyelven ellenőrizve); újdonságok;
   és a kötelező **„Javított issue-k”** szakasz:
   ```bash
   python3 improvements/scripts/improvement-gate.py release-issues <előző-címke>
   ```
   a kimenet soronként `<URL>\t<lista>` — issue-nként egy sor a jegyzetben: `#<szám>` linkkel,
   a címével és a projekt kódjával (`GH_TOKEN="$(gh_token ale-spec)" env -u GITHUB_TOKEN gh issue
   view <szám> --json title,labels -R berkiadamalerant/ale-spec` — a kód a `project:` címkéből),
   melyik kör javította, és egy félmondat a javításról (a kör listájából); ha egy issue-nak csak
   egy része javult, a sor ezt kimondja. Üres kimenetnél a szakasz egyetlen mondata: *„Ebben a
   kiadásban nincs bejelentett issue javítása.”* Az angol összefoglaló végén egy sor:
   *„Fixed issues: #8, …”* (vagy *„Fixed issues: none”*). `exit 1` (hibás `Forrás:` elem) →
   állj meg, és mutasd a kapu okát;
5. **megerősítés** — mutasd meg a pontos parancsokat és a jegyzetet (benne a „Javított issue-k”
   szakasszal), és csak igen után:
   ```bash
   git push origin main && git push origin vX.Y.Z
   GH_TOKEN="$(gh_token ale-spec)" env -u GITHUB_TOKEN gh release create vX.Y.Z --verify-tag --latest \
     --title "vX.Y.Z — <rövid cím>" --notes-file <jegyzet> -R berkiadamalerant/ale-spec
   ```
6. ha a beolvasztáskor issue-k zárultak: egy további komment mindegyiken a verzióval
   (`Kiadva: vX.Y.Z`), ugyanazzal a megerősítéssel;
7. a `-tasks.md` D szakaszában a release-döntés sora pipálva (ha a release után változik a
   fájl, egy `chore: improvement-status` commit a `main`-en, push megerősítéssel).

Ha a megerősítés elmarad, a címke és a commitok helyben maradnak — mondd meg, mi nincs kint.

## 5. Záró üzenet

- a merge commit és a `chore` commit; a címke (ha van), a release URL-je (ha kint van);
- ami helyben maradt (push nélkül).

Itt **nem** ajánlasz `/clear`-t.
