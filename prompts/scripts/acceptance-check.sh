#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────────────────────
# A kétnyelvűsítés elfogadási sora (a terv 16. szakasza) — MEGISMÉTELHETŐEN.
#
# Miért script: a 16.2 explicit „scriptelve" elvárás, a többi kritérium pedig
# amúgy is egy-egy parancs. Kézzel futtatva mindig kimarad valamelyik.
#
#   ./prompts/scripts/acceptance-check.sh            # 16.2–16.5
#   ./prompts/scripts/acceptance-check.sh --baseline # + a 16.1 alapfelvétel elkészítése
#
# A 16.1 byte-azonossághoz kell egy ALAPFELVÉTEL: futtasd `--baseline`-nal a
# módosítás ELŐTT, majd `--baseline` nélkül utána. A 16.1 két ELVÁRT kivétele
# (7.6 fixer-refaktor, 9.5 output-language beemelés) után újra kell alapozni.
#
# Kilépő kód: 0 = minden kritérium teljesült, 1 = legalább egy bukott.
# ─────────────────────────────────────────────────────────────────────────────
set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT"
WORK="${TMPDIR:-/tmp}/alespec-acceptance"
BASELINE="${WORK}/baseline"
mkdir -p "${WORK}"

ok=0; bad=0
say() { if [ "$1" = 0 ]; then echo "  ✓ $2"; ok=$((ok+1)); else echo "  ✗ $2"; bad=$((bad+1)); fi; }

# A telepített kimenet hash-listája: 5 platform × 14 skill, valamint az
# 5 platform × 11 agent `prepare_agent_content` kimenete.
snapshot() {
  local out="$1"
  python3 - "$out" <<'PYEOF'
import hashlib, importlib.util, pathlib, shutil, sys
spec = importlib.util.spec_from_file_location("ih", "prompts/scripts/install-helper.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
out = pathlib.Path(sys.argv[1]); shutil.rmtree(out, ignore_errors=True); out.mkdir(parents=True)
sums = []
for plat in ("claude", "codex", "antigravity", "cursor", "copilot"):
    dest = out / "_build" / plat
    for f in sorted(m.skills_src_dir(".").glob("*.md")):
        m.write_markdown_skill(f, dest, src_dir=pathlib.Path("."), platform=plat)
    for p in sorted(dest.rglob("SKILL.md")):
        sums.append(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  skill {plat}/{p.parent.name}")
    for f in sorted(m.agents_src_dir(".").glob("*.md")):
        c = m.prepare_agent_content(f, pathlib.Path("."), plat)
        sums.append(f"{hashlib.sha256(c.encode()).hexdigest()}  agent {plat}/{f.name}")
shutil.rmtree(out / "_build", ignore_errors=True)
(out / "SHA256SUMS").write_text("\n".join(sums) + "\n", encoding="utf-8")
print(len(sums))
PYEOF
}

if [ "${1:-}" = "--baseline" ]; then
  n="$(snapshot "${BASELINE}")"
  echo "16.1 alapfelvétel elkészült: ${n} hash → ${BASELINE}/SHA256SUMS"
  echo "Most végezd el a módosítást, majd futtasd újra a scriptet --baseline NÉLKÜL."
  exit 0
fi

echo "── 16.1 byte-azonossági keret (hu/hu regresszió)"
if [ -f "${BASELINE}/SHA256SUMS" ]; then
  n="$(snapshot "${WORK}/current")"
  diff -q "${BASELINE}/SHA256SUMS" "${WORK}/current/SHA256SUMS" >/dev/null
  say $? "${n} hash változatlan az alapfelvételhez képest"
else
  echo "  ⊘ nincs alapfelvétel — futtasd egyszer --baseline-nal (kihagyva)"
fi

echo "── 16.2 négy kombinációs próbatelepítés (a valódi install.sh-val)"
rm -rf "${WORK}/inst"; f=0
for pl in "hu hu" "en hu" "hu en" "en en"; do
  set -- $pl
  for plat in claude codex antigravity cursor copilot; do
    d="${WORK}/inst/$1-$2/${plat}"; mkdir -p "$d"
    ./install.sh --platform "${plat}" --prompt-lang "$1" --project-lang "$2" --path "$d" >/dev/null 2>&1 || f=1
  done
done
say $f "20 futás (4 nyelvkombináció × 5 platform) exit=0"
[ -z "$(grep -rl '<!-- INCLUDE:' "${WORK}/inst" 2>/dev/null)" ]; say $? "nincs feloldatlan INCLUDE marker"
# a telepített scriptek docstringjei szándékosan idézhetnek `<sec:…>` alakot — csak a skillek/ágensek számítanak
[ -z "$(grep -rl --exclude-dir=scripts '<sec:\|<field:\|<status:' "${WORK}/inst" 2>/dev/null)" ]; say $? "nincs feloldatlan nyelvi token"
total="$(find "${WORK}/inst" -name SKILL.md | wc -l)"
withdesc="$(grep -l '^description:' $(find "${WORK}/inst" -name SKILL.md) 2>/dev/null | wc -l)"
[ "${withdesc}" -eq "${total}" ]; say $? "minden telepített SKILL.md-ben van description (${withdesc}/${total})"

# 10.6 — a kapu-scriptek nyelvi szelete a scriptek MELLÉ települ, a helyes nyelven,
# és a kapu-scriptek minden `sec()/fld()/st()` kulcsa létezik a szeletben (10.7).
read -r cnt badlang missing <<<"$(python3 - "${WORK}/inst" <<'PYEOF3'
import json, pathlib, re, sys
root = pathlib.Path(sys.argv[1])
files = sorted(root.rglob("lang-keys.json"))
bad = [str(f) for f in files
       if json.loads(f.read_text(encoding="utf-8")).get("lang") != f.parts[len(root.parts)].split("-")[1]]
used = set()
for py in pathlib.Path("prompts/scripts").glob("*.py"):
    src = py.read_text(encoding="utf-8")
    for fn, grp in (("sec", "sections"), ("fld", "fields"), ("st", "status")):
        used |= {(grp, k) for k in re.findall(fn + r'\("(\w+)"\)', src)}
missing = sorted({f"{g}:{k}" for f in files for g, k in used
                  if k not in json.loads(f.read_text(encoding="utf-8")).get(g, {})})
print(len(files), ",".join(bad) or "-", ",".join(missing) or "-")
PYEOF3
)"
[ "${cnt}" -eq 20 ] && [ "${badlang}" = "-" ]; say $? "lang-keys.json mind a 20 telepítésben, a helyes nyelven (${cnt}/20)"
[ "${missing}" = "-" ]; say $? "a kapu-scriptek minden nyelvi kulcsa létezik a szeletben"

echo "── 16.3 nyelvi paritás-kapu"
python3 prompts/scripts/lang-parity-check.py --strict --check >/dev/null 2>&1
say $? "lang-parity-check.py --check --strict → exit 0"

echo "── 16.4 az Antigravity agent.md-k"
# A JSON-tükrök megszűntek: az Antigravity-ágens a `.md` forrásból készül. Amit itt
# mérünk, az a telepített kimenet: érvényes frontmatter, és eszköznév csak a
# telepítő leképezéséből (a platform regiszteréből — egy ismeretlen név mellett az
# ágens el sem indul), régi `agent.json` nélkül.
python3 - "${WORK}/inst" <<'PYEOF4'
import importlib.util, pathlib, re, sys
spec = importlib.util.spec_from_file_location("ih", "prompts/scripts/install-helper.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
registry = {n for names in m.ANTIGRAVITY_TOOL_MAP.values() for n in names}
root = pathlib.Path(sys.argv[1]); bad = []
mds = sorted(root.glob("*/antigravity/.agents/agents/*/agent.md"))
for p in mds:
    fm = re.match(r"^---\n(.*?)\n---\n", p.read_text(encoding="utf-8"), re.S)
    if not fm:
        bad.append(f"{p}: nincs frontmatter"); continue
    keys = dict(re.findall(r"^(\w+):\s*(.*)$", fm.group(1), re.M))
    for k, v in (("inheritCustomizations", "false"), ("inheritMcp", "false"), ("hidden", "false")):
        if keys.get(k) != v:
            bad.append(f"{p}: {k} != {v}")
    if keys.get("name") != p.parent.name or not keys.get("description"):
        bad.append(f"{p}: name/description")
    tools = re.findall(r"^  - (\S+)$", fm.group(1), re.M)
    if not tools or set(tools) - registry:
        bad.append(f"{p}: eszköznév a regiszteren kívül: {sorted(set(tools) - registry)}")
bad += [str(p) for p in root.glob("*/antigravity/.agents/agents/*/agent.json")]
if bad:
    print("\n".join(bad))
sys.exit(0 if len(mds) == 48 and not bad else 1)
PYEOF4
say $? "48 agent.md (4 nyelvkombináció × 12): érvényes frontmatter, regiszter-eszköznevek, agent.json nélkül"

echo "── 16.5 nyelvi tisztaság az en fákon"
# KIVÉTEL: a scriptek kimenetének magyar literáljai, amelyeket a skillek idéznek (a script a projekt nyelvén ír, nem a prompt nyelvén)
[ -z "$(grep -rn '[áéíóöőúüűÁÉÍÓÖŐÚÜŰ]' prompts/skills-en prompts/agents-en prompts/shared-en prompts/lang/en 2>/dev/null | grep -v 'célfázis\|nehéz\|MEGJEGYZÉS\|előző:\|Szeletek\|Leltár\|· fázis:')" ]
say $? "0 magyar ékezet a négy en fán"

echo ""
echo "  ÖSSZESEN: ${ok} teljesült · ${bad} bukott"
echo "  ⓘ A 16.6 (éles próba: egy valódi projekt teljes ciklusa) NEM automatizálható — kézzel futtatandó."
[ "${bad}" -eq 0 ]
