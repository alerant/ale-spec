---
name: asdev-report-bug
description: A keret egy hibájának felvétele hibajavító körként — frissíti a main-t, bekéri az elérhető információt, reprodukálja a hibát a mai main-en, bugfix/<slug> ágat nyit, és megírja a javítási listát (bugfix-<dátum>-<slug>.md + -tasks.md). Státusz → Specifikáció alatt.
model: claude-opus-5-5
disable-model-invocation: true
argument-hint: "[a hiba rövid leírása]"
---

# asdev-report-bug — hibajavító kör felvétele

A keret (ale-spec) saját hibáját veszed fel egy rövidebb, de a fő körrel azonos formátumú
listába, hogy utána a `validate` és az `impl` változatlanul fusson rajta. (A célprojekt
hibáját a termék `as-report-bug`-ja rögzíti — az más.)

**Minden lépés előtt — a Felhasználó minden válasza után is — a modell-őr**
(`improvements/improvement-prompts/asdev-common.md` 1.): ha nem `claude-opus-5-5` vagy, állj meg.

## 1. Beolvasás

`improvements/improvement-prompts/asdev-common.md` (a hibajavítás sablonja a 6. pontban); a
meta-prompt (`improvements/meta-improve-prompts.md`) **Feladatod** szakasza és a hibajelentésekről
szóló bekezdése; `improvements/framework-development.md`.

## 2. A `main` frissítése

```bash
git status --porcelain     # ha nem üres: állj meg — „a munkakönyvtár nem tiszta”
git switch main && git pull --ff-only
```

## 3. Az információ

Kérd be — egyszerre egy kérdéssel, és csak azt, ami még hiányzik (az argumentumból és a
munkamenetből vedd, ami megvan):

- mi történt, és mi lett volna a helyes viselkedés;
- hogyan reprodukálható (parancs, bemenet, platform);
- melyik keret-verzión látszott (címke, ág, commit — ha ismert);
- ha tudja: melyik fájl, script vagy skill érintett.

Utána **mérj**: reprodukáld a hibát a mai `main`-en (a scratchpadben, próba-projekttel, ha
kell), és keresd meg a forrását (`grep -n`, `git log -S`). Ha a mai `main`-en a hiba nem
jön elő, mondd meg (melyik commit javította), és kérdezd meg, kell-e mégis lista.

## 4. A név, az ág és a két fájl

Ajánlj egy `<slug>`-ot (`[a-z0-9-]`, rövid, a hibát nevezi meg), és kérdezd meg, jó-e.

```bash
git switch -c bugfix/<slug>
```

Írd meg a `improvements/improvement-cycles/bugfix-<ma>-<slug>.md`-t és a `-tasks.md`-t a
hibajavítás sablonja szerint: fejléc (`Specifikáció alatt`, `Branch:` `bugfix/<slug>`),
hatókör, **mért állapot** (a reprodukció és a forrás, fájl:sor), döntések, csomag(ok),
próbák (köztük a hibát reprodukáló próba), alattuk a **6.1 Tesztelés** (a `framework-test`
blokk — a `paths:` a csomagok fájljaiból — és a `python3 tests/run-framework-test.py --auto
--dry-run --plan <lista>` hatóköre, mint a fő körnél), napló, végrehajtási utasítás,
**Dokumentáció** (grep-méréssel, mint a fő körnél). Ami nem dönthető el méréssel, az kérdés — kontextussal.

A specifikálás alatt csak ezt a két fájlt és az állapot-táblát írod.

## 5. A felvételi commit

```bash
python3 improvements/scripts/improvement-status.py
python3 improvements/scripts/improvement-status.py --check
git add improvements/improvement-cycles/bugfix-<ma>-<slug>.md improvements/improvement-cycles/bugfix-<ma>-<slug>-tasks.md improvements/improvement-status.md
git commit -m "docs: bugfix-<slug> — felvétel"
```

Push nincs.

## 6. Záró üzenet

- a két fájl, az ág, a commit; a tábla „Hibajavítások” részében a sor;
- a következő lépés: `/asdev-validate-improvement bugfix-<ma>-<slug>`.

Itt **nem** ajánlasz `/clear`-t.
