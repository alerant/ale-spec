#!/usr/bin/env python3
"""A termék szövegének visszaesés elleni kapuja (`PT1`).

Miért kell: a keret fejlesztésének belső anyagai (`improve-list*.md`,
`meta-improve-prompts.md`) nem a termék részei. A dokumentáció és a telepített
kimenet olyan olvasónak szól, aki ezeket nem látja — egy `(L16-D25)` zárójel
vagy egy „a list16 utáni állapot" számára feloldhatatlan. A kapu megakadályozza,
hogy a következő kör első új bekezdése visszahozza őket.

Amit a termék szövegében tilt (FAIL):
  PT1  `list<NN>` — hivatkozás egy improve-listára
  PT2  `improve-list`, `meta-improve-prompts` — a belső anyagok neve
  PT3  `L<NN>-D<nn>` — döntés-azonosító
  PT4  `7/<betű>` — hivatkozás a meta-prompt elveire (szóhatárral: a `24/7` nem)
  PT5  `próz…` / `prose` — a „próza" szó (jelentés szerint cserélendő)
  PT10 a megszűnt állítás, hogy az `antigravity` CI-ágensként nincs bekötve (az `agy`
       CLI-vel be van kötve) — a `RETIRED` ugyanezt a leírásokon is nézi
  PT11 ügyfél-azonosító név egy korábbi projektből (alkalmazás-, modul-, klaszter-,
       környezet- és cégnév): a sort kisbetűsíti, `[a-z0-9]+` szavakra bontja, és minden
       szó és minden szomszédos szópár (elválasztó nélkül összefűzve) `sha256`-át a
       `CUSTOMER_HASHES` halmazzal veti össze — így a kötőjeles, a szóközös és a nagybetűs
       alak is fennakad, a tiltott név pedig a scriptben sem áll olvashatóan
  PT13 a megszűnt Sonar-alakok (a Sonar két gyári plugin: `sonar-local`, `sonar-remote`): a
       `sonar-gate.py`, a `sonar_common.py` (bármely úton), az
       `as-test-runner` régi „Sonar: kihagyva” utasítása, a `--fail-on` kapcsoló és a régi DoD-mondat
       („a Sonar és a kódreview is átment”) — a `RETIRED` ugyanezt a leírásokon is nézi
  PT9  visszaküldés specifikálni / tervezni a validálásból („a hibaleírás a tervezési
       fázishoz irányítja”, „a `02`-nek vagy a `03b`-nek szól”, egy hibaleírásra mutató
       `/as-write-spec input:`) — a jóváhagyott spec / terv tartalmi kérdése drift

A skill- és ágens-leírásokon (`prompts/lang/<L>/descriptions.json`: a skillek és
az ágensek `description`-je, az ágensek `role`-ja — ezt látja a felhasználó a
platform skill-listájában, és ezzel illeszti a modell a kérést a skillhez):
  PT6  megszűnt név (`RETIRED`, indokkal) — amelyik kör megszüntet egy skillt,
       ágenst vagy ágat, a nevét ide felveszi
  PT7  nem létező skill-név: a leírásban megnevezett `as-<név>` a telepíthető
       skillek egyike (a leghosszabb illeszkedő név dönt, a maradék legfeljebb
       egy kötőjellel tapadó rag — `as-validate-é`; kis- és nagybetű-érzékeny,
       mert az `As-built` nem skill-név)
  PT8  hívó-mondat egy ágens leírásában — a hívók egyetlen forrása az ágens
       frontmatterének `called_by` listája
  PT12 a skill leírása legfeljebb 150 karakter (a platform rendszer-promptja minden
       hívásban hordozza az összes skill leírását — a hossz minden hívás ára); az
       ágensek leírása nem tartozik ide

A „termék": `README.md`, `README-HU.md`, `ale-spec-directory-structure.md`, a
`docs/` fa, `prompts/{skills,shared,agents}-{hu,en}/`, `prompts/lang/`,
`prompts/scripts/`, `prompts/ci/`, `prompts/hooks/`, `install.sh`, `install.ps1`.
NEM termék: az `improvements/` mappa (körök, meta-prompt, `framework-development.md`,
fejlesztői skillek, ágens, scriptek).

Kivételek: a `EXEMPT` lista (fájl + minta + indok) — kicsi és indokolt marad.

Használat:
  product-text-check.py                 # teljes kimenet
  product-text-check.py --check         # csak a verdikt + a találatok
  product-text-check.py --root <repó>   # a repó gyökere (alap: a szkript helyéből)

Kilépő kód: 0 = tiszta, 1 = legalább egy találat, 2 = használati hiba.

REPÓ-KARBANTARTÓ eszköz: a célprojektbe NEM települ.
"""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

RULES = [
    ("PT1", re.compile(r"\blist\d+\b", re.IGNORECASE)),
    ("PT2", re.compile(r"improve-list|meta-improve-prompts", re.IGNORECASE)),
    ("PT3", re.compile(r"\bL\d+-D\d+")),
    ("PT4", re.compile(r"(?<![\w/])7/[a-z]\b")),
    ("PT5", re.compile(r"pr[óo]z\w*|\bprose\b", re.IGNORECASE)),
    # PT9 — a validálás nem küld vissza specifikálni vagy tervezni: a jóváhagyott spec és
    # terv tartalmi kérdése drift (a quick-flow-ban a `spec-plan.md` közvetlen javítása)
    ("PT9", re.compile(r"tervezési fázishoz irányítja|a 0?3 ?/ ?0?2 fázisban kell rendezni|"
                       r"`?02`?-(?:re|nek) vagy a `?03b`?-(?:re|nek) (?:irányít|szól)|"
                       r"directs the decision to the design phase|settled in phase 0?3 ?/ ?0?2|"
                       r"(?:points|goes) to `?02`? or (?:to )?`?03b`?|"
                       r"/as-write-spec input: @\S*failed-validation", re.IGNORECASE)),
    # PT10 — az `antigravity` CI-ágensként be van kötve (az `agy` CLI); a régi állítás nem
    # maradhat a termékben (a `centralized-ci.md` „NINCS bedrótozva ebbe a scriptbe” sora
    # másról szól, a minta nem fogja meg)
    ("PT10", re.compile(r"CI-ágensként\W{0,4}nincs\W{0,4}bekötve|nincs\W{0,4}bekötve\W{0,4}CI-ágensként|"
                        r"not\W{0,4}wired\W{0,4}in\W{0,4}as\W{0,4}a\W{0,4}CI\W{0,4}agent", re.IGNORECASE)),
    # PT13 — a megszűnt Sonar-alakok (a Sonar két gyári plugin: `sonar-local`, `sonar-remote`)
    ("PT13", re.compile(r"sonar-gate\.py|sonar_common\.py|"
                        r"Sonar: (?:kihagyva ebben a körben|fusson)|Sonar: (?:skipped in this round|should run)|"
                        r"--fail-on\b|a Sonar és a kódreview is átment|Sonar and the code review passed")),
]

# PT6 — megszűnt nevek: (minta, indok). Amelyik kör megszüntet egy skillt, ágenst
# vagy ágat, a nevét ide felveszi.
RETIRED = [
    (re.compile(r"(?<![\w-])as-review(?!-and-merge)(?![\w-])"),
     "az `as-review` skill megszűnt: a PR körében az as-validate fut, a beolvasztás az as-merge"),
    (re.compile(r"(?<![\w-])as-review-and-merge(?![\w])"),
     "az `as-review-and-merge` skill megszűnt: PR nélkül as-merge-deploy-test, PR-rel as-create-pr → as-merge"),
    (re.compile(r"(?<![\w-])as-synchronize-cycle(?![\w-])"),
     "az `as-synchronize-cycle` skill neve `as-synchronize` lett (list34)"),
    (re.compile(r"\b09d\b"), "a `09d` (dev-teszt) fázis megszűnt: a dev-teszt az as-merge-deploy-test része"),
    (re.compile(r"\bVP3\b"), "a `VP3` bizonyítási pont megszűnt"),
    (re.compile(r"\b09-review\b"), "a `09-review` ág megszűnt: a kódreview a 07-ben van"),
    (re.compile(r"\bRD2\b"), "az `RD2` (a 09 újravalidálása) megszűnt"),
    (re.compile(r"re-validate.{0,40}\b09\b|\b09\b.{0,40}re-validate"),
     "a `09` újravalidáló ága megszűnt"),
    (re.compile(r"(?<![\w-])as-init-project(?![\w-])"),
     "az `as-init-project` skill átnevezve: as-project-setup (bármikor újrafuttatható)"),
    (re.compile(r"`(?:analyzer-exec|analyzer|doc-sync-planner|implement-fixer|plan-fixer|researcher|"
                r"reviewer|review-fixer|spec-fixer|tasks-fixer|test-reviewer|test-runner)`"),
     "a subagentek `as-` előtagot kaptak (`as-reviewer`, `as-researcher` …): a régi, előtag nélküli "
     "név nem települ, egy projekt saját ágensével ütközne"),
    (re.compile(r"Sonar mode:?\s*`?central\b|`central`\s+(mód|mode)|\bcentral\s+Sonar\b"),
     "a `Sonar mode: central` érték megszűnt: a keret által nem kezelt szerver a `sonar-remote` plugin"),
    (re.compile(r"\bSonar in CI\b"),
     "a `Sonar in CI` mező megszűnt: a CI-beli Sonar a `sonar-remote` plugin példánya (`only_in_ci`)"),
    (re.compile(r"Sonar (?:mode )?in CI\W{0,6}container\b"),
     "a CI-mező `container` értéke megszűnt: a keret konténere a `sonar-local` plugin, a CI-beli Sonar a `sonar-remote`"),
    (re.compile(r"CI-ágensként\W{0,4}nincs\W{0,4}bekötve|nincs\W{0,4}bekötve\W{0,4}CI-ágensként|"
                        r"not\W{0,4}wired\W{0,4}in\W{0,4}as\W{0,4}a\W{0,4}CI\W{0,4}agent", re.IGNORECASE),
     "az `antigravity` CI-ágens az `agy` CLI-vel be van kötve (`--ci-agent antigravity`)"),
    (re.compile(r"sonar-gate\.py"),
     "a `sonar-gate.py` megszűnt: a Sonar ítéletét a `sonar-local` / `sonar-remote` plugin adja a `validate_scan` ponton"),
    (re.compile(r"(?:/scripts|<platform-scripts-(?:mappa|folder)>)/sonar_common\.py|\bsonar_common\.py"),
     "a `sonar_common.py` megszűnt: a Sonar két gyári plugin (`sonar-local`, `sonar-remote`), mindkettő egy `run.py`"),
    (re.compile(r"Sonar: (?:kihagyva ebben a körben|fusson)|Sonar: (?:skipped in this round|should run)"),
     "az `as-test-runner` Sonar-útja megszűnt: csak teszteket futtat, a kódelemzés a `validate_scan` pont pluginjaié"),
    (re.compile(r"\bnotify\.py\b"),
     "a `notify.py` megszűnt: az értesítés a `webhook` (vagy egy `command`) plugin példánya a 09-es fázisok `after` pontjain"),
    (re.compile(r"sonar-plugin\.md"),
     "a `sonar-plugin.md` megszűnt: a Sonar a `plugins.md` gyári pluginjai között (`sonar-local`, `sonar-remote`)"),
    (re.compile(r"Sonar mode in (?:cycle|CI)|\bSONAR_MODE\b"),
     "a Sonar módja megszűnt: helyben a `sonar-local`, egy meglévő szerveren a `sonar-remote` plugin példánya"),
    (re.compile(r"\bKódelemző\b|\bCode analyzer\b"),
     "a `Kódelemző` / `Code analyzer` mező megszűnt: a kódelemzés a `validate_scan` pont pluginjaié"),
    (re.compile(r"forget-cycle"),
     "a `forget-cycle` hook megszűnt: a takarítás az `after_validate` ponton fut (`action: teardown`)"),
    (re.compile(r"builtin:(?:exit-code|sarif)"),
     "a beépített ítéletek megszűntek: a kilépő kódot a `command`, a SARIF-ot a `semgrep` plugin értékeli"),
    (re.compile(r"\bfix_guide\b"),
     "a `fix_guide` megszűnt: a plugin válaszának `instructions` mezője viszi a javítónak szóló útmutatást"),
    (re.compile(r"static-checks"),
     "a statikus tábla, a `static-checks.py` és az `/as-project-setup static-checks` szakasz-szó megszűnt: a gyors ellenőrzések az `implement_check` pont `command` példányai (`./alespec plugin setup command`)"),
    (re.compile(r"as-project-setup\s+plugins\b|\(plugins\)"),
     "az `/as-project-setup plugins` ág és a `<példány>` argumentum megszűnt: a plugin-példányokat a `./alespec plugin` parancsai kezelik (`setup`, `update`, `check`, `enable`, `disable`, `rename`, `delete`)"),
    (re.compile(r"setup_plugin\.md"),
     "a `setup_plugin.md` (a modell-olvasta beállító interjú) megszűnt: a plugin beállítása a `setup.json` sémája, a `./alespec plugin setup` kérdez"),
    (re.compile(r"Notification channel|Értesítési csatorna"),
     "a `Notification channel` mező megszűnt: az értesítés a `webhook` plugin példánya a 09-es fázisok `after` pontjain"),
]

# PT7 — a leírásban megnevezett skill-név (kis- és nagybetű-érzékeny)
SKILL_NAME_RE = re.compile(r"(?<![\w-])as-[\w-]+")
SUFFIX_RE = re.compile(r"^[^\W\d_]{1,4}$")

# PT8 — hívó-mondat az ágens leírásában
CALLER_RE = re.compile(r"\bhív(ja|ják)\b|\bcalls? it\b|\bcalled by\b|\binvoked by\b",
                       re.IGNORECASE)

# (fájl-részlet, minta-részlet, indok) — a találat sorában a minta szerepel
# PT11 — a tiltott ügyfél-azonosító szavak és szópárok sha256-a. Egy új név felvétele:
# `python3 -c "import hashlib;print(hashlib.sha256(b'<szó vagy összefűzött szópár>').hexdigest())"`
# (kisbetűvel, elválasztó nélkül) — a név maga sehol ne álljon a repóban.
CUSTOMER_HASHES = {
    "1a06a9f67e722ddfbf2256a4606c8fc51538bdaa472804776f560d5e12c97791",
    "4503b318cc4c599ba00e1e92a70559ecaa911a2cfea20b08bed568c98869e99e",
    "83fc5ad30bbea065764b082ea78610fb6b7ba8a6e08d7bb2117fa76bfd4cde73",
    "b3272308456e5c512e15ff7ff284b73cf37b2e0a03a55bad6351d7be2a29185c",
    "db2ea0ecc96cd82a00c2b7f589959601c6c33ca1cd77c2a3fca75502b2cf29f3",
}
_WORD_RE = re.compile(r"[a-z0-9]+")


def customer_terms(line):
    """A sor tiltott szavai és szópárjai (PT11)."""
    words = _WORD_RE.findall(line.lower())
    cands = words + [a + b for a, b in zip(words, words[1:])]
    return [c for c in cands if hashlib.sha256(c.encode()).hexdigest() in CUSTOMER_HASHES]


EXEMPT = [
    ("prompts/scripts/product-text-check.py", "", "a kapu maga a mintákat tartalmazza"),
]

ROOT_FILES = ["README.md", "README-HU.md", "ale-spec-directory-structure.md",
              "install.sh", "install.ps1"]
TREES = ["docs", "prompts/skills-hu", "prompts/skills-en", "prompts/shared-hu",
         "prompts/shared-en", "prompts/agents-hu", "prompts/agents-en",
         "prompts/lang", "prompts/scripts", "prompts/ci", "prompts/hooks", "prompts/plugins",
         "examples"]
SKIP_PARTS = {"__pycache__", ".git"}


def product_files(root):
    for name in ROOT_FILES:
        p = root / name
        if p.is_file():
            yield p
    for tree in TREES:
        base = root / tree
        if not base.is_dir():
            continue
        for p in sorted(base.rglob("*")):
            if p.is_file() and not (SKIP_PARTS & set(p.parts)) and p.suffix != ".pyc":
                yield p


def skill_names(root):
    """A telepíthető skillek és subagentek neve: a `prompts/skills-<L>/*.md` és a
    `prompts/agents-<L>/*.md` frontmatter `name`-je (mindkettő `as-` előtagú)."""
    names = set()
    for d in sorted((root / "prompts").glob("skills-*")) + sorted((root / "prompts").glob("agents-*")):
        for f in d.glob("*.md"):
            m = re.search(r"^name:\s*\"?([^\"\n]+?)\"?\s*$", f.read_text(encoding="utf-8"), re.M)
            if m:
                names.add(m.group(1))
    return names


def known_skill(token, names):
    """`as-validate-é` → `as-validate`: a leghosszabb illeszkedő név, a maradék rag."""
    token = token.rstrip("-")
    if token in names:
        return True
    for name in sorted(names, key=len, reverse=True):
        if token.startswith(name + "-") and SUFFIX_RE.match(token[len(name) + 1:]):
            return True
    return False


SKILL_DESCRIPTION_MAX = 150


def check_descriptions(root):
    """PT6–PT8 a `descriptions.json` minden nyelvi szeletén. Visszaad: találatszám."""
    names = skill_names(root)
    hits = 0
    for path in sorted((root / "prompts" / "lang").glob("*/descriptions.json")):
        rel = path.relative_to(root).as_posix()
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError) as exc:
            print(f"FAIL PT6 {rel}: olvashatatlan JSON: {exc}")
            hits += 1
            continue
        for key, entry in data.items():
            is_agent = isinstance(entry, dict)
            fields = ([("description", entry.get("description", "")), ("role", entry.get("role", ""))]
                      if is_agent else [("description", entry)])
            if not is_agent and len(entry) > SKILL_DESCRIPTION_MAX:
                hits += 1
                print(f"FAIL PT12 {rel}:{key}.description: {len(entry)} karakter "
                      f"(legfeljebb {SKILL_DESCRIPTION_MAX})")
            for field, text in fields:
                where = f"{rel}:{key}.{field}"
                for rx, why in RETIRED:
                    m = rx.search(text)
                    if m:
                        hits += 1
                        print(f"FAIL PT6 {where}: {m.group(0)!r} — {why}")
                for m in SKILL_NAME_RE.finditer(text):
                    if not known_skill(m.group(0), names):
                        hits += 1
                        print(f"FAIL PT7 {where}: {m.group(0)!r} — nincs ilyen skill")
                if is_agent:
                    m = CALLER_RE.search(text)
                    if m:
                        hits += 1
                        print(f"FAIL PT8 {where}: {m.group(0)!r} — a hívók forrása a `called_by`")
    return hits


def exempt(rel, line):
    return any(f in rel and m in line for f, m, _ in EXEMPT)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--root", default=str(Path(__file__).resolve().parents[2]))
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    root = Path(args.root)
    if not (root / "prompts").is_dir():
        print(f"használati hiba: nincs prompts/ mappa itt: {root}", file=sys.stderr)
        return 2
    hits = 0
    files = 0
    for p in product_files(root):
        files += 1
        rel = p.relative_to(root).as_posix()
        try:
            text = p.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for n, line in enumerate(text.splitlines(), 1):
            if exempt(rel, line):
                continue
            for code, rx in RULES:
                m = rx.search(line)
                if m:
                    hits += 1
                    print(f"FAIL {code} {rel}:{n}: {m.group(0)!r}")
            for term in customer_terms(line):
                hits += 1
                print(f"FAIL PT11 {rel}:{n}: ügyfél-azonosító név ({term[:2]}…) — semleges, kitalált példanevet írj")
    hits += check_descriptions(root)
    verdict = "PASS" if hits == 0 else "FAIL"
    print(f"{verdict}: {files} fájl, {hits} találat")
    return 0 if hits == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
