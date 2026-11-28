#!/usr/bin/env bash
# ci-run-skill.sh — a központosított SDD adaptere.
#
#   .ci/ci-run-skill.sh <skill-név> [<ciklus-útvonal>] [--folder <mappa>] [--no-fix]
#   .ci/ci-run-skill.sh --resolve-cycle
#   .ci/ci-run-skill.sh --agent
#   .ci/ci-run-skill.sh --scripts-dir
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
# vezetjük le, nem önbevallásból. EZ TESZI AZ ÖSSZES ÁGAT VÁLLALHATÓVÁ: egy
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
#   antigravity  1.3.0–1.3.3   `agy -p "<prompt>" --output-format stream-json --model <id>`
#                (az `agy` CLI)  ✓ kijelző, TTY és stdin nélkül is fut (mérve 2026-10-06);
#                              a slash-parancs és a skill kibomlik, a subagentek a
#                              telepített `agent.md`-ből indulnak. 🔴 ENGEDÉLY NÉLKÜLI
#                              ESZKÖZ → a lépés CSENDBEN kimarad, `exit 0` és
#                              `"status":"SUCCESS"` mellett — a jele a záró `result`
#                              esemény `denied_actions` tömbje; `"status":"ERROR"`
#                              is jött már `exit 0`-val. Ezért ez az ág a kilépő
#                              kódtól függetlenül a `result` eseményt értékeli.
#                              Az engedélyek a futtató FELHASZNÁLÓI `settings.json`-
#                              jában élnek (a CLI a repóból nem olvas engedélyt) —
#                              ezt a script fésüli össze a futás előtt. (Az IDE-
#                              bináris `antigravity chat` GUI-sessiont nyit, CI-ben
#                              nem fut — mérve 2026-09-22.)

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
# A fő ágens modellje és effortja (`models.json` → `<platform>.ci_agent`, a CLI saját
# azonosítója, nem tier; üres = nincs kapcsoló, a CLI alapértelmezése fut): `claude-code`
# → `--model` + `--effort`, `copilot` → `--model` + `--reasoning-effort`, `cursor` →
# `--model '<m>[effort=<e>]'`, `antigravity` → `--model` (a gondolkodási szint az azonosító
# része, effort nincs). Az `antigravity` ág engedély-módja (`rules` · `skip`,
# `--ci-agent-permissions`) a többi ágnál üres. Változtatás: `models.json`, újratelepítés.
CI_AGENT_MODEL="__BS_CI_AGENT_MODEL__"
CI_AGENT_EFFORT="__BS_CI_AGENT_EFFORT__"
CI_AGENT_PERMISSIONS="__BS_CI_AGENT_PERMISSIONS__"
case "$CI_AGENT_MODEL" in __BS_*) CI_AGENT_MODEL="" ;; esac
case "$CI_AGENT_EFFORT" in __BS_*) CI_AGENT_EFFORT="" ;; esac
case "$CI_AGENT_PERMISSIONS" in __BS_*|"") CI_AGENT_PERMISSIONS="rules" ;; esac
# A git-szolgáltató, BUILD-TIME bedrótozva (`--git-provider`): üresen a futtatóból ismerjük fel.
CI_PROVIDER="__BS_CI_PROVIDER__"
case "$CI_PROVIDER" in __BS_*) CI_PROVIDER="" ;; esac

FOLDER=""
NO_FIX=0

log()  { printf '%s\n' "$*"; }
warn() { printf '%s\n' "$*" >&2; }

# A szolgáltató felismerése — a `ci-status.sh` és a `ci-run-review-merge.sh` sorrendjével:
# AS_PROVIDER → a bedrótozott CI_PROVIDER → a futtató (TF_BUILD · GITHUB_ACTIONS · GITLAB_CI)
# → `gh` + token.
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

usage() {
  printf '%s\n' "$(ui_text cis_usage 'Használat:
  .ci/ci-run-skill.sh <skill-név> [<ciklus-útvonal>] [--folder <mappa>] [--no-fix]
  .ci/ci-run-skill.sh --resolve-cycle     # csak kiírja a PR diffjéből (beolvadt PR-en az ág nevéből) feloldott ciklust
  .ci/ci-run-skill.sh --agent             # csak kiírja a bedrótozott CI-ágens nevét
  .ci/ci-run-skill.sh --scripts-dir       # csak kiírja a kapu-scriptek mappáját (az ágens platformjáé előbb)
  .ci/ci-run-skill.sh --selftest

A ciklus-útvonal elhagyható: ilyenkor a PR diffjéből oldódik fel (beolvadt PR-en az ág nevéből).
Env: AS_BASE_REF (a PR cél-ága) · AS_HEAD_REF (a forrás-ág, cross-check)

Skill-nevek: as-create-pr | as-validate | as-validate-quick-flow
  as-validate          a ciklus típusa szerint: `plan.md` → as-validate,
                       `spec-plan.md` → as-validate-quick-flow
  --folder <mappa>     a validálás kör-mappája (a PR körében: pr-validate)
  --no-fix             a validálás nem javíthat (forkból nyitott PR)
Kilépő kód: 0 = zöld · 1 = bukás · 2 = emberi döntés kell (vagy használati hiba)')"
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
  # Előbb a bedrótozott ágens SAJÁT platform-mappája: egy repóban több platform
  # telepítése is commitolva lehet (pl. a fejlesztők `.claude/`-ja mellett a CI az
  # `.agents/`-et telepíti), és a kapuknak — az `antigravity` ágnál a szabálylistának
  # is — ugyanazokat a scripteket kell látniuk, mint amelyeket az ágens skilljei hívnak.
  local d own=""
  case "$CI_AGENT" in
    claude-code) own=.claude/scripts ;;
    cursor)      own=.cursor/scripts ;;
    copilot)     own=.github/scripts ;;
    antigravity) own=.agents/scripts ;;
  esac
  for d in $own .claude/scripts .cursor/scripts .agents/scripts .codex/scripts .github/scripts; do
    if [ -f "${PROJECT_ROOT}/${d}/validate-gate-check.py" ]; then
      printf '%s' "${PROJECT_ROOT}/${d}"
      return 0
    fi
  done
  return 1
}

SCRIPT_DIR="$(resolve_scripts_dir)" || SCRIPT_DIR=""

# A projekt nyelvén írt szöveg a telepített `lang-keys.json`-ból (a `lang_keys.py`-n
# át) — ugyanaz a segéd, mint a `ci-run-review-merge.sh`-ban. Hiányzó scripts-mappa
# vagy kulcs → a második argumentum (az alapértelmezett szöveg). A további
# argumentumok `név=érték` párok a szöveg `{név}` helyőrzőihez.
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
# Egy kivétel: ha a PR közben beolvadt (a HEAD a cél-ág őse, a különbség üres), a ciklus
# a PR ágának nevéből jön (`cycle-NN`, és a `specs/` alatt pontosan egy ilyen számú
# mappa) — a különbség ilyenkor már nem mond semmit, a ciklus viszont a PR-é marad.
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

# A ciklusazonosító (`12`, `12.1` — a futó ciklus elé szúrt hibajavító ciklus alsorszáma)
# vezető nullák nélkül, szövegként összevethető alakban: `012` → `12`, `05.1` → `5.1`.
id_norm() { printf '%s' "$1" | sed 's/^0*\([0-9]\)/\1/'; }

resolve_cycle() {
  local base base_ref found count
  base="$(resolve_base_ref)"
  git fetch --quiet origin "$base" >/dev/null 2>&1 || true

  base_ref="origin/${base}"
  if ! git rev-parse --verify --quiet "$base_ref" >/dev/null 2>&1; then
    base_ref="$base"
    if ! git rev-parse --verify --quiet "$base_ref" >/dev/null 2>&1; then
      warn "$(ui_text cis_000 'HIBA: a base branch nem oldható fel: '\''{base}'\''.' base="${base}")"
      warn "$(ui_text cis_001 '      Állítsd be a AS_BASE_REF-et, vagy klónozz teljes mélységgel (fetch-depth: 0).')"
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
      bnum="$(printf '%s' "$branch" | sed -n 's/.*cycle-\([0-9][0-9]*\(\.[0-9][0-9]*\)\{0,1\}\).*/\1/p')"
      cnum="$(printf '%s' "$found"  | sed -n 's/.*cycle-\([0-9][0-9]*\(\.[0-9][0-9]*\)\{0,1\}\).*/\1/p')"
      if [ -n "$bnum" ] && [ -n "$cnum" ] && [ "$(id_norm "$bnum")" != "$(id_norm "$cnum")" ]; then
        warn "$(ui_text cis_002 'HIBA: a branch-név cycle-{bnum}-et mond, a diff viszont {found}.' bnum="${bnum}" found="${found}")"
        warn "$(ui_text cis_003 '      Rossz cél-branchre nyitott PR? (exit 2)')"
        return 2
      fi
      printf '%s' "$found"; return 0 ;;
    0)
      # A PR közben beolvadt (a HEAD a cél-ág őse, a különbség ezért üres): a ciklus a
      # PR-é, nem a különbségé — az ág nevének `cycle-NN` száma, ha a `specs/` alatt
      # pontosan egy ilyen számú mappa áll.
      if git merge-base --is-ancestor HEAD "$base_ref" 2>/dev/null; then
        local branch bnum dirs d dnum mcount
        branch="${AS_HEAD_REF:-$(git branch --show-current 2>/dev/null || true)}"
        branch="${branch#refs/heads/}"
        bnum="$(printf '%s' "$branch" | sed -n 's/.*cycle-\([0-9][0-9]*\(\.[0-9][0-9]*\)\{0,1\}\).*/\1/p')"
        if [ -z "$bnum" ]; then
          warn "$(ui_text cis_merged_no_num 'HIBA: a PR már beolvadt (a HEAD a(z) {base_ref} őse), és a(z) „{branch}” ág neve nem hordoz cycle-NN számot — a ciklus nem oldható fel.' base_ref="${base_ref}" branch="${branch}")"
          warn "$(ui_text cis_merged_hint '      Add meg a ciklus mappáját a hívásban: .ci/ci-run-skill.sh <skill> specs/cycle-NN-<név>')"
          return 2
        fi
        dirs=""
        for d in specs/cycle-*/; do
          [ -d "$d" ] || continue
          d="${d%/}"
          dnum="$(printf '%s' "${d#specs/}" | sed -n 's/^cycle-\([0-9][0-9]*\(\.[0-9][0-9]*\)\{0,1\}\).*/\1/p')"
          [ -n "$dnum" ] && [ "$(id_norm "$dnum")" = "$(id_norm "$bnum")" ] && dirs="${dirs}${d}
"
        done
        mcount="$(printf '%s' "$dirs" | grep -c . || true)"
        if [ "$mcount" = "1" ]; then
          found="$(printf '%s' "$dirs" | head -1)"
          warn "$(ui_text cis_merged_info 'a PR már beolvadt (a HEAD a(z) {base_ref} őse); a ciklus az ág nevéből: {cycle}' base_ref="${base_ref}" cycle="${found}")"
          printf '%s' "$found"; return 0
        fi
        warn "$(ui_text cis_merged_ambiguous 'HIBA: a PR már beolvadt (a HEAD a(z) {base_ref} őse); az ág neve cycle-{bnum}-et mond, de a specs/ alatt {count} ilyen számú mappa áll — a ciklus nem egyértelmű.' base_ref="${base_ref}" bnum="${bnum}" count="${mcount}")"
        printf '%s' "$dirs" | while IFS= read -r line; do [ -n "$line" ] && warn "        ${line}"; done
        warn "$(ui_text cis_merged_hint '      Add meg a ciklus mappáját a hívásban: .ci/ci-run-skill.sh <skill> specs/cycle-NN-<név>')"
        return 2
      fi
      warn "$(ui_text cis_004 'HIBA: a(z) {base_ref}...HEAD diff egyetlen specs/cycle-*/ mappát sem érint.' base_ref="${base_ref}")"
      warn "$(ui_text cis_005 '      Lehetséges okok:')"
      warn "$(ui_text cis_005_not_cycle '        - a PR nem egy alespec-ciklus PR-je (a pipeline szűrője zárja ki, például a specs/cycle-*/ útvonalra);')"
      warn "$(ui_text cis_005_base '        - a cél-ág rossz: {base} (AS_BASE_REF), és a ciklusmappa már abban is benne van;' base="${base}")"
      warn "$(ui_text cis_005_no_folder '        - a PR ága még nem commitolt ciklusmappát.')"
      return 2 ;;
    *)
      warn "$(ui_text cis_006 'HIBA: a diff {count} ciklusmappát érint — EGY PR = EGY CIKLUS:' count="${count}")"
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
      warn "$(ui_text cis_007 'HIBA: a CI-ágens NINCS bedrótozva ebbe a scriptbe.')"
      warn "$(ui_text cis_008 '      Ezt a példányt nem a telepítő írta ki. Futtasd:')"
      warn '        ./install.sh --platform <p> --path <projekt> --force \'
      warn '                     --sdd-mode centralized --ci-agent <claude-code|cursor|copilot|antigravity|command>'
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
      # (a push és a pipa a pipeline-é, a merge az emberé, nem az ágensé). A projekt saját
      # teszt-parancsait az `AS_CI_ALLOWED_TOOLS` env var egészíti ki (vesszővel
      # elválasztva, pl. `Bash(npm test*),Bash(npx playwright*)`). Bezárt, eldobható
      # futtató környezet ajánlott (docs: centralized-ci.md).
      local tools="Read,Edit,Write,Glob,Grep,Bash(python3 *),Bash(git status*),Bash(git diff*),Bash(git log*),Bash(git show*),Bash(git add *),Bash(git commit *),Bash(git rev-parse*),Bash(git ls-files*)"
      [ -n "${AS_CI_ALLOWED_TOOLS:-}" ] && tools="${tools},${AS_CI_ALLOWED_TOOLS}"
      local extra=""
      [ -n "$CI_AGENT_MODEL" ] && extra="$(printf ' --model %q' "$CI_AGENT_MODEL")"
      [ -n "$CI_AGENT_EFFORT" ] && extra="${extra}$(printf ' --effort %q' "$CI_AGENT_EFFORT")"
      printf 'claude -p %q --permission-mode acceptEdits --allowedTools %q%s' "$prompt" "$tools" "$extra" ;;
    cursor)
      # A Cursor az effortot a modell-azonosítóba fűzve várja (`<m>[effort=<e>]`).
      local extra="" spec="$CI_AGENT_MODEL"
      [ -n "$spec" ] && [ -n "$CI_AGENT_EFFORT" ] && spec="${spec}[effort=${CI_AGENT_EFFORT}]"
      [ -n "$spec" ] && extra="$(printf ' --model %q' "$spec")"
      printf 'cursor-agent -p %q --force%s' "$prompt" "$extra" ;;
    copilot)
      local extra=""
      [ -n "$CI_AGENT_MODEL" ] && extra="$(printf ' --model %q' "$CI_AGENT_MODEL")"
      [ -n "$CI_AGENT_EFFORT" ] && extra="${extra}$(printf ' --reasoning-effort %q' "$CI_AGENT_EFFORT")"
      printf 'copilot -p %q --allow-all-tools%s' "$prompt" "$extra" ;;
    antigravity)
      # Az `agy` CLI print módja. A `stream-json` lépésenként a CI-naplóba írja az
      # eszköz-hívásokat, a záró `result` eseménye pedig a verdikt előtti ellenőrzés
      # forrása (`denied_actions`, `status`) — lásd `agy_evaluate`. Engedély-kapcsolója
      # nincs (`agy --help`): `rules` módban a szabálylista a futtató `settings.json`-
      # jában él (`agy_prepare`), `skip` módban minden eszköz-hívás jóváhagyott.
      local extra=""
      [ -n "$CI_AGENT_MODEL" ] && extra="$(printf ' --model %q' "$CI_AGENT_MODEL")"
      [ "$CI_AGENT_PERMISSIONS" = "skip" ] && extra="${extra} --dangerously-skip-permissions"
      printf 'agy -p %q --output-format stream-json%s' "$prompt" "$extra" ;;
    command)
      local tmpl; tmpl="$(ci_agent_command)"
      if [ -z "$tmpl" ]; then
        warn "$(ui_text cis_009 'HIBA: a bedrótozott CI-ágens `command`, de nincs parancs-sablon.')"
        warn "$(ui_text cis_010 '      Vagy a telepítő `--ci-agent-command "<sablon {{prompt}} helyőrzővel>"` flagje,')"
        warn "$(ui_text cis_011 '      vagy a conventions.md `## Review and merge` szekciójának `CI agent command`')"
        warn "$(ui_text cis_012 '      mezője adja meg (az utóbbi FELÜLBÍRÁLJA a bedrótozottat).')"
        return 2
      fi
      # A sablonban a `{prompt}` helyőrző a skill-hívás szövegére oldódik — EGYETLEN,
      # shell-idézett szóként: a parancs `eval`-lal fut, és idézés nélkül a szóközök
      # mentén szétesne (a `claude -p` csak a `/as-…` szót kapná, a ciklus elveszne).
      # A sablonba már idézőjelek közé írt `"{prompt}"` / `'{prompt}'` is ugyanígy oldódik.
      local q dq='"{prompt}"' sq="'{prompt}'"
      q="$(printf '%q' "$prompt")"
      tmpl="${tmpl//"$dq"/$q}"
      tmpl="${tmpl//"$sq"/$q}"
      printf '%s' "${tmpl//\{prompt\}/$q}" ;;
    *)
      warn "$(ui_text cis_013 'HIBA: ismeretlen, bedrótozott CI-ágens: '\''{agent}'\''. Megengedett: claude-code | cursor | copilot | antigravity | command' agent="${agent}")"
      return 2 ;;
  esac
}

# ── az `antigravity` ág: verzió, hitelesítés, szabálylista, a `result` kiértékelése ──
AGY_MIN_VERSION="1.2.11"
AGY_SETTINGS="${HOME}/.gemini/antigravity-cli/settings.json"
AGY_TOKEN_FILE="${HOME}/.gemini/antigravity-cli/antigravity-oauth-token"

# Az önfrissítés kikapcsolása: a CLI minden futásnál háttér-frissítőt indít, egy
# jobon belül tehát verziót válthatna. Csak a pontos `true` érték hat (mérve: az `1`,
# a `TRUE` és a `yes` mellett a frissítő némán elindul).
export AGY_CLI_DISABLE_AUTO_UPDATE=true

agy_version() { agy --version 2>/dev/null | head -1 | sed -n 's/^[^0-9]*\([0-9][0-9.]*\).*$/\1/p'; }

# `a` ≥ `b` verziószám szerint
version_ge() { [ "$(printf '%s\n%s\n' "$2" "$1" | sort -V | head -1)" = "$2" ]; }

# A verzió minden futás naplójában; 1.2.11 alatt a subagentek `agent.md`-alakját a
# CLI nem tölti be — ott megállunk.
agy_check_version() {
  local v; v="$(agy_version)"
  if [ -z "$v" ]; then
    warn "$(ui_text ci_agy_version_unknown 'HIBA: az `agy --version` nem futott le — az agy nincs telepítve, vagy nem indul.')"
    return 2
  fi
  if ! version_ge "$v" "$AGY_MIN_VERSION"; then
    warn "$(ui_text ci_agy_version_old "HIBA: az agy ${v} túl régi — legalább ${AGY_MIN_VERSION} kell (a subagentek agent.md-alakja). Frissítsd: agy update, vagy a hivatalos telepítő." "v=${v}" "min=${AGY_MIN_VERSION}")"
    return 2
  fi
  log "  · $(ui_text ci_agy_version "az agy verziója: ${v}" "v=${v}")"
}

# A hitelesítés: a `GEMINI_API_KEY` az elsődleges (mellé `modelProvider: gemini` kell —
# a kulcs önmagában „authentication required” hibát ad), tartalék a tokenfájl. Ha
# mindkettő van, a kulcs nyer. Kimenet: `key` · `token` · `none`.
agy_auth_mode() {
  if [ -n "${GEMINI_API_KEY:-}" ]; then printf 'key'
  elif [ -f "$AGY_TOKEN_FILE" ]; then printf 'token'
  else printf 'none'
  fi
}

agy_report_auth() {
  case "$(agy_auth_mode)" in
    key)
      if [ -f "$AGY_TOKEN_FILE" ]; then
        log "  · $(ui_text ci_agy_auth_both 'hitelesítés: GEMINI_API_KEY és tokenfájl is van — a kulcs nyer')"
      else
        log "  · $(ui_text ci_agy_auth_key 'hitelesítés: GEMINI_API_KEY (a settings.json-ba modelProvider: gemini kerül)')"
      fi ;;
    token)
      log "  · $(ui_text ci_agy_auth_token "hitelesítés: OAuth-tokenfájl (${AGY_TOKEN_FILE})" "path=${AGY_TOKEN_FILE}")" ;;
    none)
      warn "  ✗ $(ui_text ci_agy_auth_none "nincs GEMINI_API_KEY és tokenfájl sem (${AGY_TOKEN_FILE}) — az agy „authentication required” hibával áll meg. (Fejlesztői gépen a CLI a rendszer kulcstartójába is bejelentkezhet — azt ez az ellenőrzés nem látja.)" "path=${AGY_TOKEN_FILE}")"
      return 1 ;;
  esac
}

# A `rules` mód szabálylistája, soronként egy `agy`-szabály. Az illesztés szavanként
# előtag, csillag nélkül; összetett parancsnál minden tagnak kell szabály; a fájlba
# irányítást előtagos szabály nem engedi (mérve; a `command(*)` mindent engedne — az a
# `skip` megfelelője, ezért nincs a listán) — ezért írnak az ágensek
# fájl-eszközzel. Csupasz értelmező (`python3`, `bash`) SZÁNDÉKOSAN nincs a listán:
# tetszőleges kódot engedne.
agy_rules() {
  local s rel g c
  if [ -n "$SCRIPT_DIR" ]; then
    rel="${SCRIPT_DIR#"${PROJECT_ROOT}"/}"
    for s in "${SCRIPT_DIR}"/*.py; do
      [ -f "$s" ] || continue
      # Mindkét alak: a keret a `python3`-at írja elő, ha az nem fut, `python`-nal próbál.
      printf 'command(python3 %s/%s)\n' "$rel" "${s##*/}"
      printf 'command(python %s/%s)\n' "$rel" "${s##*/}"
    done
  fi
  # A helyi git-műveletek; a push és a pipa a pipeline-é, a merge az emberé. A `checkout --` és
  # az `rm --cached` szűk előtaggal: fájlt állít vissza, ill. vesz ki a követésből —
  # ágat nem vált, fájlt nem töröl (a validálás két biztonsági ága írja elő őket).
  for g in status diff log branch show show-ref grep rev-parse ls-files add commit \
           "checkout --" "rm --cached"; do
    printf 'command(git %s)\n' "$g"
  done
  # A javító ágens a javítás előtti állapotot `cd <worktree> && <teszt>` alakban futtatja.
  printf 'command(cd)\n'
  for c in ls cat grep find test echo date head tail wc mkdir; do
    printf 'command(%s)\n' "$c"
  done
  # Fájlírás: a checkout fája (mappa-előtag; a glob nem működik).
  printf 'write_file(%s)\n' "$PROJECT_ROOT"
  # A projekt saját parancsai (teszt, build): vesszővel elválasztott `agy`-szabályok.
  if [ -n "${AS_CI_ALLOWED_COMMANDS:-}" ]; then
    printf '%s\n' "$AS_CI_ALLOWED_COMMANDS" | tr ',' '\n' | sed 's/^[[:space:]]*//; s/[[:space:]]*$//' | grep -v '^$'
  fi
}

# A futtató felhasználói `settings.json`-jának összefésülése: a meglévő kulcsok
# maradnak, a `permissions.allow` = a meglévő ∪ a keret listája (`rules` módban);
# kulccsal `modelProvider: "gemini"`. A CLI a repóból engedélyt nem olvas.
agy_merge_settings() {
  local provider="" rules=""
  [ "$(agy_auth_mode)" = "key" ] && provider="gemini"
  [ "$CI_AGENT_PERMISSIONS" = "rules" ] && rules="$(agy_rules)"
  local n
  n="$(AGY_RULES="$rules" "$PYTHON_BIN" - "$AGY_SETTINGS" "$provider" <<'PY'
import json, os, sys
path, provider = sys.argv[1], sys.argv[2]
rules = [r for r in os.environ.get("AGY_RULES", "").splitlines() if r.strip()]
data = {}
if os.path.exists(path):
    try:
        with open(path, encoding="utf-8") as f:
            text = f.read()
        data = json.loads(text) if text.strip() else {}
    except (OSError, ValueError) as exc:
        raise SystemExit("  %s: %s" % (path, exc))
    if not isinstance(data, dict):
        raise SystemExit("  %s: not a JSON object" % path)
if provider:
    data["modelProvider"] = provider
if rules:
    perms = data.get("permissions")
    if not isinstance(perms, dict):
        perms = {}
    allow = perms.get("allow")
    if not isinstance(allow, list):
        allow = []
    for r in rules:
        if r not in allow:
            allow.append(r)
    perms["allow"] = allow
    data["permissions"] = perms
os.makedirs(os.path.dirname(path), exist_ok=True)
tmp = path + ".tmp"
with open(tmp, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
    f.write("\n")
os.replace(tmp, path)
print(len(rules))
PY
)" || {
    warn "$(ui_text ci_agy_settings_fail "HIBA: a ${AGY_SETTINGS} nem írható, vagy nem érvényes JSON — a ~/.gemini legyen írható (a futtató felhasználójáé)." "path=${AGY_SETTINGS}")"
    return 2
  }
  if [ "$CI_AGENT_PERMISSIONS" = "skip" ]; then
    warn "  ⚠ $(ui_text ci_agy_skip 'engedélyek (skip): --dangerously-skip-permissions — minden eszköz-hívás jóváhagyott; csak eldobható, izolált futtatón, szűk secret-körrel')"
  else
    log "  · $(ui_text ci_agy_rules "engedélyek (rules): ${n} szabály összefésülve ide: ${AGY_SETTINGS}" "n=${n}" "path=${AGY_SETTINGS}")"
  fi
}

# A fő ágens beégetett modellje és effortja — minden ágon a napló egy sora.
ci_report_model() {
  if [ -n "$CI_AGENT_MODEL" ] && [ -n "$CI_AGENT_EFFORT" ]; then
    log "  · $(ui_text ci_model_effort "modell: ${CI_AGENT_MODEL} · effort: ${CI_AGENT_EFFORT}" "m=${CI_AGENT_MODEL}" "e=${CI_AGENT_EFFORT}")"
  elif [ -n "$CI_AGENT_MODEL" ]; then
    log "  · $(ui_text ci_agy_model "modell: ${CI_AGENT_MODEL}" "m=${CI_AGENT_MODEL}")"
  else
    log "  · $(ui_text ci_agy_model_inherit 'modell: nincs megadva (--model nélkül — a CLI alapértelmezése, a hitelesítéstől függ)')"
  fi
}

# A futás előtt: verzió, hitelesítés, modell, a `settings.json`.
agy_prepare() {
  agy_check_version || return 2
  agy_report_auth || true
  agy_merge_settings || return 2
}

# A záró `result` esemény kiértékelése, a kilépő kódtól FÜGGETLENÜL (mérve: a
# kihagyott művelet `exit 0` + `SUCCESS`, és `"status":"ERROR"` is jött `exit 0`-val):
#   nem üres `denied_actions` → megállás (exit 2), a kapuk nem futnak — a kihagyott
#       lépést a kapuk nem mindig veszik észre;
#   `"status":"ERROR"` vagy `AGY_ERROR` sor → figyelmeztetés, utána a kapuk döntenek
#       (egy záró szolgáltatói hiba kész munkát is jelölhet);
#   hiányzó `result` (és nincs `AGY_ERROR`) → megállás (exit 2): a futás nem ért véget rendben.
agy_evaluate() {
  local outf="$1" errf="$2" agent_rc="$3" parsed
  parsed="$("$PYTHON_BIN" - "$outf" "$errf" <<'PY'
import json, sys
result = None
with open(sys.argv[1], encoding="utf-8", errors="replace") as f:
    for line in f:
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            ev = json.loads(line)
        except ValueError:
            continue
        if isinstance(ev, dict) and ev.get("event") == "result":
            r = ev.get("result")
            result = r if isinstance(r, dict) else ev
def one(v):
    return " ".join(str(v).split())[:300]
agy_error = None
with open(sys.argv[2], encoding="utf-8", errors="replace") as f:
    for line in f:
        if "AGY_ERROR" in line:
            raw = line.split("AGY_ERROR", 1)[1].lstrip(": ").strip()
            try:
                obj = json.loads(raw)
            except ValueError:
                obj = None
            if isinstance(obj, dict):
                retry = obj.get("retryable", "?")
                agy_error = (obj.get("short_error") or obj.get("message") or obj.get("error") or raw,
                             json.dumps(retry) if isinstance(retry, bool) else retry)
            else:
                agy_error = (raw, "?")
if result is None:
    print("result\tmissing")
else:
    print("result\tok")
    print("status\t" + one(result.get("status", "")))
    if result.get("error"):
        print("error\t" + one(result["error"]))
    for d in result.get("denied_actions") or []:
        if isinstance(d, dict):
            print("denied\t%s\t%s" % (one(d.get("action", "?")), one(d.get("display_name", "?"))))
        else:
            print("denied\t%s\t?" % one(d))
if agy_error:
    print("agy_error\t%s\t%s" % (one(agy_error[0]), one(agy_error[1])))
PY
)" || parsed=$'result\tmissing'

  local denied status err agyerr result
  result="$(printf '%s\n' "$parsed" | awk -F'\t' '$1=="result"{print $2}')"
  denied="$(printf '%s\n' "$parsed" | awk -F'\t' '$1=="denied"{print "      - " $2 " (" $3 ")"}')"
  status="$(printf '%s\n' "$parsed" | awk -F'\t' '$1=="status"{print $2}')"
  err="$(printf '%s\n' "$parsed" | awk -F'\t' '$1=="error"{print $2}')"
  agyerr="$(printf '%s\n' "$parsed" | awk -F'\t' '$1=="agy_error"{print $2 " — retryable: " $3}')"

  if [ -n "$denied" ]; then
    local n; n="$(printf '%s\n' "$denied" | grep -c .)"
    warn "$(ui_text ci_agy_denied "HIBA: az agy ${n} eszköz-hívást engedély híján kihagyott — a kapuk nem futnak (a kihagyott lépést a kapuk nem mindig veszik észre):" "n=${n}")"
    warn "$denied"
    warn "$(ui_text ci_agy_denied_hint 'Kiút: a projekt parancsa az AS_CI_ALLOWED_COMMANDS-be (vesszővel elválasztott agy-szabályok, pl. command(npm test)), vagy újratelepítés --ci-agent-permissions skip módban (csak eldobható, izolált futtatón).')"
    return 2
  fi
  if [ "$result" != "ok" ]; then
    if [ -z "$agyerr" ]; then
      warn "$(ui_text ci_agy_no_result "HIBA: az agy kimenetében nincs záró result esemény — a futás nem ért véget rendben (az ágens kilépő kódja: ${agent_rc})." "rc=${agent_rc}")"
      return 2
    fi
  fi
  if [ -n "$agyerr" ]; then
    warn "⚠ $(ui_text ci_agy_agy_error "FIGYELEM: AGY_ERROR (az ágens kilépő kódja: ${agent_rc}): ${agyerr} — a kapuk futnak és döntenek." "rc=${agent_rc}" "detail=${agyerr}")"
  elif [ "$status" = "ERROR" ]; then
    warn "⚠ $(ui_text ci_agy_status_error "FIGYELEM: az agy záró státusza ERROR: ${err:-?} — a kapuk futnak és döntenek (egy záró szolgáltatói hiba kész munkát is jelölhet)." "error=${err:-?}")"
  fi
  return 0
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

# A kérdésfájlok lenyomata az ágens indítása előtt (`QUESTIONS_BEFORE`): a kapu így
# különbözteti meg a futás alatt írt kérdést a korábbi, lezárt kérdésektől.
QUESTIONS_BEFORE=""
questions_sum() { printf '%s %s' "$1" "$(cksum < "$1" 2>/dev/null)"; }
questions_snapshot() {
  local q out=""
  for q in "$1"/*-questions.md; do
    [ -f "$q" ] && out="${out}$(questions_sum "$q")"$'\n'
  done
  printf '%s' "$out"
}

# ── a VERDIKT: determinisztikus kapuk, nem az ágens exit kódja ───────────────
run_gates() {
  local skill="$1" cycle="$2" rc=0

  # A verdikt a kapuktól jön — ha a kapu-scripteket nem találjuk, NEM esünk
  # vissza az ágens kilépő kódjára: az a csendes, hamis zöld útja.
  if [ -z "$SCRIPT_DIR" ]; then
    warn "$(ui_text cis_014 'HIBA: a platform scripts-mappa nem található (.claude/scripts, .cursor/scripts,')"
    warn "$(ui_text cis_015 '      .agents/scripts, .codex/scripts, .github/scripts). Telepítve van a keret')"
    warn "$(ui_text cis_016 '      ebbe a checkoutba? Felülbírálás: AS_SCRIPTS_DIR=<mappa>')"
    return 2
  fi

  # Nem-interaktív szerződés: ha a skill kérdést hagyott a lemezen, EMBERI
  # DÖNTÉS kell — a kapuk eredményétől függetlenül. Kérdés = nyitott `- [ ]` tétel,
  # vagy egy kérdésfájl, amely az ágens futása alatt keletkezett vagy változott (a
  # szabad formájú kérdés is megállít). A korábbi, lezárt kérdés (`[x]`) a keret
  # szabálya szerint bent marad a fájlban — az nem állíthatja meg a CI-t.
  if ls "${cycle}"/*-questions.md >/dev/null 2>&1; then
    for q in "${cycle}"/*-questions.md; do
      if grep -q '^- \[ \]' "$q" 2>/dev/null; then
        warn "$(ui_text cis_017 'A skill kérdést hagyott: {q} — emberi döntés kell (exit 2).' q="${q}")"
        return 2
      fi
      if [ -s "$q" ] && ! printf '%s\n' "$QUESTIONS_BEFORE" | grep -qxF "$(questions_sum "$q")"; then
        warn "$(ui_text cis_017 'A skill kérdést hagyott: {q} — emberi döntés kell (exit 2).' q="${q}")"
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
    as-create-pr)
      # A PR MEGLÉTE a bizonyíték. Ha nincs elérhető szolgáltató-CLI, ezt nem
      # tudjuk gépiesen eldönteni — ilyenkor emberi döntés kell, nem vaktában
      # zöld: a csendes átengedés itt a legdrágább hiba.
      # A CLI a szolgáltató szerint (a felismerés a másik két belépőével azonos); ha az nem
      # deríthető ki, a mai sorrend: `gh`, aztán `glab`.
      local provider; provider="$(detect_provider)" || provider=""
      if [ "$provider" = "gitlab" ] && command -v glab >/dev/null 2>&1; then
        glab mr view >/dev/null 2>&1 || rc=1
      elif [ "$provider" != "gitlab" ] && command -v gh >/dev/null 2>&1; then
        gh pr view --json state >/dev/null 2>&1 || rc=1
      elif [ -z "$provider" ] && command -v glab >/dev/null 2>&1; then
        glab mr view >/dev/null 2>&1 || rc=1
      else
        warn "$(ui_text cis_018 'Nincs gh/glab a futtatón — a PR megléte gépiesen nem ellenőrizhető.')"
        return 2
      fi
      ;;
    *)
      warn "$(ui_text cis_x00 'HIBA: ismeretlen skill: '\''{skill}'\''' skill="${skill}")"
      return 2 ;;
  esac
  return $rc
}

selftest() {
  local agent rc=0
  log "ci-run-skill.sh --selftest"
  log "  · conventions.md: ${CONVENTIONS}"
  log "$(ui_text cis_x01 '  · a .ci/ mappa:   {ci_dir}' ci_dir="${CI_DIR}")"
  agent="$(ci_agent)" || return 2
  log "$(ui_text cis_019 '  · CI agent (build-time bedrótozva): {agent}' agent="${agent}")"
  [ "$agent" = "command" ] || ci_report_model

  local cmd
  cmd="$(agent_command_for "$agent" '/as-validate input: @specs/cycle-00-selftest')" || return 2
  log "$(ui_text cis_020 '  · a felépített parancs: {cmd}' cmd="${cmd}")"

  local exe="${cmd%% *}"
  if ! command -v "$exe" >/dev/null 2>&1; then
    warn "$(ui_text cis_021 '  ✗ a(z) '\''{exe}'\'' parancs nem található a PATH-on.' exe="${exe}")"
    warn "$(ui_text cis_022 '    Ez a leggyakoribb bukási ok, és SZÁNDÉKOSAN itt derül ki, nem éles PR-en.')"
    rc=2
  else
    log "$(ui_text cis_023 '  ✓ a(z) '\''{exe}'\'' elérhető: {v1}' exe="${exe}" v1="$(command -v "$exe")")"
  fi

  # A kapu-scriptek megléte — a verdikt ezektől jön, nem az ágenstől.
  if [ -z "$SCRIPT_DIR" ]; then
    warn "$(ui_text cis_024 '  ✗ a platform scripts-mappa nem található a projekt gyökerétől indulva')"
    warn "$(ui_text cis_025 '    ({project_root}) — enélkül a verdikt az ágens exit kódjára esne vissza.' project_root="${PROJECT_ROOT}")"
    warn "$(ui_text cis_026 '    Felülbírálás: AS_SCRIPTS_DIR=<mappa>')"
    rc=2
  else
    log "$(ui_text cis_x02 '  ✓ scripts-mappa: {script_dir}' script_dir="${SCRIPT_DIR}")"
    local missing=0
    for s in validate-gate-check.py report-gate-check.py pr-round.py; do
      if [ -f "${SCRIPT_DIR}/${s}" ]; then
        log "$(ui_text cis_x03 '  ✓ kapu-script: {s}' s="${s}")"
      else
        warn "$(ui_text cis_027 '  ✗ hiányzó kapu-script: {s} — enélkül a verdikt az ágens exit kódjára esne vissza' s="${s}")"
        missing=1
      fi
    done
    [ "$missing" -eq 0 ] || rc=2
  fi

  case "$agent" in
    cursor)
      if [ -z "${CURSOR_API_KEY:-}" ]; then
        warn "$(ui_text cis_028 '  ⚠ a CURSOR_API_KEY nincs beállítva — a cursor-agent CI-ben enélkül')"
        warn "$(ui_text cis_029 '    „Authentication required" hibát ír, DE `exit 0`-val lép ki (mérve).')"
        warn "$(ui_text cis_030 '    A verdikt ezért jön a kapuktól, nem az ágenstől.')"
      else
        log "$(ui_text cis_031 '  ✓ CURSOR_API_KEY beállítva')"
      fi ;;
    antigravity)
      # Verzió (1.2.11 alatt a subagentek `agent.md`-alakja nem töltődik be), a
      # hitelesítés, a modell és az engedély-mód; a `~/.gemini` írható legyen (a CLI
      # ott hoz létre projekt-beállítást, enélkül `exit 1`-gyel áll meg).
      if command -v agy >/dev/null 2>&1; then
        if agy_check_version; then
          log "  ✓ $(ui_text ci_agy_st_version_ok "agy ≥ ${AGY_MIN_VERSION}" "min=${AGY_MIN_VERSION}")"
        else
          rc=2
        fi
      fi
      agy_report_auth || rc=2
      log "  · $(ui_text ci_agy_st_perm "engedély-mód: ${CI_AGENT_PERMISSIONS}" "mode=${CI_AGENT_PERMISSIONS}")"
      [ "$CI_AGENT_PERMISSIONS" = "skip" ] && \
        warn "  ⚠ $(ui_text ci_agy_skip 'engedélyek (skip): --dangerously-skip-permissions — minden eszköz-hívás jóváhagyott; csak eldobható, izolált futtatón, szűk secret-körrel')"
      if mkdir -p "${HOME}/.gemini" 2>/dev/null && [ -w "${HOME}/.gemini" ]; then
        log "  ✓ $(ui_text ci_agy_st_home_ok "írható: ${HOME}/.gemini" "path=${HOME}/.gemini")"
      else
        warn "  ✗ $(ui_text ci_agy_st_home_ro "nem írható: ${HOME}/.gemini — az agy enélkül exit 1-gyel áll meg (failed to get/create default project)" "path=${HOME}/.gemini")"
        rc=2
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
            warn "$(ui_text cis_032 '  ✗ a `copilot instruction list` keretfájlt sorol statikusan betöltött utasításként')"
            warn "$(ui_text cis_033 '    (a régi telepítési alak):{stale}' stale="${stale}")"
            warn "$(ui_text cis_034 '    Telepíts újra (a telepítő eltávolítja őket; a skillek a .github/skills/ alatt élnek).')"
            rc=2
          else
            log "$(ui_text cis_035 '  ✓ copilot: nincs statikusan betöltött keret-utasításfájl')"
          fi
        else
          warn "$(ui_text cis_036 '  ⚠ a `copilot instruction list` nem futott le — a statikus utasítások nem ellenőrizhetők')"
        fi
        if listing="$(cd "$PROJECT_ROOT" && copilot skill list 2>&1)"; then
          if printf '%s\n' "$listing" | grep -Eq '^[[:space:]]*as-validate[[:space:]]+-[[:space:]]'; then
            log "$(ui_text cis_copilot_skill_ok '  ✓ copilot: a `copilot skill list` ismeri az as-validate skillt')"
          else
            warn "$(ui_text cis_037 '  ✗ a `copilot skill list` nem ismeri az as-validate skillt — a CI a skillt név')"
            warn "$(ui_text cis_038 '    szerint hívja. Telepíts újra: ./install.sh --platform copilot --path <projekt> --force')"
            rc=2
          fi
        else
          warn "$(ui_text cis_039 '  ⚠ a `copilot skill list` nem futott le — a skillek nem ellenőrizhetők')"
        fi
      fi ;;
  esac

  log ""
  log "$(ui_text cis_040 '  ⚠ A hitelesítést ez a selftest NEM tudja ellenőrizni: egy előfizetéses,')"
  log "$(ui_text cis_041 '    böngészős bejelentkezés a te gépeden működik, a CI-futtatón nem. Éles')"
  log "$(ui_text cis_042 '    használat előtt futtasd le ezt a scriptet MAGÁN A CI-N is, egy próba-ciklussal.')"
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
    --scripts-dir)
      # A testvér-scriptek (`ci-run-review-merge.sh`, `ci-status.sh`) ugyanezt a mappát
      # használják — a feloldás szabálya egy helyen él.
      [ -n "$SCRIPT_DIR" ] || exit 2
      printf '%s\n' "$SCRIPT_DIR"; exit 0 ;;
    -h|--help|"") usage; exit 2 ;;
  esac

  local skill="$1" cycle=""
  shift
  while [ $# -gt 0 ]; do
    case "$1" in
      --folder) FOLDER="${2:-}"; shift ;;
      --no-fix) NO_FIX=1 ;;
      -*) warn "$(ui_text cis_043 'HIBA: ismeretlen kapcsoló: {a1}' a1="$1")"; usage; exit 2 ;;
      *) cycle="$1" ;;
    esac
    shift
  done
  # A skill neve a ciklus feloldása és az ágens ELŐTT dől el: a CI nem futtat beolvasztó
  # skillt (a beolvasztás a PR-en az emberé), és egy ismeretlen név se indítson fizetős
  # ágenst, hogy utána a kapu utasítsa el.
  case "$skill" in
    as-validate|as-validate-quick-flow|as-create-pr) ;;
    *)
      warn "$(ui_text cis_x00 'HIBA: ismeretlen skill: '\''{skill}'\''' skill="${skill}")"
      warn "$(ui_text cis_skills_hint '      A CI ezeket futtatja: as-validate · as-validate-quick-flow · as-create-pr. A PR beolvasztása nem az ágensé: a zöld pipa után a PR-t az ember olvasztja be.')"
      exit 2 ;;
  esac
  if [ -z "$cycle" ]; then
    cycle="$(resolve_cycle)" || exit 2
    log "$(ui_text cis_044 'ci-run-skill.sh — a ciklus a PR diffjéből feloldva: {cycle}' cycle="${cycle}")"
  fi
  if [ ! -d "$cycle" ]; then warn "$(ui_text cis_x04 'HIBA: nincs ilyen ciklusmappa: {cycle}' cycle="${cycle}")"; exit 2; fi

  local params=""
  case "$skill" in
    as-validate|as-validate-quick-flow)
      # A ciklus típusa dönti el, melyik validáló skill fut.
      if [ -f "${cycle}/plan.md" ]; then skill=as-validate
      elif [ -f "${cycle}/spec-plan.md" ]; then skill=as-validate-quick-flow
      else warn "$(ui_text cis_045 'HIBA: a ciklusban nincs plan.md és spec-plan.md sem — nincs mit validálni')"; exit 2
      fi
      params="$(validate_params)" ;;
    *)
      if [ -n "$FOLDER" ] || [ "$NO_FIX" -eq 1 ]; then
        warn "$(ui_text cis_046 'HIBA: a --folder és a --no-fix csak a validálásnak szól (as-validate)')"; exit 2
      fi
      # A PR-nyitás plugin-pontjainak előellenőrzése az ágens indítása ELŐTT: egy hiányzó titok
      # (a `before_create_pr` / `after_create_pr` egy `command` példányáé) így nem egy drága
      # ágens-futás közepén derül ki — és egy csak a PR-nyitáshoz kellő titok a review kört
      # (`ci-run-review-merge.sh --preflight`) nem bukatja el.
      if [ "$skill" = "as-create-pr" ]; then
        log "$(ui_text cis_preflight 'as-create-pr — a plugin-példányok előellenőrzése (before_create_pr, after_create_pr)')"
        if ! "$PYTHON_BIN" "${SCRIPT_DIR}/plugin-run.py" --preflight --points before_create_pr,after_create_pr; then
          warn "$(ui_text cis_preflight_stop 'MEGÁLLÁS az ágens indítása előtt: a PR-nyitás egy plugin-példánya nincs beállítva (a fenti sorok a teendővel) — exit 2')"
          exit 2
        fi
      fi ;;
  esac
  [ -n "$FOLDER" ] || FOLDER=validate

  local agent cmd
  agent="$(ci_agent)" || exit 2
  cmd="$(agent_command_for "$agent" "/${skill} input: @${cycle}${params}")" || exit 2

  log "$(ui_text cis_047 'ci-run-skill.sh — skill: {skill} · ciklus: {cycle} · ágens: {agent}' skill="${skill}" cycle="${cycle}" agent="${agent}")"
  [ "$agent" = "command" ] || ci_report_model
  [ "$agent" = "antigravity" ] && { agy_prepare || exit 2; }
  log "$(ui_text cis_048 '  · indítás: {cmd}' cmd="${cmd}")"
  # A skill a futás végén commitol. Egy friss CI-futtatón nincs git-identitás, és egy
  # engedélylistás ágens (`rules`) a `git config`-ot nem futtathatja — ezért a commit
  # szerzőjét itt adjuk, ugyanazzal az alapértékkel, mint a `ci-run-review-merge.sh`
  # (`AS_CI_GIT_NAME` / `AS_CI_GIT_EMAIL`), és csak ha a git magától nem tud identitást.
  if ! git config user.email >/dev/null 2>&1; then
    export GIT_AUTHOR_NAME="${GIT_AUTHOR_NAME:-${AS_CI_GIT_NAME:-alespec CI}}"
    export GIT_AUTHOR_EMAIL="${GIT_AUTHOR_EMAIL:-${AS_CI_GIT_EMAIL:-alespec-ci@users.noreply.github.com}}"
    export GIT_COMMITTER_NAME="${GIT_COMMITTER_NAME:-$GIT_AUTHOR_NAME}"
    export GIT_COMMITTER_EMAIL="${GIT_COMMITTER_EMAIL:-$GIT_AUTHOR_EMAIL}"
    log "$(ui_text cis_049 '  · git-identitás az ágens commitjaihoz: {git_author_name} <{git_author_email}>' git_author_name="${GIT_AUTHOR_NAME}" git_author_email="${GIT_AUTHOR_EMAIL}")"
  fi
  QUESTIONS_BEFORE="$(questions_snapshot "$cycle")"
  local agent_rc=0
  # Az `AS_CI_RUN` jelzi a skill scriptjeinek, hogy CI-ben futnak (a
  # `main-ahead-check.py` ilyenkor nem ellenőriz: a fő branch épp előtte jött be; a
  # `phase-commit.py` a commit üzenetére ` [skip ci]`-t tesz, hogy a CI push-a ne
  # indítson új PR-kört).
  if [ "$agent" = "antigravity" ]; then
    # A `stream-json` a CI-naplóba megy (lépésenként látszanak az eszköz-hívások), és
    # egy példánya a `result` kiértékeléséhez; a stderr a futás után jelenik meg.
    local agy_out agy_err
    agy_out="$(mktemp)"; agy_err="$(mktemp)"
    ( export AS_CI_RUN=1; eval "$cmd" ) 2>"$agy_err" | tee "$agy_out"
    agent_rc="${PIPESTATUS[0]}"
    cat "$agy_err" >&2
    log "$(ui_text cis_050 '  · az ágens kilépő kódja: {agent_rc} — EZ NEM VERDIKT.' agent_rc="${agent_rc}")"
    local erc=0
    agy_evaluate "$agy_out" "$agy_err" "$agent_rc" || erc=$?
    rm -f "$agy_out" "$agy_err"
    if [ "$erc" -ne 0 ]; then
      log "$(ui_text cis_051 '  · emberi döntés kell — exit {erc}' erc="${erc}")"
      exit "$erc"
    fi
  else
    ( export AS_CI_RUN=1; eval "$cmd" ) || agent_rc=$?
    log "$(ui_text cis_052 '  · az ágens kilépő kódja: {agent_rc} — EZ NEM VERDIKT.' agent_rc="${agent_rc}")"
  fi

  local rc=0
  run_gates "$skill" "$cycle" || rc=$?
  case $rc in
    0) log "$(ui_text cis_053 '  ✓ a determinisztikus kapuk zöldek — exit 0')" ;;
    1) log "$(ui_text cis_054 '  ✗ kapu-bukás — exit 1')" ;;
    2) log "$(ui_text cis_055 '  · emberi döntés kell — exit 2')" ;;
  esac
  exit $rc
}

main "$@"
