---
name: asdev-create-improvement-spec
description: A keret új fejlesztési körének felvétele — frissíti a main-t, felajánlja a következő sorszámot (vagy egy alsorszámot), ágat nyit, és a meta-prompt alapján megírja a listát és a -tasks.md-t, a Dokumentáció szakasszal együtt. Státusz → Specifikáció alatt.
model: claude-opus-5-5
disable-model-invocation: true
argument-hint: "[a kör célja]"
---

# asdev-create-improvement-spec — új fejlesztési kör felvétele

A keret (ale-spec) egy új fejlesztési körét veszed fel, és a specifikálás végéig viszed.
Kimenet: `improvements/improvement-cycles/improve-listNN[.M].md` és `-tasks.md`, egy ág
(`improve-listNN[.M]`) és egy felvételi commit. A végrehajtás **nem** a te dolgod.

**Minden lépés előtt — a Felhasználó minden válasza után is — a modell-őr**
(`improvements/improvement-prompts/asdev-common.md` 1.): ha nem `claude-opus-5-5` vagy, állj meg.

## 1. Beolvasás

1. `improvements/improvement-prompts/asdev-common.md` — a közös szabályok, a sablon, a commit-alakok.
2. `improvements/meta-improve-prompts.md` — a teljes fájl: a workflow, a prompt-fájlok, a
   scriptek, a **Tervezési elvek** (különösen a `7/*` körök), „A promptok aktuális állapota”
   és a **Feladatod** szakasz szabályai és ellenőrzési listája.
3. `improvements/framework-development.md`.

## 2. A `main` frissítése

```bash
git status --porcelain     # ha nem üres: állj meg — „a munkakönyvtár nem tiszta”, és sorold fel
git switch main && git pull --ff-only
```

Ha a `pull` nem fast-forward, állj meg, és mondd meg, miért.

## 3. A sorszám

```bash
python3 improvements/scripts/improvement-gate.py next-number            # a következő fő sorszám
python3 improvements/scripts/improvement-gate.py next-number --under N  # N alatt a szabad N.M
```

Magyarázd el a választást: a **fő sorszám** új témájú kört nyit; az **alsorszám** (`N.M`)
egy meglévő kör (`N`) pontosítása vagy folytatása — ilyenkor a Felhasználó mondja meg az
`N`-t, és te a `--under N` eredményét ajánlod. Mélyebb szint (`N.M.K`) nincs. Kérdezd meg,
melyik legyen; ajánld a fő sorszámot, ha a cél nem egy meglévő kör folytatása.

Ha a cél nincs az argumentumban, kérdezd meg (egy mondatban: mit szeretne elérni a kör). Ha az argumentum `brainstorm: NN`: olvasd be az `improvements/brainstorm/NN-*.md` munkafájlt — a cél, a döntések és a `Javasolt kör-vágás` a kör kiinduló bemenete; a benne álló tényeket a felvételkor **újra méred** a mai `main`-en.

## 4. Az ág és a két fájl

```bash
git switch -c improve-listNN      # a frissített main-ről
```

Írd meg a listát és a `-tasks.md`-t a közös sablon (`asdev-common.md` 6.) szerint:

- a fejléc két gépi sora: `` > **Állapot:** `Specifikáció alatt` (<ma>) — <félmondat> `` és
  `` > **Branch:** `improve-listNN` ``; ha a kör forrása GitHub-issue, utánuk a
  `` > **Forrás:** <issue-URL>, <issue-URL> `` sor (a beolvasztáskor ebből zárulnak:
  `improvement-gate.py issues <lista>`);
- a cél a Felhasználó szavaival és a kiinduló `main` commitjával;
- **2. A mért állapot**: mérj, mielőtt döntést írsz — `grep -n`, `wc -l`, a scriptek
  futtatása, szükség esetén próba a scratchpadben; fájl:sor hivatkozással. Ha a kör forrása
  egy projekt hibajelentése, a jelentés telepített verzióját a mai `main`-nel veted össze,
  és a mért állapot kerül ide, nem a jelentés szövege;
- **3. Döntések** és **4. Kérdések**: ami nem dönthető el méréssel, az kérdés — a
  közös szabály szerint (kontextussal, egyszerre egy) teszed fel, és a választ a
  kérdés-táblába és a döntésbe írod;
- **9. Dokumentáció — mindig.** `grep` a megváltozó fogalmakra a `docs/hu`, `docs/en`
  fában, a nyitólapokon, az `ale-spec-directory-structure.md`-ben, az
  `improvements/framework-development.md`-ben és a meta-promptban; minden találat egy
  sor (oldal, szakasz, változás, döntés), a nem érintett oldal kimondva, „mérve”.
- **6.1 Tesztelés — mindig** (a sablon szerint, `asdev-common.md` 6.): a ```` ```framework-test ````
  blokk — a `paths:` a csomagok (5. szakasz) és a Dokumentáció (9. szakasz) fájljaiból, a
  `skip_exemptions` indokkal, a `refresh_states`, ha a kör egy keret-fájl szerkezetét
  változtatja —, és a `python3 tests/run-framework-test.py --auto --dry-run --plan <lista>`
  kimenete (a számolt hatókör és a becsült idő) a szakaszba írva, az indoklással.

A specifikálás alatt **csak ezt a két fájlt** és az állapot-táblát írod (közös szabály 2.).

## 5. A felvételi commit

```bash
python3 improvements/scripts/improvement-status.py
python3 improvements/scripts/improvement-status.py --check
git add improvements/improvement-cycles/improve-listNN.md improvements/improvement-cycles/improve-listNN-tasks.md improvements/improvement-status.md
git commit -m "docs: improve-listNN — felvétel"
```

Push nincs. **Ha a kör forrása GitHub-issue** (`Forrás:` sor): a commit után, **egy megerősítés
után** jelöld őket „folyamatban”-nak — a token ellenőrzése (`asdev-common.md` 5.), a hiányzó
`in-progress` címke létrehozása, a címke (a `reported` bejelentés-címke le — ha nincs rajta, nem
hiba) és egy komment issue-nként:

```bash
GH_TOKEN="$(gh_token ale-spec)" env -u GITHUB_TOKEN gh label create in-progress --color 0075ca --description "Taken up by an improvement cycle" -R berkiadamalerant/ale-spec   # ha hiányzik
GH_TOKEN="$(gh_token ale-spec)" env -u GITHUB_TOKEN gh issue edit <szám> -R berkiadamalerant/ale-spec --add-label in-progress --remove-label reported
GH_TOKEN="$(gh_token ale-spec)" env -u GITHUB_TOKEN gh issue comment <szám> -R berkiadamalerant/ale-spec --body "Felvéve: \`improve-listNN\`, \`improvements/improvement-cycles/improve-listNN.md\`."
```

Ez nem fájl-írás, de kifelé ható lépés: nem nélkül kimarad. A specifikálás ezután is folytatódhat ebben a munkamenetben (kérdések,
mérések, a lista bővítése) — a további változásokat a Felhasználó kérésére commitolod
(`docs: improve-listNN — specifikáció: <mi változott>`).

## 6. Záró üzenet

- a két fájl útvonala, az ág, a commit;
- a nyitott kérdések száma (ha van);
- **a következő lépés**, ha a specifikáció kész: `/asdev-validate-improvement improve-listNN`
  — a validálás nélkül nincs végrehajtás.

Itt **nem** ajánlasz `/clear`-t.
