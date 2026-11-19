#!/usr/bin/env bash
# ci-status.sh — a központosított SDD gépi PIPÁJA.
#
#   .ci/ci-status.sh <success|failure|pending> [--url <run-url>] [--sha <sha>]
#                    [--description <szöveg>] [--only-if-missing]
#   .ci/ci-status.sh --query [--sha <sha>]
#
#     → exit 0 = a státusz kint van (vagy --only-if-missing mellett már kint volt)
#     → exit 1 = a szolgáltató API-ja hibát adott
#     → exit 2 = használati / konfigurációs hiba (hiányzó token, ismeretlen szolgáltató)
#
# A `--query` kiírja a státusz állapotát az adott SHA-ra (`success` · `failure` ·
# `pending` · `none`) — a `ci-run-review-merge.sh` idempotencia-ága (CE9) ebből
# dönti el, hogy a kör erre a commitra már lefutott-e.
#
# EGY közös pipa, minden szolgáltatón AZONOS névvel:
#
#     alespec/review-and-test-runner
#
# A branch policy ezt a NEVET követeli meg, nem egy workflow lefutását — a külső
# rendszer mondja ki a verdiktet, nem a build lefutásának ténye.
#
# 🔴 MIÉRT ÖNÁLLÓ SCRIPT — nem az újrahasznosítás, hanem a TÚLÉLÉS.
# A pipeline `always()` ága AKKOR IS ki kell hogy tegye a piros pipát, ha a fő
# script elszállt (timeout, OOM, runner-vesztés). Ha a kiírás abban a scriptben
# élne, ami épp meghalt, nincs mivel kitenni, és a PR örökre, NÉMÁN vár.
#
#     - if: always()
#       run: bash .ci/ci-status.sh failure --only-if-missing
#
# A `--only-if-missing` nem írja felül a már kint lévő pipát: az `always()` ág így
# egy zöld kör után sem fest pirosra semmit (ugyanaz az elv, mint a CE9-ben).
#
# 🔴 MELYIK SHA-RA? Alapból a forrás-ág TÁVOLI csúcsára (`git ls-remote origin
# refs/heads/$AS_HEAD_REF`), nem a lokális HEAD-re. A kettő akkor tér el, ha a fő
# script a bizonyíték-commit UTÁN, de a push ELŐTT halt meg: a lokális commitot a
# szolgáltató nem ismeri (422), a PR pedig a távoli csúcsot nézi. `AS_HEAD_REF`
# nélkül (CI-n kívül) a lokális HEAD a becsületes válasz.
#
# SZOLGÁLTATÓ: `AS_PROVIDER` (github | gitlab | azure), ennek hiányában a telepítéskor
# bedrótozott `CI_PROVIDER`, aztán a futtató környezete (`TF_BUILD` → azure,
# `GITHUB_ACTIONS` → github, `GITLAB_CI` → gitlab), végül ha van `gh` és
# `GH_TOKEN`/`GITHUB_TOKEN`, github.
#
# GITLAB: a Commit Status API a `glab api`-n át (`projects/:id/statuses/<sha>`, a `:id` a
# munkakönyvtár tárolójából) — egy hitelesítés (`GITLAB_TOKEN`), egy host-kezelés
# (`GITLAB_HOST`), a saját tanúsítvány a `glab` beállítása. A GitLab-állapotok: `success` ·
# `failed` · `pending` (a `failure` itt `failed`, visszafelé a `failed`/`canceled` `failure`).
#
# ⚠ AZURE DEVOPS: UNDER DEVELOPMENT. A PR Status API hívása megvan és a
# szerződést tartja (`genre: alespec` · `name: review-and-test-runner`, a PR
# `{id}`-jával — `AS_PR_ID`), de valódi Azure szervezet ellen MÉG NEM FUTOTT.
#
# TITKOK (CE14): kizárólag környezeti változóból — GitHub `GH_TOKEN`/`GITHUB_TOKEN`,
# GitLab `GITLAB_TOKEN` (a fejlesztő gépén ennek híján a helyi `glab` bejelentkezés),
# Azure `SYSTEM_ACCESSTOKEN`. Parancssori argumentumként SOHA: a parancs szövege a
# job-logba kerül.

set -u

# A git-szolgáltató, BUILD-TIME bedrótozva (`--git-provider`): üresen a futtatóból ismerjük fel.
CI_PROVIDER="__BS_CI_PROVIDER__"
case "$CI_PROVIDER" in __BS_*) CI_PROVIDER="" ;; esac

STATUS_CONTEXT="alespec/review-and-test-runner"
AZ_GENRE="alespec"
AZ_NAME="review-and-test-runner"

log()  { printf '%s\n' "$*"; }
# ── a projekt nyelvén írt leírás: a platform scripts-mappa felderítése ────────
CI_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="${AS_PROJECT_ROOT:-$(cd "${CI_DIR}/.." && pwd)}"
PYTHON_BIN="${AS_PYTHON:-python3}"
SCRIPT_DIR=""
if [ -n "${AS_SCRIPTS_DIR:-}" ]; then
  SCRIPT_DIR="${AS_SCRIPTS_DIR}"
else
  # Ugyanaz a mappa, mint a `ci-run-skill.sh`-é (előbb a bedrótozott ágens platform-mappája).
  SCRIPT_DIR="$(bash "${CI_DIR}/ci-run-skill.sh" --scripts-dir 2>/dev/null)" || SCRIPT_DIR=""
fi
if [ -z "$SCRIPT_DIR" ]; then
  for _d in .claude/scripts .cursor/scripts .agents/scripts .codex/scripts .github/scripts; do
    if [ -f "${PROJECT_ROOT}/${_d}/lang_keys.py" ]; then SCRIPT_DIR="${PROJECT_ROOT}/${_d}"; break; fi
  done
fi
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
d = dict(a.split("=", 1) for a in sys.argv[4:])
print(l.ui(sys.argv[2], sys.argv[3]).format(**d))' "$SCRIPT_DIR" "$key" "$dflt" "$@" 2>/dev/null)" || out=""
  fi
  if [ -z "$out" ]; then
    # tartalék (nincs lang_keys.py): a magyar szöveg, a helyőrzők kitöltve
    local kv
    out="$dflt"
    for kv in "$@"; do out="${out//\{${kv%%=*}\}/${kv#*=}}"; done
    out="${out//\{\{/\{}"; out="${out//\}\}/\}}"
  fi
  printf '%s' "$out"
}

warn() { printf '%s\n' "$*" >&2; }

usage() {
  printf '%s\n' "$(ui_text cist_usage 'Használat:
  .ci/ci-status.sh <success|failure|pending> [--url <run-url>] [--sha <sha>]
                   [--description <szöveg>] [--only-if-missing]
  .ci/ci-status.sh --query [--sha <sha>]

Env: AS_PROVIDER (github|gitlab|azure) · AS_HEAD_REF · AS_PR_ID (Azure-on kötelező)
     GH_TOKEN / GITHUB_TOKEN (GitHub) · GITLAB_TOKEN (GitLab) · SYSTEM_ACCESSTOKEN (Azure)
Kilépő kód: 0 = kint van · 1 = API-hiba · 2 = használati/konfigurációs hiba')"
}

detect_provider() {
  if [ -n "${AS_PROVIDER:-}" ]; then printf '%s' "$AS_PROVIDER"; return 0; fi
  if [ -n "${CI_PROVIDER:-}" ]; then printf '%s' "$CI_PROVIDER"; return 0; fi
  if [ -n "${TF_BUILD:-}" ]; then printf 'azure'; return 0; fi
  if [ -n "${GITHUB_ACTIONS:-}" ]; then printf 'github'; return 0; fi
  if [ -n "${GITLAB_CI:-}" ]; then printf 'gitlab'; return 0; fi
  if command -v gh >/dev/null 2>&1 && [ -n "${GH_TOKEN:-${GITHUB_TOKEN:-}}" ]; then
    printf 'github'; return 0
  fi
  return 1
}

# A futás URL-je — a pipa kattintható legyen a job-logra.
default_run_url() {
  if [ -n "${GITHUB_RUN_ID:-}" ] && [ -n "${GITHUB_REPOSITORY:-}" ]; then
    printf '%s/%s/actions/runs/%s' "${GITHUB_SERVER_URL:-https://github.com}" \
      "$GITHUB_REPOSITORY" "$GITHUB_RUN_ID"
  elif [ -n "${BUILD_BUILDID:-}" ] && [ -n "${SYSTEM_COLLECTIONURI:-}" ]; then
    printf '%s%s/_build/results?buildId=%s' "$SYSTEM_COLLECTIONURI" \
      "${SYSTEM_TEAMPROJECT:-}" "$BUILD_BUILDID"
  elif [ -n "${CI_PIPELINE_URL:-}" ]; then
    printf '%s' "$CI_PIPELINE_URL"
  fi
}

resolve_sha() {
  if [ -n "${OPT_SHA:-}" ]; then printf '%s' "$OPT_SHA"; return 0; fi
  local ref="${AS_HEAD_REF:-}" sha=""
  ref="${ref#refs/heads/}"
  if [ -n "$ref" ]; then
    sha="$(git ls-remote origin "refs/heads/${ref}" 2>/dev/null | awk 'NR==1 {print $1}')"
  fi
  if [ -z "$sha" ]; then sha="$(git rev-parse HEAD 2>/dev/null)" || sha=""; fi
  [ -n "$sha" ] || return 1
  printf '%s' "$sha"
}

# ── GitHub — Commit Status API (a SHA-ra ír, nem a PR-re) ─────────────────────
gh_ready() {
  if ! command -v gh >/dev/null 2>&1; then
    warn "$(ui_text cist_203 'HIBA: a `gh` CLI nem található a futtatón — a GitHub Commit Status API-t ezzel hívjuk.')"
    return 2
  fi
  if [ -z "${GH_TOKEN:-${GITHUB_TOKEN:-}}" ]; then
    warn "$(ui_text cist_204 'HIBA: a GH_TOKEN (vagy GITHUB_TOKEN) nincs beállítva — a pipa nem írható ki.')"
    warn "$(ui_text cist_205 '      A pipeline `statuses: write` joggal adja át.')"
    return 2
  fi
  export GH_TOKEN="${GH_TOKEN:-${GITHUB_TOKEN:-}}"
}

gh_query() {
  local sha="$1" out
  # A lista időrendben CSÖKKENŐ: az első találat a legfrissebb állapot.
  out="$(gh api "repos/{owner}/{repo}/commits/${sha}/statuses" \
          --jq "[.[] | select(.context==\"${STATUS_CONTEXT}\")][0].state // \"none\"" 2>&1)" || {
    warn "$(ui_text cist_206 'HIBA: a GitHub Commit Status lekérdezése nem sikerült: {out}' out="${out}")"
    return 1
  }
  case "$out" in
    success|failure|error|pending) [ "$out" = "error" ] && out="failure"; printf '%s' "$out" ;;
    *) printf 'none' ;;
  esac
}

gh_post() {
  local sha="$1" state="$2" url="$3" desc="$4" out
  local args=(-X POST "repos/{owner}/{repo}/statuses/${sha}"
              -f "state=${state}" -f "context=${STATUS_CONTEXT}" -f "description=${desc}")
  [ -n "$url" ] && args+=(-f "target_url=${url}")
  out="$(gh api "${args[@]}" --jq '.state' 2>&1)" || {
    warn "$(ui_text cist_207 'HIBA: a GitHub Commit Status kiírása nem sikerült: {out}' out="${out}")"
    return 1
  }
}

# ── GitLab — Commit Status API a `glab api`-n át (a SHA-ra ír, nem az MR-re) ──
gl_ready() {
  if ! command -v glab >/dev/null 2>&1; then
    warn "$(ui_text cist_219 'HIBA: a `glab` CLI nem található a futtatón — a GitLab Commit Status API-t ezzel hívjuk.')"
    return 2
  fi
  # A CI-ben a GITLAB_TOKEN (a `glab` maga olvassa); a fejlesztő gépén a helyi bejelentkezés.
  if [ -z "${GITLAB_TOKEN:-}" ] && ! glab auth status >/dev/null 2>&1; then
    warn "$(ui_text cist_220 'HIBA: a GITLAB_TOKEN nincs beállítva, és a `glab` sincs bejelentkezve — a pipa nem írható ki.')"
    warn "$(ui_text cist_221 '      A pipeline maszkolt CI-változóként adja át (projekt-token: `api`, `write_repository`).')"
    return 2
  fi
}

gl_query() {
  local sha="$1" out
  out="$(glab api "projects/:id/repository/commits/${sha}/statuses" 2>&1)" || {
    warn "$(ui_text cist_222 'HIBA: a GitLab Commit Status lekérdezése nem sikerült: {out}' out="${out}")"
    return 1
  }
  # A legfrissebb (a legnagyobb `id`) a mi nevünkkel; a GitLab-állapot a közös szótárra képezve.
  printf '%s' "$out" | "$PYTHON_BIN" -c '
import json, sys
name = sys.argv[1]
try:
    vals = [s for s in json.load(sys.stdin) if s.get("name") == name]
except ValueError:
    vals = []
if vals and all("id" in s for s in vals):
    vals.sort(key=lambda s: s["id"], reverse=True)
st = vals[0].get("status", "") if vals else ""
print({"success": "success", "failed": "failure", "canceled": "failure",
       "pending": "pending", "running": "pending"}.get(st, "none"), end="")
' "$STATUS_CONTEXT"
}

gl_post() {
  local sha="$1" state="$2" url="$3" desc="$4" gl_state out
  case "$state" in
    failure) gl_state="failed" ;;
    *)       gl_state="$state" ;;
  esac
  local args=(--method POST "projects/:id/statuses/${sha}"
              -f "state=${gl_state}" -f "name=${STATUS_CONTEXT}" -f "description=${desc}")
  [ -n "$url" ] && args+=(-f "target_url=${url}")
  out="$(glab api "${args[@]}" 2>&1)" || {
    warn "$(ui_text cist_223 'HIBA: a GitLab Commit Status kiírása nem sikerült: {out}' out="${out}")"
    return 1
  }
}

# ── Azure DevOps — PR Status API (a PR {id}-jára ír) — UNDER DEVELOPMENT ──────
az_ready() {
  if [ -z "${SYSTEM_ACCESSTOKEN:-}" ]; then
    warn "$(ui_text cist_208 'HIBA: a SYSTEM_ACCESSTOKEN nincs beállítva — a pipeline adja át:')"
    warn '      env: SYSTEM_ACCESSTOKEN: $(System.AccessToken)'
    return 2
  fi
  if [ -z "${AS_PR_ID:-}" ]; then
    warn "$(ui_text cist_209 'HIBA: a AS_PR_ID nincs beállítva — az Azure PR Status API a PR {{id}}-jával címez (CE-ID).')"
    warn '      env: AS_PR_ID: $(System.PullRequest.PullRequestId)'
    return 2
  fi
  local v
  for v in SYSTEM_COLLECTIONURI SYSTEM_TEAMPROJECTID BUILD_REPOSITORY_ID; do
    if [ -z "${!v:-}" ]; then
      warn "$(ui_text cist_210 'HIBA: a(z) {v} nincs beállítva — ezt az Azure Pipelines futtató adja; CI-n kívül nem hívható.' v="${v}")"
      return 2
    fi
  done
  if ! command -v curl >/dev/null 2>&1; then
    warn "$(ui_text cist_211 'HIBA: a `curl` nem található a futtatón.')"
    return 2
  fi
  warn "$(ui_text cist_212 '⚠ Azure DevOps PR Status: UNDER DEVELOPMENT — valódi szervezet ellen még nem futott.')"
}

az_base() {
  printf '%s%s/_apis/git/repositories/%s/pullRequests/%s/statuses' \
    "$SYSTEM_COLLECTIONURI" "$SYSTEM_TEAMPROJECTID" "$BUILD_REPOSITORY_ID" "$AS_PR_ID"
}

az_query() {
  local out
  out="$(curl -fsS -H "Authorization: Bearer ${SYSTEM_ACCESSTOKEN}" \
          "$(az_base)?api-version=7.1" 2>&1)" || {
    warn "$(ui_text cist_213 'HIBA: az Azure PR Status lekérdezése nem sikerült.')"
    return 1
  }
  printf '%s' "$out" | python3 -c '
import json, sys
genre, name = sys.argv[1], sys.argv[2]
vals = [s for s in json.load(sys.stdin).get("value", [])
        if s.get("context", {}).get("genre") == genre and s.get("context", {}).get("name") == name]
vals.sort(key=lambda s: s.get("id", 0))
st = vals[-1].get("state", "") if vals else ""
print({"succeeded": "success", "failed": "failure", "error": "failure",
       "pending": "pending"}.get(st, "none"), end="")
' "$AZ_GENRE" "$AZ_NAME"
}

az_post() {
  local state="$2" url="$3" desc="$4" az_state body out
  case "$state" in
    success) az_state="succeeded" ;;
    failure) az_state="failed" ;;
    pending) az_state="pending" ;;
  esac
  body="$(python3 -c '
import json, sys
state, desc, url, genre, name = sys.argv[1:6]
doc = {"state": state, "description": desc, "context": {"genre": genre, "name": name}}
if url:
    doc["targetUrl"] = url
print(json.dumps(doc))
' "$az_state" "$desc" "$url" "$AZ_GENRE" "$AZ_NAME")"
  out="$(curl -fsS -X POST -H "Authorization: Bearer ${SYSTEM_ACCESSTOKEN}" \
          -H 'Content-Type: application/json' -d "$body" \
          "$(az_base)?api-version=7.1" 2>&1)" || {
    warn "$(ui_text cist_214 'HIBA: az Azure PR Status kiírása nem sikerült.')"
    return 1
  }
}

main() {
  local mode="" state="" only_if_missing=0 url="" desc=""
  OPT_SHA=""
  while [ $# -gt 0 ]; do
    case "$1" in
      success|failure|pending) state="$1"; mode="post" ;;
      --query)            mode="query" ;;
      --only-if-missing)  only_if_missing=1 ;;
      --url)              url="${2:-}"; shift ;;
      --sha)              OPT_SHA="${2:-}"; shift ;;
      --description)      desc="${2:-}"; shift ;;
      -h|--help)          usage; exit 2 ;;
      *) warn "$(ui_text cist_x19 'HIBA: ismeretlen argumentum: {a1}' a1="$1")"; usage; exit 2 ;;
    esac
    shift
  done
  if [ -z "$mode" ]; then usage; exit 2; fi

  local provider
  provider="$(detect_provider)" || {
    warn "$(ui_text cist_215 'HIBA: a szolgáltató nem deríthető ki. Állítsd be: AS_PROVIDER=github|gitlab|azure')"
    exit 2
  }
  case "$provider" in
    github) gh_ready || exit $? ;;
    gitlab) gl_ready || exit $? ;;
    azure)  az_ready || exit $? ;;
    *) warn "$(ui_text cist_216 'HIBA: ismeretlen / nem támogatott szolgáltató: '\''{provider}'\'' (github | gitlab | azure)' provider="${provider}")"; exit 2 ;;
  esac

  local sha
  sha="$(resolve_sha)" || { warn "$(ui_text cist_217 'HIBA: a cél-SHA nem oldható fel.')"; exit 2; }

  if [ "$mode" = "query" ]; then
    local cur
    if [ "$provider" = "github" ]; then cur="$(gh_query "$sha")" || exit 1
    elif [ "$provider" = "gitlab" ]; then cur="$(gl_query "$sha")" || exit 1
    else cur="$(az_query)" || exit 1; fi
    printf '%s\n' "$cur"
    exit 0
  fi

  if [ "$only_if_missing" -eq 1 ]; then
    local cur
    if [ "$provider" = "github" ]; then cur="$(gh_query "$sha")" || exit 1
    elif [ "$provider" = "gitlab" ]; then cur="$(gl_query "$sha")" || exit 1
    else cur="$(az_query)" || exit 1; fi
    # A `pending` NEM végleges állapot: egy félúton elhalt kör pontosan ezt
    # hagyja maga után, és az `always()` ágnak épp ezt kell lezárnia.
    if [ "$cur" = "success" ] || [ "$cur" = "failure" ]; then
      log "$(ui_text cist_218 'ci-status.sh — a(z) {status_context} már kint van ({cur}) a(z) {v1} commiton — nem írom felül (--only-if-missing).' status_context="${STATUS_CONTEXT}" cur="${cur}" v1="${sha:0:12}")"
      exit 0
    fi
  fi

  [ -n "$url" ] || url="$(default_run_url)"
  if [ -z "$desc" ]; then
    case "$state" in
      success) desc="$(ui_text ci_status_success 'a PR körének validálása zöld')" ;;
      failure) desc="$(ui_text ci_status_failure 'a kör bukott — a bizonyíték a ciklus test-report/ mappájában')" ;;
      pending) desc="$(ui_text ci_status_pending 'a kör fut')" ;;
    esac
  fi

  if [ "$provider" = "github" ]; then gh_post "$sha" "$state" "$url" "$desc" || exit 1
  elif [ "$provider" = "gitlab" ]; then gl_post "$sha" "$state" "$url" "$desc" || exit 1
  else az_post "$sha" "$state" "$url" "$desc" || exit 1; fi
  log "ci-status.sh — ${STATUS_CONTEXT}: ${state} → ${sha:0:12} (${provider})"
  exit 0
}

main "$@"
