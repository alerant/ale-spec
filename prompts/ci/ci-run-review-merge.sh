#!/usr/bin/env bash
# ci-run-review-merge.sh — a PR körének EGYETLEN belépője.
#
#   .ci/ci-run-review-merge.sh [--cycle <út>] [--dry-run] [--local]
#
#     exit 0 = zöld   (beolvasztva, VAGY minden gépi kapu zöld és emberi jóváhagyásra vár)
#     exit 1 = bukás  (a validálás bukott: elfogyott a három javítási kísérlet, vagy a
#                      forkos PR-en javítás nélkül bukott — bizonyíték a lemezen)
#     exit 2 = emberi döntés kell (nem javítható eset: merge-ütközés, tábla- vagy
#              környezet-hiba, szerződés-gyengítés, terv- vagy spec-hiba, nyitott
#              *-questions.md, visszatérő hiba, másik ciklus bukása; a generált
#              dokumentáció kapuja; hiányzó előfeltétel)
#
# A SZERZŐDÉS EGY MONDATBAN (CE-C): a PR-ből kiindulva végigviszi a ciklusvéget —
# a fő branch behozása, a validálás (ugyanaz a skill, mint a fejlesztő gépén, a
# `test-report/pr-validate/` mappába, javító hurokkal), bizonyíték, pipa,
# beolvasztás —, és bárhol megállva ÉRTESÍT, NYOMOT HAGY, ÉS MEGÁLL.
#
# A `ci-run-skill.sh` testvére: az EGY skillt futtat, ez a PR körét vezényli. Az
# SDD a PR beolvasztásáig tart: ami utána jön — dev deploy, dev-teszt, kiadás —,
# az a projekt CI/CD-jéé, a kereten kívül.
#
# ── A LÉPÉS-KÓDOK ────────────────────────────────────────────────────────────
#   kód      lépés                                                 a `09b` lépése
#   CE1      munkaterület — a pipeline checkoutjának átvétele      előkészítés
#            (forrás-ág, teljes history)
#   CE2      telepítés — A PIPELINE VÉGZI; itt csak ellenőrzés     előkészítés
#   CE-PRE   előfeltételek a drága lépés előtt: env varok (a        előkészítés
#            NEVÜK, sosem az értékük), push-próba, értesítés-próba,
#            a statikus ellenőrzések listája, a próba-telepítés hookja
#            (`.alespec-hooks/sandbox.sh`: kitöltve / váz; a váz a
#            `homokozó` / `helyi klaszter` mód mellett exit 2)
#   CE9      idempotencia: ha a zöld pipa már kint van a head       előkészítés
#            SHA-n → egyenesen a CE8-ra; a CI saját, már bukott
#            commitjára nem indul újra
#   CE4      a fő branch behozása a ciklus ágába (`git merge`, nem   1.
#            rebase: a rebase force pusht kérne); a `specs/roadmap.md`
#            ütközése gépi egyesítés (`roadmap-merge.py`); más
#            ütközés → exit 2
#   CE4/b    verzió-léptetés (`version-bump.py`), a validálás ELŐTT, 1.
#            hogy a kör azt mérje, ami landol
#   CE5      a validálás: a kihagyás döntése (`pr-round.py skip`),   2.
#            különben `ci-run-skill.sh as-validate --folder
#            pr-validate` (forkos PR-en `--no-fix`) időkorláttal, az
#            írás-hatókör kapuval; javítás után a generált
#            dokumentáció kapuja (`ds22-gate-check.py`). Telepítést
#            érintő ciklusnál a teljes kör a projekt hookjával próba-
#            telepít (`AS_CI_RUN=1`): 1 → a kör bukása (javító hurok),
#            4 → környezeti hiba (megállás, emberi döntés, exit 2),
#            3 → kimondott kimaradás, ismeretlen kód → exit 2
#   CE6      bizonyíték: commit + push a forrás-ágra `[skip ci]`-vel  2. (lezárás)
#   CE7      zöld PIPA a friss head SHA-ra (`.ci/ci-status.sh`)     3.
#   CE7/b    a roadmap lezárása (`✅`) + `cycle-status.md`: commit    3.
#            és push a forrás-ágra `[skip ci]`-vel, a zöld pipa az
#            ÚJ head SHA-ra is kikerül (a lezárás a PR része)
#   CE8      beolvaszthatóság + merge — a SZOLGÁLTATÓ mondja meg     3. + 4.
#   CE-FAIL  bármely megállás: a léptetés visszaállítása →          4. (bukás)
#            bizonyíték commit + push → piros pipa → PR-komment a
#            folytatással → értesítés → exit 1|2
#   CE-ID    a PR azonosítása: AS_PR_ID, különben a forrás- és a cél-ág párja
#   CE11     a vállalt duplikáció: a lépések SORRENDJE a `09b-merge` skillben is
#            le van írva (lent)
#   CE13     a CI-belépők helye: a projekt gyökerének `.ci/` mappája
#   CE14     titkok kizárólag env varból (lent)
#
# A PR-komment és az értesítés: megálláskor mindig (a hibaleírás „hogyan folytasd"
# részével, a kommentre és a leírásra mutatva), és zöld zárásnál is, ha a körben
# javítás történt — hány javítási kísérlet, mit javított, módosított-e tesztet, hol
# a bizonyíték. Javítás nélküli zöld futásról nem megy külön értesítés.
#
# ── AMIT NEM CSINÁL ──────────────────────────────────────────────────────────
#   nem klónoz és nem telepít · nem old fel merge-ütközést · nem dönt a branch
#   policy helyett · nem nyit PR-t · nem telepít és nem tesztel a merge után ·
#   a generált dokumentációt nem javítja (az ember vezérli, `08`) · forkból
#   nyitott PR-en nem javít, nem push-ol és nem olvaszt be.
#
# 🔴 A VÁLLALT DUPLIKÁCIÓ (CE11): ez a script a `09b-merge` skill négy lépésének
# SORRENDJÉT valósítja meg újra (a fő branch + léptetés · validálás · a
# beolvaszthatóság · beolvasztás vagy bukás-ág). Az egyes lépések ugyanazokat a
# scripteket és ugyanazt a validáló skillt hívják. Ha a `09b` lépései változnak,
# ezt is módosítani kell, és fordítva. Az `as-merge` skillt a CI NEM hívja: a
# keretezés determinisztikus, ágens csak a validáláshoz kell.
#
# ── KÖRNYEZETI VÁLTOZÓK ──────────────────────────────────────────────────────
#   AS_BASE_REF · AS_HEAD_REF · AS_HEAD_SHA  a PR cél-ága, forrás-ága, forrás-commitja
#   AS_PR_ID            a PR szolgáltató-oldali azonosítója (CE-ID) — Azure-on kötelező
#   AS_PR_FROM_FORK     true | false — forkból nyitott-e a PR (alapból a futtató
#                       környezetéből: GitHub esemény-fájl, Azure SYSTEM_PULLREQUEST_ISFORK)
#   AS_PROVIDER         github | azure (alapból a futtató környezetéből)
#   AS_SCRIPTS_DIR · AS_CONVENTIONS · AS_PYTHON   felülbírálások
#   AS_VALIDATE_TIMEOUT a teljes validálás időkorlátja másodpercben (alap: 10800 = 3 óra).
#                       Becslés: egy teljes kör ideje × 4 (az első kör + három javítási
#                       kísérlet), plusz tartalék. A pipeline job-időkorlátja ennél nagyobb.
#   AS_MERGE_WAIT       a CE8 türelmi ideje másodpercben (alap: 60)
#   AS_CI_GIT_NAME · AS_CI_GIT_EMAIL   a CI commitjainak szerzője
#   titkok (CE14): GH_TOKEN / SYSTEM_ACCESSTOKEN · az ágens kulcsa ·
#                  a `Notification secret (env var)` által megnevezett változó · SONAR_TOKEN
#   A statikus ellenőrzések (a Sonar-elemzés indítása is) a `conventions.md`
#   „Statikus és biztonsági ellenőrzések" listájából futnak, helyben és itt is —
#   a pipeline csak a környezetet adja (futtatókép, hálózat, titkok).
#
# ── LOKÁLIS MÓD (`--local`) ──────────────────────────────────────────────────
#   Ugyanaz a kör a fejlesztő gépéről, CI nélkül, a gép MEGLÉVŐ bejelentkezéseivel:
#   · GH_TOKEN nélkül a `gh auth token` adja (a helyi `gh` login); AS_PROVIDER alapból github
#   · claude-code ágensnél nem kell ANTHROPIC_API_KEY / CLAUDE_CODE_OAUTH_TOKEN: a
#     `claude auth status` igazolja a helyi bejelentkezést (más ágensnél marad a kulcs)
#   · AS_HEAD_REF / AS_BASE_REF / AS_HEAD_SHA nélkül: az aktuális ág, az origin alapága
#   · VÉDELEM: tiszta munkafa (követett fájlokban nincs módosítás), és a helyi ág
#     nem jár az origin előtt — a kör azt értékelje, ami a PR-en van
#   A kör egyébként AZONOS: validálás, push, pipa, BEOLVASZTÁS. Próbához: --local --dry-run.

# 🔴 TITKOK KIZÁRÓLAG ENV VARBÓL (CE14). Egyetlen hívás sem kap titkot
# parancssori argumentumként, és a hibaüzenetek a változó NEVÉT írják ki, soha az
# értékét — a job-log gyakran a szervezet bármely tagjának olvasható.

set -u

CI_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="${AS_PROJECT_ROOT:-$(cd "${CI_DIR}/.." && pwd)}"
CONVENTIONS="${AS_CONVENTIONS:-conventions.md}"
PYTHON_BIN="${AS_PYTHON:-python3}"
VALIDATE_TIMEOUT="${AS_VALIDATE_TIMEOUT:-10800}"
MERGE_WAIT="${AS_MERGE_WAIT:-60}"
CI_GIT_NAME="${AS_CI_GIT_NAME:-alespec CI}"
CI_GIT_EMAIL="${AS_CI_GIT_EMAIL:-alespec-ci@users.noreply.github.com}"
FOLDER="pr-validate"

DRY_RUN=0
LOCAL=0
FORK=0
CYCLE=""
HEAD_REF=""
BASE=""
PROVIDER=""
START_SHA=""
PRE_VALIDATE_SHA=""
VERSION_PATHS=()   # a CE4/b által léptetett fájlok — a CE6 bizonyíték-commitjába mennek
FIX_PATHS=()       # a validálás javító körének (az írás-hatókör kapun átment) változásai
SKIPPED=0
FIXES=0
SCRIPT_DIR=""
PHASE="pr-validate"
SCRATCH=""

log()  { printf '%s\n' "$*"; }
warn() { printf '%s\n' "$*" >&2; }
step() { printf '\n── %s\n' "$*"; }

usage() {
  cat <<'USAGE'
Használat:
  .ci/ci-run-review-merge.sh [--cycle <út>] [--dry-run] [--local]

  --cycle <út>   a ciklus mappája; alapból a PR diffjéből oldódik fel
  --dry-run      csak a CE1/CE2/CE-PRE ellenőrzések futnak, és kiírja a tervet
                 (a kihagyás döntésével együtt)
  --local        a fejlesztő gépén, CI nélkül: a helyi `gh` és `claude` bejelentkezés
                 kiváltja a GH_TOKEN-t és az ágens kulcsát (a kör egyébként azonos)

Kilépő kód: 0 = zöld (beolvasztva vagy jóváhagyásra vár) · 1 = bukás · 2 = emberi döntés kell
USAGE
}

# ── a `## Review and merge` szekció egy mezője (ANGOL literál) ───────────────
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
  # A `ci-run-skill.sh` dönti el (előbb a bedrótozott ágens platform-mappája: egy repóban
  # több platform telepítése is commitolva lehet); ha az nem fut, a régi sorrend.
  local d
  if d="$(bash "${CI_DIR}/ci-run-skill.sh" --scripts-dir 2>/dev/null)" && [ -n "$d" ]; then
    printf '%s' "$d"; return 0
  fi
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
# A commitba a ciklus kör-termékei, a léptetés fájljai és a validálás javító
# körének változásai kerülnek — ez utóbbiak csak az írás-hatókör kapu után
# (CE5). A munkafában lévő bármi más (a CE2 telepítésének nyoma, egy ágens
# mellékes módosítása) NEM utazhat a PR-re. A validáló skill saját lezáró
# commitja már a HEAD-ben van. A `[skip ci]` optimalizáció, nem teherhordó: a
# hurkot a CE9 töri meg.
# A projekt nyelvén írt szöveg a `lang-keys.json`-ból (a commit-üzenetek és a pipa leírása
# egy angol projekt repójába nem mehet magyarul). Hiányzó scripts-mappa vagy kulcs →
# a második argumentum (az alapértelmezett szöveg).
ui_text() {
  local key="$1" dflt="$2"; shift 2
  local out=""
  if [ -n "${SCRIPT_DIR:-}" ] && [ -f "${SCRIPT_DIR}/lang_keys.py" ]; then
    out="$("${PYTHON_BIN:-python3}" -c 'import sys
sys.path.insert(0, sys.argv[1])
import lang_keys as l
d = dict(a.split("=", 1) for a in sys.argv[3:])
print(l.ui(sys.argv[2]).format(**d))' "$SCRIPT_DIR" "$key" "$@" 2>/dev/null)" || out=""
  fi
  printf '%s' "${out:-$dflt}"
}

push_evidence() {
  local what="$1" paths=() p
  for p in "${CYCLE}/test-report" "${CYCLE}/cycle-status.md" \
           "${CYCLE}"/*-questions.md \
           ${VERSION_PATHS[@]+"${VERSION_PATHS[@]}"} ${FIX_PATHS[@]+"${FIX_PATHS[@]}"}; do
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
  if [ "$FORK" -eq 1 ]; then
    log '  · forkból nyitott PR: nincs push (a token csak olvas) — a bizonyítékot a pipeline'
    log '    töltse fel artefaktumként'
    return 0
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
    warn '  ⚠ az értesítés NEM ment ki (lásd fent) — a megállás ettől még megállás.'
}

# ── a PR azonosítása (CE-ID) ─────────────────────────────────────────────────
# A base-ref átadásával — eltérő cél-ágakra ugyanarról a head-ágról két nyitott
# PR is lehet, a base nélküli lekérdezés ott kétértelmű.
resolve_pr() {
  if [ -n "${AS_PR_ID:-}" ]; then printf '%s' "$AS_PR_ID"; return 0; fi
  [ "$PROVIDER" = "github" ] || return 1
  local pr
  pr="$(gh pr list --head "$HEAD_REF" --base "$BASE" --state all --json number,state \
         --jq 'sort_by(if .state=="OPEN" then 0 else 1 end) | .[0].number // empty' 2>/dev/null)" || pr=""
  [ -n "$pr" ] || return 1
  printf '%s' "$pr"
}

# ── a PR-komment: a kör összefoglalója, megálláskor a folytatás ───────────────
# A szöveget a `pr-round.py comment` írja a projekt nyelvén: a javítási kísérletek
# száma és a javított tételek, a módosított tesztfájlok, a bizonyíték mappái, és
# megálláskor a hibaleírás „hogyan folytasd" része szó szerint. Kimenet: a
# komment-fájl útvonala; a FIXES változó a javítási kísérletek száma.
pr_comment() {
  local body="${SCRATCH}/pr-comment.md" out cargs
  cargs=(comment "$CYCLE" --folder "$FOLDER" --since "${PRE_VALIDATE_SHA:-}" --out "$body")
  [ "$FORK" -eq 1 ] && cargs+=(--fork)
  [ -z "$PRE_VALIDATE_SHA" ] && [ "$SKIPPED" -eq 0 ] && cargs+=(--no-rounds)
  out="$("$PYTHON_BIN" "${SCRIPT_DIR}/pr-round.py" "${cargs[@]}" 2>&1)" || {
    warn "  ⚠ a PR-komment szövege nem készült el: ${out}"; return 1; }
  if [ "$FORK" -eq 1 ]; then
    log '  · forkból nyitott PR: a PR-komment nem megy ki (a token csak olvas) — a szövege:'
    sed 's/^/    | /' "$body"
    return 0
  fi
  case "$PROVIDER" in
    github)
      local pr; pr="$(resolve_pr)" || { warn '  ⚠ a PR nem azonosítható — a komment nem ment ki'; return 1; }
      if gh pr comment "$pr" --body-file "$body" >/dev/null 2>&1; then
        log "  ✓ PR-komment a #${pr} PR-en"
      else
        warn "  ⚠ a PR-komment kiírása nem sikerült (#${pr}) — a szövege:"
        sed 's/^/    | /' "$body" >&2
      fi ;;
    *)
      log "  · ${PROVIDER}: a PR-komment még nem készült el ezen a szolgáltatón — a szövege:"
      sed 's/^/    | /' "$body" ;;
  esac
}

# ── a fork felismerése: forkból nyitott PR-en a javító hurok nem indul ──────
detect_fork() {
  case "$(printf '%s' "${AS_PR_FROM_FORK:-}" | tr '[:upper:]' '[:lower:]')" in
    true|yes|1) FORK=1; return 0 ;;
    false|no|0) FORK=0; return 0 ;;
  esac
  case "$(printf '%s' "${SYSTEM_PULLREQUEST_ISFORK:-}" | tr '[:upper:]' '[:lower:]')" in
    true) FORK=1; return 0 ;;
  esac
  if [ -n "${GITHUB_EVENT_PATH:-}" ] && [ -f "${GITHUB_EVENT_PATH}" ]; then
    local f
    f="$("$PYTHON_BIN" - "$GITHUB_EVENT_PATH" <<'PY' 2>/dev/null
import json, sys
pr = json.load(open(sys.argv[1], encoding="utf-8")).get("pull_request") or {}
head = (pr.get("head") or {}).get("repo") or {}
base = (pr.get("base") or {}).get("repo") or {}
print("1" if head.get("fork") or (head.get("full_name") and head.get("full_name") != base.get("full_name")) else "0")
PY
)" || f=0
    [ "$f" = "1" ] && FORK=1
  fi
  return 0
}

# ── CE-FAIL — a közös bukás-ág ───────────────────────────────────────────────
# Sorrend: 1. a léptetés visszaállítása  2. a bizonyíték commit+push (a bukott
# kör riportja a FONTOSABB)  3. piros pipa a friss head SHA-ra  4. PR-komment a
# folytatással  5. értesítés (a leírás útvonalával)  6. exit 1|2
ce_fail() {
  local code="$1" reason="$2"
  trap - TERM INT
  step "CE-FAIL — ${reason}"
  if [ "$DRY_RUN" -eq 1 ] || [ -z "$CYCLE" ] || [ -z "$SCRIPT_DIR" ]; then
    warn "  ✗ ${reason} — exit ${code}"
    exit "$code"
  fi
  # A bukott kör NEM viszi magával a léptetést: a ciklus ágán léptetett, de be
  # nem olvasztott `VERSION` egy később előrelépő fő branch-csel ütközne.
  if [ "${#VERSION_PATHS[@]}" -gt 0 ]; then
    "$PYTHON_BIN" "${SCRIPT_DIR}/version-bump.py" "$CYCLE" --restore >/dev/null 2>&1 || true
    VERSION_PATHS=()
  fi
  "$PYTHON_BIN" "${SCRIPT_DIR}/cycle-status.py" "$CYCLE" --write >/dev/null 2>&1 || true
  local pushed=1
  push_evidence "$(ui_text ci_ev_stopped "megállt kör (${PHASE})" "phase=${PHASE}")" || pushed=0
  local head; head="$(remote_head)"
  if [ "$pushed" -eq 0 ] && [ -n "$START_SHA" ] && [ "$head" != "$START_SHA" ]; then
    # Verseny: a fejlesztő közben push-olt. Az új commitra az ÚJ futás ad pipát —
    # a piros pipát itt kitenni egy még ki sem értékelt commitot festene be.
    warn "  ⚠ a forrás-ág közben továbblépett (${head:0:12}) — a pipát az új futás teszi ki."
  else
    bash "${CI_DIR}/ci-status.sh" failure --sha "$head" \
      --description "$(ui_text ci_stopped_desc "megállt (${PHASE}): ${reason:0:100}" "phase=${PHASE}" "reason=${reason:0:100}")" || \
      warn '  ⚠ a piros pipa kiírása nem sikerült — a pipeline always() ága pótolja.'
  fi
  pr_comment || true
  local desc; desc="$(newest_description)"
  notify fail "${reason}${desc:+
Hibaleírás: ${desc}}
A PR-kommentben a folytatás pontos parancsa áll."
  warn "  ✗ exit ${code}"
  exit "$code"
}

# A legújabb, nem lezárt hibaleírás a kör mappájában (üres, ha nincs).
newest_description() {
  "$PYTHON_BIN" "${SCRIPT_DIR}/pr-round.py" verdict "$CYCLE" --folder "$FOLDER" 2>/dev/null \
    | sed -n 's/^description: //p' | head -1
}

# A job megszakítása (a pipeline időkorlátja, kézi leállítás): a bizonyíték az
# eddigi körökkel együtt felkerül, a pipa piros.
on_term() {
  ce_fail 1 'a futás megszakadt (a job leállt vagy lejárt az időkorlátja) — az eddigi körök bizonyítéka felkerült'
}

# ── CE1 — a munkaterület átvétele ────────────────────────────────────────────
ce1_workspace() {
  step 'CE1 — munkaterület (a pipeline checkoutjának átvétele)'
  if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    warn "HIBA: a(z) ${PROJECT_ROOT} nem git munkafa."; exit 2
  fi
  if [ "$(git rev-parse --is-shallow-repository 2>/dev/null)" = "true" ]; then
    warn 'HIBA: a checkout SEKÉLY (shallow) — a ciklus-feloldás, a CE4 és a kihagyás döntése teljes historyt kér.'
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
  local missing=0 noconv=0 f
  # Előbb a scripts-mappa: a hibaüzenetek a projekt nyelvén, a `lang-keys.json`-ból jönnek.
  SCRIPT_DIR="$(resolve_scripts_dir)" || SCRIPT_DIR=""
  for f in ci-run-skill.sh ci-status.sh; do
    [ -f "${CI_DIR}/${f}" ] || { warn "HIBA: hiányzik a .ci/${f}"; missing=1; }
  done
  if [ -z "$SCRIPT_DIR" ]; then
    warn 'HIBA: a platform scripts-mappa nem található (.claude/scripts, .cursor/scripts,'
    warn '      .agents/scripts, .codex/scripts, .github/scripts). Felülbírálás: AS_SCRIPTS_DIR'
    missing=1
  else
    for f in run-tests.py sonar-gate.py static-checks.py report-gate-check.py \
             validate-gate-check.py write-scope-check.py failed-validation.py pr-round.py \
             ds22-gate-check.py version-bump.py notify.py cycle-status.py lang_keys.py \
             secrets_env.py secrets-check.py sonar_common.py roadmap-close.py roadmap-merge.py; do
      [ -f "${SCRIPT_DIR}/${f}" ] || { warn "HIBA: hiányzó script: ${SCRIPT_DIR}/${f}"; missing=1; }
    done
  fi
  if [ "$missing" -ne 0 ]; then
    warn "$(ui_text ci_ce2_install_hint '      A pipeline telepítse a keretet a hívás ELŐTT — a parancs a központi CI leírásának futtatási példáiban (centralized-ci.md, 6.2):
        <alespec-klón>/install.sh --platform <p> ... --path . --force --sdd-mode centralized --ci-agent <ágens>')"
  fi
  # A `conventions.md` hiánya NEM telepítési hiba: a projekt-beállítás hozza létre, és a
  # forrás-ágon commitolva kell lennie (a telepítő nem írja).
  if [ ! -f "$CONVENTIONS" ]; then
    warn "$(ui_text ci_ce2_no_conventions "HIBA: nincs ${CONVENTIONS} a projekt gyökerében — ez nem telepítési hiba, hanem a projekt-beállítás hiánya.
      Teendő: futtasd a /as-project-setup parancsot, és commitold a ${CONVENTIONS}-t a PR forrás-ágára." "file=${CONVENTIONS}")"
    noconv=1
  fi
  [ "$missing" -ne 0 ] || [ "$noconv" -ne 0 ] && exit 2
  log "  ✓ .ci/ · ${CONVENTIONS} · scripts-mappa: ${SCRIPT_DIR#"${PROJECT_ROOT}"/}"
}

resolve_cycle() {
  step 'A ciklus'
  if [ -z "$CYCLE" ]; then
    CYCLE="$(AS_HEAD_REF="$HEAD_REF" bash "${CI_DIR}/ci-run-skill.sh" --resolve-cycle)" || exit 2
    log "  ✓ a PR diffjéből feloldva: ${CYCLE}"
  else
    CYCLE="${CYCLE%/}"
    log "  · megadva: ${CYCLE}"
  fi
  [ -d "$CYCLE" ] || { warn "HIBA: nincs ilyen ciklusmappa: ${CYCLE}"; exit 2; }
}

# ── a `.alespec-secrets/` és a `.alespec-env/` betöltése (a `secrets_env.py` szabályaival) ─
# Szövegként olvassa a `NÉV=érték` sorokat (nem `source`), a sorrend: env var →
# `.alespec-secrets/` → `.alespec-env/`; csak a nevet írja ki, hiányzó mappa nem hiba;
# a régi `secrets/` alak → `exit 2` a kézi lépésekkel.
load_secrets() {
  local f line name value loaded="" dir
  if [ -d secrets ] && ! ls .alespec-secrets/ 2>/dev/null | grep -qv '^README.md$' \
     && { grep -qs '^# `secrets/`' secrets/README.md || grep -qsxF '!secrets/README.md' .gitignore; }; then
    "$PYTHON_BIN" -c 'import sys; sys.path.insert(0, sys.argv[1]); import secrets_env as s; s.legacy_exit([s.msg("secrets")])' "$SCRIPT_DIR"
    exit 2
  fi
  for dir in .alespec-secrets .alespec-env; do
  [ -d "$dir" ] || continue
    for f in "$dir"/*; do
      [ -f "$f" ] || continue
      [ "$(basename "$f")" = "README.md" ] && continue
      while IFS= read -r line || [ -n "$line" ]; do
        line="${line#"${line%%[![:space:]]*}"}"
        case "$line" in ''|'#'*) continue ;; esac
        line="${line#export }"
        [[ "$line" == *=* ]] || continue
        name="${line%%=*}"; value="${line#*=}"
        name="${name//[[:space:]]/}"
        [[ "$name" =~ ^[A-Za-z_][A-Za-z0-9_]*$ ]] || continue
        value="${value#"${value%%[![:space:]]*}"}"; value="${value%"${value##*[![:space:]]}"}"
        if [[ ${#value} -ge 2 && ( ( "${value:0:1}" == '"' && "${value: -1}" == '"' ) || ( "${value:0:1}" == "'" && "${value: -1}" == "'" ) ) ]]; then
          value="${value:1:${#value}-2}"
        fi
        [ -n "${!name+x}" ] && continue
        export "$name=$value"
        loaded="${loaded:+$loaded, }$name"
      done < "$f"
    done
  done
  [ -n "$loaded" ] && log "  · .alespec-secrets/ + .alespec-env/: ${loaded}"
  return 0
}

require_env() {
  local name="$1" why="$2"
  if [ -z "${!name:-}" ]; then
    warn "  ✗ hiányzik a(z) ${name} környezeti változó — ${why}"
    return 1
  fi
  log "  ✓ ${name} beállítva"
}

# ── CE-PRE — előfeltételek a DRÁGA lépés (az ágens-futás) ELŐTT ──────────────
ce_pre() {
  step 'CE-PRE — előfeltételek (a drága lépés előtt)'
  local bad=0 v

  # A mezők: ha egy kézzel szerkesztett conventions.md ellentmond a központosított
  # útnak, azt itt kell megfogni, nem egy lefutott validálás után.
  v="$(rm_field "PR submission" | tr '[:upper:]' '[:lower:]')"
  if [ "$v" != "yes" ]; then
    warn "  ✗ a conventions.md \`PR submission\` mezője '${v:-üres}', nem \`yes\` — a PR-es kör nem ide való."
    bad=1
  fi
  if [ -n "$(rm_field "Failure handling")" ]; then
    # A mező megszűnt: a PR körében mindig a validálás hurka fut, és az értesítés
    # minden megálláskor megy. A régi érték nem állít meg — csak szól.
    log '  ⚠ a `Failure handling` mező megszűnt (a PR körében mindig a javító hurok fut) — törölhető'
  fi
  if [ "$FORK" -eq 1 ]; then
    log '  · forkból nyitott PR: a validálás javítás nélkül fut, push, komment és beolvasztás nincs'
  fi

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
      warn '  ⚠ Azure DevOps: UNDER DEVELOPMENT — a CE8 beolvasztás itt nem készült el.'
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
        warn '  ✗ hiányzik az ANTHROPIC_API_KEY (vagy CLAUDE_CODE_OAUTH_TOKEN) — CE5 validálás'
        warn '    (a fejlesztő gépén a --local a helyi `claude` bejelentkezést fogadja el)'; bad=1
      fi ;;
    cursor) require_env CURSOR_API_KEY 'CE5 validálás (a cursor-agent enélkül is exit 0-val lép ki!)' || bad=1 ;;
    antigravity)
      # Két út: a `GEMINI_API_KEY` (env var vagy a `.alespec-secrets/` — fent betöltve) vagy
      # a tokenfájl; a fejlesztő gépén (`--local`) a CLI a kulcstartóba is bejelentkezhet.
      local agy_tok="${HOME}/.gemini/antigravity-cli/antigravity-oauth-token"
      if [ -n "${GEMINI_API_KEY:-}" ]; then
        log "  ✓ $(ui_text ci_pre_agy_key 'az ágens kulcsa beállítva (antigravity: GEMINI_API_KEY)')"
      elif [ -f "$agy_tok" ]; then
        log "  ✓ $(ui_text ci_pre_agy_token "az ágens hitelesítése: OAuth-tokenfájl (${agy_tok})" "path=${agy_tok}")"
      elif [ "$LOCAL" -eq 1 ] && command -v agy >/dev/null 2>&1 \
          && AGY_CLI_DISABLE_AUTO_UPDATE=true agy models >/dev/null 2>&1; then
        log "  ✓ $(ui_text ci_pre_agy_local 'lokális mód: az agy a helyi bejelentkezéssel fut (agy models)')"
      else
        warn "  ✗ $(ui_text ci_pre_agy_none "hiányzik a GEMINI_API_KEY (a .alespec-secrets/-ben sincs) és a tokenfájl (${agy_tok}) — CE5 validálás" "path=${agy_tok}")"; bad=1
      fi ;;
    copilot|command) log "  · CI-ágens: ${agent} — a hitelesítését a selftest nem látja (a projekt dolga)" ;;
    "") warn '  ✗ a .ci/ci-run-skill.sh nem ad bedrótozott ágenst (lásd: .ci/ci-run-skill.sh --selftest)'; bad=1 ;;
    *) log "  · CI-ágens: ${agent}" ;;
  esac

  # A statikus és biztonsági ellenőrzések listája: a validálás helyben és itt is
  # ebből futtat (a Sonar-elemzés indítását is) — a pipeline csak a környezetet adja.
  if ! has_section "$(lang_sec cv_static_checks)"; then
    warn "  ✗ a conventions.md-ben nincs „$(lang_sec cv_static_checks)” szekció — a validálás"
    warn '    statikus lépése ebből futtat (az üres tábla is kimondott válasz; a `00` sablonja szerint)'
    bad=1
  else
    log "  ✓ a statikus ellenőrzések listája: „$(lang_sec cv_static_checks)”"
  fi
  if [ -n "${AS_SONAR_SCAN_CMD:-}" ]; then
    log '  ⚠ az AS_SONAR_SCAN_CMD megszűnt, és nem fut: a Sonar-elemzés parancsa a statikus'
    log '    ellenőrzések listájába tartozik (a scanner a pipeline képéből is hívható onnan)'
  fi
  if ! has_section "$(lang_sec cv_sonar)"; then
    log "  ⚠ $(ui_text ci_pre_no_sonar 'nincs Sonar-szakasz a conventions.md-ben — a Sonar-réteg kimarad; a projekt-beállítás pótolja (/as-project-setup)')"
  else
    local sonar_mode
    if ! sonar_mode="$("$PYTHON_BIN" "${SCRIPT_DIR}/sonar_common.py" mode "$CONVENTIONS" 2>&1)"; then
      warn "  ✗ ${sonar_mode#HIBA: }"; bad=1
    else
      case "$sonar_mode" in
        none) log '  · Sonar mode: none — a Sonar-réteg kimarad' ;;
        local)
          # A keret kezelte helyi Sonar. A fejlesztő gépén (--local) a `static-checks.py` a
          # keret címkés konténerét magától indítja — itt csak a drága ágens-futás ELŐTT
          # derül ki, ha ez nem lehetséges. A CI-ben a `Sonar in CI` mező dönt (`container`
          # · `none`); a hiánya emberi döntés (a CI nem találgat). A CI friss konténerén a
          # ciklus kulcsa nincs meg, ezért az alap-scan minden futásban lefut.
          local smsg ci_mode
          if [ "$LOCAL" -eq 1 ]; then
            ci_mode=container
          elif ! ci_mode="$("$PYTHON_BIN" "${SCRIPT_DIR}/sonar_common.py" ci-mode "$CONVENTIONS" 2>&1)"; then
            warn "  ✗ ${ci_mode#HIBA: }"
            warn '    Teendő: a conventions.md Sonar-szekciójába a `Sonar in CI: container` vagy'
            warn '    `Sonar in CI: none` mező (az 00 kérdése szerint).'
            bad=1; ci_mode=""
          fi
          case "$ci_mode" in
            none) log '  · Sonar in CI: none — a PR körében a Sonar kimarad' ;;
            container)
              if smsg="$("$PYTHON_BIN" "${SCRIPT_DIR}/sonar_common.py" ensure-local "$CONVENTIONS" 2>&1)"; then
                log "  ✓ Sonar (local): ${smsg##*$'\n'}"
              else
                warn "  ✗ Sonar (local): ${smsg##*$'\n'}"
                warn '    Teendő: a futtatón podman vagy docker-in-docker és hálózat kell a Sonar-konténerhez,'
                warn '    vagy a `Sonar in CI: none`.'
                bad=1
              fi ;;
          esac ;;
        remote)
          # A keret által nem kezelt szerver: a címe a `.alespec-env/`-ben, a token titok —
          # a hiányzó adatot a `sonar_common.py check` a nevével és a helyével írja ki.
          local cmsg
          if cmsg="$("$PYTHON_BIN" "${SCRIPT_DIR}/sonar_common.py" check "$CONVENTIONS" 2>&1)"; then
            log '  ✓ Sonar (remote): a cím a .alespec-env/-ben, a token megvan'
          else
            warn "  ✗ ${cmsg#HIBA: }"; bad=1
          fi ;;
      esac
    fi
  fi

  # A próba-telepítés hookja: a PR körének teljes köre telepítést érintő ciklusnál a
  # projekt `.alespec-hooks/sandbox.sh`-ját hívja (`AS_CI_RUN=1`). A váz kimondott
  # kimaradás; a `homokozó` / `helyi klaszter` mód mellett álló váz ellentmondás, amely
  # a validálást `exit 2`-vel állítaná meg — itt olcsóbb megfogni.
  local dmsg drc=0
  dmsg="$("$PYTHON_BIN" "${SCRIPT_DIR}/run-tests.py" --deploy-state --conventions "$CONVENTIONS" 2>&1)" || drc=$?
  local hook_line
  hook_line="$(printf '%s\n' "$dmsg" | grep -F '(`.alespec-hooks/sandbox.sh`):' | head -1)"
  [ -n "$hook_line" ] && log "  · ${hook_line}"
  if [ "$drc" -ne 0 ]; then
    local hook_err
    hook_err="$(printf '%s\n' "$dmsg" | grep -F 'HIBA' | grep -F 'sandbox.sh`) ' | head -1)"
    if [ -n "$hook_err" ]; then
      warn "  ✗ ${hook_err#HIBA: }"
      bad=1
    fi
  fi

  # Értesítés: ha épp ennek a titka hiányzik, nincs mivel szólni — ezért itt,
  # hangosan (a néma átlépés a legrosszabb: a fejlesztő azt hinné, értesülne).
  if ! "$PYTHON_BIN" "${SCRIPT_DIR}/notify.py" --conventions "$CONVENTIONS" --dry-run \
        --phase pr-validate --cycle "$CYCLE" >/dev/null; then
    warn '  ✗ az értesítés konfigurációja hibás (lásd fent) — CE-FAIL'; bad=1
  else
    log "  ✓ értesítés: $(rm_field "Notification channel" || true)"
  fi

  # A push-jog — írás nélküli próba. Forkos PR-en nincs push (a token csak olvas).
  if [ "$FORK" -eq 1 ]; then
    log '  · forkos PR: a push-próba kimarad'
  elif git push --dry-run -q origin "HEAD:refs/heads/${HEAD_REF}" >/dev/null 2>&1; then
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
      log "  ✓ a zöld pipa már kint van a head SHA-n (${head:0:12}) — CE4–CE7 átugorva (CE9)" >&2
      printf 'merge' ;;
    failure)
      author="$(git log -1 --format=%an "$head" 2>/dev/null || true)"
      if [ "$author" = "$CI_GIT_NAME" ]; then
        # A head a CI SAJÁT bizonyíték-commitja, és már bukottként értékelt:
        # nincs új kód, amit újra kellene mérni. Ez töri meg a push → újrafutás
        # hurkot ott, ahol a push a validációt újraindítja (Azure).
        log "  ✗ a head (${head:0:12}) a CI bizonyíték-commitja, és már BUKOTT — új push kell (CE9)" >&2
        printf 'failed'
      else
        printf 'run'
      fi ;;
    *) printf 'run' ;;
  esac
}

# ── CE4 — a fő branch behozása a ciklus ágába ────────────────────────────────
ce4_merge_base() {
  PHASE="merge"
  step "CE4 — egyesítés: origin/${BASE} → ${HEAD_REF}"
  git fetch -q origin "$BASE" 2>/dev/null || ce_fail 2 "az origin/${BASE} nem hozható le"
  local behind; behind="$(git rev-list --count "HEAD..origin/${BASE}" 2>/dev/null || echo 0)"
  if [ "$behind" = "0" ]; then
    log "  · a fő branch már be van hozva (HEAD..origin/${BASE} üres)"
    return 0
  fi
  local out
  if out="$(ci_git merge -q --no-edit -m "$(cycle_prefix): ci — origin/${BASE} behozása (CE4)" \
       "origin/${BASE}" 2>&1)"; then
    log "  ✓ ${behind} commit behozva az origin/${BASE}-ből → $(git rev-parse --short HEAD)"
    return 0
  fi
  local conflicts; conflicts="$(git diff --name-only --diff-filter=U 2>/dev/null)"
  # A párhuzamos ciklusok roadmapja: a `specs/roadmap.md` ütközését a keret gépileg
  # egyesíti (ciklus-szakaszonként, a pipák és a lezárások uniójával); ha ez volt az
  # EGYETLEN ütköző fájl, és a script feloldotta, a merge commitolható.
  if printf '%s
' "$conflicts" | grep -qx 'specs/roadmap.md'; then
    local rm_out rm_rc=0
    rm_out="$("$PYTHON_BIN" "${SCRIPT_DIR}/roadmap-merge.py" --file specs/roadmap.md 2>&1)" || rm_rc=$?
    printf '%s\n' "$rm_out" | sed 's/^/  /' >&2
    if [ "$rm_rc" -eq 0 ]; then
      conflicts="$(git diff --name-only --diff-filter=U 2>/dev/null)"
      if [ -z "$conflicts" ]; then
        ci_git commit -q --no-edit >/dev/null 2>&1 && {
          log "  ✓ ${behind} commit behozva az origin/${BASE}-ből; a roadmap ütközése gépileg egyesítve → $(git rev-parse --short HEAD)"
          return 0
        }
      fi
    fi
  fi
  git merge --abort 2>/dev/null || true
  if [ -z "$conflicts" ]; then
    # Nem ütközés: a git el sem kezdte az egyesítést — tipikusan a CE2 telepítése
    # által módosított, de commitolt eszköz-fájlt írná felül a behozott változás.
    printf '%s\n' "$out" >&2
    ce_fail 2 "az origin/${BASE} behozása nem indult el (a munkafa módosított fájlja útban van — lásd fent)"
  fi
  # Ütközést a CI NEM old fel: hibaleírás a folytatással + exit 2 (nem javítható eset).
  printf '%s\n' "$conflicts" | sed '/^$/d' > "${SCRATCH}/conflicts.txt"
  "$PYTHON_BIN" "${SCRIPT_DIR}/pr-round.py" describe "$CYCLE" --kind merge-conflict \
    --details-file "${SCRATCH}/conflicts.txt" --folder "$FOLDER" --base "$BASE" | sed 's/^/  /'
  ce_fail 2 "merge-ütközés az origin/${BASE} behozásakor ($(grep -c . "${SCRATCH}/conflicts.txt") fájl)"
}

# ── CE4/b — VERZIÓ-LÉPTETÉS a validálás ELŐTT ─────────────────────────────────
# Egyetlen `version-bump.py` hívás: a FŐ BRANCH `VERSION`-jéből számol (az
# újrafuttatás sosem léptet kétszer), lefuttatja a `Verzió-szinkron parancs`-ot,
# és bukásnál maga állítja vissza a léptetést.
ce4b_version_bump() {
  PHASE="merge"
  step 'CE4/b — verzió-léptetés (version-bump.py)'
  local out rc=0
  out="$("$PYTHON_BIN" "${SCRIPT_DIR}/version-bump.py" "$CYCLE" --base "origin/${BASE}" \
         --conventions "$CONVENTIONS" 2>&1)" || rc=$?
  printf '%s\n' "$out" | awk -F'\t' '$1 != "CHANGED"' | sed 's/^/  /'
  case "$rc" in
    0) ;;
    1) ce_fail 1 'a Verzió-szinkron parancs bukott — a léptetés visszaállítva, a validálás és a merge nem fut' ;;
    *) ce_fail 2 "a version-bump.py exit ${rc} — nincs VERSION a fő branch-en, vagy nem semver" ;;
  esac
  VERSION_PATHS=()
  local p
  while IFS= read -r p; do
    [ -n "$p" ] && VERSION_PATHS+=("$p")
  done < <(printf '%s\n' "$out" | awk -F'\t' '$1 == "CHANGED" { print $2 }')
}

# ── a kihagyás döntése (CE5 eleje) ───────────────────────────────────────────
# A `## Review and merge` `Skip PR validation if unchanged` mezője engedi; a
# feltételt a `pr-round.py skip` méri: a helyi validálás zöld teljes körének
# commitja (`validate/round-NN/results.json`) már tartalmazza a fő branch mostani
# csúcsát, és azóta nincs kódváltozás (a `specs/` és a `docs-generated/` kivételével).
# Kimenet (stdout): `skip` · `run`; a naplósorok a stderr-re mennek.
skip_decision() {
  local v
  v="$(rm_field "Skip PR validation if unchanged" | tr '[:upper:]' '[:lower:]')"
  if [ -z "$v" ]; then
    v="$(rm_field "Skip post-merge tests if master unchanged" | tr '[:upper:]' '[:lower:]')"
    [ -n "$v" ] && log "  ⚠ a régi \`Skip post-merge tests if master unchanged\` mező — az új neve: \`Skip PR validation if unchanged\`" >&2
  fi
  if [ "$v" != "yes" ]; then
    log "  · Skip PR validation if unchanged: ${v:-no (alap)} — a validálás lefut" >&2
    printf 'run'; return 0
  fi
  local out rc=0 wargs=()
  [ "$DRY_RUN" -eq 1 ] || wargs=(--write)
  out="$("$PYTHON_BIN" "${SCRIPT_DIR}/pr-round.py" skip "$CYCLE" --base "origin/${BASE}" \
         ${wargs[@]+"${wargs[@]}"} 2>&1)" || rc=$?
  printf '%s\n' "$out" | sed 's/^/  · /' >&2
  case "$rc" in
    0) printf 'skip' ;;
    1) printf 'run' ;;
    *) printf 'error' ;;
  esac
}

# A munkafa változott fájljai tartalom-hash-sel: `<hash>\t<út>` soronként.
dirty_snapshot() {
  local p
  git status --porcelain=v1 --untracked-files=all | cut -c4- | sed 's/^"\(.*\)"$/\1/' | sort -u \
    | while IFS= read -r p; do
        [ -n "$p" ] || continue
        if [ -f "$p" ]; then printf '%s\t%s\n' "$(git hash-object -- "$p")" "$p"
        else printf 'deleted\t%s\n' "$p"; fi
      done
}

# ── CE5 — a validálás a PR körében ───────────────────────────────────────────
ce5_validate() {
  PHASE="pr-validate"
  step 'CE5 — validálás (test-report/pr-validate/)'
  case "$(skip_decision)" in
    skip)
      SKIPPED=1
      log "  ✓ a validálás kihagyva — ${CYCLE}/test-report/${FOLDER}/skipped.md"
      return 0 ;;
    error) ce_fail 2 'a kihagyás feltétele nem mérhető (pr-round.py skip — lásd fent)' ;;
  esac

  PRE_VALIDATE_SHA="$(git rev-parse HEAD)"
  local before scope="${SCRATCH}/scope-before.json"
  before="$(dirty_snapshot)"
  "$PYTHON_BIN" "${SCRIPT_DIR}/write-scope-check.py" "$CYCLE" --snapshot "$scope" \
    --conventions "$CONVENTIONS" >/dev/null 2>&1 || ce_fail 2 'az írás-hatókör pillanatképe nem készült el (write-scope-check.py)'

  local sargs=(as-validate "$CYCLE" --folder "$FOLDER") rc=0
  [ "$FORK" -eq 1 ] && sargs+=(--no-fix) && log '  · forkból nyitott PR: a validálás javítás nélkül fut (javíthat: nem)'
  if command -v timeout >/dev/null 2>&1; then
    timeout "$VALIDATE_TIMEOUT" bash "${CI_DIR}/ci-run-skill.sh" "${sargs[@]}" || rc=$?
  else
    warn "  ⚠ a \`timeout\` parancs nem elérhető — a validálás időkorlát nélkül fut (a pipeline timeoutja marad)"
    bash "${CI_DIR}/ci-run-skill.sh" "${sargs[@]}" || rc=$?
  fi

  local verdict reason
  verdict="$("$PYTHON_BIN" "${SCRIPT_DIR}/pr-round.py" verdict "$CYCLE" --folder "$FOLDER" 2>/dev/null)" || true
  FIXES="$(printf '%s\n' "$verdict" | sed -n 's/^fixes: //p' | head -1)"; FIXES="${FIXES:-0}"
  reason="$(printf '%s\n' "$verdict" | sed -n 's/^reason: //p' | head -1)"

  if [ "$rc" -ne 0 ]; then
    # Megállt vagy bukott validálás: a javítás NEM kerül a PR-re (nem vezetett zöld
    # körhöz, és az írás-hatókörét sem mértük végig) — csak a kör bizonyítéka. A
    # validálás saját commitjait visszavesszük; a CE-FAIL a test-report/ mappát commitolja.
    git reset -q --soft "$PRE_VALIDATE_SHA" 2>/dev/null || true
    git reset -q 2>/dev/null || true
    case "$rc" in
      1)   ce_fail 1 "a validálás bukott — ${reason:-lásd a hibaleírást}" ;;
      124) ce_fail 1 "a validálás túllépte az időkorlátot (${VALIDATE_TIMEOUT}s, AS_VALIDATE_TIMEOUT)" ;;
      2)   ce_fail 2 "a validálás emberi döntést kér — ${reason:-nem javítható eset, lásd a hibaleírást}" ;;
      *)   ce_fail 2 "a validálás váratlan kilépő kóddal állt meg (${rc})" ;;
    esac
  fi

  # Az írás-hatókör kapu a teljes validálásra: a javító kör a ciklus kódját és
  # tesztjeit, a ciklus mappájában pedig csak a kör mappáját írhatja (meg a
  # generált `cycle-status.md`-t). Ami ezen kívül változott, az nem utazik a PR-re.
  # A CI saját írásai nem a javító kör sértései: a generált `cycle-status.md`, és a
  # CE4/b léptetésének nyomai (`version-bump.json`, a léptetett fájlok) — ezeket a
  # validálás lezáró commitja a ciklus mappájával együtt magával viheti.
  local keep=(--keep "${CYCLE}/cycle-status.md" --keep "${CYCLE}/version-bump.json") vp
  for vp in ${VERSION_PATHS[@]+"${VERSION_PATHS[@]}"}; do keep+=(--keep "$vp"); done
  local sout src=0
  sout="$("$PYTHON_BIN" "${SCRIPT_DIR}/write-scope-check.py" "$CYCLE" --compare "$scope" \
           --round-dir "${CYCLE}/test-report/${FOLDER}" "${keep[@]}" \
           --conventions "$CONVENTIONS" 2>&1)" || src=$?
  if [ "$src" -ne 0 ]; then
    printf '%s\n' "$sout" | sed 's/^/  /' >&2
    git reset -q --soft "$PRE_VALIDATE_SHA" 2>/dev/null || true
    git reset -q 2>/dev/null || true
    if [ "$src" -eq 1 ]; then
      printf '%s\n' "$sout" > "${SCRATCH}/scope.txt"
      "$PYTHON_BIN" "${SCRIPT_DIR}/pr-round.py" describe "$CYCLE" --kind write-scope \
        --details-file "${SCRATCH}/scope.txt" --folder "$FOLDER" | sed 's/^/  /'
      ce_fail 2 'a validálás a megengedett írás-hatókörön kívül írt (write-scope-check.py: OUTSIDE) — a javítás nem került a PR-re'
    fi
    ce_fail 2 "az írás-hatókör kapu nem futott le (write-scope-check.py exit ${src})"
  fi

  # A javítás változásai (a kapu után): ami a pillanatkép óta új vagy más lett.
  local after p
  after="$(dirty_snapshot)"
  FIX_PATHS=()
  while IFS= read -r p; do
    [ -n "$p" ] && FIX_PATHS+=("$p")
  done < <(comm -13 <(printf '%s\n' "$before" | sort) <(printf '%s\n' "$after" | sort) | cut -f2- | sort -u)
  log "  ✓ a validálás zöld teljes körrel zárult (javítási kísérlet: ${FIXES})"

  ce5_docs_gate
}

# ── a generált dokumentáció kapuja a validálás után ──────────────────────────
# Csak akkor fut, ha a körben javítás történt (a kód változott, a `docs-generated/`
# elavulhatott), VAGY ha egy korábbi PR-kör ebből a kapuból született hibaleírása
# még nincs lezárva (hogy a zöld futás lezárhassa). A CI ezt nem javítja: a
# doc-sync ember-vezérelt — bukásnál hibaleírás a `08`-nak, exit 2.
ce5_docs_gate() {
  local open_desc=0
  "$PYTHON_BIN" "${SCRIPT_DIR}/pr-round.py" open-ds22 "$CYCLE" --folder "$FOLDER" >/dev/null 2>&1 && open_desc=1
  if [ "${FIXES:-0}" -eq 0 ] && [ "$open_desc" -eq 0 ]; then
    return 0
  fi
  if [ ! -f "${CYCLE}/plan.md" ] || [ ! -d docs-generated ]; then
    log '  · a generált dokumentáció kapuja kimarad (quick-flow ciklus, vagy nincs docs-generated/)'
    return 0
  fi
  log "  · a generált dokumentáció kapuja (ds22-gate-check.py) — $([ "$open_desc" -eq 1 ] && printf 'nyitott hibaleírás lezárásához' || printf 'javítás történt')"
  local out rc=0
  out="$("$PYTHON_BIN" "${SCRIPT_DIR}/ds22-gate-check.py" docs-generated/ --marker "$(cycle_prefix)" \
         --spec-file "${CYCLE}/spec.md" --plan-file "${CYCLE}/plan.md" 2>&1)" || rc=$?
  if [ "$rc" -eq 0 ]; then
    log '  ✓ a generált dokumentáció kapuja zöld'
    if [ "$open_desc" -eq 1 ]; then
      "$PYTHON_BIN" "${SCRIPT_DIR}/failed-validation.py" close "$CYCLE" --folder "$FOLDER" --ds22 \
        --timestamp "$(date '+%Y-%m-%d %H:%M')" | sed 's/^/  /'
    fi
    return 0
  fi
  printf '%s\n' "$out" > "${SCRATCH}/ds22.txt"
  "$PYTHON_BIN" "${SCRIPT_DIR}/pr-round.py" describe "$CYCLE" --kind ds22 \
    --details-file "${SCRATCH}/ds22.txt" --folder "$FOLDER" | sed 's/^/  /'
  ce_fail 2 'a generált dokumentáció kapuja bukott a javítás után — a doc-sync (08) kell'
}

# ── CE7/b — a roadmap lezárása a beolvasztás ELŐTT ────────────────────────────
# A merge-kapu zöld (CE5), a pipa kint (CE7): a `✅` és a friss `cycle-status.md`
# a ciklus ágára kerül, így a PR része és a `main`-en is ott lesz. Megálláskor
# (CE-FAIL) ez a lépés nem fut, a roadmap érintetlen. A push új head SHA-t ad,
# ezért a zöld pipa az új SHA-ra is kikerül, különben a kötelező check hiányozna.
ce7b_close_roadmap() {
  PHASE="merge"
  step 'CE7/b — roadmap lezárása'
  if [ "$FORK" -eq 1 ]; then
    log '  · forkból nyitott PR: nincs push — a roadmap lezárása kimarad'
    return 0
  fi
  if ! "$PYTHON_BIN" "${SCRIPT_DIR}/roadmap-close.py" "$CYCLE"; then
    warn '  ⚠ a roadmap nem zárható le automatikusan — a beolvasztás után kézzel pótolandó'
    return 0
  fi
  "$PYTHON_BIN" "${SCRIPT_DIR}/cycle-status.py" "$CYCLE" --write >/dev/null 2>&1 || true
  local before; before="$(git rev-parse HEAD)"
  git add -- specs/roadmap.md "${CYCLE}/cycle-status.md" 2>/dev/null || true
  if git diff --cached --quiet 2>/dev/null; then
    log '  · a roadmap és a cycle-status már naprakész'
    return 0
  fi
  ci_git commit -q -m "$(cycle_prefix): ci — roadmap lezárva [skip ci]" || {
    warn 'HIBA: a roadmap-lezárás commitja nem sikerült.'; ce_fail 1 'a roadmap-lezárás commitja nem sikerült'; }
  if ! git push -q origin "HEAD:refs/heads/${HEAD_REF}"; then
    ce_fail 1 'a roadmap-lezárás push-olása nem sikerült'
  fi
  log "  ✓ push → origin/${HEAD_REF} ($(git rev-parse --short HEAD)), előző: ${before:0:12}"
  bash "${CI_DIR}/ci-status.sh" success --sha "$(git rev-parse HEAD)" \
    || warn '  ⚠ a zöld pipa az új head SHA-ra nem írható ki'
}

# ── CE8 — beolvaszthatóság + merge: a SZOLGÁLTATÓ dönt ────────────────────────
ce8_merge() {
  PHASE="merge"
  step 'CE8 — beolvaszthatóság + merge'
  if [ "$FORK" -eq 1 ]; then
    log '  · forkból nyitott PR: minden gépi kapu zöld — a beolvasztás a szolgáltatónál,'
    log '    kézzel történik (a CI nem olvaszt be idegen ágat). exit 0'
    exit 0
  fi
  if [ "$PROVIDER" != "github" ]; then
    log "  · ${PROVIDER}: a CE8 beolvasztás UNDER DEVELOPMENT — a pipa kint van,"
    log '    a PR beolvasztása kézi (vagy a szolgáltató saját policy-je szerint).'
    exit 2
  fi
  local pr
  pr="$(resolve_pr)" || {
    warn "HIBA: nincs PR a(z) ${HEAD_REF} → ${BASE} irányra (AS_PR_ID sincs)."
    exit 2; }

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
  load_secrets
  log "ci-run-review-merge.sh — ${PROJECT_ROOT}$([ "$LOCAL" -eq 1 ] && printf ' (lokális mód)')"
  SCRATCH="$(mktemp -d "${TMPDIR:-/tmp}/alespec-pr-round.XXXXXX")" || { warn 'HIBA: nincs ideiglenes mappa'; exit 2; }
  trap 'rm -rf "$SCRATCH"' EXIT

  ce1_workspace
  ce2_install
  BASE="${AS_BASE_REF:-}"
  BASE="${BASE#refs/heads/}"
  if [ -z "$BASE" ] && [ "$LOCAL" -eq 1 ] && command -v gh >/dev/null 2>&1 && [ -n "${HEAD_REF:-}" ]; then
    # Lokálisan nincs a pipeline által adott cél-ág: a PR-ből olvassuk (az `origin/HEAD`
    # elavult vagy a feature ágra mutathat, és téves kihagyási döntést adna).
    BASE="$(gh pr view "$HEAD_REF" --json baseRefName --jq .baseRefName 2>/dev/null || true)"
  fi
  if [ -z "$BASE" ]; then
    BASE="$(git symbolic-ref --quiet --short refs/remotes/origin/HEAD 2>/dev/null || true)"
    BASE="${BASE#origin/}"
    BASE="${BASE:-main}"
  fi
  resolve_cycle
  detect_fork
  ce_pre

  if [ "$DRY_RUN" -eq 1 ]; then
    step 'DRY-RUN — a terv'
    log "  ciklus: ${CYCLE} · forrás-ág: ${HEAD_REF} · cél-ág: ${BASE} · szolgáltató: ${PROVIDER}$([ "$FORK" -eq 1 ] && printf ' · forkos PR (javítás nélkül)')"
    local plan_skill=as-validate
    [ -f "${CYCLE}/plan.md" ] || plan_skill=as-validate-quick-flow
    git fetch -q origin "$BASE" 2>/dev/null || true
    log "  a kihagyás feltétele most: $(skip_decision)"
    log "  CE9 → CE4 merge origin/${BASE} → CE4/b verzió-léptetés → CE5 ${plan_skill} (pr-validate/,"
    log "      kihagyható, ha a helyi PASS ugyanerre a kódra szól) → CE6 bizonyíték push → CE7 pipa → CE7/b roadmap-lezárás → CE8 merge"
    log '  ✓ minden előfeltétel megvan — exit 0'
    exit 0
  fi

  trap on_term TERM INT

  step 'CE9 — idempotencia'
  case "$(ce9_state)" in
    merge)  ce8_merge ;;
    failed) exit 1 ;;
  esac

  ce4_merge_base
  ce4b_version_bump
  ce5_validate

  PHASE="merge"
  step 'CE6 — bizonyíték: commit + push'
  "$PYTHON_BIN" "${SCRIPT_DIR}/secrets-check.py" || ce_fail 1 'követett titokfájl a .alespec-secrets/ alatt'
  "$PYTHON_BIN" "${SCRIPT_DIR}/cycle-status.py" "$CYCLE" --write >/dev/null 2>&1 || true
  local what; what="$(ui_text ci_ev_green 'validálás (zöld)')"
  [ "$SKIPPED" -eq 1 ] && what="$(ui_text ci_ev_skipped 'validálás kihagyva (a helyi PASS ugyanerre a kódra szól)')"
  [ "${FIXES:-0}" -gt 0 ] && what="$(ui_text ci_ev_green_fixes "validálás (zöld, ${FIXES} javítási kísérlettel)" "n=${FIXES}")"
  if ! push_evidence "$what"; then
    local head; head="$(remote_head)"
    if [ "$head" != "$START_SHA" ]; then
      warn "  ⚠ a forrás-ág közben továbblépett (${head:0:12}) — az új commitra az új futás ad pipát. exit 1"
      exit 1
    fi
    ce_fail 1 'a bizonyíték push-olása nem sikerült'
  fi
  trap - TERM INT

  # Javítás után a gazdának szólni kell akkor is, ha a kör zöld: a pipa egyedül
  # nem mondja meg, hogy a CI kódot és esetleg tesztet változtatott.
  if [ "${FIXES:-0}" -gt 0 ]; then
    step 'PR-komment és értesítés — a körben javítás történt'
    pr_comment || true
    notify info "A PR körében a validálás ${FIXES} javítási kísérlettel zöldre zárult (szerző: $(git log -1 --format=%an "$PRE_VALIDATE_SHA" 2>/dev/null || printf '?')). A részletek a PR-kommentben; a bizonyíték: ${CYCLE}/test-report/${FOLDER}/."
  fi

  step 'CE7 — pipa'
  if ! bash "${CI_DIR}/ci-status.sh" success --sha "$(git rev-parse HEAD)"; then
    if [ "$FORK" -eq 1 ]; then
      warn '  ⚠ forkos PR: a pipa nem írható ki (a token csak olvas) — a pipeline állapota mutatja az eredményt'
    else
      ce_fail 1 'a zöld pipa kiírása nem sikerült (ci-status.sh)'
    fi
  fi

  ce7b_close_roadmap

  ce8_merge
}

main "$@"
