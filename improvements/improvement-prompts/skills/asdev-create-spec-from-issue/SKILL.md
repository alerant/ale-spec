---
name: asdev-create-spec-from-issue
description: Hibajavító kör egy GitHub-issue URL-jéből vagy egy issue-fájlból (például egy projekt as-report-alespec-issue jelentéséből) — a jelentés verzióját a mai main-nel veti össze, a mért állapotot írja a javítási listába, bugfix/<slug> ágat nyit, és megerősítés után felteszi az issue címkéit. Státusz → Specifikáció alatt.
model: claude-opus-5-5
disable-model-invocation: true
argument-hint: "<issue URL vagy fájl>"
---

# asdev-create-spec-from-issue — hibajavító kör egy issue-ból

**Minden lépés előtt — a Felhasználó minden válasza után is — a modell-őr**
(`improvements/improvement-prompts/asdev-common.md` 1.): ha nem `claude-opus-5-5` vagy, állj meg.

## 1. Beolvasás

`improvements/improvement-prompts/asdev-common.md` (a token-ellenőrzés az 5., a hibajavítás
sablonja a 6. pontban); a meta-prompt (`improvements/meta-improve-prompts.md`) **Feladatod**
szakasza, a „GitHub-release” bekezdés token-szabálya és a hibajelentésekről szóló bekezdés;
`improvements/framework-development.md` 1. szakasza.

## 2. Az issue betöltése

**URL** (`https://github.com/<owner>/<repo>/issues/<szám>`):

1. a repó-kulcs a repó nevéből: `ale-spec` → `ale-spec`, `ale-spec-test` → `ale-spec-test`;
   más repóhoz nincs tokenünk — állj meg;
2. a token ellenőrzése (`asdev-common.md` 5.) — `401`-nél, `403`/`404`-nél állj meg;
3. ```bash
   GH_TOKEN="$(gh_token <repo-kulcs>)" env -u GITHUB_TOKEN gh issue view <URL> \
     --json number,title,body,labels,author,createdAt,url,state
   ```

**Fájl** (egy `.alespec-issues/NN-<név>.md` vagy egy issue szövege): olvasd be. A címke-lépés
(5.) ilyenkor elmarad.

**A felismerés:** a cím `[KÓD]` előtagja a projekt kódja; a törzs elején a gépi fejléc-tábla
(`| Mező | Érték |` vagy `| Field | Value |`) sorai: `Projekt-kód` / `Project code`,
`Ciklus` / `Cycle`, `Fázis` / `Phase`, `Ágens-platform` / `Agent platform`,
`ale-spec verzió` / `ale-spec version`, `ale-spec branch`, `ale-spec commit`, `ale-spec tag`,
`Dátum` / `Date`. Ha a tábla hiányzik, a jelentés kézzel írt — a hiányzó mezőket kérdezd meg,
vagy hagyd `—`-n.

## 3. Mérés — a mai `main`-en

A jelentés egy **telepített** verzióról szól, és azóta a keret változhatott:

- a jelentés commitja és a mai `main` közötti változás az érintett fájlokon
  (`git log --oneline <commit>..main -- <fájlok>`; ha a commit nem ismert, a címkéből);
- a hiba reprodukálása a mai `main`-en (scratchpad, próba-projekt, ha kell);
- a forrás megkeresése (`grep -n`, `git log -S`).

**A listába a mért állapot kerül, nem a jelentés szövege.** Ha a hiba a mai `main`-en már nem
jön elő, mondd meg (melyik commit javította), és kérdezd meg, kell-e mégis lista. Ha nem kell
(„nem releváns / már javítva”), és a forrás URL volt: egy megerősítés után zárd le `not planned`
okkal, kommenttel (melyik commit javította, vagy miért nem releváns):

```bash
GH_TOKEN="$(gh_token <repo-kulcs>)" env -u GITHUB_TOKEN gh issue close <szám> -R <owner/repo> --reason "not planned" --comment "<miért>"
```

## 4. A `main`, az ág és a két fájl

```bash
git status --porcelain     # ha nem üres: állj meg
git switch main && git pull --ff-only
git switch -c bugfix/<slug>
```

A `<slug>`-ot az issue-ból ajánld (`[a-z0-9-]`, rövid), és kérdezd meg, jó-e. A lista
(`improvements/improvement-cycles/bugfix-<ma>-<slug>.md`) és a `-tasks.md` a hibajavítás
sablonja szerint; a fejléc két gépi sora után a **`> **Forrás:** <issue-URL>`** sor (több
issue-nál vesszővel; fájlból indulva a sor elmarad, a fájl útja a cél-bekezdésbe kerül) — ezt
olvassa a beolvasztáskor az `improvement-gate.py issues <lista>` —, utána a projekt kódja és a
jelentés verziója. A Dokumentáció szakasz grep-méréssel; a 6.1 Tesztelés a `framework-test`
blokkal (a `paths:` a csomagok fájljaiból) és a `python3 tests/run-framework-test.py --auto
--dry-run --plan <lista>` hatókörével.

```bash
python3 improvements/scripts/improvement-status.py
python3 improvements/scripts/improvement-status.py --check
git add improvements/improvement-cycles/bugfix-<ma>-<slug>.md improvements/improvement-cycles/bugfix-<ma>-<slug>-tasks.md improvements/improvement-status.md
git commit -m "docs: bugfix-<slug> — felvétel"
```

## 5. Az issue címkéi és a „folyamatban” jelölés (csak URL-nél)

A projektek írási szerep nélkül küldenek, ezért a címkéik elvesznek; a keret oldala teszi fel
őket utólag, a fejléc-táblából — ugyanazzal a szabállyal, mint az `alespec-issue.py`:

- `alespec-issue`;
- `project:<kód>` (a `[KÓD]` előtag vagy a `Projekt-kód` sor);
- `phase:<szó>` — a `Fázis` mező **első szava** (`as-implement, 06` → `phase:as-implement`), ha van;
- `platform:<platform>` — az `Ágens-platform` mezőből, ha van;
- `in-progress` — a kör felvette, a beolvasztáskor lekerül (az issue akkor zárul).

Nézd meg, melyik címke létezik a repóban, és melyik van már az issue-n:

```bash
GH_TOKEN="$(gh_token <repo-kulcs>)" env -u GITHUB_TOKEN gh label list -R <owner/repo> --limit 1000 --json name
```

**Egy megerősítést kérsz** a kifelé ható lépésekre együtt — mutasd meg: mely címkéket hozod
létre a repóban (az `alespec-issue` és az `in-progress` is, ha hiányzik), melyeket teszed fel az
issue-ra, és a kommentet. Csak igen után:

```bash
GH_TOKEN="$(gh_token <repo-kulcs>)" env -u GITHUB_TOKEN gh label create "<címke>" -R <owner/repo>   # a hiányzókra
GH_TOKEN="$(gh_token <repo-kulcs>)" env -u GITHUB_TOKEN gh issue edit <szám> -R <owner/repo> --add-label "<c1>,<c2>,…,in-progress"
GH_TOKEN="$(gh_token <repo-kulcs>)" env -u GITHUB_TOKEN gh issue comment <szám> -R <owner/repo> --body "Felvéve: \`<ág>\`, \`<lista>\`."
```

Ha a Felhasználó nemet mond, a lépés kimarad; a lista ettől független.

## 6. Záró üzenet

- az issue, a két fájl, az ág, a commit; a feltett (vagy kihagyott) címkék;
- a következő lépés: `/asdev-validate-improvement bugfix-<ma>-<slug>`.

Itt **nem** ajánlasz `/clear`-t.
