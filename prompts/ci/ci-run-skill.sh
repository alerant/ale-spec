#!/usr/bin/env bash
# ci-run-skill.sh — a központosított SDD adaptere.
#
#   .ci/ci-run-skill.sh <skill-név> [<ciklus-útvonal>] [--folder <mappa>] [--no-fix]
#   .ci/ci-run-skill.sh --resolve-cycle
#   .ci/ci-run-skill.sh --agent
#   .ci/ci-run-skill.sh --selftest
#
#     → artefaktumok a lemezen (riport, cycle-status.md)
#     → exit 0 = zöld · exit 1 = bukás · exit 2 = emberi döntés kell
#
# A VALIDÁLÁS A PR KÖRÉBEN: `as-validate` — a ciklus típusa szerint a teljes flow
# `as-validate`-je (van `plan.md`) vagy az `as-validate-quick-flow` (van
# `spec-plan.md`). A két hívói paraméter a skill-hívás szövegébe kerül, a
# telepített skill PROMPT-nyelvén: `--folder pr-validate` → `kör-mappa: pr-validate`
# (`round-folder:`), `--no-fix` → `javíthat: nem` (`may-fix: no`). Más PR-specifikus
# ág a skillben nincs: ugyanaz fut, mint a fejlesztő gépén.
#
# A CI MINDIG ezt hívja; hogy mögötte melyik ágens fut, azt a TELEPÍTŐ drótozza
# be (`--ci-agent`) — NEM a `conventions.md` egy mezője. Egy új platform
# támogatása EGYETLEN FÁJL bővítése, és a skillek törzse változatlan marad.
#
# 🔴 A HELYE: a PROJEKT GYÖKERÉBEN LÉVŐ `.ci/` MAPPA (CE13). Nem az
# ágens-mappa alatt, mert (a) a pipeline-fájl fix helyen él, az ágens-mappa
# viszont platformonként más (`.claude/` · `.cursor/` · `.agents/` · `.codex/` ·
# `.github/`), és (b) a tartalma ÁGENS-specifikus, nem platform-specifikus. A
# `.ci/` KERET-TULAJDON: az `install.sh` írja és újratelepítéskor FELÜLÍRJA —
# ne szerkeszd. Ami a projekté (titkok, runner pool, szervezeti szabály), az a
# pipeline-fájlban él, amit a telepítő nem hoz létre és soha nem ír felül.
#
# 🔴 A KLÓNOZÁST ÉS A TELEPÍTÉST A PIPELINE VÉGZI, NEM EZ A SCRIPT:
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
# ⚠ A CLI-kapcsolók gyorsan változnak. Ezért van `--selftest`: a `00-project-setup`
# futtatja a projekt indításakor, hogy az elavulás a PROJEKT INDÍTÁSAKOR
# derüljön ki, ne éles PR-en.
#
# ── MÉRÉS (2026-09-22, éles CLI-kkel) ────────────────────────────────────────
#   claude-code  2.1.278       `claude -p "<prompt>" --permission-mode acceptEdits --allowedTools <szűk lista>`
#                              ✓ nem-interaktív, mérve: a prompt lefut, exit 0
#   cursor       2026.08.11    `cursor-agent -p "<prompt>" --force`  (a `--yolo` alias)
#                              ✓ van print mód · ⚠ CI-ben `CURSOR_API_KEY` KELL, és
#                              🔴 HITELESÍTÉSI HIBA UTÁN IS `exit 0`-val lép ki
#                              („Authentication required…") — ez élőben igazolja,
#                              hogy az ágens exit kódja NEM verdikt
#   copilot      1.0.80        `copilot -p "<prompt>" --allow-all-tools`
#                              ✓ nem-interaktív mód dokumentálva
#   antigravity  1.107.0       🔴 CI-ágensként NINCS bekötve. A mérés az IDE-
#                (IDE-bináris)  binárisra szólt: az `antigravity chat "<prompt>"`
#                              GUI chat-session-t NYIT, CI-futtatón (display
#                              nélkül) nem használható. Az `agy` CLI-nek VAN
#                              headless módja (mérve 2026-10-06, agy 1.3.0:
#                              `agy -p`, JSON-kimenet, kijelző nélkül is), de ez
#                              az adapter még nem kezeli, és a hitelesítése CI-
#                              futtatón nem mért — addig a `CI agent: command` ág
#                              a becsületes válasz (pl. a platform saját, esemény-
#                              vezérelt integrációja a PR-en).

set -u

CONVENTIONS="${AS_CONVENTIONS:-conventions.md}"
CI_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON_BIN="${AS_PYTHON:-python3}"

# ── BUILD-TIME BEDRÓTOZOTT ÉRTÉKEK ──────────────────────────────────
# A telepítő a `--ci-agent` / `--ci-agent-command` flagből cseréli le a két
# helyőrzőt. Ha a helyőrző megmarad, a script NEM találgat: beszédes hibával áll
# meg. Ez szándékos — a futásidejű markdown-parszolás pont az a függőség, ami
# egy átformázott szekció után NÉMÁN üres értéket adott, a legdrágább ponton.
CI_AGENT="__BS_CI_AGENT__"
CI_AGENT_COMMAND_BUILTIN="__BS_CI_AGENT_COMMAND__"
CI_PROMPT_LANG="__BS_PROMPT_LANG__"

FOLDER=""
NO_FIX=0

log()  { printf '%s\n' "$*"; }
warn() { printf '%s\n' "$*" >&2; }

usage() {
  cat <<'USAGE'
Használat:
  .ci/ci-run-skill.sh <skill-név> [<ciklus-útvonal>] [--folder <mappa>] [--no-fix]
  .ci/ci-run-skill.sh --resolve-cycle     # csak kiírja a PR diffjéből feloldott ciklust
  .ci/ci-run-skill.sh --agent             # csak kiírja a bedrótozott CI-ágens nevét
  .ci/ci-run-skill.sh --selftest

A ciklus-útvonal elhagyható: ilyenkor a PR diffjéből oldódik fel.
Env: AS_BASE_REF (a PR cél-ága) · AS_HEAD_REF (a forrás-ág, cross-check)

Skill-nevek: as-create-pr | as-validate | as-validate-quick-flow | as-merge
  as-validate          a ciklus típusa szerint: `plan.md` → as-validate,
                       `spec-plan.md` → as-validate-quick-flow
  --folder <mappa>     a validálás kör-mappája (a PR körében: pr-validate)
  --no-fix             a validálás nem javíthat (forkból nyitott PR)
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

# ── a ciklus feloldása a PR DIFFJÉBŐL ───────────────────────────────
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

# ── a `## Review and merge` szekció egy mezője (ANGOL literál) ────────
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

# A `CI agent` mező MEGSZŰNT — az ágenst a telepítő drótozza be. A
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
  # Az üres-jelölő (`—` / `-` / `n/a` / `none`) és a sablon dőlt helyőrzője
  # (`_(…)_`) azt jelenti: NINCS felülbírálás — nem parancs.
  case "${v:-}" in
    ""|"—"|"–"|"-"|"n/a"|"N/A"|"none"|_\(*) v="" ;;
  esac
  if [ -n "${v:-}" ]; then printf '%s' "$v"; return 0; fi
  case "$CI_AGENT_COMMAND_BUILTIN" in
    __BS_*) printf '%s' '' ;;
    *)      printf '%s' "$CI_AGENT_COMMAND_BUILTIN" ;;
  esac
}

# ── az ágens indítása — platformonként MÁS, a szerződés AZONOS ───────────────
# A prompt szövegében a skill hívása áll: ugyanaz, mintha egy ember beírná, hogy
# `/as-validate input: @specs/cycle-NN-…` — csak a beírás helyett a parancs
# argumentuma hordozza.
agent_command_for() {
  local agent="$1" prompt="$2"
  case "$agent" in
    claude-code)
      # Engedélylista: CI-ben nincs, aki jóváhagyja a shell-parancsokat, és egy nem
      # megbízott checkoutban a projekt `.claude/settings.json`-ja figyelmen kívül
      # marad — a lista tehát a PARANCSBAN él. Szándékosan szűk: fájl-eszközök, a
      # keret scriptjei és a tesztek (`python3 …`), és csak a HELYI git-műveletek
      # (a push, a pipa és a merge a pipeline-é, nem az ágensé). A projekt saját
      # teszt-parancsait az `AS_CI_ALLOWED_TOOLS` env var egészíti ki (vesszővel
      # elválasztva, pl. `Bash(npm test*),Bash(npx playwright*)`). Bezárt, eldobható
      # futtató környezet ajánlott (docs: centralized-ci.md).
      local tools="Read,Edit,Write,Glob,Grep,Bash(python3 *),Bash(git status*),Bash(git diff*),Bash(git log*),Bash(git show*),Bash(git add *),Bash(git commit *),Bash(git rev-parse*),Bash(git ls-files*)"
      [ -n "${AS_CI_ALLOWED_TOOLS:-}" ] && tools="${tools},${AS_CI_ALLOWED_TOOLS}"
      printf 'claude -p %q --permission-mode acceptEdits --allowedTools %q' "$prompt" "$tools" ;;
    cursor)
      printf 'cursor-agent -p %q --force' "$prompt" ;;
    copilot)
      printf 'copilot -p %q --allow-all-tools' "$prompt" ;;
    antigravity)
      # 🔴 MÉRVE (az IDE-bináris, 1.107.0): az `antigravity chat` GUI
      # chat-session-t nyit, tehát CI-futtatón nem futtatható. (Az `agy` CLI
      # headless módját — `agy -p` — ez az adapter még nem kezeli.) A parancsot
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

# A validálás két hívói paramétere a skill-hívás szövegében, a telepített skill
# PROMPT-nyelvén (a skill a saját nyelvén ismeri fel a szót). Ha a nyelv nincs
# bedrótozva (nem a telepítő írta ki ezt a példányt), mindkét alak megy.
validate_params() {
  local out="" folder="${FOLDER:-validate}"
  case "$CI_PROMPT_LANG" in
    hu) [ "$folder" != validate ] && out="${out} kör-mappa: ${folder}"
        [ "$NO_FIX" -eq 1 ] && out="${out} javíthat: nem" ;;
    en) [ "$folder" != validate ] && out="${out} round-folder: ${folder}"
        [ "$NO_FIX" -eq 1 ] && out="${out} may-fix: no" ;;
    *)  [ "$folder" != validate ] && out="${out} kör-mappa: ${folder} (round-folder: ${folder})"
        [ "$NO_FIX" -eq 1 ] && out="${out} javíthat: nem (may-fix: no)" ;;
  esac
  printf '%s' "$out"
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
  # DÖNTÉS kell — a kapuk eredményétől függetlenül.
  if ls "${cycle}"/*-questions.md >/dev/null 2>&1; then
    for q in "${cycle}"/*-questions.md; do
      if grep -q '^- \[ \]' "$q" 2>/dev/null || [ -s "$q" ]; then
        warn "A skill kérdést hagyott: ${q} — emberi döntés kell (exit 2)."
        return 2
      fi
    done
  fi

  case "$skill" in
    as-validate|as-validate-quick-flow)
      # Előbb a kimenet besorolása (a bukás-számlálóból és a hibaleírásból): a
      # megállás oka dönti el, bukás-e (exit 1) vagy emberi döntés (exit 2).
      local vargs=(verdict "$cycle" --folder "$FOLDER") vr=0
      [ "$NO_FIX" -eq 1 ] && vargs+=(--no-fix)
      "$PYTHON_BIN" "${SCRIPT_DIR}/pr-round.py" "${vargs[@]}" || vr=$?
      case "$vr" in
        0) ;;
        1) return 1 ;;
        *) return 2 ;;
      esac
      # Zöld teljes kör: a determinisztikus kapuk mondják ki a PASS-t (review-tábla,
      # RUN1, DoD, a kör artefaktumai) — nem az ágens önbevallása.
      local gargs=("$cycle" --folder "$FOLDER" --require-review)
      [ "$skill" = "as-validate" ] && gargs+=(--require-test-review)
      "$PYTHON_BIN" "${SCRIPT_DIR}/validate-gate-check.py" "${gargs[@]}" || rc=1
      ;;
    as-merge)
      # A merge-kapu: a PR körének utolsó lezárt köre (kihagyáskor a `skipped.md`
      # mutatóján át a helyi validálás utolsó köre) — nincs nyitott Must fix.
      "$PYTHON_BIN" "${SCRIPT_DIR}/validate-gate-check.py" "$cycle" --review-only \
        --folder pr-validate || rc=1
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
  cmd="$(agent_command_for "$agent" '/as-validate input: @specs/cycle-00-selftest')" || return 2
  log "  · a felépített parancs: ${cmd}"

  if [ "$agent" = "antigravity" ]; then
    warn '  ✗ az antigravity CI-ágensként nincs bekötve: az `antigravity chat` (az IDE-bináris)'
    warn '    GUI chat-session-t nyit, ami egy CI-futtatón (display nélkül) nem fut le; az'
    warn '    `agy -p` headless módját ez az adapter még nem kezeli.'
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
    for s in validate-gate-check.py report-gate-check.py pr-round.py; do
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
    copilot)
      # A Copilot a skilleket a `.github/skills/` alól olvassa, a hívásukkor. A régi
      # alakot (`.github/instructions/as-*.instructions.md`) minden munkamenetbe
      # statikusan betölti, és a CLI a kontextus-keret túllépése miatt el sem indul —
      # ezt itt kell elkapni, az első drága futás előtt.
      if command -v copilot >/dev/null 2>&1; then
        local listing src stale=""
        if listing="$(cd "$PROJECT_ROOT" && copilot instruction list 2>&1)"; then
          while IFS= read -r src; do
            [ -f "${PROJECT_ROOT}/${src}" ] || continue
            if head -c 2000 "${PROJECT_ROOT}/${src}" | grep -q 'alespec'; then
              stale="${stale} ${src}"
            fi
          done < <(printf '%s\n' "$listing" | sed -n 's/^[[:space:]]*from[[:space:]]\{1,\}//p')
          if [ -n "$stale" ]; then
            warn '  ✗ a `copilot instruction list` keretfájlt sorol statikusan betöltött utasításként'
            warn "    (a régi telepítési alak):${stale}"
            warn '    Telepíts újra (a telepítő eltávolítja őket; a skillek a .github/skills/ alatt élnek).'
            rc=2
          else
            log '  ✓ copilot: nincs statikusan betöltött keret-utasításfájl'
          fi
        else
          warn '  ⚠ a `copilot instruction list` nem futott le — a statikus utasítások nem ellenőrizhetők'
        fi
        if listing="$(cd "$PROJECT_ROOT" && copilot skill list 2>&1)"; then
          if printf '%s\n' "$listing" | grep -Eq '^[[:space:]]*as-validate[[:space:]]+-[[:space:]]'; then
            log '  ✓ copilot: a `copilot skill list` ismeri az as-validate skillt'
          else
            warn '  ✗ a `copilot skill list` nem ismeri az as-validate skillt — a CI a skillt név'
            warn '    szerint hívja. Telepíts újra: ./install.sh --platform copilot --path <projekt> --force'
            rc=2
          fi
        else
          warn '  ⚠ a `copilot skill list` nem futott le — a skillek nem ellenőrizhetők'
        fi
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

  local skill="$1" cycle=""
  shift
  while [ $# -gt 0 ]; do
    case "$1" in
      --folder) FOLDER="${2:-}"; shift ;;
      --no-fix) NO_FIX=1 ;;
      -*) warn "HIBA: ismeretlen kapcsoló: $1"; usage; exit 2 ;;
      *) cycle="$1" ;;
    esac
    shift
  done
  if [ -z "$cycle" ]; then
    cycle="$(resolve_cycle)" || exit 2
    log "ci-run-skill.sh — a ciklus a PR diffjéből feloldva: ${cycle}"
  fi
  if [ ! -d "$cycle" ]; then warn "HIBA: nincs ilyen ciklusmappa: ${cycle}"; exit 2; fi

  local params=""
  case "$skill" in
    as-validate|as-validate-quick-flow)
      # A ciklus típusa dönti el, melyik validáló skill fut.
      if [ -f "${cycle}/plan.md" ]; then skill=as-validate
      elif [ -f "${cycle}/spec-plan.md" ]; then skill=as-validate-quick-flow
      else warn "HIBA: a ciklusban nincs plan.md és spec-plan.md sem — nincs mit validálni"; exit 2
      fi
      params="$(validate_params)" ;;
    *)
      if [ -n "$FOLDER" ] || [ "$NO_FIX" -eq 1 ]; then
        warn "HIBA: a --folder és a --no-fix csak a validálásnak szól (as-validate)"; exit 2
      fi ;;
  esac
  [ -n "$FOLDER" ] || FOLDER=validate

  local agent cmd
  agent="$(ci_agent)" || exit 2
  cmd="$(agent_command_for "$agent" "/${skill} input: @${cycle}${params}")" || exit 2

  log "ci-run-skill.sh — skill: ${skill} · ciklus: ${cycle} · ágens: ${agent}"
  log "  · indítás: ${cmd}"
  local agent_rc=0
  # Az `AS_CI_RUN` jelzi a skill scriptjeinek, hogy CI-ben futnak (a
  # `main-ahead-check.py` ilyenkor nem ellenőriz: a fő branch épp előtte jött be).
  ( export AS_CI_RUN=1; eval "$cmd" ) || agent_rc=$?
  log "  · az ágens kilépő kódja: ${agent_rc} — EZ NEM VERDIKT."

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
