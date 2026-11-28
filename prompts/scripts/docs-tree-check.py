#!/usr/bin/env python3
"""A kétnyelvű `docs/` dokumentáció-fa determinisztikus kapuja (`DG1`–`DG14`).

Miért kell: a `lang-parity-check.py` docstringje pontosan ezt a hibaosztályt írja
le a prompt-fákra — a kézzel tartott kétnyelvű fák CSENDBEN szétcsúsznak. A
`docs/en` + `docs/hu` fa ugyanígy fog: a magyar oldalon bővül egy szakasz, az
angol oldal pedig a régi állapotot mutatja tovább. A README szétvágása ráadásul
ÚJ hibaosztályt is behozott, a törött relatív linket — ami egy egyfájlos
README-ben definíció szerint nem létezett.

Amit ellenőriz:
  DG1  fájlhalmaz-paritás    — `docs/en/*.md` névhalmaza ≡ `docs/hu/*.md`
  DG2  szakasz-paritás       — fájlpáronként a fejlécek SZÁMA és MÉLYSÉG-SORRENDJE
                               egyezik (a szövegük nem — az fordítás)
  DG3  link-feloldás         — minden relatív link létező fájlra mutat, minden
                               `#horgony` létező fejlécre
  DG4  index halmaz-egyezés  — a `docs/<lang>/README.md` oldalindex bejegyzései
                               ≡ a mappa tényleges `.md` fájljai, és a nyitólap
                               tartalomjegyzéke ≡ ugyanez a halmaz
  DG5  a nyitólap nem hízik  — a gyökér-README-k ≤ 400 sorosak, és nem
                               tartalmaznak `<!-- TOC -->` markert
  DG6  ábra-paritás          — a ```mermaid blokkok száma fájlpáronként egyezik
  DG7  dokumentáció-token     — a prompt-forrás minden `<doc:<oldal>#<horgony>>` és
                               `<doc-link:<címke>|<oldal>#<horgony>>` tokenje feloldható:
                               az oldal mindkét nyelven létezik, a horgony mindkettőben
                               megvan (fejléc-horgony vagy explicit `<a id="…">`)
  DG8  link a záró üzenetben  — a következő lépést felajánló üzenet-horgonyok
                               (`DOC_LINK_REQUIRED`) mindkét nyelven hordoznak tokent
  DG9  az agent-index hívói   — a `skills-and-agents.md` agent-indexének „Hívja” cellája
                               soronként ≡ az ágens frontmatterének `called_by` listája,
                               mindkét nyelven (a fázis-skill a fázisszámával — a `03a` és
                               a `03b` együtt `03` —, a többi skill `as-<név>` alakban)
  DG10 a doksi-példák script-hívásai — a `docs/<lang>/*.md` kódblokkjaiban és a
                               `examples/CI-integration/github/*.example.yml` fájlokban a keretrendszer-
                               scriptek (`.ci/<név>.sh`, `install.sh`, `…/scripts/<név>.py`,
                               `<platform-scripts-mappa>/<név>.py`) hívásai a scriptekhez mérve:
                               a script létezik, minden `--kapcsoló` szerepel a forrásában, és
                               minden `AS_*` környezeti változót olvas legalább egy
                               `prompts/ci/*.sh` vagy `prompts/scripts/*.py` fájl
  DG11 számozatlan címsorok   — a `docs/<lang>/*.md` oldalakon és a két nyitólapon nincs
                               számmal kezdődő címsor (`## 4.1 …`): a szakaszszám a nyitólap
                               és az oldalak szétválása óta félrevezető, a hivatkozás link
  DG12 szabály-azonosító      — belső szabály-azonosító (`KF1`, `CE4/b`, `TS1`) csak a
                               `troubleshooting.md` szójegyzékében áll; máshol (a `docs/`
                               oldalain és a két nyitólapon, a kódblokkokon kívül) a szabály a
                               nevével vagy egy félmondattal szerepel. Kivétel (`RULE_ID_EXEMPT`):
                               a markdown-címsorszint (`H1`), és a nullával kitöltött sorszám
                               (`K02`, `T01`, `P00`) — az példa- vagy sor-azonosító, nem szabály
  DG13 az oldaltáblák sorrendje — a négy oldaltábla (a `docs/<lang>/README.md` oldalindexe és a
                               nyitólap oldaltáblája — az a tábla, amelynek link-halmaza a `DG4`
                               halmaza, nyelvfüggetlenül, szerkezetből) linkelt oldalainak SOROZATA
                               egyezik: az oldalindex ≡ a saját nyelvű nyitólap, és minden nyelv
                               oldalindexe ≡ a referencia-nyelvé. A link nélküli sorok
                               (csoportsor, a projektbe telepített mappa sora) nem számítanak
  DG14 a pont-referencia      — a `docs/<lang>/plugins.md` `<a id="point-reference"></a>` horgonya
                               utáni első táblája a pont-katalógus (`plugin_loader.py` `POINTS`)
                               MINDEN pontját sorolja, a katalógus sorrendjében, és nincs benne
                               katalóguson kívüli név; minden sorban kitöltött a fázis, a hely,
                               a két következmény, a mappa, a quick-flow és a CI oszlop (`—` nem
                               kitöltés) — egy új pont így nem maradhat le a dokumentációból

Amit NEM ellenőriz: a fordítás jelentés-helyességét (ugyanaz a korlát, mint a
`lang-parity-check.py` 11.11-nél), a szövegek minőségét és a külső (http) linkek
elérhetőségét.

A fájlpárokba a két gyökér-nyitólap (`README.md` ↔ `README-HU.md`) is beleszámít
a `DG2`/`DG6` szempontjából: a nyitólapok is tükrözött szerkezetűek.

Használat:
  docs-tree-check.py                    # teljes kimenet
  docs-tree-check.py --check            # csendesebb kimenet (csak a verdikt + FAIL)
  docs-tree-check.py --root <repó>      # a repó gyökere (alap: a szkript helyéből)
  docs-tree-check.py --doc-links        # a dokumentáció-tokenek listája (forrás-fájl:sor →
                                        # oldal#horgony, mindkét nyelven feloldva), ellenőrzés nélkül

Kilépő kód: 0 = nincs hiba (WARN megengedett), 1 = legalább egy FAIL,
            2 = használati hiba (nincs `docs/` fa, nincs nyelvi ág).

Ez REPÓ-KARBANTARTÓ eszköz: a célprojektbe NEM települ (az `install-helper.py`
`copy_helper_scripts()` kizárási listáján szerepel), mert ott nincs `docs/en` fa.
"""
import argparse
import re
import sys
from pathlib import Path

# ── konstansok ────────────────────────────────────────────────────────────────
MAX_ROOT_LINES = 400          # DG5 — kemény korlát, nem WARN
INDEX_NAME = "README.md"      # a nyelvi ág oldalindexe
LANG_DIR_RE = re.compile(r"^[a-z]{2}$")   # `docs/en`, `docs/hu` — a `talks`/`assets` kimarad
TOC_MARKER_RE = re.compile(r"<!--\s*/?\s*TOC\s*-->", re.IGNORECASE)

FENCE_RE = re.compile(r"^\s*`{3,}(.*)$")
NUMBERED_HEADING_RE = re.compile(r"^#{1,6}\s+\d+(?:\.\d+)*\.?\s")          # DG11
RULE_ID_RE = re.compile(r"(?<![\w/-])[A-Z]{1,4}[0-9]{1,2}(?:/[a-z])?(?![\w])")   # DG12
# DG12 — a minta alá eső, de nem szabály-azonosító alakok, indokkal:
RULE_ID_EXEMPT = (
    re.compile(r"^H[1-6]$"),            # a markdown címsorszintje (`H1`)
    re.compile(r"^[A-Z]{1,4}0\d$"),     # nullával kitöltött sorszám: példa- vagy sor-azonosító
)
GLOSSARY_PAGE = "troubleshooting.md"    # DG12 — a szabály-azonosítók egyetlen helye
HEADING_RE = re.compile(r"^(#{1,6})\s+(\S.*?)\s*$")
LINK_RE = re.compile(r"!?\[[^\]]*\]\(\s*([^)\s]+?)\s*(?:\s+\"[^\"]*\")?\s*\)")
EXTERNAL_RE = re.compile(r"^(?:https?:|mailto:|tel:|#?/)", re.IGNORECASE)
EXPLICIT_ANCHOR_RE = re.compile(r"<a\s+(?:id|name)=\"([^\"]+)\"", re.IGNORECASE)
DOC_TOKEN_RE = re.compile(r"<doc:(?P<page>[\w.-]+)(?:#(?P<anchor>[^>\s|]+))?>")
DOC_LINK_TOKEN_RE = re.compile(r"<doc-link:[^|>\n]+\|(?P<page>[\w.-]+)(?:#(?P<anchor>[^>\s]+))?>")
# A token-források: a prompt-fák és a projekt-nyelvi blokkok (a telepítő ezekből old fel).
DOC_TOKEN_TREES = ("skills-hu", "skills-en", "shared-hu", "shared-en", "agents-hu",
                   "agents-en", "lang/hu", "lang/en")
# DG8 — a következő lépést felajánló üzenetek (a `lang/<nyelv>/` horgonyai, „fájl#horgony”).
# Ami ide új záró / folytató üzenetként kerül, annak linket is kell adni.
DOC_LINK_REQUIRED = (
    "00-project-setup.md#zaro-uzenet", "01-add-cycles.md#A-mod-zaro-uzenet",
    "01-add-cycles.md#B-mod-zaro-uzenet", "02-write-spec.md#zaro-uzenet",
    "03a-write-code-plan.md#zaro-uzenet", "03b-write-test-plan.md#zaro-uzenet",
    "04-write-tasks.md#zaro-uzenet", "05-analyze.md#zaro-uzenet", "06-implement.md#zaro-uzenet",
    "07-validate.md#zaro-uzenet", "07-validate.md#megallas-folytatas-uzenet",
    "08-doc-sync.md#zaro-uzenet", "09-merge.md#zaro-uzenet", "09-merge.md#dev-teszt-bukas-uzenet",
    "09-merge.md#zaro-uzenet-create-pr", "09-merge.md#zaro-uzenet-merge",
    "report-bug.md#zaro-uzenet-futo", "report-bug.md#zaro-uzenet-kulon",
    "synchronize-cycle.md#zaro-uzenet-a", "synchronize-cycle.md#zaro-uzenet-b",
    "synchronize-cycle.md#zaro-uzenet-c", "validate-quick-flow.md#zaro-uzenet",
    "input-from-next.md#NX3-uzenet",
)
ANCHOR_LINE_RE = re.compile(r"^\s*<!--\s*ANCHOR:\s*(\S+?)\s*-->\s*$")


def root_page(lang):
    """A nyelvi ághoz tartozó gyökér-nyitólap neve. Az `en` a kitüntetett
    alapértelmezés (`README.md`), minden más nyelv utótagot kap — így egy
    harmadik nyelv sem igényel script-módosítást."""
    return "README.md" if lang == "en" else f"README-{lang.upper()}.md"


class Report:
    """FAIL/WARN gyűjtő. A FAIL-ok a kilépő kódot is állítják."""

    def __init__(self):
        self.fails = []
        self.warns = []

    def fail(self, check, where, msg):
        self.fails.append((check, where, msg))

    def warn(self, check, where, msg):
        self.warns.append((check, where, msg))


# ── segédfüggvények ───────────────────────────────────────────────────────────
def strip_fences(text):
    """A kódblokkok sorait üresre cseréli, de a SORSZÁMOZÁST megtartja — így a
    fence-en belüli `#` sor nem fejléc és a `](...)` nem link, a hibaüzenet
    sorszáma viszont a valódi fájlra mutat."""
    out = []
    fence = None
    for line in text.splitlines():
        m = FENCE_RE.match(line)
        if m:
            marker = line.strip()[:3]
            if fence is None:
                fence = marker
            elif line.strip().startswith(fence):
                fence = None
            out.append("")
            continue
        out.append("" if fence else line)
    return out


def headings(lines):
    """(szint, szöveg) párok a fence-mentesített sorokból."""
    found = []
    for line in lines:
        m = HEADING_RE.match(line)
        if m:
            found.append((len(m.group(1)), m.group(2)))
    return found


def slugify(text):
    """A GitHub fejléc-horgony képzése: a linkekből a szöveg marad, az inline
    markdown jelölők eltűnnek, a maradékból kisbetűs, kötőjeles slug lesz."""
    s = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text)
    s = re.sub(r"[`*_~]", "", s)
    s = s.strip().lower()
    s = re.sub(r"[^\w\s-]", "", s, flags=re.UNICODE)
    # GitHub szóközönként egy kötőjelet ír (a ` — ` így `--` lesz), nem vonja össze őket
    return re.sub(r"\s", "-", s)


def anchors(lines):
    """A fájl fejléceiből képzett horgony-halmaz, a GitHub duplikátum-kezelésével
    (`-1`, `-2` utótag az ismétlődő slugokra)."""
    seen = {}
    result = set()
    for _level, text in headings(lines):
        base = slugify(text)
        n = seen.get(base, 0)
        seen[base] = n + 1
        result.add(base if n == 0 else f"{base}-{n}")
    for line in lines:
        result.update(EXPLICIT_ANCHOR_RE.findall(line))
    return result


def mermaid_count(text):
    """A ```mermaid blokkok száma (csak a NYITÓ fence-t számoljuk)."""
    return sum(1 for line in text.splitlines()
               if line.strip().startswith("```") and line.strip()[3:].strip().lower() == "mermaid")


def links(lines):
    """(sorszám, cél) párok a fence-mentesített sorokból, a külső linkek nélkül."""
    found = []
    for i, line in enumerate(lines, start=1):
        for target in LINK_RE.findall(line):
            if EXTERNAL_RE.match(target):
                continue
            found.append((i, target))
    return found


def page_set(directory):
    """A mappa témaoldalai — az oldalindex (`README.md`) nélkül."""
    return {p.name for p in directory.glob("*.md") if p.name != INDEX_NAME}


# ── DG1 ───────────────────────────────────────────────────────────────────────
def check_file_sets(docs_dir, langs, ref, rep):
    """Fájlhalmaz-paritás. Visszaadja a MINDEN nyelvi ágban meglévő fájlneveket."""
    sets = {lang: {p.name for p in (docs_dir / lang).glob("*.md")} for lang in langs}
    common = set.intersection(*sets.values())
    for lang in langs:
        if lang == ref:
            continue
        missing = sorted(sets[ref] - sets[lang])
        extra = sorted(sets[lang] - sets[ref])
        for name in missing:
            rep.fail("DG1", f"docs/{lang}/{name}", f"hiányzik (a `{ref}` ágban megvan)")
        for name in extra:
            rep.fail("DG1", f"docs/{lang}/{name}", f"nincs párja a `{ref}` ágban")
    return sorted(common)


# ── DG2 · DG6 ─────────────────────────────────────────────────────────────────
def check_pair(rep, ref_path, other_path, ref_label, other_label):
    """Szakasz- és ábra-paritás egy fájlpárra."""
    ref_text = ref_path.read_text(encoding="utf-8")
    other_text = other_path.read_text(encoding="utf-8")
    ref_heads = headings(strip_fences(ref_text))
    other_heads = headings(strip_fences(other_text))

    ref_levels = [lvl for lvl, _ in ref_heads]
    other_levels = [lvl for lvl, _ in other_heads]
    if len(ref_levels) != len(other_levels):
        rep.fail("DG2", other_label,
                 f"{len(other_levels)} fejléc, a `{ref_label}` oldalon {len(ref_levels)}")
    elif ref_levels != other_levels:
        for idx, (a, b) in enumerate(zip(ref_levels, other_levels), start=1):
            if a != b:
                rep.fail("DG2", other_label,
                         f"a(z) {idx}. fejléc mélysége {b} (`{other_heads[idx - 1][1]}`), "
                         f"a `{ref_label}` oldalon {a} (`{ref_heads[idx - 1][1]}`)")
                break

    ref_mermaid = mermaid_count(ref_text)
    other_mermaid = mermaid_count(other_text)
    if ref_mermaid != other_mermaid:
        rep.fail("DG6", other_label,
                 f"{other_mermaid} mermaid blokk, a `{ref_label}` oldalon {ref_mermaid}")


# ── DG3 ───────────────────────────────────────────────────────────────────────
def check_links(rep, root, paths):
    """Relatív link- és horgony-feloldás. A horgonyt a CÉLFÁJL fejléceihez méri,
    tehát az oldalközi `fájl.md#szakasz` alakot is ellenőrzi."""
    anchor_cache = {}

    def anchors_of(path):
        key = str(path)
        if key not in anchor_cache:
            anchor_cache[key] = anchors(strip_fences(path.read_text(encoding="utf-8")))
        return anchor_cache[key]

    for path in paths:
        label = path.relative_to(root).as_posix()
        lines = strip_fences(path.read_text(encoding="utf-8"))
        for lineno, target in links(lines):
            file_part, _, anchor = target.partition("#")
            if not file_part:
                if anchor and anchor not in anchors_of(path):
                    rep.fail("DG3", f"{label}:{lineno}",
                             f"a `#{anchor}` horgonynak nincs fejléce a saját fájljában")
                continue
            resolved = (path.parent / file_part).resolve()
            if not resolved.exists():
                rep.fail("DG3", f"{label}:{lineno}", f"a `{target}` nem létező fájlra mutat")
                continue
            if anchor and resolved.suffix == ".md" and anchor not in anchors_of(resolved):
                rep.fail("DG3", f"{label}:{lineno}",
                         f"a `#{anchor}` horgonynak nincs fejléce a `{file_part}` fájlban")


# ── DG4 ───────────────────────────────────────────────────────────────────────
def check_indexes(rep, root, docs_dir, langs):
    """Az oldalindex és a nyitólap tartalomjegyzéke ≡ a mappa tényleges oldalai."""
    for lang in langs:
        lang_dir = docs_dir / lang
        actual = page_set(lang_dir)

        index_path = lang_dir / INDEX_NAME
        if not index_path.exists():
            rep.fail("DG4", f"docs/{lang}/{INDEX_NAME}", "nincs oldalindex")
        else:
            lines = strip_fences(index_path.read_text(encoding="utf-8"))
            indexed = {t.partition("#")[0] for _n, t in links(lines)
                       if "/" not in t and t.partition("#")[0].endswith(".md")}
            indexed.discard(INDEX_NAME)
            _diff(rep, f"docs/{lang}/{INDEX_NAME}", actual, indexed, "az oldalindexből")

        page = root / root_page(lang)
        if not page.exists():
            rep.fail("DG4", root_page(lang), "nincs nyitólap ehhez a nyelvi ághoz")
            continue
        lines = strip_fences(page.read_text(encoding="utf-8"))
        prefix = f"docs/{lang}/"
        listed = {t.partition("#")[0][len(prefix):] for _n, t in links(lines)
                  if t.startswith(prefix) and t.partition("#")[0].endswith(".md")}
        listed.discard(INDEX_NAME)
        _diff(rep, root_page(lang), actual, listed, "a nyitólap tartalomjegyzékéből")


def _diff(rep, where, actual, listed, what):
    for name in sorted(actual - listed):
        rep.fail("DG4", where, f"a `{name}` oldal hiányzik {what}")
    for name in sorted(listed - actual):
        rep.fail("DG4", where, f"a `{name}` bejegyzés mögött nincs oldal ({what} elavult)")


# ── DG13 ──────────────────────────────────────────────────────────────────────
def _index_sequence(lang_dir):
    """Az oldalindex linkelt oldalainak sorozata (első előfordulás szerint, az index nélkül)."""
    lines = strip_fences((lang_dir / INDEX_NAME).read_text(encoding="utf-8"))
    seq = []
    for _n, target in links(lines):
        name = target.partition("#")[0]
        if "/" not in name and name.endswith(".md") and name != INDEX_NAME and name not in seq:
            seq.append(name)
    return seq


def _root_table_sequence(page, lang, actual):
    """A nyitólap oldaltáblájának sorozata: az a markdown-tábla, amelynek `docs/<lang>/` link-halmaza a
    mappa oldalainak halmaza (a tábla a szerkezetéből, nem a címéből) — vagy None, ha nincs ilyen."""
    prefix = f"docs/{lang}/"
    tables, cur = [], []
    for line in strip_fences(page.read_text(encoding="utf-8")) + [""]:
        if line.lstrip().startswith("|"):
            cur.append(line)
        elif cur:
            tables.append(cur)
            cur = []
    for table in tables:
        seq = []
        for _n, target in links(table):
            name = target.partition("#")[0]
            if name.startswith(prefix) and name.endswith(".md"):
                name = name[len(prefix):]
                if name != INDEX_NAME and name not in seq:
                    seq.append(name)
        if seq and set(seq) == actual:
            return seq
    return None


def _first_diff(a, b):
    for i, (x, y) in enumerate(zip(a, b), start=1):
        if x != y:
            return i, x, y
    return min(len(a), len(b)) + 1, (a[len(b)] if len(a) > len(b) else "—"), (b[len(a)] if len(b) > len(a) else "—")


def check_index_order(rep, root, docs_dir, langs, ref):
    """DG13 — a négy oldaltábla oldal-sorrendje egyezik (az oldalindex ≡ a nyitólap, és az en ≡ a hu)."""
    seqs = {}
    for lang in langs:
        lang_dir = docs_dir / lang
        if not (lang_dir / INDEX_NAME).exists():
            continue
        seqs[lang] = _index_sequence(lang_dir)
        page = root / root_page(lang)
        if not page.exists():
            continue
        table = _root_table_sequence(page, lang, page_set(lang_dir))
        if table is None:
            rep.fail("DG13", root_page(lang), "nincs olyan tábla, amelynek linkjei a mappa oldalai (a DG4 halmaza)")
        elif table != seqs[lang]:
            i, x, y = _first_diff(seqs[lang], table)
            rep.fail("DG13", root_page(lang),
                     f"az oldaltábla sorrendje eltér a `docs/{lang}/{INDEX_NAME}` oldalindexétől "
                     f"({i}. hely: az indexben `{x}`, itt `{y}`)")
    if ref in seqs:
        for lang, seq in seqs.items():
            if lang != ref and seq != seqs[ref]:
                i, x, y = _first_diff(seqs[ref], seq)
                rep.fail("DG13", f"docs/{lang}/{INDEX_NAME}",
                         f"az oldalindex sorrendje eltér a `docs/{ref}/{INDEX_NAME}`-étől "
                         f"({i}. hely: ott `{x}`, itt `{y}`)")


# ── DG14 ──────────────────────────────────────────────────────────────────────
POINT_REF_ANCHOR = '<a id="point-reference"></a>'
POINT_PAIR_RE = re.compile(r'\(\s*"(\w+)"\s*,\s*"(\w+)"\s*\)')
POINT_REF_FILLED = 8      # a pont, a fázis, a hely, a két következmény, a mappa, a quick-flow, a CI


def catalog_points(root):
    """A `plugin_loader.py` `POINTS` pontnevei a katalógus sorrendjében (a forrásból olvasva,
    import nélkül); None, ha nem olvasható."""
    try:
        text = (root / "prompts" / "scripts" / "plugin_loader.py").read_text(encoding="utf-8")
    except OSError:
        return None
    m = re.search(r"^POINTS = \((.*?)^\)", text, re.MULTILINE | re.DOTALL)
    return [p for _, p in POINT_PAIR_RE.findall(m.group(1))] if m else None


def check_point_reference(rep, root, docs_dir, langs):
    """DG14 — a `plugins.md` pont-referenciája a teljes katalógust sorolja, kitöltve."""
    points = catalog_points(root)
    if not points:
        rep.fail("DG14", "prompts/scripts/plugin_loader.py", "a `POINTS` katalógus nem olvasható")
        return
    for lang in langs:
        label = f"docs/{lang}/plugins.md"
        path = docs_dir / lang / "plugins.md"
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        if POINT_REF_ANCHOR not in text:
            rep.fail("DG14", label, f"nincs pont-referencia (`{POINT_REF_ANCHOR}`)")
            continue
        rows, started = [], False
        for line in text[text.index(POINT_REF_ANCHOR):].splitlines():
            s = line.strip()
            if s.startswith("|"):
                started = True
                cells = [c.strip() for c in re.split(r"(?<!\\)\|", s.strip("|"))]
                if cells and not re.fullmatch(r":?-{3,}:?", cells[0]):
                    rows.append(cells)
            elif started:
                break
        body = rows[1:]
        names = [re.sub(r"[`*]", "", r[0]).strip() for r in body]
        missing = [p for p in points if p not in names]
        extra = [n for n in names if n not in points]
        if missing:
            rep.fail("DG14", label, "a pont-referenciából hiányzik: " + ", ".join(missing))
        if extra:
            rep.fail("DG14", label, "a pont-referenciában katalóguson kívüli név: " + ", ".join(extra))
        if not missing and not extra and names != points:
            rep.fail("DG14", label, "a pont-referencia sorrendje nem a katalógusé")
        for name, cells in zip(names, body):
            empty = [i for i in range(1, POINT_REF_FILLED)
                     if i >= len(cells) or cells[i] in ("", "—", "-")]
            if empty:
                rep.fail("DG14", label, f"a `{name}` sorában üres oszlop: " + ", ".join(
                    (rows[0][i] if i < len(rows[0]) else str(i + 1)) for i in empty))


# ── DG11 · DG12 ───────────────────────────────────────────────────────────────
def check_headings_and_rule_ids(rep, root, paths):
    """DG11 — nincs számozott címsor; DG12 — szabály-azonosító csak a szójegyzékben."""
    for path in paths:
        label = path.relative_to(root).as_posix()
        lines = strip_fences(path.read_text(encoding="utf-8"))
        for n, line in enumerate(lines, 1):
            if NUMBERED_HEADING_RE.match(line):
                rep.fail("DG11", f"{label}:{n}", "számozott címsor — a szám nélküli címsor a horgony, "
                         "a hivatkozás link legyen, ne szakaszszám")
        if path.name == GLOSSARY_PAGE:
            continue
        for n, line in enumerate(lines, 1):
            for m in RULE_ID_RE.finditer(line):
                ident = m.group(0)
                if any(rx.match(ident) for rx in RULE_ID_EXEMPT):
                    continue
                rep.fail("DG12", f"{label}:{n}", f"szabály-azonosító (`{ident}`) a `{GLOSSARY_PAGE}`-n "
                         "kívül — a szabályt a nevével vagy egy félmondattal írd le; ha a felhasználó "
                         "egy script kimenetében vagy egy telepített sablonban látja, a szójegyzékbe való")


# ── DG5 ───────────────────────────────────────────────────────────────────────
def check_root_pages(rep, root, langs):
    """A nyitólap nem hízik vissza: sorkorlát + tiltott generált TOC marker."""
    for lang in langs:
        name = root_page(lang)
        path = root / name
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        count = len(text.splitlines())
        if count > MAX_ROOT_LINES:
            rep.fail("DG5", name,
                     f"{count} sor — a felső korlát {MAX_ROOT_LINES} "
                     f"(a részleteknek a `docs/{lang}/` fában a helyük)")
        for i, line in enumerate(text.splitlines(), start=1):
            if TOC_MARKER_RE.search(line):
                rep.fail("DG5", f"{name}:{i}",
                         "generált `<!-- TOC -->` marker — a tartalomjegyzék "
                         "fizikai aloldalakra visz, nem fájlon belüli horgonyokra")


# ── belépő ────────────────────────────────────────────────────────────────────
def doc_tokens(root):
    """(forrás-relatív útvonal, sorszám, oldal, horgony) — minden dokumentáció-token."""
    out = []
    for tree in DOC_TOKEN_TREES:
        base = root / "prompts" / tree
        if not base.is_dir():
            continue
        for path in sorted(base.rglob("*.md")):
            for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
                for m in list(DOC_TOKEN_RE.finditer(line)) + list(DOC_LINK_TOKEN_RE.finditer(line)):
                    out.append((path.relative_to(root).as_posix(), n, m.group("page"),
                                m.group("anchor") or ""))
    return out


def check_doc_tokens(rep, root, docs_dir, langs):
    """DG7 — minden token oldala és horgonya mindkét nyelven megvan."""
    cache = {}
    for rel, n, page, anchor in doc_tokens(root):
        for lang in langs:
            path = docs_dir / lang / f"{page}.md"
            if not path.is_file():
                rep.fail("DG7", f"{rel}:{n}", f"a `{page}` oldal nem létezik: docs/{lang}/{page}.md")
                continue
            if anchor:
                if path not in cache:
                    cache[path] = anchors(strip_fences(path.read_text(encoding="utf-8")))
                if anchor not in cache[path]:
                    rep.fail("DG7", f"{rel}:{n}", f"a `#{anchor}` horgony nincs meg: docs/{lang}/{page}.md "
                             "(a nyelvenként eltérő címsor-horgony helyett explicit `<a id=\"…\">` kell)")


def anchor_blocks(path):
    """A `lang/` fájl horgony-blokkjai: {horgony: szöveg}."""
    blocks, cur = {}, None
    for line in path.read_text(encoding="utf-8").splitlines():
        m = ANCHOR_LINE_RE.match(line)
        if m:
            cur = m.group(1)
            blocks[cur] = []
            continue
        if cur is not None:
            blocks[cur].append(line)
    return {k: "\n".join(v) for k, v in blocks.items()}


def check_doc_link_required(rep, root):
    """DG8 — a következő lépést felajánló üzenetek hordoznak dokumentáció-tokent."""
    for lang in ("hu", "en"):
        for ref in DOC_LINK_REQUIRED:
            name, _, anchor = ref.partition("#")
            path = root / "prompts" / "lang" / lang / name
            if not path.is_file():
                rep.fail("DG8", f"prompts/lang/{lang}/{name}", "a fájl nem létezik")
                continue
            body = anchor_blocks(path).get(anchor)
            if body is None:
                rep.fail("DG8", f"prompts/lang/{lang}/{ref}", "a horgony nem létezik")
            elif not (DOC_TOKEN_RE.search(body) or DOC_LINK_TOKEN_RE.search(body)):
                rep.fail("DG8", f"prompts/lang/{lang}/{ref}",
                         "a következő lépést felajánló üzenetben nincs `<doc:…>` / `<doc-link:…>` token")


# DG9 — az agent-index sora: | `agents/<név>.md` | <hívók> | …
AGENT_ROW_RE = re.compile(r"^\|\s*`agents/([\w-]+)\.md`\s*\|([^|]*)\|")
AGENT_INDEX_PAGE = "skills-and-agents.md"
PHASE_SKILL_RE = re.compile(r"^(\d\d)([a-z]?)-")


def _fm_lines(path):
    lines = path.read_text(encoding="utf-8").split("\n")
    if not lines or lines[0].strip() != "---":
        return []
    out = []
    for line in lines[1:]:
        if line.strip() == "---":
            break
        out.append(line)
    return out


def called_by(agent_path):
    """Az ágens frontmatterének `called_by` listája (inline vagy többsoros)."""
    lines = _fm_lines(agent_path)
    for i, line in enumerate(lines):
        if line.startswith("called_by:"):
            rest = line[len("called_by:"):].strip()
            if rest.startswith("["):
                return [x.strip().strip('"').strip("'") for x in rest.strip("[]").split(",") if x.strip()]
            items = []
            for nxt in lines[i + 1:]:
                if not nxt.startswith((" ", "\t")):
                    break
                if nxt.strip().startswith("-"):
                    items.append(nxt.strip()[1:].strip().strip('"').strip("'"))
            return items
    return []


def caller_labels(root, lang, refs):
    """`skills/07-validate.md` → `07`; a `03a` + `03b` együtt `03`; a többi skill
    a frontmatter `name`-jével (`as-brainstorm`)."""
    labels, phases = set(), {}
    for ref in refs:
        fname = ref.split("/")[-1]
        m = PHASE_SKILL_RE.match(fname)
        if m:
            phases.setdefault(m.group(1), set()).add(m.group(2))
            continue
        path = root / "prompts" / f"skills-{lang}" / fname
        name = ""
        if path.exists():
            for line in _fm_lines(path):
                if line.startswith("name:"):
                    name = line[len("name:"):].strip().strip('"').strip("'")
        labels.add(name or fname)
    for num, subs in phases.items():
        if subs == {"a", "b"} or subs == {""}:
            labels.add(num)
        else:
            labels.update(num + s for s in subs)
    return labels


def check_agent_callers(rep, root, docs_dir, langs):
    """DG9 — az agent-index „Hívja” cellája ≡ a `called_by`."""
    for lang in langs:
        page = docs_dir / lang / AGENT_INDEX_PAGE
        agents_dir = root / "prompts" / f"agents-{lang}"
        if not page.exists() or not agents_dir.is_dir():
            continue
        for n, line in enumerate(page.read_text(encoding="utf-8").split("\n"), 1):
            m = AGENT_ROW_RE.match(line)
            if not m:
                continue
            name = m.group(1)
            agent = agents_dir / f"{name}.md"
            where = f"docs/{lang}/{AGENT_INDEX_PAGE}:{n}"
            if not agent.exists():
                rep.fail("DG9", where, f"a `{name}` ágensnek nincs forrása: prompts/agents-{lang}/{name}.md")
                continue
            cell = {c.strip().strip("`") for c in m.group(2).split(",") if c.strip()}
            expected = caller_labels(root, lang, called_by(agent))
            for x in sorted(expected - cell):
                rep.fail("DG9", where, f"`{name}`: a `{x}` hívó hiányzik a cellából (a `called_by` szerint)")
            for x in sorted(cell - expected):
                rep.fail("DG9", where, f"`{name}`: a `{x}` hívó fölös (nincs a `called_by`-ban)")


# ── DG10 ──────────────────────────────────────────────────────────────────────
# A keretrendszer-script hívása egy kódsorban. A `<platform-scripts-mappa>/x.py`
# és a `.claude/scripts/x.py` alak egyaránt a `prompts/scripts/x.py`-ra mutat; a gyári
# plugin kódja (`…/scripts/plugins/<név>/<x>.py`) a `prompts/plugins/<név>/<x>.py`-ra.
SCRIPT_CALL_RE = re.compile(
    r"(?:(?<![\w.-])\.ci/(?P<ci>[\w-]+\.sh)"
    r"|(?<![\w-])(?P<inst>install\.sh)"
    r"|(?:/scripts|<platform-scripts-(?:mappa|folder)>)/(?:plugins/(?P<plug>[\w-]+)/)?"
    r"(?P<py>[\w-]+\.(?:py|sh)))(?![\w.-])")
OPTION_RE = re.compile(r"(?<![\w-])--([a-z][a-z0-9-]*)")
ENV_RE = re.compile(r"(?<![\w])(AS_[A-Z0-9_]*[A-Z0-9])(?![\w])")
PLACEHOLDER_RE = re.compile(r"<[^<>\n]*>")
# A parancs vége: cső, `;`, `&&`, `||`, szóközzel kezdődő `#` megjegyzés, `>` átirányítás.
CMD_END_RE = re.compile(r"\||;|&&|(?:^|\s)#|>")


def code_lines(path, whole_file):
    """(sorszám, sor) — a fájl kódsorai: a yml-ben az egész fájl, a markdownban
    a ``` fence-ek közötti sorok."""
    lines = path.read_text(encoding="utf-8").splitlines()
    if whole_file:
        return list(enumerate(lines, start=1))
    out, fence = [], None
    for n, line in enumerate(lines, start=1):
        if FENCE_RE.match(line):
            marker = line.strip()[:3]
            if fence is None:
                fence = marker
            elif line.strip().startswith(fence):
                fence = None
            continue
        if fence:
            out.append((n, line))
    return out


def logical_lines(numbered):
    """A `\\` sorfolytatással tördelt parancsokat egy sorrá fűzi; a sorszám a
    parancs ELSŐ soráé."""
    out, buf, start = [], [], None
    for n, line in numbered:
        if start is None:
            start = n
        stripped = line.rstrip()
        if stripped.endswith("\\"):
            buf.append(stripped[:-1])
            continue
        buf.append(line)
        out.append((start, " ".join(buf)))
        buf, start = [], None
    if buf:
        out.append((start, " ".join(buf)))
    return out


def script_source(root, m):
    """A hívott script forrás-útvonala és megjelenített neve."""
    if m.group("ci"):
        return root / "prompts" / "ci" / m.group("ci"), m.group("ci")
    if m.group("inst"):
        return root / "install.sh", "install.sh"
    if m.group("plug"):
        rel = f"{m.group('plug')}/{m.group('py')}"
        return root / "prompts" / "plugins" / rel, f"plugins/{rel}"
    return root / "prompts" / "scripts" / m.group("py"), m.group("py")


def knows_option(source_text, is_py, opt):
    """Szöveges jelenlét: a `.py` forrásban string-literálként (`"--x"` — argparse
    vagy kézi `sys.argv`-feldolgozás), a `.sh` forrásban bárhol önálló szóként
    (`--x)` / `--x|` case-ág, `"--x"`)."""
    if is_py:
        return re.search(r"[\"']--" + re.escape(opt) + r"(?:=[^\"']*)?[\"']", source_text) is not None
    return re.search(r"(?<![\w-])--" + re.escape(opt) + r"(?![\w-])", source_text) is not None


def check_doc_script_calls(rep, root, docs_dir, langs):
    """DG10 — a doksi-példák script-hívásai és `AS_*` változói a scriptekhez mérve."""
    targets = [(p, False) for lang in langs for p in sorted((docs_dir / lang).glob("*.md"))]
    targets += [(p, True) for p in sorted((root / "examples" / "CI-integration").rglob("*.example.yml"))]
    readers = (sorted((root / "prompts" / "ci").glob("*.sh")) + sorted((root / "prompts" / "scripts").glob("*.py"))
               + sorted((root / "prompts" / "plugins").glob("*/*.py")))
    reader_text = "\n".join(p.read_text(encoding="utf-8") for p in readers)
    src_cache = {}
    for path, whole in targets:
        label = path.relative_to(root).as_posix()
        numbered = code_lines(path, whole)
        for n, line in numbered:
            for var in sorted(set(ENV_RE.findall(line))):
                if not re.search(r"(?<![\w])" + re.escape(var) + r"(?![\w])", reader_text):
                    rep.fail("DG10", f"{label}:{n}",
                             f"az `{var}` környezeti változót egyetlen `prompts/ci/*.sh` / "
                             "`prompts/scripts/*.py` sem olvassa")
        for n, line in logical_lines(numbered):
            for m in SCRIPT_CALL_RE.finditer(line):
                source, name = script_source(root, m)
                if not source.is_file():
                    rep.fail("DG10", f"{label}:{n}",
                             f"a `{name}` script nem létezik ({source.relative_to(root).as_posix()})")
                    continue
                if source not in src_cache:
                    src_cache[source] = source.read_text(encoding="utf-8")
                rest = PLACEHOLDER_RE.sub(" ", line[m.end():])
                end = CMD_END_RE.search(rest)
                if end:
                    rest = rest[:end.start()]
                for opt in dict.fromkeys(OPTION_RE.findall(rest)):
                    if not knows_option(src_cache[source], source.suffix == ".py", opt):
                        rep.fail("DG10", f"{label}:{n}",
                                 f"a `--{opt}` kapcsolót a `{name}` nem ismeri")


def print_doc_links(root, langs):
    for rel, n, page, anchor in doc_tokens(root):
        frag = f"#{anchor}" if anchor else ""
        print(f"{rel}:{n} → {page}{frag}  ·  " +
              "  ·  ".join(f"docs/{lang}/{page}.md{frag}" for lang in langs))


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true",
                        help="csendesebb kimenet (csak a verdikt és a FAIL-ok)")
    parser.add_argument("--ref", default="en", help="a referencia nyelvi ág (alap: en)")
    parser.add_argument("--doc-links", action="store_true",
                        help="a dokumentáció-tokenek listája, ellenőrzés nélkül")
    parser.add_argument("--root", default=Path(__file__).resolve().parents[2],
                        help="a repó gyökere (alap: a szkript helyéből számolva)")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    docs_dir = root / "docs"
    if not docs_dir.is_dir():
        print(f"HIBA: nincs {docs_dir} mappa.", file=sys.stderr)
        return 2

    langs = sorted(d.name for d in docs_dir.iterdir()
                   if d.is_dir() and LANG_DIR_RE.match(d.name))
    if len(langs) < 2:
        print("HIBA: legalább két nyelvi ág kell a docs/ alatt "
              "(pl. docs/en és docs/hu).", file=sys.stderr)
        return 2
    ref = args.ref if args.ref in langs else langs[0]
    if args.doc_links:
        print_doc_links(root, langs)
        return 0

    rep = Report()
    common = check_file_sets(docs_dir, langs, ref, rep)

    pairs = 0
    for lang in langs:
        if lang == ref:
            continue
        for name in common:
            check_pair(rep, docs_dir / ref / name, docs_dir / lang / name,
                       f"docs/{ref}/{name}", f"docs/{lang}/{name}")
            pairs += 1
        ref_page, other_page = root / root_page(ref), root / root_page(lang)
        if ref_page.exists() and other_page.exists():
            check_pair(rep, ref_page, other_page, root_page(ref), root_page(lang))
            pairs += 1

    scanned = [p for lang in langs for p in sorted((docs_dir / lang).glob("*.md"))]
    scanned += [root / root_page(lang) for lang in langs if (root / root_page(lang)).exists()]
    check_links(rep, root, scanned)
    check_headings_and_rule_ids(rep, root, scanned)
    check_indexes(rep, root, docs_dir, langs)
    check_index_order(rep, root, docs_dir, langs, ref)
    check_root_pages(rep, root, langs)
    check_doc_tokens(rep, root, docs_dir, langs)
    check_doc_link_required(rep, root)
    check_agent_callers(rep, root, docs_dir, langs)
    check_doc_script_calls(rep, root, docs_dir, langs)
    check_point_reference(rep, root, docs_dir, langs)

    print(f"DOCS-TREE — nyelvi ágak: {', '.join(langs)} (referencia: {ref}) · "
          f"{len(scanned)} oldal · {pairs} fájlpár ellenőrizve")
    if rep.warns and not args.check:
        print(f"\n  WARN ({len(rep.warns)}):")
        for check, where, msg in rep.warns:
            print(f"    [{check}] {where}: {msg}")
    elif rep.warns:
        print(f"  WARN: {len(rep.warns)} tétel")
    if rep.fails:
        print(f"\n  ✗ FAIL ({len(rep.fails)}):")
        for check, where, msg in rep.fails:
            print(f"    [{check}] {where}: {msg}")
        return 1
    print("  ✓ a fa paritásos, minden link felold, a nyitólapok a korláton belül vannak.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
