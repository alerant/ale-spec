#!/usr/bin/env bash
# Installer of the framework's developer skills and agents (Claude Code only).
#
# Source: improvements/improvement-prompts/{skills/asdev-*/, agents/*.md}
# Target: <repo>/.claude/skills/<name>/ and <repo>/.claude/agents/<name>.md
#
# By default it installs with symbolic links (editing the source takes effect at once); with
# --copy it copies, and writes a marker next to the copy (for a skill .asdev-installed in the
# folder, for an agent <name>.md.asdev-installed) holding the source path. It always refreshes
# its own earlier installation; a foreign file of the same name (not from this installer) is
# overwritten only with --force.
# It writes the session model into .claude/settings.local.json ("model": "claude-opus-5-5").
#
# Usage: improvements/install.sh [--copy] [--force] [--no-model]
#
# REPOSITORY-MAINTAINER tool: it is NOT installed into the target project, and it is not the
# product's installer.
set -euo pipefail

MODEL="claude-opus-5-5"
MARK=".asdev-installed"

usage() { sed -n '2,17p' "$0" | sed 's/^# \{0,1\}//'; }

mode=link force=0 set_model=1
while [ $# -gt 0 ]; do
  case "$1" in
    --copy) mode=copy ;;
    --force) force=1 ;;
    --no-model) set_model=0 ;;
    -h|--help) usage; exit 0 ;;
    *) echo "ERROR: unknown option: $1" >&2; usage >&2; exit 2 ;;
  esac
  shift
done

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
root="$(cd "$here/.." && pwd -P)"
src="$here/improvement-prompts"
# the link is relative (seen from the .claude/<skills|agents>/ folder), so it survives moving the repository
relsrc="../../$(basename "$here")/improvement-prompts"
skills_dst="$root/.claude/skills"
agents_dst="$root/.claude/agents"
mkdir -p "$skills_dst" "$agents_dst"

installed=() skipped=() removed=()

# whether the target is our own: a link into improvement-prompts/, or a copy with a marker
is_own() {  # $1 = target, $2 = path of the marker file
  local dst="$1" marker="$2" t
  if [ -L "$dst" ]; then
    t="$(readlink -f "$dst" 2>/dev/null || true)"
    case "$t" in "$src"/*) return 0 ;; esac
    # a broken link that pointed to our source
    t="$(readlink "$dst")"
    case "$t" in "$src"/*|"$relsrc"/*) return 0 ;; esac
    return 1
  fi
  [ -f "$marker" ] && grep -qF "$src/" "$marker"
}

remove_target() {  # $1 = target, $2 = marker
  rm -rf -- "$1"
  [ "$2" != "$1/$MARK" ] && rm -f -- "$2"
  return 0
}

install_one() {  # $1 = source, $2 = target, $3 = marker, $4 = display name, $5 = relative link target
  local s="$1" dst="$2" marker="$3" name="$4" rel="$5"
  if [ -e "$dst" ] || [ -L "$dst" ]; then
    if is_own "$dst" "$marker"; then
      remove_target "$dst" "$marker"
    elif [ "$force" = 1 ]; then
      echo "WARNING: foreign $name overwritten (--force): ${dst#$root/}"
      remove_target "$dst" "$marker"
    else
      echo "WARNING: ${dst#$root/} already exists and does not come from this installer — skipped (to overwrite: --force)"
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

# --- skills ---
for s in "$src"/skills/asdev-*/; do
  s="${s%/}"; [ -f "$s/SKILL.md" ] || continue
  n="$(basename "$s")"
  install_one "$s" "$skills_dst/$n" "$skills_dst/$n/$MARK" "skill $n" "$relsrc/skills/$n"
done

# --- agents ---
for s in "$src"/agents/*.md; do
  [ -f "$s" ] || continue
  n="$(basename "$s")"
  install_one "$s" "$agents_dst/$n" "$agents_dst/$n$MARK" "agent ${n%.md}" "$relsrc/agents/$n"
done

# --- removing our own installations whose source is gone ---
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
  if is_own "$d" "$d$MARK"; then remove_target "$d" "$d$MARK"; removed+=("agent ${n%.md}"); fi
done

# --- the session model ---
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
        sys.exit(f"ERROR: {p} is not valid JSON ({e}) — the model was not written")
old = data.get("model")
if old == model:
    print(f"model: .claude/settings.local.json — \"model\": \"{model}\" (already set)")
else:
    data["model"] = model
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    was = f" (before: \"{old}\")" if old else ""
    print(f"model: .claude/settings.local.json — \"model\": \"{model}\" set{was}; the other keys unchanged")
PY
fi

echo "mode: $mode"
for x in "${installed[@]}"; do echo "installed: $x"; done
for x in "${removed[@]}"; do echo "removed (its source is gone): $x"; done
if [ "${#skipped[@]}" -gt 0 ]; then
  echo "SKIPPED (foreign, same name — to overwrite: --force): ${skipped[*]}"
fi
# a skill of the same name under .claude/skills/ that does not come from us (e.g. an old copy made by hand)
for d in "$skills_dst"/asdev-*; do
  [ -e "$d" ] || [ -L "$d" ] || continue
  is_own "$d" "$d/$MARK" || echo "WARNING: .claude/skills/$(basename "$d") does not come from this installer"
done
echo "The skills: /asdev-create-improvement-spec, /asdev-validate-improvement, /asdev-impl-improvement-from-spec,"
echo "            /asdev-merge-and-release, /asdev-report-bug, /asdev-create-spec-from-issue,"
echo "            /asdev-brainstorm (manual call only)."
echo "They take effect in a new Claude Code session; the model: $MODEL."
