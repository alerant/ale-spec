#!/usr/bin/env bash
# A keret fejlesztői skilljeinek és ágensének telepítője (csak Claude Code).
#
# A forrás: improvements/improvement-prompts/{skills/asdev-*/, agents/*.md}
# A cél:    <repó>/.claude/skills/<név>/ és <repó>/.claude/agents/<név>.md
#
# Alapból szimbolikus linkkel telepít (a forrás szerkesztése azonnal él); --copy-val másol,
# és a másolat mellé jelölőt ír (skillnél a mappában .asdev-installed, ágensnél
# <név>.md.asdev-installed), benne a forrás útvonalával. A saját korábbi telepítést mindig
# frissíti; idegen (nem tőle származó) azonos nevű fájlt csak --force-szal ír felül.
# A munkamenet modelljét a .claude/settings.local.json-ba írja ("model": "claude-opus-5-5").
#
# Használat: improvements/install.sh [--copy] [--force] [--no-model]
#
# REPÓ-KARBANTARTÓ eszköz: a célprojektbe NEM települ, és nem a termék telepítője.
set -euo pipefail

MODEL="claude-opus-5-5"
MARK=".asdev-installed"

usage() { sed -n '2,15p' "$0" | sed 's/^# \{0,1\}//'; }

mode=link force=0 set_model=1
while [ $# -gt 0 ]; do
  case "$1" in
    --copy) mode=copy ;;
    --force) force=1 ;;
    --no-model) set_model=0 ;;
    -h|--help) usage; exit 0 ;;
    *) echo "HIBA: ismeretlen kapcsoló: $1" >&2; usage >&2; exit 2 ;;
  esac
  shift
done

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
root="$(cd "$here/.." && pwd -P)"
src="$here/improvement-prompts"
# a link relatív (a .claude/<skills|agents>/ mappából nézve), hogy a repó áthelyezése után is éljen
relsrc="../../$(basename "$here")/improvement-prompts"
skills_dst="$root/.claude/skills"
agents_dst="$root/.claude/agents"
mkdir -p "$skills_dst" "$agents_dst"

installed=() skipped=() removed=()

# saját-e a cél: link az improvement-prompts/ alá, vagy jelölős másolat
is_own() {  # $1 = cél, $2 = jelölőfájl útvonala
  local dst="$1" marker="$2" t
  if [ -L "$dst" ]; then
    t="$(readlink -f "$dst" 2>/dev/null || true)"
    case "$t" in "$src"/*) return 0 ;; esac
    # törött link, amely a mi forrásunkra mutatott
    t="$(readlink "$dst")"
    case "$t" in "$src"/*|"$relsrc"/*) return 0 ;; esac
    return 1
  fi
  [ -f "$marker" ] && grep -qF "$src/" "$marker"
}

remove_target() {  # $1 = cél, $2 = jelölő
  rm -rf -- "$1"
  [ "$2" != "$1/$MARK" ] && rm -f -- "$2"
  return 0
}

install_one() {  # $1 = forrás, $2 = cél, $3 = jelölő, $4 = megjelenített név, $5 = relatív link-cél
  local s="$1" dst="$2" marker="$3" name="$4" rel="$5"
  if [ -e "$dst" ] || [ -L "$dst" ]; then
    if is_own "$dst" "$marker"; then
      remove_target "$dst" "$marker"
    elif [ "$force" = 1 ]; then
      echo "FIGYELEM: idegen $name felülírva (--force): ${dst#$root/}"
      remove_target "$dst" "$marker"
    else
      echo "FIGYELEM: ${dst#$root/} már létezik, és nem ettől a telepítőtől származik — kihagyva (felülírás: --force)"
      skipped+=("$name")
      return 0
    fi
  fi
  if [ "$mode" = link ]; then
    ln -s "$rel" "$dst"
  else
    cp -R "$s" "$dst"
    printf '%s\n' "$s" > "$marker"
  fi
  installed+=("$name")
}

# --- skillek ---
for s in "$src"/skills/asdev-*/; do
  s="${s%/}"; [ -f "$s/SKILL.md" ] || continue
  n="$(basename "$s")"
  install_one "$s" "$skills_dst/$n" "$skills_dst/$n/$MARK" "skill $n" "$relsrc/skills/$n"
done

# --- ágensek ---
for s in "$src"/agents/*.md; do
  [ -f "$s" ] || continue
  n="$(basename "$s")"
  install_one "$s" "$agents_dst/$n" "$agents_dst/$n$MARK" "ágens ${n%.md}" "$relsrc/agents/$n"
done

# --- a saját, de forrás nélkül maradt telepítések törlése ---
for d in "$skills_dst"/asdev-*; do
  [ -e "$d" ] || [ -L "$d" ] || continue
  n="$(basename "$d")"
  [ -d "$src/skills/$n" ] && continue
  if is_own "$d" "$d/$MARK"; then remove_target "$d" "$d/$MARK"; removed+=("skill $n"); fi
done
for d in "$agents_dst"/*.md; do
  [ -e "$d" ] || [ -L "$d" ] || continue
  n="$(basename "$d")"
  [ -f "$src/agents/$n" ] && continue
  if is_own "$d" "$d$MARK"; then remove_target "$d" "$d$MARK"; removed+=("ágens ${n%.md}"); fi
done

# --- a munkamenet modellje ---
if [ "$set_model" = 1 ]; then
  python3 - "$root/.claude/settings.local.json" "$MODEL" <<'PY'
import json, sys
from pathlib import Path
p, model = Path(sys.argv[1]), sys.argv[2]
data = {}
if p.is_file() and p.read_text(encoding="utf-8").strip():
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        sys.exit(f"HIBA: {p} nem érvényes JSON ({e}) — a modellt nem írtam be")
old = data.get("model")
if old == model:
    print(f"modell: .claude/settings.local.json — \"model\": \"{model}\" (már be volt állítva)")
else:
    data["model"] = model
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    was = f" (előtte: \"{old}\")" if old else ""
    print(f"modell: .claude/settings.local.json — \"model\": \"{model}\" beállítva{was}; a többi kulcs változatlan")
PY
fi

echo "mód: $mode"
for x in "${installed[@]}"; do echo "telepítve: $x"; done
for x in "${removed[@]}"; do echo "törölve (a forrása megszűnt): $x"; done
if [ "${#skipped[@]}" -gt 0 ]; then
  echo "KIHAGYVA (idegen, azonos nevű — felülírás: --force): ${skipped[*]}"
fi
# azonos nevű, nem tőlünk származó skill a .claude/skills/ alatt (pl. kézzel másolt régi változat)
for d in "$skills_dst"/asdev-*; do
  [ -e "$d" ] || [ -L "$d" ] || continue
  is_own "$d" "$d/$MARK" || echo "FIGYELEM: .claude/skills/$(basename "$d") nem ettől a telepítőtől származik"
done
echo "A skillek: /asdev-create-improvement-spec, /asdev-validate-improvement, /asdev-impl-improvement-from-spec,"
echo "           /asdev-merge-and-release, /asdev-report-bug, /asdev-create-spec-from-issue,"
echo "           /asdev-brainstorm (csak kézi hívásra)."
echo "Új Claude Code munkamenetben élnek; a modell: $MODEL."
