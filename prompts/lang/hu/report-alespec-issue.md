# Elemzés a keret elakadásáról — projekt-nyelvi blokkok

<!-- ANCHOR:sablon -->
```markdown
# <egy mondat a bajról — a keret mit csinált rosszul, vagy hol akadt el>

**Dátum:** <ÉÉÉÉ-HH-NN> _(a sorszámok és a fájl:sor hivatkozások erre a napra szólnak)_
**<field:f_affected_cycle>:** <specs/cycle-NN-…> — ha nincs ciklus: `—`
**<field:f_phase>:** <a skill / fázis neve, pl. `as-validate`, 07> — ha nincs: `—`
**<field:f_ai_head>:** `<a projekt HEAD commitja, rövid alak>`
**<field:f_ai_version>:** `<az alespec-version.py --json kimenetéből: ág @ commit, címke, dirty, platform, prompt- és projekt-nyelv>`
**<field:f_ai_detected_by>:** <a keret maga — melyik kapu / megállás / kimerült hurok —, vagy a fejlesztő (review)>
**<field:f_ai_context>:** <elérhető — az idővonal a munkamenetből és a lemezről / nem volt elérhető — az idővonal a lemezről>
**<field:f_ai_state>:** módosítás nem történt — ez elemzés, javítás nincs benne

> Jelölés: a forrás-hivatkozással (`fájl:sor`, commit, hibaleírás, riport-kör) álló állítás **tény**; a `(következtetés)` jelölésű nem ellenőrzött.

## <sec:ai_summary>

<legfeljebb három mondat: mi történt, mi lett belőle, mi a javaslat lényege>

## <sec:ai_timeline>

| lépés | mi történt | forrás |
|---|---|---|
| 1 | <…> | `<fájl:sor` / commit / `test-report/…/failed-validation-NN.md` / `round-NN`> |

## <sec:ai_cause>

<a technikai ok — tényekkel; ahol feltevés, `(következtetés)`>

## <sec:ai_why_not>

<melyik szabály / kapu / hiányzó felelősség miatt nem oldotta meg a keret magától; az ágens saját része külön bekezdésben>

## <sec:ai_proposal>

<az ágens saját véleménye, kifejtve: hogyan javítaná a keretet, hogy ez többé ne forduljon elő. Mi a megoldás ötlete, és miért szünteti meg a 3. szakasz okát; milyen más utat mérlegelt, és miért nem azt választaná; mi lehet a mellékhatása (más projektre, más fázisra, a meglévő ciklusokra); mennyire biztos benne — ami nem ellenőrzött, `(következtetés)`>

## <sec:ai_changes>

| prioritás | a telepített fájl (skill / közös blokk / script) és a szakasz | mit kell változtatni |
|---|---|---|
| magas | `<pl. as-07-validate — „A hívó skill paraméterei”>` | <…> |

### A projekt saját teendője

<ami nem a keret hibája, hanem a projekté — ha nincs: „nincs”>

## <sec:ai_acceptance>

- <miből látszik, hogy a javítás működik — mérhető, a projekt nevei nélkül is érthető alakban>

## <sec:ai_open>

- <ami eldöntetlen; ha nincs: „nincs”>
```

**Nincs benne:** titok, token, jelszó, a `.alespec-secrets/` tartalma; és a keret belső fejlesztési hivatkozásai (fejlesztési kör, döntés-azonosító) — a jelentés a projekt felől beszél.

**A küldhető változat** (`NN-<rövid-név>.public.md`, ez megy ki): ugyanez a szerkezet, de a projekt útvonalai és nevei helyettesítővel — `<app>/…`, `<modul>`, `<klaszter>`, `<környezet>`, a ciklus `cycle-NN-<név>` —; ügyfél-, alkalmazás-, személy- és domainnév, jegyszám és üzleti adat nincs benne. A keret fájljaira (telepített skill, közös blokk, script és szakasza) szó szerint hivatkozhat; a projekt-kód marad.
