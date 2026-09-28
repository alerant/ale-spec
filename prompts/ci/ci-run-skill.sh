#!/usr/bin/env bash
# ci-run-skill.sh — a központosított SDD adaptere (L13-D12 / L13-D13).
#
#   .ci/ci-run-skill.sh <skill-név> [<ciklus-útvonal>]
#   .ci/ci-run-skill.sh --resolve-cycle
#   .ci/ci-run-skill.sh --agent
#   .ci/ci-run-skill.sh --selftest
#
#     → artefaktumok a lemezen (riport, cycle-status.md)
#     → exit 0 = zöld · exit 1 = bukás · exit 2 = emberi döntés kell
#
# A CI MINDIG ezt hívja; hogy mögötte melyik ágens fut, azt a TELEPÍTŐ drótozza
# be (`--ci-agent`, L15-D9) — NEM a `conventions.md` egy mezője. Egy új platform
# támogatása EGYETLEN FÁJL bővítése, és a skillek törzse változatlan marad.
#
# 🔴 A HELYE: a PROJEKT GYÖKERÉBEN LÉVŐ `.ci/` MAPPA (CE13 / L15-D16). Nem az
# ágens-mappa alatt, mert (a) a pipeline-fájl fix helyen él, az ágens-mappa
# viszont platformonként más (`.claude/` · `.cursor/` · `.agents/` · `.codex/` ·
# `.github/`), és (b) a tartalma ÁGENS-specifikus, nem platform-specifikus. A
# `.ci/` KERET-TULAJDON: az `install.sh` írja és újratelepítéskor FELÜLÍRJA —
# ne szerkeszd. Ami a projekté (titkok, runner pool, szervezeti szabály), az a
# pipeline-fájlban él, amit a telepítő nem hoz létre és soha nem ír felül.
#
# 🔴 A KLÓNOZÁST ÉS A TELEPÍTÉST A PIPELINE VÉGZI, NEM EZ A SCRIPT (L15-D16):
# mire ez lefut, a `.ci/` és a kapu-scriptek már a friss példányból származnak.
# A fordított sorrend azt írná elő, hogy a futó script a SAJÁT fájlját cserélje
# ki maga alatt (`shutil.copy` helyben ír, a bash pedig bájt-eltolás szerint
# olvas tovább).
#
# 🔴 A VERDIKT A DETERMINISZTIKUS KAPUKTÓL JÖN, NEM AZ ÁGENSTŐL. Az ágens kilépő
# kódja nem verdikt: a legtöbb CLI `0`-val lép ki akkor is, ha a munka rosszul
# sikerült. Ezért a kilépő kódot a `report-gate-check.py` / `validate-gate-check.py`
# adja — ugyanaz az elv, mint a `cycle-status.md`-nél: a tényt a bizonyítékból
# vezetjük le, nem önbevallásból. EZ TESZI A NÉGY PLATFORMOT VÁLLALHATÓVÁ: egy
# elavult kapcsoló így HANGOS bukást okoz, nem csendben rossz eredményt.
#
# 🔴 NEM-INTERAKTÍV SZERZŐDÉS: a kérdés = STOP. Ha a skill kérdezni akar, a kérdés
# a ciklusmappa `*-questions.md` fájljába kerül, megy az értesítés, és ez az
# adapter `exit 2`-vel tér vissza. A PR nyitva marad, a fejlesztő a saját gépén
# folytatja. Kitalált válasz gépi futtatásban észrevétlen marad — nincs ember a
# hurokban, aki észrevegye.
#
# A HÁROM NEHÉZ RÉSZ (ezek döntik el, hogy egy ágens tényleg futtatható-e CI-ben,
# nem a `-p` flag megléte):
#   1. Hitelesítés — előfizetéses, böngészős bejelentkezés CI-futtatón NEM
#      működik: API-kulcs vagy szolgáltatás-fiók kell, tokenenkénti költséggel.
#      Ez gyakran nem technikai, hanem beszerzési kérdés — a `00` tisztázza.
#   2. Engedély-modell — CI-ben nincs, aki jóváhagyja a shell-parancsokat:
#      előre engedélyezett eszköz-lista kell, platformonként más alakban.
#   3. A verdikt forrása — lásd fent.
#
# ⚠ A CLI-kapcsolók gyorsan változnak. Ezért van `--selftest`: a `00-init-project`
# futtatja a projekt indításakor, hogy az elavulás a PROJEKT INDÍTÁSAKOR
# derüljön ki, ne éles PR-en.
#
# ── MÉRÉS (2026-09-22, éles CLI-kkel) ────────────────────────────────────────
#   claude-code  2.1.278       `claude -p "<prompt>" --permission-mode acceptEdits`
#                              ✓ nem-interaktív, mérve: a prompt lefut, exit 0
#   cursor       2026.08.11    `cursor-agent -p "<prompt>" --force`  (a `--yolo` alias)
#                              ✓ van print mód · ⚠ CI-ben `CURSOR_API_KEY` KELL, és
#                              🔴 HITELESÍTÉSI HIBA UTÁN IS `exit 0`-val lép ki
#                              („Authentication required…") — ez élőben igazolja,
#                              hogy az ágens exit kódja NEM verdikt (L13-D13)
#   copilot      1.0.80        `copilot -p "<prompt>" --allow-all-tools`
#                              ✓ nem-interaktív mód dokumentálva
#   antigravity  1.107.0       🔴 NINCS headless mód: a CLI egy VS Code-szerű
#                              szerkesztő, az `antigravity chat "<prompt>"` GUI
#                              chat-session-t NYIT. CI-futtatón (display nélkül)
#                              ez nem használható — ott a `CI agent: command` ág a
#                              becsületes válasz (pl. a platform saját, esemény-
#                              vezérelt integrációja a PR-en).

set -u

CONVENTIONS="${AS_CONVENTIONS:-conventions.md}"
CI_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON_BIN="${AS_PYTHON:-python3}"

# ── BUILD-TIME BEDRÓTOZOTT ÉRTÉKEK (L15-D9) ──────────────────────────────────
# A telepítő a `--ci-agent` / `--ci-agent-command` flagből cseréli le a két
# helyőrzőt. Ha a helyőrző megmarad, a script NEM találgat: beszédes hibával áll
# meg. Ez szándékos — a futásidejű markdown-parszolás pont az a függőség, ami
# egy átformázott szekció után NÉMÁN üres értéket adott, a legdrágább ponton.
CI_AGENT="__BS_CI_AGENT__"
CI_AGENT_COMMAND_BUILTIN="__BS_CI_AGENT_COMMAND__"

log()  { printf '%s\n' "$*"; }
warn() { printf '%s\n' "$*" >&2; }

usage() {
  cat <<'USAGE'
Használat:
  .ci/ci-run-skill.sh <skill-név> [<ciklus-útvonal>]
  .ci/ci-run-skill.sh --resolve-cycle     # csak kiírja a PR diffjéből feloldott ciklust
  .ci/ci-run-skill.sh --agent             # csak kiírja a bedrótozott CI-ágens nevét
  .ci/ci-run-skill.sh --selftest

A ciklus-útvonal elhagyható: ilyenkor a PR diffjéből oldódik fel (L15-D1).
Env: AS_BASE_REF (a PR cél-ága) · AS_HEAD_REF (a forrás-ág, cross-check)

Skill-nevek: as-create-pr | as-review | as-merge | as-dev-test | as-review-and-merge
Kilépő kód: 0 = zöld · 1 = bukás · 2 = emberi döntés kell (vagy használati hiba)
USAGE
}

# ── a platform scripts-mappa felderítése (CE13) ──────────────────────────────
# A script a `.ci/`-ben él, a kapu-scriptek viszont a platform ágens-mappájában
# (`.claude/scripts`, `.cursor/scripts`, …) — a kettő NEM ugyanaz a hely. A
# `AS_SCRIPTS_DIR` felülbírálásként marad, de ne kelljen beállítani: az öt ismert
# helyet végigpróbáljuk a projekt gyökerétől (a `.ci/` szülőmappájától) indulva.
PROJECT_ROOT="${AS_PROJECT_ROOT:-$(cd "${CI_DIR}/.." && pwd)}"

resolve_scripts_dir() {
  if [ -n "${AS_SCRIPTS_DIR:-}" ]; then
    printf '%s' "${AS_SCRIPTS_DIR}"
    return 0
  fi
  local d
  for d in .claude/scripts .cursor/scripts .agents/scripts .codex/scripts .github/scripts; do
    if [ -f "${PROJECT_ROOT}/${d}/validate-gate-check.py" ]; then
      printf '%s' "${PROJECT_ROOT}/${d}"
      return 0
    fi
  done
  return 1
}

SCRIPT_DIR="$(resolve_scripts_dir)" || SCRIPT_DIR=""

# ── a ciklus feloldása a PR DIFFJÉBŐL (L15-D1) ───────────────────────────────
# Nem a branch-névből: az konfigurálható (BD8 — Jira-prefix, szervezeti szabály),
# a mappanév viszont mindig tiszta, és a keret végig mappa → branch irányban képez
# le. Nem a PR címéből: azt ember írja, és a kiolvasása szolgáltató-CLI-t kér. A
# diff CSAK gitet igényel, és BIZONYÍTÉK, nem önbevallás.
#
# 🔴 A HÁROM PONT (`...`) KÖTELEZŐ: a ciklusvég behozza a fő branch-et a ciklus
# ágába, és két ponttal a fő branch SAJÁT változásai — köztük más ciklusok
# `specs/` mappái — is bejönnének: a feloldás azonnal kétértelmű lenne.
#
# A base-ref forrása: AS_BASE_REF → origin/HEAD → `main`. A `conventions.md`
# `## Merge stratégia` szekcióját SZÁNDÉKOSAN nem olvassuk: a neve projekt-nyelvű.
resolve_base_ref() {
  local v="${AS_BASE_REF:-}"
  if [ -n "$v" ]; then printf '%s' "${v#refs/heads/}"; return 0; fi
  local head
  head="$(git symbolic-ref --quiet --short refs/remotes/origin/HEAD 2>/dev/null)" || head=""
  if [ -n "$head" ]; then printf '%s' "${head#origin/}"; return 0; fi
  printf 'main'
}

resolve_cycle() {
  local base base_ref found count
  base="$(resolve_base_ref)"
  git fetch --quiet origin "$base" >/dev/null 2>&1 || true

  base_ref="origin/${base}"
  if ! git rev-parse --verify --quiet "$base_ref" >/dev/null 2>&1; then
    base_ref="$base"
    if ! git rev-parse --verify --quiet "$base_ref" >/dev/null 2>&1; then
      warn "HIBA: a base branch nem oldható fel: '${base}'."
      warn "      Állítsd be a AS_BASE_REF-et, vagy klónozz teljes mélységgel (fetch-depth: 0)."
      return 2
    fi
  fi

  # A `cycle-NN_quick-flow_<név>` (QF22) mappanév is `cycle-`-szel kezdődik.
  found="$(git diff --name-only "${base_ref}...HEAD" 2>/dev/null \
            | awk -F/ 'NF>=3 && $1=="specs" && $2 ~ /^cycle-/ {print $1"/"$2}' \
            | sort -u)"
  count="$(printf '%s\n' "$found" | grep -c . || true)"

  case "$count" in
    1)
      # Cross-check, NEM forrás: ha a branch-név hordoz `cycle-NN`-t, egyezzen.
      local branch bnum cnum
      branch="${AS_HEAD_REF:-$(git branch --show-current 2>/dev/null || true)}"
      branch="${branch#refs/heads/}"
      bnum="$(printf '%s' "$branch" | sed -n 's/.*cycle-\([0-9][0-9]*\).*/\1/p')"
      cnum="$(printf '%s' "$found"  | sed -n 's/.*cycle-\([0-9][0-9]*\).*/\1/p')"
      if [ -n "$bnum" ] && [ -n "$cnum" ] && [ "$((10#$bnum))" != "$((10#$cnum))" ]; then
        warn "HIBA: a branch-név cycle-${bnum}-et mond, a diff viszont ${found}."
        warn "      Rossz cél-branchre nyitott PR? (exit 2)"
        return 2
      fi
      printf '%s' "$found"; return 0 ;;
    0)
      warn "HIBA: a(z) ${base_ref}...HEAD diff egyetlen specs/cycle-*/ mappát sem érint."
      warn "      Ez nem alespec-ciklus PR-je — a pipeline szűrőjének ki kellett volna zárnia."
      return 2 ;;
    *)
      warn "HIBA: a diff ${count} ciklusmappát érint — EGY PR = EGY CIKLUS:"
      printf '%s\n' "$found" | while IFS= read -r line; do warn "        ${line}"; done
      return 2 ;;
  esac
}

# ── a `## Review and merge` szekció egy mezője (ANGOL literál, L13-D2) ────────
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

# A `CI agent` mező MEGSZŰNT (L15-D9) — az ágenst a telepítő drótozza be. A
# `CI agent command` mező viszont MARAD, FELÜLBÍRÁLÁSKÉNT: a `command` ág
# sablonja a projekté, és egy CI-recept megváltozása ne igényeljen
# újratelepítést.
ci_agent() {
  case "$CI_AGENT" in
    __BS_*)
      warn 'HIBA: a CI-ágens NINCS bedrótozva ebbe a scriptbe.'
      warn '      Ezt a példányt nem a telepítő írta ki. Futtasd:'
      warn '        ./install.sh --platform <p> --path <projekt> --force \'
      warn '                     --sdd-mode centralized --ci-agent <claude-code|cursor|copilot|command>'
      return 2 ;;
  esac
  printf '%s' "$CI_AGENT"
}

ci_agent_command() {
  local v; v="$(rm_field "CI agent command")"
  if [ -n "${v:-}" ]; then printf '%s' "$v"; return 0; fi
  case "$CI_AGENT_COMMAND_BUILTIN" in
    __BS_*) printf '%s' '' ;;
    *)      printf '%s' "$CI_AGENT_COMMAND_BUILTIN" ;;
  esac
}

# ── az ágens indítása — platformonként MÁS, a szerződés AZONOS ───────────────
# A prompt szövegében a skill hívása áll: ugyanaz, mintha egy ember beírná, hogy
# `/as-review input: @specs/cycle-NN-…` — csak a beírás helyett a parancs
# argumentuma hordozza.
agent_command_for() {
  local agent="$1" prompt="$2"
  case "$agent" in
    claude-code)
      printf 'claude -p %q --permission-mode acceptEdits' "$prompt" ;;
    cursor)
      printf 'cursor-agent -p %q --force' "$prompt" ;;
    copilot)
      printf 'copilot -p %q --allow-all-tools' "$prompt" ;;
    antigravity)
      # 🔴 MÉRVE (1.107.0): nincs headless mód — az `antigravity chat` GUI
      # chat-session-t nyit, tehát CI-futtatón nem futtatható. A parancsot
      # megépítjük (interaktív gépen használható), de a selftest KIMONDJA a
      # korlátot: kipróbálatlan/alkalmatlan ágenst csendben beleírni nem szabad.
      # (Az Antigravity allowlistje ráadásul PREFIX-ILLESZTÉSES, és a `$( )`
      # parancs-behelyettesítés NEM engedélyezhető — ezért nincs a keret
      # parancsaiban sem, lásd a merge-ág `HEAD..origin/main` alakját.)
      printf 'antigravity chat %q --mode agent' "$prompt" ;;
    command)
      local tmpl; tmpl="$(ci_agent_command)"
      if [ -z "$tmpl" ]; then
        warn 'HIBA: a bedrótozott CI-ágens `command`, de nincs parancs-sablon.'
        warn '      Vagy a telepítő `--ci-agent-command "<sablon {prompt} helyőrzővel>"` flagje,'
        warn '      vagy a conventions.md `## Review and merge` szekciójának `CI agent command`'
        warn '      mezője adja meg (az utóbbi FELÜLBÍRÁLJA a bedrótozottat).'
        return 2
      fi
      # A sablonban a `{prompt}` helyőrző a skill-hívás szövegére oldódik.
      printf '%s' "${tmpl//\{prompt\}/$prompt}" ;;
    *)
      warn "HIBA: ismeretlen, bedrótozott CI-ágens: '${agent}'. Megengedett: claude-code | cursor | copilot | antigravity | command"
      return 2 ;;
  esac
}

# ── a VERDIKT: determinisztikus kapuk, nem az ágens exit kódja ───────────────
run_gates() {
  local skill="$1" cycle="$2" rc=0

  # A verdikt a kapuktól jön — ha a kapu-scripteket nem találjuk, NEM esünk
  # vissza az ágens kilépő kódjára: az a csendes, hamis zöld útja.
  if [ -z "$SCRIPT_DIR" ]; then
    warn 'HIBA: a platform scripts-mappa nem található (.claude/scripts, .cursor/scripts,'
    warn '      .agents/scripts, .codex/scripts, .github/scripts). Telepítve van a keret'
    warn '      ebbe a checkoutba? Felülbírálás: AS_SCRIPTS_DIR=<mappa>'
    return 2
  fi

  # Nem-interaktív szerződés: ha a skill kérdést hagyott a lemezen, EMBERI
  # DÖNTÉS kell — a kapuk eredményétől függetlenül (L13-D12).
  if ls "${cycle}"/*-questions.md >/dev/null 2>&1; then
    for q in "${cycle}"/*-questions.md; do
      if grep -q '^- \[ \]' "$q" 2>/dev/null || [ -s "$q" ]; then
        warn "A skill kérdést hagyott: ${q} — emberi döntés kell (exit 2)."
        return 2
      fi
    done
  fi

  case "$skill" in
    as-review)
      "$PYTHON_BIN" "${SCRIPT_DIR}/validate-gate-check.py" "$cycle" \
        --review-only --require-ci-review || rc=1
      ;;
    as-merge|as-review-and-merge)
      "$PYTHON_BIN" "${SCRIPT_DIR}/validate-gate-check.py" "$cycle" --review-only || rc=1
      if [ -d "${cycle}/test-report/post-merge" ]; then
        "$PYTHON_BIN" "${SCRIPT_DIR}/report-gate-check.py" "$CONVENTIONS" "$cycle" \
          --report-subdir test-report/post-merge || rc=1
      else
        warn 'A test-report/post-merge/ kör-mappa nem jött létre — a VP2 kör nem futott le.'
        rc=1
      fi
      ;;
    as-dev-test)
      if [ -d "${cycle}/test-report/dev-test" ]; then
        "$PYTHON_BIN" "${SCRIPT_DIR}/report-gate-check.py" "$CONVENTIONS" "$cycle" \
          --report-subdir test-report/dev-test || rc=1
      else
        warn 'A test-report/dev-test/ kör-mappa nem jött létre — a VP3 kör nem futott le.'
        rc=1
      fi
      ;;
    as-create-pr)
      # A PR MEGLÉTE a bizonyíték. Ha nincs elérhető szolgáltató-CLI, ezt nem
      # tudjuk gépiesen eldönteni — ilyenkor emberi döntés kell, nem vaktában
      # zöld: a csendes átengedés itt a legdrágább hiba.
      if command -v gh >/dev/null 2>&1; then
        gh pr view --json state >/dev/null 2>&1 || rc=1
      elif command -v glab >/dev/null 2>&1; then
        glab mr view >/dev/null 2>&1 || rc=1
      else
        warn 'Nincs gh/glab a futtatón — a PR megléte gépiesen nem ellenőrizhető.'
        return 2
      fi
      ;;
    *)
      warn "HIBA: ismeretlen skill: '${skill}'"
      return 2 ;;
  esac
  return $rc
}

selftest() {
  local agent rc=0
  log "ci-run-skill.sh --selftest"
  log "  · conventions.md: ${CONVENTIONS}"
  log "  · a .ci/ mappa:   ${CI_DIR}"
  agent="$(ci_agent)" || return 2
  log "  · CI agent (build-time bedrótozva): ${agent}"

  local cmd
  cmd="$(agent_command_for "$agent" '/as-review input: @specs/cycle-00-selftest')" || return 2
  log "  · a felépített parancs: ${cmd}"

  if [ "$agent" = "antigravity" ]; then
    warn '  ✗ az antigravity CLI (1.107.0) NEM ismer headless módot: az `antigravity chat`'
    warn '    GUI chat-session-t nyit, ami egy CI-futtatón (display nélkül) nem fut le.'
    warn '    Központosított úton válaszd a `CI agent: command` ágat, vagy a platform saját,'
    warn '    esemény-vezérelt PR-integrációját. Interaktív gépen a felépített parancs jó.'
    rc=2
  fi

  local exe="${cmd%% *}"
  if ! command -v "$exe" >/dev/null 2>&1; then
    warn "  ✗ a(z) '${exe}' parancs nem található a PATH-on."
    warn "    Ez a leggyakoribb bukási ok, és SZÁNDÉKOSAN itt derül ki, nem éles PR-en."
    rc=2
  else
    log "  ✓ a(z) '${exe}' elérhető: $(command -v "$exe")"
  fi

  # A kapu-scriptek megléte — a verdikt ezektől jön, nem az ágenstől.
  if [ -z "$SCRIPT_DIR" ]; then
    warn '  ✗ a platform scripts-mappa nem található a projekt gyökerétől indulva'
    warn "    (${PROJECT_ROOT}) — enélkül a verdikt az ágens exit kódjára esne vissza."
    warn '    Felülbírálás: AS_SCRIPTS_DIR=<mappa>'
    rc=2
  else
    log "  ✓ scripts-mappa: ${SCRIPT_DIR}"
    local missing=0
    for s in validate-gate-check.py report-gate-check.py; do
      if [ -f "${SCRIPT_DIR}/${s}" ]; then
        log "  ✓ kapu-script: ${s}"
      else
        warn "  ✗ hiányzó kapu-script: ${s} — enélkül a verdikt az ágens exit kódjára esne vissza"
        missing=1
      fi
    done
    [ "$missing" -eq 0 ] || rc=2
  fi

  case "$agent" in
    cursor)
      if [ -z "${CURSOR_API_KEY:-}" ]; then
        warn '  ⚠ a CURSOR_API_KEY nincs beállítva — a cursor-agent CI-ben enélkül'
        warn '    „Authentication required" hibát ír, DE `exit 0`-val lép ki (mérve).'
        warn '    A verdikt ezért jön a kapuktól, nem az ágenstől.'
      else
        log '  ✓ CURSOR_API_KEY beállítva'
      fi ;;
  esac

  log ""
  log "  ⚠ A hitelesítést ez a selftest NEM tudja ellenőrizni: egy előfizetéses,"
  log "    böngészős bejelentkezés a te gépeden működik, a CI-futtatón nem. Éles"
  log "    használat előtt futtasd le ezt a scriptet MAGÁN A CI-N is, egy próba-ciklussal."
  return $rc
}

main() {
  case "${1:-}" in
    --selftest) selftest; exit $? ;;
    --resolve-cycle)
      local resolved
      resolved="$(resolve_cycle)" || exit 2
      printf '%s\n' "$resolved"; exit 0 ;;
    --agent)
      ci_agent || exit 2
      printf '\n'; exit 0 ;;
    -h|--help|"") usage; exit 2 ;;
  esac

  local skill="$1" cycle="${2:-}"
  if [ -z "$cycle" ]; then
    cycle="$(resolve_cycle)" || exit 2
    log "ci-run-skill.sh — a ciklus a PR diffjéből feloldva (L15-D1): ${cycle}"
  fi
  if [ ! -d "$cycle" ]; then warn "HIBA: nincs ilyen ciklusmappa: ${cycle}"; exit 2; fi

  local agent cmd
  agent="$(ci_agent)" || exit 2
  cmd="$(agent_command_for "$agent" "/${skill} input: @${cycle}")" || exit 2

  log "ci-run-skill.sh — skill: ${skill} · ciklus: ${cycle} · ágens: ${agent}"
  log "  · indítás: ${cmd}"
  local agent_rc=0
  eval "$cmd" || agent_rc=$?
  log "  · az ágens kilépő kódja: ${agent_rc} — EZ NEM VERDIKT (L13-D13)."

  local rc=0
  run_gates "$skill" "$cycle" || rc=$?
  case $rc in
    0) log "  ✓ a determinisztikus kapuk zöldek — exit 0" ;;
    1) log "  ✗ kapu-bukás — exit 1" ;;
    2) log "  · emberi döntés kell — exit 2" ;;
  esac
  exit $rc
}

main "$@"
