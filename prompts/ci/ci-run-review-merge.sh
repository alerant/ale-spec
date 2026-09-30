#!/usr/bin/env bash
# ci-run-review-merge.sh — a PR körének EGYETLEN belépője (CE0–CE15, list15 3.1).
#
#   .ci/ci-run-review-merge.sh [--cycle <út>] [--dry-run] [--local]
#
#     exit 0 = zöld   (beolvasztva, VAGY minden gépi kapu zöld és emberi jóváhagyásra vár)
#     exit 1 = bukás  (review-finding, bukott teszt, bukott kapu — bizonyíték a lemezen)
#     exit 2 = emberi döntés kell (ütközés, terv-hiány, nyitott *-questions.md,
#              hiányzó előfeltétel)
#
# A SZERZŐDÉS EGY MONDATBAN (CE-C): a PR-ből kiindulva végigviszi a ciklusvéget —
# review, egyesítés, merge utáni tesztek, bizonyíték, pipa, beolvasztás —, és
# bárhol hibázva ÉRTESÍT, NYOMOT HAGY, ÉS MEGÁLL.
#
# A `ci-run-skill.sh` testvére: az EGY skillt futtat, ez a PR körét vezényli. Az
# SDD a PR beolvasztásáig tart (L16-D3): ami utána jön — dev deploy, dev-teszt,
# kiadás —, az a projekt CI/CD-jéé, a kereten kívül (L16-D2).
#
# ── A LÉPÉSEK ────────────────────────────────────────────────────────────────
#   CE1  munkaterület — a pipeline checkoutjának ÁTVÉTELE (forrás-ág, teljes history)
#   CE2  telepítés — A PIPELINE VÉGZI (L15-D16); itt csak ellenőrzés
#   CE-PRE előfeltételek a DRÁGA lépés előtt: env varok (a NEVÜK, sosem az értékük),
#        push-próba, értesítés-próba
#   CE9  idempotencia: ha a pipa már kint van a head SHA-n → egyenesen a CE8-ra
#   CE3  KÓDREVIEW — `ci-run-skill.sh as-review`, időkorláttal és ÍRÁS-HATÓKÖR
#        kapuval (L15-D15, CE3-SCOPE)
#   CE4  egyesítés: a fő branch behozása a ciklus ágába (`git merge origin/<base>`)
#   CE4/b VERZIÓ-LÉPTETÉS — `version-bump.py` (L16-D7/D25): a `VERSION` + a projekt
#        szinkron-parancsa, a VP2 ELŐTT, hogy a kör azt mérje, ami landol
#   CE5  MERGE UTÁNI TESZTEK (L15-D20): gyors → Sonar → nehéz → riport-kapu
#   CE6  bizonyíték: commit + push a forrás-ágra
#   CE7  PIPA a friss head SHA-ra — `.ci/ci-status.sh success` (L15-D21)
#   CE8  beolvaszthatóság + merge — a SZOLGÁLTATÓ mondja meg (L15-D3)
#   CE-FAIL  bármely bukás: bizonyíték commit+push → piros pipa → értesítés → exit 1|2
#
# ── AMIT NEM CSINÁL (CE10) ───────────────────────────────────────────────────
#   nem klónoz és nem telepít (L15-D16) · nem javít (az `auto-fix-loop` NOT YET
#   IMPLEMENTED, L15-D12) · nem old fel merge-ütközést · nem dönt a branch policy
#   helyett · nem nyit PR-t · nem telepít és nem tesztel a merge után (L16-D2).
#
# 🔴 A VÁLLALT DUPLIKÁCIÓ (CE11): ez a script a `09c-merge` skill lépés-SORRENDJÉT
# valósítja meg újra (az egyes lépések ugyanazokat a scripteket hívják). Ha a `09c`
# prózája változik, ezt is módosítani kell, és fordítva. A CI-n az `as-merge`
# skillt NEM hívjuk: a CE4–CE8 determinisztikus, ágens nem kell hozzá.
#
# ── KÖRNYEZETI VÁLTOZÓK ──────────────────────────────────────────────────────
#   AS_BASE_REF · AS_HEAD_REF · AS_HEAD_SHA  a PR cél-ága, forrás-ága, forrás-commitja
#   AS_PR_ID            a PR szolgáltató-oldali azonosítója (CE-ID) — Azure-on kötelező
#   AS_PROVIDER         github | azure (alapból a futtató környezetéből)
#   AS_SCRIPTS_DIR · AS_CONVENTIONS · AS_PYTHON   felülbírálások
#   AS_SONAR_SCAN_CMD   a Sonar ELEMZÉS parancsa a CE5/b előtt — a pipeline adja
#                       (scanner-kép, hálózat: a futtató dolga). Csak akkor kell, ha a
#                       `conventions.md`-ben van Sonar-szekció.
#   AS_REVIEW_TIMEOUT   a CE3 időkorlátja másodpercben (alap: 2700 = 45 perc, L15-D15)
#   AS_MERGE_WAIT       a CE8 türelmi ideje másodpercben (alap: 60)
#   AS_CI_GIT_NAME · AS_CI_GIT_EMAIL   a CI commitjainak szerzője (L15-D8)
#   titkok (CE14): GH_TOKEN / SYSTEM_ACCESSTOKEN · az ágens kulcsa ·
#                  a `Notification secret (env var)` által megnevezett változó · SONAR_TOKEN
#
# ── LOKÁLIS MÓD (`--local`) ──────────────────────────────────────────────────
#   Ugyanaz a kör a fejlesztő gépéről, CI nélkül, a gép MEGLÉVŐ bejelentkezéseivel:
#   · GH_TOKEN nélkül a `gh auth token` adja (a helyi `gh` login); AS_PROVIDER alapból github
#   · claude-code ágensnél nem kell ANTHROPIC_API_KEY / CLAUDE_CODE_OAUTH_TOKEN: a
#     `claude auth status` igazolja a helyi bejelentkezést (más ágensnél marad a kulcs)
#   · AS_HEAD_REF / AS_BASE_REF / AS_HEAD_SHA nélkül: az aktuális ág, az origin alapága
#   · VÉDELEM: tiszta munkafa (követett fájlokban nincs módosítás), és a helyi ág
#     nem jár az origin előtt — a kör azt értékelje, ami a PR-en van
#   A kör egyébként AZONOS: review, push, pipa, BEOLVASZTÁS. Próbához: --local --dry-run.

# 🔴 TITKOK KIZÁRÓLAG ENV VARBÓL (CE14 / L13-D11). Egyetlen hívás sem kap titkot
# parancssori argumentumként, és a hibaüzenetek a változó NEVÉT írják ki, soha az
# értékét — a job-log gyakran a szervezet bármely tagjának olvasható.

set -u

CI_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="${AS_PROJECT_ROOT:-$(cd "${CI_DIR}/.." && pwd)}"
CONVENTIONS="${AS_CONVENTIONS:-conventions.md}"
PYTHON_BIN="${AS_PYTHON:-python3}"
REVIEW_TIMEOUT="${AS_REVIEW_TIMEOUT:-2700}"
MERGE_WAIT="${AS_MERGE_WAIT:-60}"
CI_GIT_NAME="${AS_CI_GIT_NAME:-alespec CI}"
CI_GIT_EMAIL="${AS_CI_GIT_EMAIL:-alespec-ci@users.noreply.github.com}"

DRY_RUN=0
LOCAL=0
CYCLE=""
HEAD_REF=""
BASE=""
PROVIDER=""
START_SHA=""
MERGED_NEW=0
VERSION_PATHS=()   # a CE4/b által léptetett fájlok — a CE6 bizonyíték-commitjába mennek
SONAR_ON=0
SCRIPT_DIR=""
PHASE="review"

log()  { printf '%s\n' "$*"; }
warn() { printf '%s\n' "$*" >&2; }
step() { printf '\n── %s\n' "$*"; }

usage() {
  cat <<'USAGE'
Használat:
  .ci/ci-run-review-merge.sh [--cycle <út>] [--dry-run] [--local]

  --cycle <út>   a ciklus mappája; alapból a PR diffjéből oldódik fel (L15-D1)
  --dry-run      csak a CE1/CE2/CE-PRE ellenőrzések futnak, és kiírja a tervet
  --local        a fejlesztő gépén, CI nélkül: a helyi `gh` és `claude` bejelentkezés
                 kiváltja a GH_TOKEN-t és az ágens kulcsát (a kör egyébként azonos)

Kilépő kód: 0 = zöld (beolvasztva vagy jóváhagyásra vár) · 1 = bukás · 2 = emberi döntés kell
USAGE
}

# ── a `## Review and merge` szekció egy mezője (ANGOL literál, L13-D2) ────────
# Ugyanaz a parszoló, mint a `ci-run-skill.sh`-ban: a két belépő ugyanazt a
# szekciót olvassa, és a `.ci/` scriptjei nem osztoznak közös könyvtáron.
rm_field() {
  local key="$1"
  awk -v key="$key" '
    /^##[ \t]+/ { insec = (tolower($0) ~ /^##[ \t]+review and merge[ \t]*$/) }
    insec {
      line = $0
      if (match(tolower(line), "\\*\\*" tolower(key) ":\\*\\*")) {
        sub(/^.*\*\*[^*]*:\*\*[ \t]*/, "", line)
        gsub(/^[ \t`]+|[ \t`]+$/, "", line)
        if (line ~ /\|/) next          # a sablon kitöltetlen sora
        print line
        exit
      }
    }
  ' "$CONVENTIONS" 2>/dev/null
}

resolve_scripts_dir() {
  if [ -n "${AS_SCRIPTS_DIR:-}" ]; then printf '%s' "${AS_SCRIPTS_DIR}"; return 0; fi
  local d
  for d in .claude/scripts .cursor/scripts .agents/scripts .codex/scripts .github/scripts; do
    if [ -f "${PROJECT_ROOT}/${d}/validate-gate-check.py" ]; then
      printf '%s' "${PROJECT_ROOT}/${d}"; return 0
    fi
  done
  return 1
}

# A projekt-nyelvű szekciónevek a telepített `lang-keys.json`-ból jönnek (LG18) —
# ugyanaz a betöltő, amit a kapu-scriptek használnak; itt nincs találgatás.
lang_sec() {
  "$PYTHON_BIN" - "$SCRIPT_DIR" "$1" <<'PY' 2>/dev/null
import sys
sys.path.insert(0, sys.argv[1])
from lang_keys import sec
print(sec(sys.argv[2]), end="")
PY
}

has_section() {
  local title="$1"
  [ -n "$title" ] && grep -qiE "^##[[:space:]]+${title}[[:space:]]*$" "$CONVENTIONS" 2>/dev/null
}

# A `## Merge stratégia` → `Merge típusa` (hu) / `Merge type` (en) mező. A mezőnek
# nincs `status-keys.json` kulcsa, ezért a két ismert címkét illesztjük.
merge_type() {
  local title; title="$(lang_sec cv_merge_strategy)"
  awk -v title="$title" '
    /^##[ \t]+/ { insec = (tolower($0) == tolower("## " title)) }
    insec && match(tolower($0), /\*\*merge (típusa|type):\*\*/) {
      line = $0
      sub(/^.*\*\*[^*]*:\*\*[ \t]*/, "", line)
      gsub(/^[ \t`]+|[ \t`]+$/, "", line)
      if (line ~ /\|/) next
      print tolower(line); exit
    }
  ' "$CONVENTIONS" 2>/dev/null
}

detect_provider() {
  if [ -n "${AS_PROVIDER:-}" ]; then printf '%s' "$AS_PROVIDER"; return 0; fi
  if [ -n "${TF_BUILD:-}" ]; then printf 'azure'; return 0; fi
  if [ -n "${GITHUB_ACTIONS:-}" ]; then printf 'github'; return 0; fi
  if command -v gh >/dev/null 2>&1 && [ -n "${GH_TOKEN:-${GITHUB_TOKEN:-}}" ]; then
    printf 'github'; return 0
  fi
  return 1
}

run_url() {
  if [ -n "${GITHUB_RUN_ID:-}" ] && [ -n "${GITHUB_REPOSITORY:-}" ]; then
    printf '%s/%s/actions/runs/%s' "${GITHUB_SERVER_URL:-https://github.com}" \
      "$GITHUB_REPOSITORY" "$GITHUB_RUN_ID"
  elif [ -n "${BUILD_BUILDID:-}" ] && [ -n "${SYSTEM_COLLECTIONURI:-}" ]; then
    printf '%s%s/_build/results?buildId=%s' "$SYSTEM_COLLECTIONURI" \
      "${SYSTEM_TEAMPROJECT:-}" "$BUILD_BUILDID"
  fi
}

remote_head() {
  git ls-remote origin "refs/heads/${HEAD_REF}" 2>/dev/null | awk 'NR==1 {print $1}'
}

cycle_prefix() {
  basename "$CYCLE" | sed -n 's/^\(cycle-[0-9][0-9]*\).*/\1/p'
}

ci_git() {
  git -c "user.name=${CI_GIT_NAME}" -c "user.email=${CI_GIT_EMAIL}" "$@"
}

# ── a bizonyíték commitolása + push-olása (CE6, a CE-FAIL 1. lépése is) ───────
# CSAK a ciklus kör-termékei kerülnek a commitba — a CE3-SCOPE szerint a
# munkafában lévő bármi más (egy ágens mellékes módosítása) NEM utazhat a PR-re.
# A `[skip ci]` optimalizáció, nem teherhordó: a hurkot a CE9 töri meg.
push_evidence() {
  local what="$1" paths=() p
  for p in "${CYCLE}/test-report" "${CYCLE}/cycle-status.md" \
           "${CYCLE}/review-questions.md" "${CYCLE}/merge-questions.md" \
           ${VERSION_PATHS[@]+"${VERSION_PATHS[@]}"}; do
    if [ -e "$p" ] || git ls-files --error-unmatch "$p" >/dev/null 2>&1; then paths+=("$p"); fi
  done
  if [ "${#paths[@]}" -gt 0 ]; then
    git add -A -- "${paths[@]}" 2>/dev/null || true
  fi
  if ! git diff --cached --quiet 2>/dev/null; then
    ci_git commit -q -m "$(cycle_prefix): ci — ${what} [skip ci]" || {
      warn 'HIBA: a bizonyíték commitja nem sikerült.'; return 1; }
    log "  · bizonyíték-commit: $(git rev-parse --short HEAD) (${what})"
  else
    log '  · nincs új bizonyíték a commitoláshoz (CE9: átlép, nem hiba)'
  fi
  if [ "$(git rev-parse HEAD)" = "$(remote_head)" ]; then
    return 0
  fi
  if git push -q origin "HEAD:refs/heads/${HEAD_REF}"; then
    log "  ✓ push → origin/${HEAD_REF} ($(git rev-parse --short HEAD))"
    return 0
  fi
  warn "HIBA: a push az origin/${HEAD_REF} ágra nem sikerült."
  return 1
}

notify() {
  local status="$1" body="$2" url
  url="$(run_url)"
  [ -n "$url" ] && body="${body}
CI-futás: ${url}"
  "$PYTHON_BIN" "${SCRIPT_DIR}/notify.py" --conventions "$CONVENTIONS" --phase "$PHASE" \
    --cycle "$CYCLE" --status "$status" --body "$body" || \
    warn '  ⚠ az értesítés NEM ment ki (lásd fent) — a bukás ettől még bukás.'
}

# ── CE-FAIL — a közös bukás-ág ───────────────────────────────────────────────
# Sorrend: 1. a bizonyíték commit+push (a bukott kör riportja a FONTOSABB, CS6)
#          2. piros pipa a friss head SHA-ra   3. értesítés   4. exit 1|2
ce_fail() {
  local code="$1" reason="$2"
  step "CE-FAIL — ${reason}"
  if [ "$DRY_RUN" -eq 1 ] || [ -z "$CYCLE" ]; then
    warn "  ✗ ${reason} — exit ${code}"
    exit "$code"
  fi
  # A bukott kör NEM viszi magával a léptetést (L16-D22): a ciklus ágán léptetett,
  # de be nem olvasztott `VERSION` egy később előrelépő fő branch-csel ütközne.
  if [ "${#VERSION_PATHS[@]}" -gt 0 ]; then
    "$PYTHON_BIN" "${SCRIPT_DIR}/version-bump.py" "$CYCLE" --restore >/dev/null 2>&1 || true
    VERSION_PATHS=()
  fi
  "$PYTHON_BIN" "${SCRIPT_DIR}/cycle-status.py" "$CYCLE" --write >/dev/null 2>&1 || true
  local pushed=1
  push_evidence "bukott kör (${PHASE})" || pushed=0
  local head; head="$(remote_head)"
  if [ "$pushed" -eq 0 ] && [ -n "$START_SHA" ] && [ "$head" != "$START_SHA" ]; then
    # Verseny: a fejlesztő közben push-olt. Az új commitra az ÚJ futás ad pipát —
    # a piros pipát itt kitenni egy még ki sem értékelt commitot festene be.
    warn "  ⚠ a forrás-ág közben továbblépett (${head:0:12}) — a pipát az új futás teszi ki."
  else
    bash "${CI_DIR}/ci-status.sh" failure --sha "$head" \
      --description "bukás (${PHASE}): ${reason:0:100}" || \
      warn '  ⚠ a piros pipa kiírása nem sikerült — a pipeline always() ága pótolja.'
  fi
  notify fail "${reason}"
  warn "  ✗ exit ${code}"
  exit "$code"
}

# ── CE1 — a munkaterület átvétele (L15-D16) ──────────────────────────────────
ce1_workspace() {
  step 'CE1 — munkaterület (a pipeline checkoutjának átvétele)'
  if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    warn "HIBA: a(z) ${PROJECT_ROOT} nem git munkafa."; exit 2
  fi
  if [ "$(git rev-parse --is-shallow-repository 2>/dev/null)" = "true" ]; then
    warn 'HIBA: a checkout SEKÉLY (shallow) — a ciklus-feloldás és a CE4 teljes historyt kér.'
    warn '      GitHub: actions/checkout `fetch-depth: 0` · Azure: `fetchDepth: 0`'
    exit 2
  fi
  # CE-ID: AS_HEAD_REF → az aktuális ág → exit 2 (detached HEAD-en nincs push-cél).
  HEAD_REF="${AS_HEAD_REF:-}"
  HEAD_REF="${HEAD_REF#refs/heads/}"
  local current; current="$(git symbolic-ref --quiet --short HEAD 2>/dev/null || true)"
  if [ -z "$HEAD_REF" ]; then
    if [ -z "$current" ]; then
      warn 'HIBA: nincs AS_HEAD_REF, és a HEAD detached — a bizonyíték push-célja (CE6)'
      warn '      nem határozható meg. A pipeline adja át a PR forrás-ágát (CE-ID).'
      exit 2
    fi
    HEAD_REF="$current"
  fi
  git fetch -q origin "$HEAD_REF" 2>/dev/null || {
    warn "HIBA: az origin/${HEAD_REF} nem hozható le."; exit 2; }
  if [ "$current" != "$HEAD_REF" ]; then
    # Azure PR-build: a checkout a `refs/pull/N/merge` merge-commit, detached —
    # a CE1 áll át a forrás-ágra (3.3).
    if ! git checkout -q -B "$HEAD_REF" "origin/${HEAD_REF}" 2>/dev/null; then
      warn "HIBA: nem sikerült átállni a forrás-ágra (${HEAD_REF}) — a munkafa módosított?"
      exit 2
    fi
    log "  · átállva a forrás-ágra: ${HEAD_REF}"
  elif git merge-base --is-ancestor HEAD "origin/${HEAD_REF}" 2>/dev/null; then
    git merge -q --ff-only "origin/${HEAD_REF}" 2>/dev/null || true
  fi
  START_SHA="$(remote_head)"
  if [ -n "${AS_HEAD_SHA:-}" ] && [ "$START_SHA" != "$AS_HEAD_SHA" ]; then
    warn "  ⚠ a PR head közben továbblépett (${AS_HEAD_SHA:0:12} → ${START_SHA:0:12}) —"
    warn '    ez a futás a frissebb állapotot értékeli; az újabb push saját futást is indít.'
  fi
  log "  ✓ forrás-ág: ${HEAD_REF} @ $(git rev-parse --short HEAD) · teljes history"
  [ "$LOCAL" -eq 1 ] && ce1_local_guard
  return 0
}

# A lokális mód védelme: a CI friss checkoutot kap, a fejlesztő gépe nem. A kör a
# bizonyítékot commitolja és push-olja — egy félkész helyi módosítás vagy egy fel
# nem küldött commit így a PR-re kerülne, a review pedig mást értékelne, mint ami ott van.
ce1_local_guard() {
  if [ -n "$(git status --porcelain=v1 --untracked-files=no)" ]; then
    warn 'HIBA (--local): a munkafában nem commitolt módosítás van a követett fájlokban.'
    warn '      Commitold és push-old, vagy tedd félre (git stash), aztán futtasd újra.'
    exit 2
  fi
  local ahead
  ahead="$(git rev-list --count "origin/${HEAD_REF}..HEAD" 2>/dev/null || echo 0)"
  if [ "$ahead" != "0" ]; then
    warn "HIBA (--local): a helyi ${HEAD_REF} ${ahead} committal az origin előtt jár."
    warn '      Előbb push-old — a kör a PR-en lévő állapotot értékeli és azt olvasztja be.'
    exit 2
  fi
  log '  ✓ lokális mód: tiszta munkafa, a helyi ág az originnel egyezik'
}

# ── CE2 — a telepítés ELLENŐRZÉSE (a telepítést a pipeline végzi) ─────────────
ce2_install() {
  step 'CE2 — telepítés (a pipeline végzi; itt csak ellenőrzés)'
  local missing=0 f
  for f in ci-run-skill.sh ci-status.sh; do
    [ -f "${CI_DIR}/${f}" ] || { warn "HIBA: hiányzik a .ci/${f}"; missing=1; }
  done
  [ -f "$CONVENTIONS" ] || { warn "HIBA: nincs ${CONVENTIONS} a projekt gyökerében."; missing=1; }
  SCRIPT_DIR="$(resolve_scripts_dir)" || SCRIPT_DIR=""
  if [ -z "$SCRIPT_DIR" ]; then
    warn 'HIBA: a platform scripts-mappa nem található (.claude/scripts, .cursor/scripts,'
    warn '      .agents/scripts, .codex/scripts, .github/scripts). Felülbírálás: AS_SCRIPTS_DIR'
    missing=1
  else
    for f in run-tests.py sonar-gate.py report-gate-check.py validate-gate-check.py \
             notify.py cycle-status.py lang_keys.py; do
      [ -f "${SCRIPT_DIR}/${f}" ] || { warn "HIBA: hiányzó script: ${SCRIPT_DIR}/${f}"; missing=1; }
    done
  fi
  if [ "$missing" -ne 0 ]; then
    warn '      A pipeline telepítse a keretet a hívás ELŐTT:'
    warn '        bash .alespec/install.sh --platform <p> ... --path . --force \'
    warn '             --sdd-mode centralized --ci-agent <ágens>      (L15-D16)'
    exit 2
  fi
  log "  ✓ .ci/ · ${CONVENTIONS} · scripts-mappa: ${SCRIPT_DIR#"${PROJECT_ROOT}"/}"
}

resolve_cycle() {
  step 'A ciklus'
  if [ -z "$CYCLE" ]; then
    CYCLE="$(AS_HEAD_REF="$HEAD_REF" bash "${CI_DIR}/ci-run-skill.sh" --resolve-cycle)" || exit 2
    log "  ✓ a PR diffjéből feloldva (L15-D1): ${CYCLE}"
  else
    CYCLE="${CYCLE%/}"
    log "  · megadva: ${CYCLE}"
  fi
  [ -d "$CYCLE" ] || { warn "HIBA: nincs ilyen ciklusmappa: ${CYCLE}"; exit 2; }
}

require_env() {
  local name="$1" why="$2"
  if [ -z "${!name:-}" ]; then
    warn "  ✗ hiányzik a(z) ${name} környezeti változó — ${why}"
    return 1
  fi
  log "  ✓ ${name} beállítva"
}

# ── CE-PRE — előfeltételek a DRÁGA lépés (az ágens-futás) ELŐTT (G7) ──────────
ce_pre() {
  step 'CE-PRE — előfeltételek (a drága lépés előtt)'
  local bad=0 v

  # A mezők: ha egy kézzel szerkesztett conventions.md ellentmond a központosított
  # útnak, azt itt kell megfogni, nem egy lefutott review után.
  v="$(rm_field "PR submission" | tr '[:upper:]' '[:lower:]')"
  if [ "$v" != "yes" ]; then
    warn "  ✗ a conventions.md \`PR submission\` mezője '${v:-üres}', nem \`yes\` — a PR-es kör nem ide való."
    bad=1
  fi
  v="$(rm_field "Failure handling" | tr '[:upper:]' '[:lower:]')"
  case "$v" in
    *auto-fix-loop*)
      # L15-D12: az érték LÁTSZIK, de választva HANGOSAN elszáll.
      warn '  ✗ `Failure handling: auto-fix-loop` — NOT YET IMPLEMENTED (L15-D12).'
      warn '    A CI-oldali javító hurok egy későbbi kör tárgya; válaszd a `notify` ágat.'
      bad=1 ;;
    notify|"") log "  ✓ Failure handling: ${v:-notify (alap)}" ;;
    *) warn "  ✗ ismeretlen \`Failure handling\` érték: '${v}' (notify)"; bad=1 ;;
  esac

  if [ "$LOCAL" -eq 1 ]; then
    [ -z "${AS_PROVIDER:-}" ] && command -v gh >/dev/null 2>&1 && export AS_PROVIDER=github
    if [ "${AS_PROVIDER:-}" = "github" ] && [ -z "${GH_TOKEN:-${GITHUB_TOKEN:-}}" ] \
        && command -v gh >/dev/null 2>&1; then
      local t; t="$(gh auth token 2>/dev/null)" || t=""
      if [ -n "$t" ]; then
        export GH_TOKEN="$t"
        log '  · lokális mód: a GH_TOKEN a helyi `gh` bejelentkezésből (gh auth token)'
      else
        warn '  ✗ lokális mód: a `gh auth token` nem adott tokent — futtasd: gh auth login'
      fi
    fi
  fi
  PROVIDER="$(detect_provider)" || PROVIDER=""
  case "$PROVIDER" in
    github)
      command -v gh >/dev/null 2>&1 || { warn '  ✗ a `gh` CLI nem található a futtatón.'; bad=1; }
      if [ -z "${GH_TOKEN:-${GITHUB_TOKEN:-}}" ]; then
        warn '  ✗ hiányzik a GH_TOKEN (vagy GITHUB_TOKEN) — CE7 pipa · CE8 merge'; bad=1
      else
        export GH_TOKEN="${GH_TOKEN:-${GITHUB_TOKEN:-}}"
        log '  ✓ GH_TOKEN beállítva'
      fi ;;
    azure)
      warn '  ⚠ Azure DevOps: UNDER DEVELOPMENT (L15-D11) — a CE8 beolvasztás itt nem készült el.'
      require_env SYSTEM_ACCESSTOKEN 'CE6 push · CE7 PR Status' || bad=1
      require_env AS_PR_ID 'Azure-on KÖTELEZŐ: a PR Status API {id}-vel címez (CE-ID)' || bad=1 ;;
    *)
      warn '  ✗ a szolgáltató nem deríthető ki — AS_PROVIDER=github|azure'; bad=1 ;;
  esac

  # Az ágens kulcsa — a CLI olvassa, nekünk csak a MEGLÉTE a dolgunk.
  local agent; agent="$(bash "${CI_DIR}/ci-run-skill.sh" --agent 2>/dev/null)" || agent=""
  case "$agent" in
    claude-code)
      if [ -n "${ANTHROPIC_API_KEY:-}" ] || [ -n "${CLAUDE_CODE_OAUTH_TOKEN:-}" ]; then
        log '  ✓ az ágens kulcsa beállítva (claude-code)'
      elif [ "$LOCAL" -eq 1 ]; then
        # A `claude auth status` JSON-t ír; a `loggedIn` mező a helyi bejelentkezés ténye.
        if command -v claude >/dev/null 2>&1 \
            && claude auth status --json 2>/dev/null | grep -Eq '"loggedIn"[[:space:]]*:[[:space:]]*true'; then
          log '  ✓ lokális mód: a claude-code a helyi bejelentkezéssel fut (claude auth status)'
        else
          warn '  ✗ lokális mód: a `claude` nincs bejelentkezve (claude auth status) — futtasd: claude auth login'; bad=1
        fi
      else
        warn '  ✗ hiányzik az ANTHROPIC_API_KEY (vagy CLAUDE_CODE_OAUTH_TOKEN) — CE3 kódreview'
        warn '    (a fejlesztő gépén a --local a helyi `claude` bejelentkezést fogadja el)'; bad=1
      fi ;;
    cursor) require_env CURSOR_API_KEY 'CE3 kódreview (a cursor-agent enélkül is exit 0-val lép ki!)' || bad=1 ;;
    copilot|command) log "  · CI-ágens: ${agent} — a hitelesítését a selftest nem látja (a projekt dolga)" ;;
    "") warn '  ✗ a .ci/ci-run-skill.sh nem ad bedrótozott ágenst (lásd: .ci/ci-run-skill.sh --selftest)'; bad=1 ;;
    *) log "  · CI-ágens: ${agent}" ;;
  esac

  # Sonar (CE5/b): ha a projekt kéri, a kör NEM hagyhatja ki némán (L15-D10 elve).
  SONAR_ON=0
  if has_section "$(lang_sec cv_sonar)"; then
    SONAR_ON=1
    require_env AS_SONAR_SCAN_CMD 'a Sonar-elemzés parancsa a CE5/b-hez (a pipeline adja; a merge UTÁNI állapotot kell elemezni)' || bad=1
    require_env SONAR_TOKEN 'a sonar-gate.py a Quality Gate-et az API-ból kérdezi' || bad=1
  else
    log '  · nincs Sonar-szekció a conventions.md-ben — a CE5/b kimarad'
  fi

  # Értesítés: ha épp ennek a titka hiányzik, nincs mivel szólni — ezért itt,
  # hangosan (a néma átlépés a legrosszabb: a fejlesztő azt hinné, értesülne).
  if ! "$PYTHON_BIN" "${SCRIPT_DIR}/notify.py" --conventions "$CONVENTIONS" --dry-run \
        --phase review --cycle "$CYCLE" >/dev/null; then
    warn '  ✗ az értesítés konfigurációja hibás (lásd fent) — CE-FAIL'; bad=1
  else
    log "  ✓ értesítés: $(rm_field "Notification channel" || true)"
  fi

  # A push-jog — írás nélküli próba.
  if git push --dry-run -q origin "HEAD:refs/heads/${HEAD_REF}" >/dev/null 2>&1; then
    log "  ✓ push-jog az origin/${HEAD_REF} ágra (dry-run)"
  else
    warn "  ✗ a push-próba az origin/${HEAD_REF} ágra bukott — GitHub: \`contents: write\` +"
    warn '    `persist-credentials: true` · Azure: Build Service „Contribute" + `persistCredentials`'
    bad=1
  fi

  if [ "$bad" -ne 0 ]; then
    warn ''
    warn 'CE-PRE: hiányzó előfeltétel — az ágens el sem indult (exit 2).'
    # Itt a CE-FAIL NEM fut: nincs bizonyíték, és a pipa-/értesítés-út maga lehet
    # a hiányzó darab. A pipeline always() ága teszi ki a piros pipát.
    exit 2
  fi
}

# ── CE9 — idempotencia ───────────────────────────────────────────────────────
# Kimenet (stdout): `run` (teljes kör) · `merge` (egyenesen a CE8-ra) · `failed`.
# A naplósorok ezért a stderr-re mennek.
ce9_state() {
  local head state author
  head="$(remote_head)"
  state="$(bash "${CI_DIR}/ci-status.sh" --query --sha "$head" 2>/dev/null)" || state="none"
  case "$state" in
    success)
      log "  ✓ a zöld pipa már kint van a head SHA-n (${head:0:12}) — CE3–CE7 átugorva (CE9)" >&2
      printf 'merge' ;;
    failure)
      author="$(git log -1 --format=%an "$head" 2>/dev/null || true)"
      if [ "$author" = "$CI_GIT_NAME" ]; then
        # A head a CI SAJÁT bizonyíték-commitja, és már bukottként értékelt:
        # nincs új kód, amit újra kellene mérni. Ez töri meg a push → újrafutás
        # hurkot ott, ahol a push a validációt újraindítja (Azure, L15-D6).
        log "  ✗ a head (${head:0:12}) a CI bizonyíték-commitja, és már BUKOTT — új push kell (CE9)" >&2
        printf 'failed'
      else
        printf 'run'
      fi ;;
    *) printf 'run' ;;
  esac
}

# ── CE3 — KÓDREVIEW + írás-hatókör kapu (L15-D15 / L15-D22) ───────────────────
ce3_review() {
  PHASE="review"
  step 'CE3 — kódreview (formális biztonsági kapu, L15-D22)'
  local pre_head before after rc=0
  pre_head="$(git rev-parse HEAD)"
  before="$(git status --porcelain=v1 --untracked-files=all | cut -c4- | sort -u)"

  if command -v timeout >/dev/null 2>&1; then
    timeout "$REVIEW_TIMEOUT" bash "${CI_DIR}/ci-run-skill.sh" as-review "$CYCLE" || rc=$?
  else
    warn "  ⚠ a \`timeout\` parancs nem elérhető — a CE3 időkorlát nélkül fut (a pipeline timeoutja marad)"
    bash "${CI_DIR}/ci-run-skill.sh" as-review "$CYCLE" || rc=$?
  fi

  # CE3-SCOPE — pillanatkép-összevetés, NEM abszolút allowlist: a CE2 telepítése
  # maga is módosít fájlokat, tehát csak az ÚJONNAN megjelent útvonal számít —
  # a munkafában ÉS az ágens esetleges saját commitjaiban.
  after="$(git status --porcelain=v1 --untracked-files=all | cut -c4- | sort -u)"
  local changed stray=""
  changed="$( { comm -13 <(printf '%s\n' "$before") <(printf '%s\n' "$after");
                git diff --name-only "$pre_head" HEAD 2>/dev/null; } | sed '/^$/d' | sort -u)"
  local p
  while IFS= read -r p; do
    [ -n "$p" ] || continue
    case "$p" in
      "${CYCLE}/test-report/ci-code-review.md"|"${CYCLE}/cycle-status.md"|"${CYCLE}/review-questions.md") ;;
      *) stray="${stray}${p}"$'\n' ;;
    esac
  done <<< "$changed"

  if [ -n "$stray" ]; then
    warn '  ✗ CE3-SCOPE: az ágens a megengedett halmazon KÍVÜL írt:'
    printf '%s' "$stray" | sed 's/^/      /' >&2
    # A kósza módosítás NEM utazhat a PR-re: az ágens saját commitjait visszavesszük
    # (a munkafában maradnak, a job végén elvesznek), és csak a kör-termékek mennek.
    git reset -q --soft "$pre_head" 2>/dev/null || true
    git reset -q 2>/dev/null || true
    {
      printf '\n## CE3-SCOPE — írás a megengedett halmazon kívül (%s)\n\n' "$(date -u +%Y-%m-%dT%H:%MZ)"
      printf 'A CI-ben futó review-ágens a `ci-code-review.md` · `cycle-status.md` · `review-questions.md`\n'
      printf 'halmazon kívül is írt. A módosítások NEM kerültek a PR-re; a döntés emberi:\n\n'
      printf '%s' "$stray" | sed 's/^/- [ ] `/; s/$/`/'
    } >> "${CYCLE}/review-questions.md"
    ce_fail 2 "CE3-SCOPE: az ágens a megengedett halmazon kívül írt ($(printf '%s' "$stray" | grep -c .) útvonal)"
  fi

  case "$rc" in
    0) log '  ✓ a review kapui zöldek' ;;
    1) ce_fail 1 'a kódreview bukott (nyitott Must Fix vagy befejezetlen review — ci-code-review.md)' ;;
    124) ce_fail 1 "a kódreview túllépte az időkorlátot (${REVIEW_TIMEOUT}s, AS_REVIEW_TIMEOUT)" ;;
    2) ce_fail 2 'a kódreview emberi döntést kér (review-questions.md) vagy hiányzó előfeltételt jelzett' ;;
    *) ce_fail 2 "a kódreview váratlan kilépő kóddal állt meg (${rc})" ;;
  esac
}

# ── CE4 — a fő branch behozása a ciklus ágába ────────────────────────────────
ce4_merge_base() {
  PHASE="post-merge"
  step "CE4 — egyesítés: origin/${BASE} → ${HEAD_REF}"
  git fetch -q origin "$BASE" 2>/dev/null || ce_fail 2 "az origin/${BASE} nem hozható le"
  local behind; behind="$(git rev-list --count "HEAD..origin/${BASE}" 2>/dev/null || echo 0)"
  if [ "$behind" = "0" ]; then
    MERGED_NEW=0
    log "  · a fő branch már be van hozva (HEAD..origin/${BASE} üres) — üres menet (CE9)"
    return 0
  fi
  local out
  if out="$(ci_git merge -q --no-edit -m "$(cycle_prefix): ci — origin/${BASE} behozása (CE4)" \
       "origin/${BASE}" 2>&1)"; then
    MERGED_NEW=1
    log "  ✓ ${behind} commit behozva az origin/${BASE}-ből → $(git rev-parse --short HEAD)"
    return 0
  fi
  local conflicts; conflicts="$(git diff --name-only --diff-filter=U 2>/dev/null)"
  git merge --abort 2>/dev/null || true
  if [ -z "$conflicts" ]; then
    # Nem ütközés: a git el sem kezdte az egyesítést — tipikusan a CE2 telepítése
    # által módosított, de commitolt eszköz-fájlt írná felül a behozott változás.
    printf '%s\n' "$out" >&2
    ce_fail 2 "az origin/${BASE} behozása nem indult el (a munkafa módosított fájlja útban van — lásd fent)"
  fi
  # A keret szabálya változatlan: ütközést NEM oldunk fel — kérdés + exit 2.
  {
    printf '\n## CE4 — merge-ütközés az origin/%s behozásakor (%s)\n\n' "$BASE" "$(date -u +%Y-%m-%dT%H:%MZ)"
    printf 'A CI nem old fel ütközést (CE10). Hozd be a fő branch-et a saját gépeden, és push-olj:\n\n'
    printf '%s\n' "$conflicts" | sed '/^$/d; s/^/- [ ] `/; s/$/`/'
  } >> "${CYCLE}/merge-questions.md"
  ce_fail 2 "merge-ütközés az origin/${BASE} behozásakor ($(printf '%s\n' "$conflicts" | grep -c .) fájl)"
}

# ── CE4/b — VERZIÓ-LÉPTETÉS a VP2 ELŐTT (L16-D7, L16-D22, L16-D25) ─────────────
# Egyetlen `version-bump.py` hívás: a FŐ BRANCH `VERSION`-jéből számol (az
# újrafuttatás sosem léptet kétszer), lefuttatja a `Verzió-szinkron parancs`-ot,
# és bukásnál maga állítja vissza a léptetést. A CE11 duplikáció így nem bővül.
ce4b_version_bump() {
  PHASE="post-merge"
  step 'CE4/b — verzió-léptetés (version-bump.py)'
  local out rc=0
  out="$("$PYTHON_BIN" "${SCRIPT_DIR}/version-bump.py" "$CYCLE" --base "origin/${BASE}" \
         --conventions "$CONVENTIONS" 2>&1)" || rc=$?
  printf '%s\n' "$out" | awk -F'\t' '$1 != "CHANGED"' | sed 's/^/  /'
  case "$rc" in
    0) ;;
    1) ce_fail 1 'a Verzió-szinkron parancs bukott — a léptetés visszaállítva, a VP2 és a merge nem fut (L16-D22)' ;;
    *) ce_fail 2 "a version-bump.py exit ${rc} — nincs VERSION a fő branch-en, vagy nem semver (L16-D24)" ;;
  esac
  VERSION_PATHS=()
  local p
  while IFS= read -r p; do
    [ -n "$p" ] && VERSION_PATHS+=("$p")
  done < <(printf '%s\n' "$out" | awk -F'\t' '$1 == "CHANGED" { print $2 }')
}

# A `run-tests.py --dry-run` kimenetéből: `<kategória>\t<gyors|nehez>` soronként.
split_categories() {
  "$PYTHON_BIN" -c '
import re, sys
for line in sys.stdin:
    m = re.match(r"^(.+?) \[([^\]]*)\] @ ", line)
    if m:
        t = m.group(2).strip().lower()
        print(m.group(1) + "\t" + ("nehez" if t.startswith("neh") else "gyors"))
'
}

# ── CE5 — MERGE UTÁNI TESZTEK: gyors → Sonar → nehéz → riport-kapu (L15-D20) ──
ce5_post_merge() {
  PHASE="post-merge"
  step 'CE5 — merge utáni tesztek (VP2)'
  local rd="${CYCLE}/test-report/post-merge"
  local pm skip
  pm="$(rm_field "Post-merge tests" | tr '[:upper:]' '[:lower:]')"
  skip="$(rm_field "Skip post-merge tests if master unchanged" | tr '[:upper:]' '[:lower:]')"
  if [ "$pm" = "no" ]; then
    log '  · `Post-merge tests: no` — a VP2 kör ki van kapcsolva (kimondott döntés)'
    return 0
  fi
  if [ "$pm" != "yes" ]; then
    ce_fail 2 "a \`Post-merge tests\` mező értéke '${pm:-üres}' — yes | no kell (conventions.md)"
  fi
  if [ "$skip" = "yes" ] && [ "$MERGED_NEW" -eq 0 ]; then
    mkdir -p "$rd"
    printf 'VP2 kihagyva: a fő branch nem ment előre a ciklus ága óta (`git log HEAD..origin/%s` üres), `Skip post-merge tests if master unchanged: yes`. origin/%s = %s (%s)\n' \
      "$BASE" "$BASE" "$(git rev-parse "origin/${BASE}")" "$(date -u +%Y-%m-%dT%H:%MZ)" > "${rd}/skipped.md"
    log "  · VP2 kihagyva (RM11) — ${rd}/skipped.md"
    return 0
  fi

  # A tábla forrása: teljes flow-ban a plan gépi táblája, quick-flow ciklusban a
  # `conventions.md` projekt-szintű táblája, a `spec-plan.md` kiválasztásával (QF23).
  local src=()
  if [ -f "${CYCLE}/plan.md" ]; then
    src=("${CYCLE}/plan.md")
  elif [ -f "${CYCLE}/spec-plan.md" ]; then
    local cats
    cats="$(sed -n 's/^.*\*\*Post-merge test categories:\*\*[[:space:]]*//p' "${CYCLE}/spec-plan.md" | head -1 | tr -d '`')"
    case "$(printf '%s' "$cats" | tr '[:upper:]' '[:lower:]')" in
      "")
        ce_fail 2 'quick-flow ciklus: a spec-plan.md `**Post-merge test categories:**` mezője hiányzik (QF23)' ;;
      nincs*|none*)
        mkdir -p "$rd"
        printf 'VP2 kihagyva: a spec-plan.md kimondta, hogy nincs merge utáni teszt — „%s" (%s)\n' \
          "$cats" "$(date -u +%Y-%m-%dT%H:%MZ)" > "${rd}/skipped.md"
        log "  · VP2 kihagyva (QF23: „${cats}\") — ${rd}/skipped.md"
        return 0 ;;
    esac
    src=(--table-source conventions --conventions "$CONVENTIONS")
    local c
    for c in $(printf '%s' "$cats" | tr ',' ' '); do src+=(--only "$c"); done
  else
    ce_fail 2 "a ciklusban nincs plan.md és spec-plan.md sem — nincs mit futtatni"
  fi

  # A felosztás a futtató SAJÁT dry-run kimenetéből — így a „nincs mit futtatni"
  # (PH1) és a tábla-hiba (exit 2/3/4) még a drága rész előtt kiderül.
  local plan_out rc=0
  plan_out="$("$PYTHON_BIN" "${SCRIPT_DIR}/run-tests.py" "${src[@]}" --round-dir "$rd" \
               --phase post-merge --conventions "$CONVENTIONS" --dry-run 2>&1)" || rc=$?
  if [ "$rc" -ne 0 ]; then
    printf '%s\n' "$plan_out" >&2
    ce_fail 2 "a gépi futtatási tábla hibás (run-tests.py --dry-run exit ${rc}) — a 03 hiánya, nem kód-bug"
  fi
  local split fast=() heavy=() cat typ
  split="$(printf '%s\n' "$plan_out" | split_categories)"
  if [ -z "$split" ]; then
    printf '%s\n' "$plan_out"
    {
      printf '\n## CE5 — nincs `post-merge` kategória (%s)\n\n' "$(date -u +%Y-%m-%dT%H:%MZ)"
      printf 'A `Post-merge tests: yes`, de a tábla egyetlen sora sem fut a `post-merge` fázisban.\n'
      printf 'Ez terv-hiány, nem „nincs teendő" (PH1): mely kategóriák tartoznak a merge utáni körbe?\n'
    } >> "${CYCLE}/merge-questions.md"
    ce_fail 2 'terv-hiány: a gépi tábla egyetlen kategóriája sem fut a post-merge fázisban (PH1)'
  fi
  while IFS=$'\t' read -r cat typ; do
    [ -n "$cat" ] || continue
    if [ "$typ" = "nehez" ]; then heavy+=(--only "$cat"); else fast+=(--only "$cat"); fi
  done <<< "$split"
  # quick-flow: a `--only`-k a --table-source után jönnek; a plan-ágon a src egy elem
  local base_src=("${src[@]}")
  if [ "${#src[@]}" -gt 1 ]; then base_src=(--table-source conventions --conventions "$CONVENTIONS"); fi

  local appended=0
  run_pass() {
    local label="$1"; shift
    local extra=()
    [ "$appended" -eq 1 ] && extra=(--append)
    log "  · CE5 — ${label}"
    local r=0
    "$PYTHON_BIN" "${SCRIPT_DIR}/run-tests.py" "${base_src[@]}" "$@" --round-dir "$rd" \
      --phase post-merge --conventions "$CONVENTIONS" ${extra[@]+"${extra[@]}"} || r=$?
    appended=1
    case "$r" in
      0) ;;
      1) ce_fail 1 "a merge utáni tesztek bukottak (${label}) — ${rd}/results.json" ;;
      *) ce_fail 2 "a teszt-futtató exit ${r}-vel állt meg (${label}) — tábla-/környezet-hiba" ;;
    esac
  }

  if [ "${#fast[@]}" -gt 0 ]; then run_pass 'gyors tesztek (CE5/a)' "${fast[@]}"; fi

  if [ "$SONAR_ON" -eq 1 ]; then
    log '  · CE5/b — Sonar-elemzés (AS_SONAR_SCAN_CMD), a merge UTÁNI állapoton'
    local sr=0
    bash -c "$AS_SONAR_SCAN_CMD" || sr=$?
    [ "$sr" -eq 0 ] || ce_fail 1 "a Sonar-elemzés nem futott le (AS_SONAR_SCAN_CMD exit ${sr})"
    mkdir -p "$rd"
    "$PYTHON_BIN" "${SCRIPT_DIR}/sonar-gate.py" --conventions "$CONVENTIONS" \
      --out "${rd}/sonar-report.md" || sr=$?
    case "$sr" in
      0) ;;
      1) ce_fail 1 'Sonar Quality Gate FAIL — blokkoló finding (sonar-report.md)' ;;
      3) ce_fail 1 'Sonar Quality Gate FAIL — küszöb (QG1, sonar-report.md)' ;;
      *) ce_fail 2 "a sonar-gate.py használati hibával állt meg (exit ${sr})" ;;
    esac
  fi

  if [ "${#heavy[@]}" -gt 0 ]; then run_pass 'nehéz tesztek (CE5/c)' "${heavy[@]}"; fi

  log '  · CE5/d — riport-kapu'
  local gr=0
  "$PYTHON_BIN" "${SCRIPT_DIR}/report-gate-check.py" "$CONVENTIONS" "$CYCLE" \
    --report-subdir test-report/post-merge || gr=$?
  case "$gr" in
    0) ;;
    1) ce_fail 1 'a post-merge riport-kapu bukott (report-gate-check.py)' ;;
    *) ce_fail 2 "a report-gate-check.py exit ${gr} — a conventions.md riport-táblája hiányos" ;;
  esac

  log '  ✓ a merge utáni kör zöld'
}

# ── CE8 — beolvaszthatóság + merge: a SZOLGÁLTATÓ dönt (L15-D3) ───────────────
ce8_merge() {
  PHASE="merge"
  step 'CE8 — beolvaszthatóság + merge'
  if [ "$PROVIDER" != "github" ]; then
    log "  · ${PROVIDER}: a CE8 beolvasztás UNDER DEVELOPMENT (L15-D11) — a pipa kint van,"
    log '    a PR beolvasztása kézi (vagy a szolgáltató saját policy-je szerint).'
    exit 2
  fi
  local pr="${AS_PR_ID:-}"
  if [ -z "$pr" ]; then
    # CE-ID: a base-ref átadásával — eltérő cél-ágakra ugyanarról a head-ágról két
    # nyitott PR is lehet, a base nélküli lekérdezés ott kétértelmű.
    pr="$(gh pr list --head "$HEAD_REF" --base "$BASE" --state all --json number,state \
           --jq 'sort_by(if .state=="OPEN" then 0 else 1 end) | .[0].number // empty' 2>/dev/null)" || pr=""
    if [ -z "$pr" ]; then
      warn "HIBA: nincs PR a(z) ${HEAD_REF} → ${BASE} irányra (AS_PR_ID sincs)."
      exit 2
    fi
  fi

  local mtype flag
  mtype="$(merge_type)"
  case "$mtype" in
    squash) flag=--squash ;;
    "merge commit"|merge) flag=--merge ;;
    rebase) flag=--rebase ;;
    *) warn "HIBA: a conventions.md Merge stratégia → Merge típusa értéke '${mtype:-üres}' (squash | merge commit | rebase)."
       exit 2 ;;
  esac

  local waited=0 info state mss draft
  while :; do
    info="$(gh pr view "$pr" --json state,mergeStateStatus,isDraft \
             --jq '"\(.state) \(.mergeStateStatus) \(.isDraft)"' 2>/dev/null)" || {
      warn "HIBA: a PR #${pr} állapota nem kérdezhető le."; exit 1; }
    read -r state mss draft <<< "$info"
    case "$state" in
      MERGED) log "  ✓ a PR #${pr} már be van olvasztva — exit 0"; exit 0 ;;
      CLOSED) warn "  · a PR #${pr} le van zárva (beolvasztás nélkül) — exit 2"; exit 2 ;;
    esac
    if [ "$draft" = "true" ]; then
      log "  · a PR #${pr} DRAFT — minden gépi kapu zöld, a beolvasztás a „ready for review\" után jöhet (exit 0)"
      exit 0
    fi
    case "$mss" in
      CLEAN|HAS_HOOKS|UNSTABLE) break ;;
      DIRTY)  warn "  · a PR #${pr} ütközik a(z) ${BASE} ággal — emberi döntés (exit 2)"; exit 2 ;;
      BEHIND) warn "  · a(z) ${BASE} közben előrement — a kört újra kell futtatni (exit 2)"; exit 2 ;;
    esac
    # BLOCKED / UNKNOWN: a szolgáltató a friss pipát még nem látja, VAGY emberi
    # jóváhagyás kell. Rövid türelmi idő, aztán a „jóváhagyásra vár" ág.
    if [ "$waited" -ge "$MERGE_WAIT" ]; then
      log "  · a PR #${pr} nem beolvasztható most (${mss}) — minden gépi kapu zöld, JÓVÁHAGYÁSRA VÁR."
      log '    A jóváhagyás utáni futás a CE9 szerint egyenesen ide ugrik. (exit 0)'
      exit 0
    fi
    sleep 5; waited=$((waited + 5))
  done

  # --match-head-commit: csak AZT a commitot olvasszuk be, amire a pipa készült —
  # ha közben új push érkezett, a szolgáltató elutasítja, és az új futás dönt.
  local head; head="$(remote_head)"
  if gh pr merge "$pr" "$flag" --match-head-commit "$head"; then
    log "  ✓ a PR #${pr} beolvasztva (${mtype}) — exit 0"
    exit 0
  fi
  warn "  ✗ a PR #${pr} beolvasztása nem sikerült — exit 1"
  exit 1
}

main() {
  while [ $# -gt 0 ]; do
    case "$1" in
      --cycle)   CYCLE="${2:-}"; shift ;;
      --dry-run) DRY_RUN=1 ;;
      --local)   LOCAL=1 ;;
      -h|--help) usage; exit 2 ;;
      *) warn "HIBA: ismeretlen argumentum: $1"; usage; exit 2 ;;
    esac
    shift
  done

  cd "$PROJECT_ROOT" || { warn "HIBA: a projekt gyökere nem elérhető: ${PROJECT_ROOT}"; exit 2; }
  log "ci-run-review-merge.sh — ${PROJECT_ROOT}$([ "$LOCAL" -eq 1 ] && printf ' (lokális mód)')"

  ce1_workspace
  ce2_install
  BASE="${AS_BASE_REF:-}"
  BASE="${BASE#refs/heads/}"
  if [ -z "$BASE" ]; then
    BASE="$(git symbolic-ref --quiet --short refs/remotes/origin/HEAD 2>/dev/null || true)"
    BASE="${BASE#origin/}"
    BASE="${BASE:-main}"
  fi
  resolve_cycle
  ce_pre

  if [ "$DRY_RUN" -eq 1 ]; then
    step 'DRY-RUN — a terv'
    log "  ciklus: ${CYCLE} · forrás-ág: ${HEAD_REF} · cél-ág: ${BASE} · szolgáltató: ${PROVIDER}"
    log '  CE9 → CE3 as-review → CE4 merge origin/'"${BASE}"' → CE4/b verzió-léptetés → CE5 gyors → Sonar → nehéz → riport-kapu'
    log '      → CE6 bizonyíték push → CE7 pipa → CE8 merge'
    log '  ✓ minden előfeltétel megvan — exit 0'
    exit 0
  fi

  step 'CE9 — idempotencia'
  case "$(ce9_state)" in
    merge)  ce8_merge ;;
    failed) exit 1 ;;
  esac

  ce3_review
  ce4_merge_base
  ce4b_version_bump
  ce5_post_merge

  PHASE="post-merge"
  step 'CE6 — bizonyíték: commit + push'
  "$PYTHON_BIN" "${SCRIPT_DIR}/cycle-status.py" "$CYCLE" --write >/dev/null 2>&1 || true
  if ! push_evidence 'review + merge utáni tesztek (zöld)'; then
    local head; head="$(remote_head)"
    if [ "$head" != "$START_SHA" ]; then
      warn "  ⚠ a forrás-ág közben továbblépett (${head:0:12}) — az új commitra az új futás ad pipát. exit 1"
      exit 1
    fi
    ce_fail 1 'a bizonyíték push-olása nem sikerült'
  fi

  step 'CE7 — pipa'
  bash "${CI_DIR}/ci-status.sh" success --sha "$(git rev-parse HEAD)" || \
    ce_fail 1 'a zöld pipa kiírása nem sikerült (ci-status.sh)'

  ce8_merge
}

main "$@"
