#!/usr/bin/env bash
set -euo pipefail

# ─────────────────────────────────────────────────────────────────────────────
# AleSpec Installer
# Telepíti az AleSpec agent-eket és skill-eket a célprojektbe (a fájlokat másolja).
# Supports: Google Antigravity CLI, Claude Code, GitHub Copilot (CLI & IDE)
# ─────────────────────────────────────────────────────────────────────────────

# ── Színek és stílusok ──────────────────────────────────────────────────────
readonly RESET='\033[0m'
readonly BOLD='\033[1m'
readonly DIM='\033[2m'
readonly ITALIC='\033[3m'
readonly UNDERLINE='\033[4m'

readonly RED='\033[38;5;196m'
readonly GREEN='\033[38;5;82m'
readonly YELLOW='\033[38;5;220m'
readonly BLUE='\033[38;5;75m'
readonly CYAN='\033[38;5;45m'
readonly MAGENTA='\033[38;5;213m'
readonly ORANGE='\033[38;5;208m'
readonly WHITE='\033[38;5;255m'
readonly GRAY='\033[38;5;245m'

readonly BG_GREEN='\033[48;5;22m'
readonly BG_RED='\033[48;5;52m'
readonly BG_BLUE='\033[48;5;24m'

# ── AleSpec repo detekció ─────────────────────────────────────────────────
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
readonly SCRIPT_DIR

readonly HISTORY_FILE="${SCRIPT_DIR}/history"

# A prompt-forrásmappákat NEM itt oldjuk fel: a nyelvenkénti fát
# (`prompts/skills-<lang>` stb.) az install-helper.py `_lang_subdir()`-je
# választja ki. Korábban itt három konstans állt, de egyik sem volt használatban.

# Globális állapot változók
PROJECT_PATH=""
UPDATE_ALL=0       # `--update-all`: a gépen lévő minden telepítés (`--path`-szal: egy projekt) frissítése
PATH_NO_DEFAULT=0  # 1: a célmappa-kérdés nem kínálja fel a legutóbbit (a 3-as pont „megadom az útvonalat” sora)
# A 3-as pontban kiválasztott ágens beállításai: a kérdések alapértékei (üres = a megszokott alapérték).
DEFAULT_PROMPT_LANG=""
DEFAULT_PROJECT_LANG=""
DEFAULT_SDD_MODE=""
DEFAULT_CI_AGENT=""
DEFAULT_CI_AGENT_COMMAND=""
KEEP_INHERITED_PROVIDER=0  # 1: a git-szolgáltató kérdésében az Enter az ágens mostani értékét tartja meg
PLATFORM_CHOICE="" # "antigravity" · "antigravity-legacy" · "claude" · "cursor" · "copilot" · "codex"
INSTALL_STATUS=""  # "done", ha a telepítés lefutott
UNINSTALL=0        # `--uninstall`: a platform eltávolítása a fájllista alapján
PLAN_SUMMARY=""    # a helper `--plan` kimenetének összesítő sora (`PLAN …`)

# ── Nyelvi választás (LG1/LG7) ──────────────────────────────────────────────
# KÉT FÜGGETLEN tengely, mindkettő `hu` | `en`, és ORTOGONÁLISAK:
#   PROMPT_LANG_CHOICE  — milyen nyelvű INSTRUKCIÓT kap az ágens (default: en)
#   PROJECT_LANG_CHOICE — milyen nyelven ÍR a projektbe és a felhasználónak (default: en)
# Mindkettő BUILD-TIME dől el és bedrótozódik a telepített promptba (LG2): a
# projektben semmilyen nyelvi mező nem marad (LG17), tehát utólag csak
# újratelepítéssel változtatható. Ezért írja ki a záró összefoglaló hangosan (12.3).
PROMPT_LANG_CHOICE=""
PROJECT_LANG_CHOICE=""

# ── A ciklusvég üzemmódja és a CI-ágens ────────────────────────────
# Mindkettő BUILD-TIME dől el, mint a két nyelv: az `SDD mode` határozza meg,
# hogy létrejön-e a `.ci/` mappa, a `CI agent` pedig BEDRÓTOZÓDIK a CI-belépőkbe.
# Azért nem futásidejű `conventions.md`-mező, mert egy
# átformázott markdown-szekció NÉMÁN üres értéket adott volna vissza — pont a
# legdrágább ponton, egy éles PR-en. Ami build-time eldől, az nem marad mezőként.
# A `CI agent command` sablon a `conventions.md`-ből FELÜLBÍRÁLHATÓ marad.
SDD_MODE_CHOICE=""
CI_AGENT_CHOICE=""
CI_AGENT_COMMAND_CHOICE=""
# Az `antigravity` ág engedély-módja: `rules` (a futtató settings.json-jába összefésült
# szabálylista — az alap) vagy `skip` (--dangerously-skip-permissions). Más ágnál üres.
CI_AGENT_PERMISSIONS_CHOICE=""
# ── A git-szolgáltató ─────────────────────────────────────────────────────────
# BUILD-TIME dől el, mint az `SDD mode`: a nyilvántartásba (`git_provider`) és a `.ci/`
# belépőkbe (`CI_PROVIDER`) kerül, a `00-project-setup` onnan veszi át. Üres = még nincs
# eldöntve (a 00 kérdez). A korábbi érték a helper lekérdezéséből jön (`--print-git-provider`,
# a menü előtt): kapcsoló nélkül és Enterre az öröklődik.
GIT_PROVIDER_CHOICE=""
GIT_PROVIDER_KEPT=0     # 1, ha az érték a korábbi telepítésből öröklődött
PROVIDER_INHERITED=""   # a korábbi nyilvántartás értéke
PROVIDER_CI=""          # egy másik platform által tartott `.ci/` `CI_PROVIDER` sora
PROVIDER_CI_AGENT=""    # … és a `CI_AGENT` sora — nem üres = egy másik platform tartja a `.ci/`-t
# A dokumentáció-linkek alapja (a záró üzenetek a következő lépés leírására mutatnak).
# Üresen az install-helper.py alapértéke (vagy az ALESPEC_DOCS_BASE_URL) érvényes.
DOCS_BASE_URL_CHOICE=""
DOCS_URL_TEMPLATE_CHOICE=""

# ── Nem interaktív mód (LG20) ───────────────────────────────────────────────
# Ha EGYETLEN flag sincs megadva, a mai interaktív út fut változatlanul — ez a
# visszafelé kompatibilitás feltétele. Részlegesen megadott flagek esetén a
# megadottakat használjuk, a többit interaktívan kérdezzük.
NON_INTERACTIVE=0
FORCE=0
# Gyakorló mód (`--training-mode`): a 02–05, a quick-flow, a 07-validate és a validate-quick-flow rövid
# változata települ. Csak izolált módban; nem öröklődik (kapcsoló nélkül a teljes változat).
TRAINING_MODE=0
# a .github/copilot/settings.json eltérő `model` / `effortLevel` kulcsa: overwrite | keep | "" (kérdés)
COPILOT_SETTINGS_CHOICE=""
DEFAULT_AGENT_CHOICE=""  # `--default-agent`: a `./alespec` nem interaktív hívásainak ágense (fejlesztőnként)

# ── Segédfüggvények ─────────────────────────────────────────────────────────
info()    { echo -e "  ${CYAN}ℹ${RESET}  $*"; }

# Kisbetűsítés. A bash 4-es kisbetűsítő kifejtés (két vessző a változó neve után) a
# macOS gyári bash-ében (3.2) `bad substitution` hiba, ezért a telepítő minden
# kisbetűsítése ezen megy át.
lower() { printf '%s' "$1" | tr '[:upper:]' '[:lower:]'; }

# ── A gépen lévő telepítések listája (`history` fájl) ─────────────────────────
# A repo gyökerében lévő `history` fájl a gépen telepített projektek útvonalait tartja (az utolsó
# jelölve); az ágenseket, a verziójukat és a beállításaikat a telepítő induláskor a projektek
# `alespec-install.json`-jaiból olvassa ki. A fájl GÉPFÜGGŐ — a `.gitignore` kizárja. Olvasása és
# írása az `install-helper.py --history` alparancsain át (a `.ps1` ugyanezt hívja);
# `ALESPEC_NO_HISTORY=1` mellett a lista se nem olvasódik, se nem íródik (a tesztek).

history_helper() {
  python3 "${SCRIPT_DIR}/prompts/scripts/install-helper.py" --history "$1" "${HISTORY_FILE}" "${@:2}"
}

load_last_project_path() {
  history_helper last 2>/dev/null || true
}

save_history() {
  history_helper add "$1" || warn "Could not save the installation history (${HISTORY_FILE})."
}
success() { echo -e "  ${GREEN}✔${RESET}  $*"; }
warn()    { echo -e "  ${YELLOW}⚠${RESET}  $*"; }
error()   { echo -e "  ${RED}✖${RESET}  $*"; }
step()    { echo -e "\n  ${BLUE}▸${RESET} ${BOLD}$*${RESET}"; }

separator() {
  echo -e "  ${DIM}$(printf '─%.0s' {1..68})${RESET}"
}

# ── Logo ────────────────────────────────────────────────────────────────────
show_logo() {
  echo ""
  echo -e "${BOLD}${CYAN}"
  cat << 'LOGO'
    ╔══════════════════════════════════════════════════════════════╗
    ║                                                              ║
    ║    █████╗ ██╗     ███████╗███████╗██████╗ ███████╗ ██████╗   ║
    ║   ██╔══██╗██║     ██╔════╝██╔════╝██╔══██╗██╔════╝██╔════╝   ║
    ║   ███████║██║     █████╗  ███████╗██████╔╝█████╗  ██║        ║
    ║   ██╔══██║██║     ██╔══╝  ╚════██║██╔═══╝ ██╔══╝  ██║        ║
    ║   ██║  ██║███████╗███████╗███████║██║     ███████╗╚██████╗   ║
    ║   ╚═╝  ╚═╝╚══════╝╚══════╝╚══════╝╚═╝     ╚══════╝ ╚═════╝   ║
    ║                                                              ║
    ╚══════════════════════════════════════════════════════════════╝
LOGO
  echo -e "${RESET}"
  echo -e "  ${DIM}${WHITE}Spec-Driven Development Framework${RESET}"
  echo -e "  ${DIM}${GRAY}v1.2 · Installer${RESET}"
  echo ""
  separator
}

# ── Üdvözlés ────────────────────────────────────────────────────────────────
show_welcome() {
  echo ""
  echo -e "  ${WHITE}${BOLD}Welcome to the AleSpec installer!${RESET}"
  echo ""
  echo -e "  ${GRAY}This script sets up the AleSpec agents and skills"
  echo -e "  in your target project (it copies the files into the project).${RESET}"
  echo ""
  echo -e "  ${DIM}AleSpec source: ${CYAN}${SCRIPT_DIR}${RESET}"
  echo ""
  if [[ "${TRAINING_MODE}" -eq 1 ]]; then
    echo -e "  ${RED}${BOLD}TRAINING MODE — DO NOT USE IN PRODUCTION. 02–05, quick-flow, 07-validate and validate-quick-flow are the short training versions (the model decides instead of asking; at most two validation rounds; open items are accepted).${RESET}"
    echo ""
  fi
  separator
}

# ── 1. lépés: Projekt mappa bekérése ────────────────────────────────────────
# `$1` = back: a 0. lépés menüjéből (vagy a 3-as pont fájáról) jöttünk — terminálon az Esc oda visszalép
# (1-es visszatérés); különben a kérdés csak érvényes mappával tér vissza.
ask_project_path() {
  local back=0
  [[ "${1:-}" == "back" ]] && keys_available && back=1
  step "Step 1: Project folder"
  echo ""
  echo -e "  ${GRAY}Enter the root folder of the target project."
  echo -e "  ${DIM}💡 Tip: while typing the path you can use the ${BOLD}Tab${RESET}${DIM} key"
  echo -e "     for completion, or press ${BOLD}Tab twice${RESET}${DIM}"
  echo -e "     to list the contents of the current folder.${RESET}"
  echo ""

  local project_path=""
  local last_path=""
  [[ "${PATH_NO_DEFAULT}" -eq 1 ]] || last_path="$(load_last_project_path)"

  if [[ -n "${last_path}" ]]; then
    if [[ -d "${last_path}" ]]; then
      echo -e "  ${GRAY}Last installation location: ${BOLD}${last_path}${RESET}"
      echo -e "  ${GRAY}Press ${BOLD}Enter${RESET}${GRAY} to accept it, or enter another one.${RESET}"
    else
      echo -e "  ${GRAY}The last installation location no longer exists (${last_path}) — enter a new one.${RESET}"
      last_path=""
    fi
    echo ""
  fi
  if [[ ${back} -eq 1 ]]; then
    echo -e "  ${GRAY}${BOLD}Esc${RESET}${GRAY} = back to the previous screen.${RESET}"
    echo ""
  fi

  local rc
  while true; do
    if [[ ${back} -eq 1 ]]; then
      rc=0
      read_path_line "  ${MAGENTA}❯${RESET} Project folder: " || rc=$?
      [[ ${rc} -eq 2 ]] && return 1
      [[ ${rc} -eq 1 ]] && { error "No input — cancelled."; exit 1; }
      project_path="${REPLY_LINE}"
    else
      echo -ne "  ${MAGENTA}❯${RESET} Project folder: "
      # Előtöltés nélkül: a `read -i` a bash 4-ben jelent meg, a macOS gyári bash-e 3.2 —
      # az üres Enter ezért a kiírt legutóbbi helyet fogadja el (mint a Windows-ágon).
      read -e -r project_path
    fi
    if [[ -z "${project_path}" && -n "${last_path}" ]]; then
      project_path="${last_path}"
    fi

    # Tilde kifejtés
    project_path="${project_path/#\~/$HOME}"

    # Trailing slash eltávolítás
    project_path="${project_path%/}"

    if [[ -z "${project_path}" ]]; then
      warn "Please enter a path."
      continue
    fi

    if [[ ! -d "${project_path}" ]]; then
      error "The folder does not exist: ${project_path}"
      echo -e "  ${GRAY}Please enter an existing folder.${RESET}"
      continue
    fi

    # Ellenőrzés: ne saját magát telepítse
    if [[ "$(realpath "${project_path}")" == "$(realpath "${SCRIPT_DIR}")" ]]; then
      error "You cannot install AleSpec into itself!"
      continue
    fi

    echo ""
    success "Target project: ${BOLD}${project_path}${RESET}"
    break
  done

  PROJECT_PATH="$(cd "${project_path}" && pwd)"
}

# ── 0. lépés: a gépen lévő korábbi telepítések ──────────────────────────────
# Ha a `history` listáján marad élő projekt, egy kérdés: 1. új projektbe · 2. a meglévők tömeges
# frissítése (a beállításaik maradnak) · 3. egy projekt újratelepítése új beállításokkal. Csak
# terminálon (kapcsolók nélkül); a billentyűt a shell olvassa, a fát az `install-helper.py` rajzolja.
# Az `ALESPEC_KEYS_FROM_STDIN=1` a teszteknek: a menü átirányított bemenettel is él.
keys_available() {
  [[ -t 0 && -t 1 ]] || [[ "${ALESPEC_KEYS_FROM_STDIN:-}" == "1" ]]
}

PENDING_INPUT=""   # egy, az Esc után már beolvasott, de nem hozzá tartozó karakter
# A mappa bekérése terminálon, Esc-kel: a `read -e` (readline) az Esc-et nem adja vissza, ezért a
# sort itt állítjuk össze billentyűnként — betű, Backspace, Tab (mappa-kiegészítés; a második Tab
# kiírja a lehetőségeket), Enter. `$1` a prompt. Kimenet a `REPLY_LINE`-ban; visszatérés: 0 = Enter,
# 1 = nincs bemenet (EOF, Ctrl-D üres sorban), 2 = Esc (vissza az előző képernyőre).
read_path_line() {
  local prompt="$1" buf="" c rest t=1 tabs=0 cands=() common x i
  [[ "${BASH_VERSINFO[0]}" -ge 4 ]] && t=0.05
  REPLY_LINE=""
  printf '%b' "${prompt}"
  while true; do
    if [[ -n "${PENDING_INPUT:-}" ]]; then
      c="${PENDING_INPUT}"; PENDING_INPUT=""
      [[ "${c}" == $'\n' ]] && c=""
    elif ! IFS= read -rsn1 c; then
      [[ -n "${buf}" ]] && { echo ""; REPLY_LINE="${buf}"; return 0; }
      echo ""; return 1
    fi
    [[ "${c}" == $'\t' ]] || tabs=0
    case "${c}" in
      $'\033')
        if IFS= read -rsn1 -t "${t}" rest; then
          # egy billentyű-szekvencia (nyíl, Home…) — elnyeljük, a sor nem változik
          if [[ "${rest}" == "[" || "${rest}" == "O" ]]; then
            while IFS= read -rsn1 -t "${t}" rest; do [[ "${rest}" =~ [A-Za-z~] ]] && break; done
          fi
          continue
        fi
        echo ""; return 2 ;;
      "") echo ""; REPLY_LINE="${buf}"; return 0 ;;
      $'\004') [[ -z "${buf}" ]] && { echo ""; return 1; } ;;
      $'\177'|$'\b')
        if [[ -n "${buf}" ]]; then buf="${buf%?}"; printf '\b \b'; fi ;;
      $'\t')
        tabs=$((tabs + 1))
        x="${buf/#\~/$HOME}"
        cands=()
        while IFS= read -r i; do [[ -n "${i}" ]] && cands+=("${i}"); done < <(compgen -d -- "${x}" 2>/dev/null)
        [[ ${#cands[@]} -gt 0 ]] || continue
        if [[ ${#cands[@]} -eq 1 ]]; then
          common="${cands[0]}/"
        else
          common="${cands[0]}"
          for i in "${cands[@]}"; do
            while [[ "${i#"${common}"}" == "${i}" ]]; do common="${common%?}"; done
          done
        fi
        [[ "${x}" != "${buf}" && "${common#"${HOME}"}" != "${common}" ]] && common="~${common#"${HOME}"}"
        if [[ "${#common}" -gt "${#buf}" ]]; then
          buf="${common}"; tabs=0
        elif [[ ${tabs} -ge 2 ]]; then
          echo ""
          for i in "${cands[@]:0:40}"; do printf '    %s/\n' "${i##*/}"; done
          [[ ${#cands[@]} -gt 40 ]] && printf '    … (%d)\n' "${#cands[@]}"
          tabs=0
        fi
        printf '\r\033[K%b%s' "${prompt}" "${buf}" ;;
      *) buf+="${c}"; printf '%s' "${c}" ;;
    esac
  done
}

KEY=""
# Egy billentyű a `KEY`-be: up · down · space · enter · back (Esc, b) · quit (q) · other · eof.
read_key() {
  local k="" rest="" t=1
  if [[ -n "${PENDING_INPUT}" ]]; then
    k="${PENDING_INPUT}"; PENDING_INPUT=""
    [[ "${k}" == $'\n' ]] && k=""
  elif ! IFS= read -rsn1 k; then
    KEY="eof"; return 0
  fi
  if [[ "${k}" == $'\033' ]]; then
    # a nyíl-billentyű `ESC [ A`; a magában álló Esc után nem jön semmi (a bash 3.2 csak egész
    # másodperces várakozást ismer)
    [[ "${BASH_VERSINFO[0]}" -ge 4 ]] && t=0.05
    if IFS= read -rsn1 -t "${t}" rest; then
      if [[ "${rest}" == "[" || "${rest}" == "O" ]]; then
        IFS= read -rsn1 -t "${t}" rest || rest=""
        case "${rest}" in A) KEY="up" ;; B) KEY="down" ;; *) KEY="other" ;; esac
        return 0
      fi
      PENDING_INPUT="${rest:-$'\n'}"
    fi
    KEY="back"; return 0
  fi
  case "${k}" in
    k|K) KEY="up" ;;
    j|J) KEY="down" ;;
    " ") KEY="space" ;;
    "")  KEY="enter" ;;
    b|B) KEY="back" ;;
    q|Q) KEY="quit" ;;
    *)   KEY="other" ;;
  esac
}

# Egy sor beolvasása a `REPLY_LINE`-ba (az Esc után félretett karakterrel együtt); 1 a bemenet végén.
REPLY_LINE=""
read_line() {
  local line="" pending="${PENDING_INPUT}"
  PENDING_INPUT=""
  if [[ "${pending}" == $'\n' ]]; then
    REPLY_LINE=""; return 0
  fi
  IFS= read -r line || { [[ -n "${pending}${line}" ]] || return 1; }
  REPLY_LINE="${pending}${line}"
}

# A fa egy képe: terminálon a régi kép fölé (villogás nélkül), különben egyszerűen kiírva.
show_frame() {
  local frame="$1"
  if [[ -t 1 ]]; then
    printf '\033[H%s\033[J' "${frame//$'\n'/$'\033[K\n'}"
  else
    printf '%s\n' "${frame}"
  fi
}

# A fa elhagyása: a kurzor vissza; visszalépéskor (Esc / b) a fa képe letörölve, hogy az 1/2/3 kérdés
# tiszta képernyőn álljon, ne a fa alatt.
tree_leave() {
  [[ -t 1 ]] || return 0
  if [[ "${TREE_RESULT}" == "back" ]]; then
    printf '\033[?25h\033[H\033[2J\033[3J'
  else
    printf '\033[?25h\n'
  fi
}

# Visszalépés egy kérdésről: a képernyő letörölve, felül a logó.
clear_back() {
  [[ -t 1 ]] && printf '\033[H\033[2J\033[3J'
  show_logo
}

# A 3-as pont fájának teteje gyakorló módban: ami itt újratelepül, gyakorló lesz.
training_tree_banner() {
  [[ "${TRAINING_MODE}" -eq 1 ]] || return 0
  echo -e "  ${RED}${BOLD}TRAINING MODE (--training-mode) — whatever you reinstall here becomes a training installation.${RESET}"
  echo -e "  ${RED}Do not use it in production.${RESET}"
  echo ""
}

TREE_RESULT=""   # start · pick · back · quit
TREE_MARKED=""
# A 2-es pont: a pipálós fa. Enter: indítás; Esc / b: vissza az 1/2/3 kérdésre; q: kilépés.
# Az első argumentum (ha van) a kezdő jelölés: a gyakorló módos kérdésre adott „nem” után a pipák megmaradnak.
tree_update() {
  local out cursor=1 total marked msg="" frame
  out="$(history_helper rows "${SCRIPT_DIR}" --mode update)"
  total="$(plan_value "$(printf '%s\n' "${out}" | grep '^ROWS ')" n)"
  marked="$(plan_value "$(printf '%s\n' "${out}" | grep '^ROWS ')" marked)"
  [[ -n "${1:-}" ]] && marked="$1"
  [[ -t 1 ]] && { printf '\033[?25l\033[H\033[2J'; trap 'printf "\033[?25h"' EXIT; }
  while true; do
    frame="$(
      step "Option 2: update the existing installations"
      echo ""
      history_helper draw "${SCRIPT_DIR}" --mode update "--marked=${marked}" --cursor "${cursor}"
      echo ""
      echo -e "  ${GRAY}${BOLD}↑/↓${RESET}${GRAY} move, ${BOLD}Space${RESET}${GRAY} tick or untick, ${BOLD}Enter${RESET}${GRAY} = start the update,${RESET}"
      echo -e "  ${BOLD}Esc${RESET}${GRAY} or ${BOLD}b${RESET}${GRAY} = back to the previous menu, ${BOLD}q${RESET}${GRAY} = quit.${RESET}"
      if [[ -n "${msg}" ]]; then warn "${msg}"; else echo ""; fi
    )"
    show_frame "${frame}"
    msg=""
    read_key
    case "${KEY}" in
      up)    (( cursor > 1 )) && cursor=$((cursor - 1)) || cursor=${total} ;;
      down)  (( cursor < total )) && cursor=$((cursor + 1)) || cursor=1 ;;
      space)
        out="$(history_helper toggle "${SCRIPT_DIR}" --mode update "--marked=${marked}" --row "${cursor}")"
        marked="$(printf '%s\n' "${out}" | sed -n 's/^MARKED //p')"
        msg="$(printf '%s\n' "${out}" | sed -n 's/^MSG //p')"
        ;;
      enter)
        if [[ -z "${marked}" ]]; then
          msg="Nothing is ticked."
        else
          TREE_RESULT="start"; TREE_MARKED="${marked}"; break
        fi
        ;;
      back)  TREE_RESULT="back"; break ;;
      quit|eof) TREE_RESULT="quit"; break ;;
      *) ;;
    esac
  done
  tree_leave
  return 0
}

# A 2-es pont indítása előtt: ha a kipipáltak közt gyakorló módú ágens van, figyelmeztet, hogy az
# gyakorló marad (a tömeges frissítés a saját beállításait tartja), és rákérdez. 0: indulhat, 1: vissza a fára.
confirm_training_kept() {
  local list
  list="$(history_helper training "${SCRIPT_DIR}" "--marked=$1" | sed -n 's/^TRAINING //p')"
  [[ -n "${list}" ]] || return 0
  echo ""
  echo -e "  ${RED}${BOLD}At least one ticked agent is in TRAINING MODE, and it stays in training mode after the update:${RESET}"
  while IFS= read -r line; do
    echo -e "    ${RED}- ${line}${RESET}"
  done <<< "${list}"
  echo -e "  ${GRAY}To install it normally, choose option 3 (without --training-mode).${RESET}"
  echo ""
  echo -ne "    ${YELLOW}?${RESET} Start the update anyway? [${BOLD}y${RESET}/${BOLD}n${RESET}, n = back to the tree]: "
  read_line || { echo ""; error "No input — cancelled."; exit 1; }
  case "$(lower "${REPLY_LINE//[[:space:]]/}")" in
    y|yes|i|igen) return 0 ;;
    *) return 1 ;;
  esac
}

# A 3-as pont: ugyanaz a fa pipák nélkül; egy ágens, vagy az utolsó sor („megadom az útvonalat”).
tree_select() {
  local out cursor=1 total msg="" frame pick
  out="$(history_helper rows "${SCRIPT_DIR}" --mode select)"
  total="$(plan_value "$(printf '%s\n' "${out}" | grep '^ROWS ')" n)"
  [[ -t 1 ]] && { printf '\033[?25l\033[H\033[2J'; trap 'printf "\033[?25h"' EXIT; }
  while true; do
    frame="$(
      step "Option 3: reinstall one project with new settings"
      echo ""
      training_tree_banner
      echo -e "  ${GRAY}Choose an agent: every question of the installation offers its current setting.${RESET}"
      echo ""
      history_helper draw "${SCRIPT_DIR}" --mode select --cursor "${cursor}"
      echo ""
      echo -e "  ${GRAY}${BOLD}↑/↓${RESET}${GRAY} move, ${BOLD}Enter${RESET}${GRAY} = choose, ${BOLD}Esc${RESET}${GRAY} or ${BOLD}b${RESET}${GRAY} = back to the previous menu, ${BOLD}q${RESET}${GRAY} = quit.${RESET}"
      if [[ -n "${msg}" ]]; then warn "${msg}"; else echo ""; fi
    )"
    show_frame "${frame}"
    msg=""
    read_key
    case "${KEY}" in
      up)    (( cursor > 1 )) && cursor=$((cursor - 1)) || cursor=${total} ;;
      down)  (( cursor < total )) && cursor=$((cursor + 1)) || cursor=1 ;;
      enter)
        pick="$(history_helper pick "${SCRIPT_DIR}" --row "${cursor}" | grep '^PICK ' | tail -n 1)"
        if [[ "${pick}" == "PICK none" ]]; then
          msg="Choose an agent row, or the last row."
        else
          TREE_RESULT="pick"; TREE_MARKED="${pick#PICK }"; break
        fi
        ;;
      back)  TREE_RESULT="back"; break ;;
      quit|eof) TREE_RESULT="quit"; break ;;
      *) ;;
    esac
  done
  tree_leave
  return 0
}

# A 3-as pontban választott ágens: a projekt, a platform, és a kérdések alapértékei a mostani
# beállításai (a gyakorló módot a `--training-mode` kapcsoló adja, mint az 1-es pontban).
apply_picked_agent() {
  local pick="$1" path platform out key value
  path="${pick%%$'\t'*}"; path="${path#path=}"
  if [[ -z "${path}" ]]; then
    PATH_NO_DEFAULT=1
    return 0
  fi
  platform="${pick#*$'\t'}"; platform="${platform#platform=}"
  PROJECT_PATH="${path}"
  PLATFORM_CHOICE="${platform}"
  out="$(history_helper settings "${SCRIPT_DIR}" "${path}" "${platform}")" || return 0
  while IFS='=' read -r key value; do
    case "${key}" in
      PROMPT_LANG)      DEFAULT_PROMPT_LANG="${value}" ;;
      PROJECT_LANG)     DEFAULT_PROJECT_LANG="${value}" ;;
      SDD_MODE)         DEFAULT_SDD_MODE="${value}" ;;
      CI_AGENT)         DEFAULT_CI_AGENT="${value}" ;;
      CI_AGENT_COMMAND) DEFAULT_CI_AGENT_COMMAND="${value}" ;;
      GIT_PROVIDER)     [[ -n "${value}" ]] && KEEP_INHERITED_PROVIDER=1 ;;
    esac
  done <<< "${out}"
  echo ""
  success "Target project: ${BOLD}${PROJECT_PATH}${RESET} · platform: ${BOLD}${PLATFORM_CHOICE}${RESET}"
}

opening_menu() {
  keys_available || return 0
  local out live choice rc
  out="$(history_helper scan "${SCRIPT_DIR}")" || return 0
  printf '%s\n' "${out}" | grep -v '^HISTORY ' || true
  live="$(plan_value "$(printf '%s\n' "${out}" | grep '^HISTORY ')" live)"
  [[ "${live:-0}" -gt 0 ]] || return 0
  while true; do
    step "Step 0: ale-spec is already installed on this machine"
    echo ""
    echo -e "  ${CYAN}1)${RESET} install into a new project ${GRAY}[default]${RESET}"
    # Gyakorló módban a 2-es pont szürke és nem választható: a tömeges frissítés a saját beállításokat tartja.
    if [[ "${TRAINING_MODE}" -eq 1 ]]; then
      echo -e "  ${GRAY}2) update the existing installations in bulk (not available in training mode)${RESET}"
    else
      echo -e "  ${CYAN}2)${RESET} update the existing installations in bulk ${GRAY}(settings unchanged)${RESET}"
    fi
    echo -e "  ${CYAN}3)${RESET} reinstall one project with new settings"
    echo ""
    local choices="1-3"
    [[ "${TRAINING_MODE}" -eq 1 ]] && choices="1 or 3"
    echo -ne "  ${MAGENTA}❯${RESET} Choice [${choices}, Enter = 1, ${BOLD}q${RESET} = quit]: "
    if ! read_line; then
      echo ""; error "No input — cancelled."; exit 1
    fi
    choice="${REPLY_LINE//[[:space:]]/}"
    case "${choice}" in
      ""|1)
        # a mappa már itt: az Esc a menüre lép vissza (tiszta képernyővel)
        if [[ -n "${PROJECT_PATH}" ]] || ask_project_path back; then return 0; fi
        clear_back
        continue
        ;;
      2)
        if [[ "${TRAINING_MODE}" -eq 1 ]]; then
          warn "Option 2 is not available in training mode — choose 1 or 3."
          continue
        fi
        local preset=""
        while true; do
          tree_update "${preset}"
          case "${TREE_RESULT}" in
            back) continue 2 ;;
            quit) info "Cancelled — nothing was installed."; exit 0 ;;
          esac
          confirm_training_kept "${TREE_MARKED}" && break
          preset="${TREE_MARKED}"
        done
        step "Updating the installations"
        echo ""
        rc=0
        history_helper update "${SCRIPT_DIR}" "--marked=${TREE_MARKED}" || rc=$?
        exit "${rc}"
        ;;
      3)
        while true; do
          tree_select
          case "${TREE_RESULT}" in
            back) continue 2 ;;
            quit) info "Cancelled — nothing was installed."; exit 0 ;;
          esac
          apply_picked_agent "${TREE_MARKED}"
          [[ -n "${PROJECT_PATH}" ]] && return 0
          # a „nincs a listán” sor: a mappa kézzel; az Esc vissza a fára
          ask_project_path back && return 0
          PATH_NO_DEFAULT=0
        done
        ;;
      q|Q) info "Cancelled — nothing was installed."; exit 0 ;;
      *) warn "Please choose ${choices}, or q to quit." ;;
    esac
  done
}

# `--update-all`: a gépen lévő minden telepítés (`--path`-szal: egy projekt minden ágense)
# újratelepítése a saját beállításaival, kérdés nélkül; a végén a nem frissítettek listája.
run_update_all() {
  local rc=0
  step "Updating the installations (--update-all)"
  echo ""
  if [[ -n "${PROJECT_PATH}" ]]; then
    history_helper update "${SCRIPT_DIR}" --path "${PROJECT_PATH}" || rc=$?
  else
    history_helper scan "${SCRIPT_DIR}" | grep -v '^HISTORY ' || true
    history_helper update "${SCRIPT_DIR}" || rc=$?
  fi
  exit "${rc}"
}

# ── Az Antigravity két sora (agent.md / agent.json) ─────────────────────────
# Az `agy` 1.2.11-től tölti be megbízhatóan a projekt `.agents/agents/` Markdown-
# ágenseit (`agent.md`); a régi `agent.json`-t mérve NEM (2026-10-06, agy 1.3.0).
# Ezért két sor él: az új és a deprecated régi. A választást a felhasználó teszi;
# ha az `agy` a PATH-on van, a verziójához illő sort „(recommended)” jelöléssel látjuk el.
readonly AGY_MD_MIN_VERSION="1.2.11"

# Kiírja az `agy` verzióját (pl. `1.3.0`), vagy semmit, ha nem érhető el.
detect_agy_version() {
  command -v agy >/dev/null 2>&1 || return 0
  agy --version 2>/dev/null | grep -oE '[0-9]+\.[0-9]+\.[0-9]+' | head -n 1 || true
}

# 0, ha az első verzió >= a másodiknál.
version_ge() {
  [[ "$(printf '%s\n%s\n' "$1" "$2" | sort -V | head -n 1)" == "$2" ]]
}

# A régi sor figyelmeztetése — interaktívan a képernyőre, nem-interaktívan a
# standard hibakimenetre.
legacy_antigravity_warning() {
  echo -e "  ${YELLOW}⚠${RESET}  The legacy Antigravity format (agent.json) is not compatible from agy ${AGY_MD_MIN_VERSION}:"
  echo -e "    the CLI does not load it, the subagents will not be callable, and the agent rewrites"
  echo -e "    their prompts itself — shortened, with only part of the rules."
}

# Nem-interaktív `--platform antigravity-legacy`: figyelmeztetés a stderr-re, és
# folytatás csak `--force` mellett — egy szkriptelt telepítés se kapjon csendben
# nem működő ágenseket.
check_legacy_antigravity_flag() {
  [[ "${PLATFORM_CHOICE}" == "antigravity-legacy" ]] || return 0
  legacy_antigravity_warning >&2
  if [[ "${FORCE}" -ne 1 ]]; then
    error "The legacy Antigravity option (deprecated) can only be installed with --force." >&2
    exit 2
  fi
  warn "Continuing with the legacy option (--force)." >&2
}

# ── 2. lépés: Agent platform választó ───────────────────────────────────────
# A célmappában már telepített platform verziója (a platform mappájának `alespec-install.json`-ja,
# a `platform` mező egyezésével) — a platform-menü „Already installed (<verzió>)” jelölése; üres, ha nincs.
installed_version() {
  local platform="$1" dir
  case "${platform}" in
    claude) dir=".claude" ;; cursor) dir=".cursor" ;; codex) dir=".codex" ;;
    copilot) dir=".github" ;; antigravity|antigravity-legacy) dir=".agents" ;; *) return 0 ;;
  esac
  [[ -n "${PROJECT_PATH}" && -f "${PROJECT_PATH}/${dir}/alespec-install.json" ]] || return 0
  python3 - "${PROJECT_PATH}/${dir}/alespec-install.json" "${platform}" <<'PY' 2>/dev/null
import json, sys
try:
    d = json.load(open(sys.argv[1], encoding="utf-8"))
except Exception:
    sys.exit(0)
if d.get("platform") == sys.argv[2]:
    print(d.get("version") or "unknown", end="")
PY
}

# A platform-menü sorának jelölése: narancssárga „Already installed (<verzió>)”, ha a célmappában van.
installed_mark() {
  local v
  v="$(installed_version "$1")"
  [[ -n "${v}" ]] && printf ' %b' "${ORANGE}Already installed (${v})${RESET}"
}

ask_agent_platform() {
  step "Step 2: Choose the agent platform"
  echo ""

  local agy_version="" mark_new="" mark_legacy=""
  agy_version="$(detect_agy_version)"
  if [[ -n "${agy_version}" ]]; then
    echo -e "  ${GRAY}Installed Antigravity CLI: ${BOLD}agy ${agy_version}${RESET}"
    if version_ge "${agy_version}" "${AGY_MD_MIN_VERSION}"; then
      mark_new=" ${GREEN}(recommended)${RESET}"
    else
      mark_legacy=" ${GREEN}(recommended)${RESET}"
    fi
    echo ""
  fi

  echo -e "  ${GRAY}Which AI agent platform do you use?${RESET}"
  echo ""
  echo -e "  ${CYAN}1)${RESET} ${GREEN}●${RESET} Google Antigravity CLI (agy ${AGY_MD_MIN_VERSION} or newer)${mark_new}$(installed_mark antigravity)"
  echo -e "  ${CYAN}2)${RESET} ${GREEN}●${RESET} Google Antigravity CLI — legacy, before agy ${AGY_MD_MIN_VERSION} (deprecated)${mark_legacy}$(installed_mark antigravity-legacy)"
  echo -e "  ${CYAN}3)${RESET} ${GRAY}○${RESET} Google Gemini CLI"
  echo -e "  ${CYAN}4)${RESET} ${GREEN}●${RESET} Claude Code$(installed_mark claude)"
  echo -e "  ${CYAN}5)${RESET} ${GREEN}●${RESET} Cursor$(installed_mark cursor)"
  echo -e "  ${CYAN}6)${RESET} ${GREEN}●${RESET} GitHub Copilot (CLI & IDE)$(installed_mark copilot)"
  echo -e "  ${CYAN}7)${RESET} ${GREEN}●${RESET} Codex CLI$(installed_mark codex)"
  echo ""

  local choice="" confirm=""
  while true; do
    echo -ne "  ${MAGENTA}❯${RESET} Choice [1-7]: "
    read -r choice

    case "${choice}" in
      1)
        PLATFORM_CHOICE="antigravity"
        break
        ;;
      2)
        echo ""
        legacy_antigravity_warning
        echo -ne "  Do you really want the legacy version? [y/${BOLD}N${RESET}]: "
        read -r confirm
        case "$(lower "${confirm}")" in
          y|yes|i|igen)
            PLATFORM_CHOICE="antigravity-legacy"
            break
            ;;
          *)
            echo ""
            ;;
        esac
        ;;
      4)
        PLATFORM_CHOICE="claude"
        break
        ;;
      5)
        PLATFORM_CHOICE="cursor"
        break
        ;;
      6)
        PLATFORM_CHOICE="copilot"
        break
        ;;
      7)
        PLATFORM_CHOICE="codex"
        break
        ;;
      3)
        echo ""
        separator
        echo ""
        echo -e "  ${ORANGE}🚧  Not implemented yet.${RESET}"
        echo ""
        echo -e "  ${GRAY}Currently ${GREEN}Google Antigravity CLI${GRAY}, ${GREEN}Claude Code${GRAY}, ${GREEN}Cursor${GRAY}, ${GREEN}GitHub Copilot${GRAY} and ${GREEN}Codex CLI${GRAY} are supported."
        echo -e "  The other platforms are coming soon!${RESET}"
        echo ""
        separator
        echo ""
        exit 0
        ;;
      *)
        warn "Please choose a number from 1 to 7."
        ;;
    esac
  done

  echo ""
  if [[ "${PLATFORM_CHOICE}" == "antigravity" ]]; then
    success "Platform: ${BOLD}Google Antigravity CLI${RESET}"
  elif [[ "${PLATFORM_CHOICE}" == "antigravity-legacy" ]]; then
    success "Platform: ${BOLD}Google Antigravity CLI — legacy (deprecated)${RESET}"
  elif [[ "${PLATFORM_CHOICE}" == "claude" ]]; then
    success "Platform: ${BOLD}Claude Code${RESET}"
  elif [[ "${PLATFORM_CHOICE}" == "cursor" ]]; then
    success "Platform: ${BOLD}Cursor${RESET}"
  elif [[ "${PLATFORM_CHOICE}" == "codex" ]]; then
    success "Platform: ${BOLD}Codex CLI${RESET}"
  else
    success "Platform: ${BOLD}GitHub Copilot${RESET}"
  fi

  # ── Codex ↔ Antigravity kölcsönös kizárás — előzetes figyelmeztetés ──
  if [[ "${PLATFORM_CHOICE}" == "codex" || "${PLATFORM_CHOICE}" == antigravity* ]]; then
    echo ""
    warn "${BOLD}Codex CLI${RESET} and ${BOLD}Google Antigravity CLI${RESET} use the shared ${BOLD}.agents/skills/${RESET} folder."
    echo -e "  ${GRAY}So in practice only one of them can be installed into a project — if you install"
    echo -e "  this one, you cannot install the other one into the same project later.${RESET}"
  fi
}

# ── 2/b. lépés: Nyelvi választás (LG1/LG7) ──────────────────────────────────
# A két választható nyelv; a `[default]` jelölés az alapértéken (a 3-as pontban az ágens mostani nyelvén).
lang_menu() {
  local def="$1" m_en="" m_hu=""
  if [[ "${def}" == "hu" ]]; then m_hu=" ${GRAY}[default]${RESET}"; else m_en=" ${GRAY}[default]${RESET}"; fi
  echo -e "  ${CYAN}1)${RESET} English${m_en}"
  echo -e "  ${CYAN}2)${RESET} Hungarian${m_hu}"
}

# A két tengely FÜGGETLEN. A leggyakoribb eset — és a default — az `EN` prompt +
# `HU` projekt: az angol instrukció olcsóbb (tokenben) és a gyenge modellek
# pontosabban követik, miközben a leadott dokumentáció magyar marad.
ask_languages() {
  # Flaggel megadott értéket nem kérdezünk újra (12.4: részleges flag-megadás).
  if [[ -n "${PROMPT_LANG_CHOICE}" && -n "${PROJECT_LANG_CHOICE}" ]]; then
    return 0
  fi

  step "Step 2/b: Choose the languages"
  echo ""
  echo -e "  ${GRAY}Two separate settings — they are not the same, and they do not have to match.${RESET}"
  echo ""

  local choice=""

  if [[ -z "${PROMPT_LANG_CHOICE}" ]]; then
    echo -e "  ${WHITE}Which language should the PROMPTS be in?${RESET}"
    echo -e "  ${GRAY}(what the agent reads — it does not affect your documents)${RESET}"
    echo ""
    lang_menu "${DEFAULT_PROMPT_LANG:-en}"
    # A tervezett nyelvek: szürkén, sorszám nélkül — még nem választhatók.
    echo -e "  ${DIM}${GRAY}   German   (coming soon)${RESET}"
    echo -e "  ${DIM}${GRAY}   Spanish  (coming soon)${RESET}"
    echo -e "  ${DIM}${GRAY}   Polish   (coming soon)${RESET}"
    echo ""
    while true; do
      echo -ne "  ${MAGENTA}❯${RESET} Choice [1-2, Enter = default]: "
      read -r choice
      case "${choice}" in
        "")   PROMPT_LANG_CHOICE="${DEFAULT_PROMPT_LANG:-en}"; break ;;
        1)    PROMPT_LANG_CHOICE="en"; break ;;
        2)    PROMPT_LANG_CHOICE="hu"; break ;;
        *)    warn "Please choose 1 or 2." ;;
      esac
    done
    echo ""
  fi

  if [[ -z "${PROJECT_LANG_CHOICE}" ]]; then
    echo -e "  ${WHITE}Which language should the PROJECT be in?${RESET}"
    echo -e "  ${GRAY}(what the agent WRITES: spec.md, plan.md, reports, and its answers to you)${RESET}"
    echo ""
    lang_menu "${DEFAULT_PROJECT_LANG:-en}"
    # A tervezett projekt-nyelvek: szürkén, sorszám nélkül — még nem választhatók.
    echo -e "  ${DIM}${GRAY}   German   (coming soon)${RESET}"
    echo -e "  ${DIM}${GRAY}   Spanish  (coming soon)${RESET}"
    echo -e "  ${DIM}${GRAY}   Polish   (coming soon)${RESET}"
    echo ""
    while true; do
      echo -ne "  ${MAGENTA}❯${RESET} Choice [1-2, Enter = default]: "
      read -r choice
      case "${choice}" in
        "")   PROJECT_LANG_CHOICE="${DEFAULT_PROJECT_LANG:-en}"; break ;;
        1)    PROJECT_LANG_CHOICE="en"; break ;;
        2)    PROJECT_LANG_CHOICE="hu"; break ;;
        *)    warn "Please choose 1 or 2." ;;
      esac
    done
    echo ""
  fi

  success "Prompt language: ${BOLD}$(lang_label "${PROMPT_LANG_CHOICE}")${RESET} · Project language: ${BOLD}$(lang_label "${PROJECT_LANG_CHOICE}")${RESET}"
}

# ── 2/c. lépés: A git-szolgáltató ───────────────────────────────────────────
# Szolgáltató-kód → ember-olvasható címke.
provider_label() {
  case "$1" in
    github)           printf 'GitHub' ;;
    gitlab)           printf 'GitLab' ;;
    bitbucket-cloud)  printf 'Bitbucket Cloud' ;;
    bitbucket-server) printf 'Bitbucket Server' ;;
    local)            printf 'Local (no PR)' ;;
    *)                printf '%s' "$1" ;;
  esac
}

# A helper csak olvasó lekérdezése a menük előtt: a korábbi telepítés szolgáltatója és egy
# másik platform által tartott `.ci/` bedrótozott értékei (`PROVIDER inherited=… ci=… ci_agent=…`).
query_git_provider() {
  local out="" line=""
  if ! out="$(python3 "${SCRIPT_DIR}/prompts/scripts/install-helper.py" --print-git-provider "${PROJECT_PATH}" "${PLATFORM_CHOICE}")"; then
    printf '%s\n' "${out}"
    error "An error occurred while reading the previous installation!"
    exit 1
  fi
  line="$(printf '%s\n' "${out}" | grep '^PROVIDER ' | tail -n 1)"
  PROVIDER_INHERITED="$(plan_value "${line}" inherited)"
  PROVIDER_CI="$(plan_value "${line}" ci)"
  PROVIDER_CI_AGENT="$(plan_value "${line}" ci_agent)"
}

# A korábbi érték átvétele (kapcsoló nélkül, illetve interaktívan Enterre).
keep_inherited_provider() {
  if [[ -n "${PROVIDER_INHERITED}" ]]; then
    GIT_PROVIDER_CHOICE="${PROVIDER_INHERITED}"
    GIT_PROVIDER_KEPT=1
  fi
}

# A célmappa git-tárolójából felismert szolgáltató (a menü `DETECTED` jelölése): az `origin`
# (ennek hiányában az első) remote URL-jének hostja szerint; remote nélküli tároló → `local`;
# nincs git vagy ismeretlen host → üres.
detect_git_provider() {
  local dir="$1" url remote
  [[ -n "${dir}" ]] && command -v git >/dev/null 2>&1 || return 0
  git -C "${dir}" rev-parse --git-dir >/dev/null 2>&1 || return 0
  url="$(git -C "${dir}" remote get-url origin 2>/dev/null)"
  if [[ -z "${url}" ]]; then
    remote="$(git -C "${dir}" remote 2>/dev/null | head -n 1)"
    [[ -n "${remote}" ]] && url="$(git -C "${dir}" remote get-url "${remote}" 2>/dev/null)"
  fi
  if [[ -z "${url}" ]]; then
    printf 'local'
    return 0
  fi
  url="$(lower "${url}")"
  case "${url}" in
    *github.com[:/]*)                       printf 'github' ;;
    *bitbucket.org[:/]*)                    printf 'bitbucket-cloud' ;;
    *dev.azure.com*|*visualstudio.com*)     printf 'azure' ;;
    *gitlab*)                               printf 'gitlab' ;;
    *bitbucket*|*/scm/*)                    printf 'bitbucket-server' ;;
  esac
}

ask_git_provider() {
  # Flaggel megadott értéket nem kérdezünk újra (12.4); nem interaktívan a korábbi érték marad.
  [[ -n "${GIT_PROVIDER_CHOICE}" ]] && return 0
  if [[ "${NON_INTERACTIVE}" -eq 1 ]]; then
    keep_inherited_provider
    return 0
  fi

  step "Step 2/c: Where is the git repository hosted?"
  echo ""
  echo -e "  ${GRAY}The pull requests (merge requests), the CI status and the PR comments go here.${RESET}"
  echo ""
  local detected mark_gh="" mark_gl="" mark_bc="" mark_bs="" mark_lo="" mark_az=""
  local tag=" ${ORANGE}${BOLD}DETECTED${RESET}"
  detected="$(detect_git_provider "${PROJECT_PATH}")"
  case "${detected}" in
    github)           mark_gh="${tag}" ;;
    gitlab)           mark_gl="${tag}" ;;
    bitbucket-cloud)  mark_bc="${tag}" ;;
    bitbucket-server) mark_bs="${tag}" ;;
    local)            mark_lo="${tag}" ;;
    azure)            mark_az="${tag}" ;;
  esac
  echo -e "  ${CYAN}1)${RESET} ${GREEN}●${RESET} GitHub${mark_gh}"
  echo -e "  ${CYAN}2)${RESET} ${GREEN}●${RESET} GitLab${mark_gl}"
  echo -e "  ${CYAN}3)${RESET} ${GREEN}●${RESET} Bitbucket Cloud${mark_bc}"
  echo -e "  ${CYAN}4)${RESET} ${GREEN}●${RESET} Bitbucket Server${mark_bs}"
  echo -e "  ${CYAN}5)${RESET} ${GREEN}●${RESET} Local (no PR)${mark_lo}"
  echo -e "  ${CYAN}6)${RESET} ${GRAY}○${RESET} Azure DevOps${mark_az}"
  # A felismert (és választható) szolgáltató az Enter alapértéke — a korábbi telepítés értéke elé.
  local enter_detected=""
  [[ -n "${detected}" && "${detected}" != "azure" && "${KEEP_INHERITED_PROVIDER}" -ne 1 ]] && enter_detected="${detected}"
  if [[ -n "${enter_detected}" ]]; then
    echo -e "  ${GRAY}Enter: [default: ${RESET}${ORANGE}$(provider_label "${enter_detected}")${RESET}${GRAY} — detected]${RESET}"
  elif [[ -n "${PROVIDER_INHERITED}" ]]; then
    echo -e "  ${GRAY}Enter: [default: keep ${PROVIDER_INHERITED}] — the value of the previous installation${RESET}"
  else
    echo -e "  ${GRAY}Enter: [default] not decided now — /as-project-setup asks${RESET}"
  fi
  echo ""

  local choice=""
  while true; do
    echo -ne "  ${MAGENTA}❯${RESET} Choice [1-6, Enter = default]: "
    read -r choice
    case "${choice}" in
      "")
        if [[ -n "${enter_detected}" ]]; then GIT_PROVIDER_CHOICE="${enter_detected}"; else keep_inherited_provider; fi
        break ;;
      1)  GIT_PROVIDER_CHOICE="github"; break ;;
      2)  GIT_PROVIDER_CHOICE="gitlab"; break ;;
      3)  GIT_PROVIDER_CHOICE="bitbucket-cloud"; break ;;
      4)  GIT_PROVIDER_CHOICE="bitbucket-server"; break ;;
      5)  GIT_PROVIDER_CHOICE="local"; break ;;
      6)
        # A szürke sor nem választható: a korábbi válaszok nem vesznek el, újra kérdezünk.
        echo ""
        echo -e "  ${ORANGE}🚧  Not implemented yet.${RESET}"
        echo -e "  ${GRAY}Currently ${GREEN}GitHub${GRAY}, ${GREEN}GitLab${GRAY}, ${GREEN}Bitbucket Cloud${GRAY}, ${GREEN}Bitbucket Server${GRAY} and ${GREEN}Local${GRAY} are supported.${RESET}"
        echo ""
        ;;
      *) warn "Please choose a number from 1 to 6, or press Enter." ;;
    esac
  done
  echo ""
  if [[ -n "${GIT_PROVIDER_CHOICE}" ]]; then
    success "Git provider: ${BOLD}$(provider_label "${GIT_PROVIDER_CHOICE}")${RESET}"
  else
    success "Git provider: ${BOLD}not decided now${RESET} ${GRAY}(/as-project-setup asks)${RESET}"
  fi
}

# A szolgáltató és a ciklusvég kereszt-ellenőrzése, mielőtt bármi íródna. Interaktívan kétszer
# fut: a 2/c után (ekkor csak a már biztos hiba áll meg) és a 2/d után.
check_git_provider() {
  local final="${GIT_PROVIDER_CHOICE}"
  [[ -n "${final}" ]] || return 0
  if [[ "${SDD_MODE_CHOICE}" == "centralized" ]]; then
    case "${final}" in
      bitbucket-*|local)
        error "Centralized SDD needs GitHub or GitLab as the git provider (got: ${final})."
        if [[ "${GIT_PROVIDER_KEPT}" -eq 1 ]]; then
          echo -e "  ${GRAY}The value was kept from the previous installation. Give ${BOLD}--git-provider github|gitlab${RESET}${GRAY}.${RESET}"
        else
          echo -e "  ${GRAY}Give ${BOLD}--git-provider github|gitlab${RESET}${GRAY}, or choose the isolated cycle end.${RESET}"
        fi
        exit 2
        ;;
    esac
    return 0
  fi
  # Egy másik platform központosított `.ci/`-je mellett (a `.ci/` közös, izoláltan nem íródik).
  [[ -n "${PROVIDER_CI_AGENT}" ]] || return 0
  case "${final}" in
    bitbucket-*|local)
      error "The .ci/ folder of a centralized installation of another platform needs GitHub or GitLab: ${final} cannot be chosen next to it."
      echo -e "  ${GRAY}Give ${BOLD}--git-provider github|gitlab${RESET}${GRAY}, or first reinstall the platform(s) holding .ci/ as isolated"
      echo -e "  (or uninstall them) — that removes the .ci/ folder.${RESET}"
      exit 2
      ;;
    *)
      if [[ "${SDD_MODE_CHOICE}" == "isolated" && -n "${PROVIDER_CI}" && "${PROVIDER_CI}" != "${final}" ]]; then
        local agent_args="--ci-agent ${PROVIDER_CI_AGENT}"
        [[ "${PROVIDER_CI_AGENT}" == "command" ]] && agent_args+=" --ci-agent-command '<template>'"
        error "The .ci/ folder of a centralized installation of another platform is wired to ${PROVIDER_CI}: an isolated installation cannot switch it to ${final}."
        echo -e "  ${GRAY}Reinstall centralized: ${BOLD}--sdd-mode centralized ${agent_args} --git-provider ${final}${RESET}"
        exit 2
      fi
      ;;
  esac
}

# ── 2/d. lépés: A ciklusvég üzemmódja és a CI-ágens ────────────────
# Két kérdés, a másodikat csak a központosított válasz nyitja meg (fut-e a keret a CI-ben; ha igen, melyik ágens). Izolált
# válasznál a `.ci/` mappa NEM jön létre — a hiánya is információ: a
# `00-project-setup` kereszt-ellenőrzése ezt veti össze az `SDD mode` mezővel.
ask_sdd_mode() {
  # Flaggel megadott értéket nem kérdezünk újra (12.4).
  if [[ -n "${SDD_MODE_CHOICE}" ]]; then
    return 0
  fi

  # A központosított út csak PR-es, CI-támogatott szolgáltatóval él.
  local no_central=0
  case "${GIT_PROVIDER_CHOICE}" in bitbucket-*|local) no_central=1 ;; esac

  step "Step 2/d: How does a cycle close?"
  echo ""
  echo -e "  ${GRAY}This decides whether the code review and the merge run on your machine or on CI/CD.${RESET}"
  echo ""
  local def_sdd="${DEFAULT_SDD_MODE:-isolated}" m_iso="" m_cen=""
  [[ "${no_central}" -eq 1 ]] && def_sdd="isolated"
  if [[ "${def_sdd}" == "centralized" ]]; then m_cen=" ${GRAY}[default]${RESET}"; else m_iso=" ${GRAY}[default]${RESET}"; fi
  echo -e "  ${CYAN}1)${RESET} Isolated ${GRAY}— everything runs on the developer machine${RESET}${m_iso}"
  if [[ "${no_central}" -eq 1 ]]; then
    echo -e "  ${CYAN}2)${RESET} ${GRAY}○ Centralized — needs GitHub or GitLab (the git provider: $(provider_label "${GIT_PROVIDER_CHOICE}"))${RESET}"
  else
    echo -e "  ${CYAN}2)${RESET} Centralized ${GRAY}— after the PR is submitted, the review and the merge run on CI/CD${RESET}${m_cen}"
  fi
  echo ""
  local choice=""
  while true; do
    echo -ne "  ${MAGENTA}❯${RESET} Choice [1-2, Enter = default]: "
    read -r choice
    [[ -z "${choice}" ]] && { [[ "${def_sdd}" == "centralized" ]] && choice=2 || choice=1; }
    case "${choice}" in
      1) SDD_MODE_CHOICE="isolated"; break ;;
      2)
        if [[ "${no_central}" -eq 1 ]]; then
          warn "Centralized SDD needs GitHub or GitLab — choose 1, or reinstall with another git provider."
        else
          SDD_MODE_CHOICE="centralized"; break
        fi
        ;;
      *)    warn "Please choose 1 or 2." ;;
    esac
  done
  echo ""

  if [[ "${SDD_MODE_CHOICE}" != "centralized" ]]; then
    success "Cycle end: ${BOLD}isolated${RESET} ${GRAY}(the .ci/ folder is not created)${RESET}"
    return 0
  fi

  [[ -n "${CI_AGENT_CHOICE}" ]] && return 0

  # Fut-e a keret a CI-ben: szabály alapú zárásnál a PR körét a projekt saját
  # szabályai viszik (kötelező reviewer, saját pipeline) — nincs CI-ágens, nincs belépő.
  echo -e "  ${WHITE}Will ale-spec run on CI?${RESET}"
  echo ""
  if [[ "${TRAINING_MODE}" -eq 1 ]]; then
    echo -e "  ${CYAN}1)${RESET} ${GRAY}○ Yes, ale-spec — not in training mode: CI would accept a PR on the short training validation${RESET}"
  else
    echo -e "  ${CYAN}1)${RESET} Yes, ale-spec ${GRAY}— an agent on CI runs the review and the validation of the PR, and sets the check${RESET}"
  fi
  echo -e "  ${CYAN}2)${RESET} No, rule-based ${GRAY}— the rules of your platform take the PR (required reviewers, your own pipeline);${RESET}"
  echo -e "     ${GRAY}no CI agent and no .ci/ entry points; after the merge, /as-finish-pr closes the cycle${RESET}"
  echo ""
  local def_run=""
  case "${DEFAULT_CI_AGENT}" in none) def_run=2 ;; "") ;; *) def_run=1 ;; esac
  [[ -n "${def_run}" ]] && echo -e "  ${GRAY}Enter: [default: ${def_run}] — the current setting${RESET}"
  while true; do
    echo -ne "  ${MAGENTA}❯${RESET} Choice [1-2]: "
    read -r choice
    [[ -z "${choice}" ]] && choice="${def_run}"
    case "${choice}" in
      1) if [[ "${TRAINING_MODE}" -eq 1 ]]; then
           warn "In training mode ale-spec does not run on CI — choose 2 (rule-based)."
         else
           break
         fi ;;
      2) CI_AGENT_CHOICE="none"; break ;;
      *) warn "Please choose 1 or 2." ;;
    esac
  done
  echo ""
  if [[ "${CI_AGENT_CHOICE}" == "none" ]]; then
    success "Cycle end: ${BOLD}centralized${RESET} · rule-based ${GRAY}(ale-spec does not run on CI)${RESET}"
    return 0
  fi

  echo -e "  ${WHITE}Which agent should run on CI?${RESET}"
  echo -e "  ${GRAY}(its command is HARD-WIRED into the .ci/ entry points — to switch, reinstall)${RESET}"
  echo ""
  echo -e "  ${CYAN}1)${RESET} claude-code  ${GRAY}claude -p … --permission-mode acceptEdits${RESET}"
  echo -e "  ${CYAN}2)${RESET} cursor       ${GRAY}cursor-agent -p … --force${RESET}"
  echo -e "  ${CYAN}3)${RESET} copilot      ${GRAY}copilot -p … --allow-all-tools${RESET}"
  echo -e "  ${CYAN}4)${RESET} antigravity  ${GRAY}agy -p … --output-format stream-json (rule list on the runner)${RESET}"
  echo -e "  ${CYAN}5)${RESET} command      ${GRAY}your own command (an event-driven integration of the platform, etc.)${RESET}"
  echo ""
  case "${DEFAULT_CI_AGENT}" in
    claude-code|cursor|copilot|antigravity|command)
      echo -e "  ${GRAY}Enter: [default: ${DEFAULT_CI_AGENT}] — the current setting${RESET}" ;;
  esac
  while true; do
    echo -ne "  ${MAGENTA}❯${RESET} Choice [1-5]: "
    read -r choice
    if [[ -z "${choice}" ]]; then
      case "${DEFAULT_CI_AGENT}" in
        claude-code|cursor|copilot|antigravity|command) CI_AGENT_CHOICE="${DEFAULT_CI_AGENT}"; break ;;
      esac
    fi
    case "${choice}" in
      1) CI_AGENT_CHOICE="claude-code"; break ;;
      2) CI_AGENT_CHOICE="cursor"; break ;;
      3) CI_AGENT_CHOICE="copilot"; break ;;
      4) CI_AGENT_CHOICE="antigravity"; break ;;
      5) CI_AGENT_CHOICE="command"; break ;;
      *) warn "Please choose from 1 to 5." ;;
    esac
  done
  echo ""

  if [[ "${CI_AGENT_CHOICE}" == "antigravity" && -z "${CI_AGENT_PERMISSIONS_CHOICE}" ]]; then
    echo -e "  ${WHITE}The permission mode of agy?${RESET}"
    echo -e "  ${CYAN}1)${RESET} rules  ${GRAY}rule list in the settings.json of the runner (recommended)${RESET}"
    echo -e "  ${CYAN}2)${RESET} skip   ${GRAY}--dangerously-skip-permissions — only on a disposable, isolated runner${RESET}"
    echo ""
    while true; do
      echo -ne "  ${MAGENTA}❯${RESET} Choice [1-2]: "
      read -r choice
      case "${choice}" in
        1|"") CI_AGENT_PERMISSIONS_CHOICE="rules"; break ;;
        2) CI_AGENT_PERMISSIONS_CHOICE="skip"; break ;;
        *) warn "Please choose 1 or 2." ;;
      esac
    done
    echo ""
  fi

  if [[ "${CI_AGENT_CHOICE}" == "command" ]]; then
    echo -e "  ${WHITE}What should the command template be?${RESET}"
    echo -e "  ${GRAY}(the ${BOLD}{prompt}${RESET}${GRAY} placeholder resolves to the text of the skill call)${RESET}"
    echo ""
    [[ -n "${DEFAULT_CI_AGENT_COMMAND}" ]] && echo -e "  ${GRAY}Enter: [default: ${DEFAULT_CI_AGENT_COMMAND}] — the current template${RESET}"
    while true; do
      echo -ne "  ${MAGENTA}❯${RESET} Template: "
      read -r CI_AGENT_COMMAND_CHOICE
      [[ -z "${CI_AGENT_COMMAND_CHOICE}" ]] && CI_AGENT_COMMAND_CHOICE="${DEFAULT_CI_AGENT_COMMAND}"
      if [[ "${CI_AGENT_COMMAND_CHOICE}" == *"{prompt}"* ]]; then break; fi
      warn "The template must contain the {prompt} placeholder."
    done
    echo ""
  fi

  success "Cycle end: ${BOLD}centralized${RESET} · CI agent: ${BOLD}${CI_AGENT_CHOICE}${RESET}"
}

# A gyakorló mód izolált vagy szabály alapú központosított ciklusvéggel él (`--ci-agent none`: az
# ale-spec nem fut a CI-ben). CI-ágenssel a CI a rövid, nyitott tételeket elfogadó validálással engedne
# be PR-t — ez itt áll meg, még a telepítés előtt.
check_training_mode() {
  if [[ "${TRAINING_MODE}" -eq 1 && "${SDD_MODE_CHOICE:-isolated}" == "centralized" && "${CI_AGENT_CHOICE}" != "none" ]]; then
    error "--training-mode with --sdd-mode centralized only works with --ci-agent none (ale-spec does not run on CI)."
    exit 2
  fi
}

# A CI-flagek átadása az install-helper.py-nak. A tömb SOHA nem üres (az
# `--sdd-mode` mindig benne van), ezért `set -u` mellett is biztonságos.
HELPER_CI_ARGS=()
build_helper_ci_args() {
  HELPER_CI_ARGS=(--sdd-mode "${SDD_MODE_CHOICE:-isolated}")
  [[ -n "${CI_AGENT_CHOICE}" ]] && HELPER_CI_ARGS+=(--ci-agent "${CI_AGENT_CHOICE}")
  [[ -n "${CI_AGENT_COMMAND_CHOICE}" ]] && HELPER_CI_ARGS+=(--ci-agent-command "${CI_AGENT_COMMAND_CHOICE}")
  [[ -n "${CI_AGENT_PERMISSIONS_CHOICE}" ]] && HELPER_CI_ARGS+=(--ci-agent-permissions "${CI_AGENT_PERMISSIONS_CHOICE}")
  # a végső érték (a kapcsolóé vagy az örökölt) — a helper telepítő ága maga nem örököl
  [[ -n "${GIT_PROVIDER_CHOICE}" ]] && HELPER_CI_ARGS+=(--git-provider "${GIT_PROVIDER_CHOICE}")
  [[ -n "${DOCS_BASE_URL_CHOICE}" ]] && HELPER_CI_ARGS+=(--docs-base-url "${DOCS_BASE_URL_CHOICE}")
  [[ -n "${DOCS_URL_TEMPLATE_CHOICE}" ]] && HELPER_CI_ARGS+=(--docs-url-template "${DOCS_URL_TEMPLATE_CHOICE}")
  [[ "${TRAINING_MODE}" -eq 1 ]] && HELPER_CI_ARGS+=(--training-mode)
  [[ -n "${DEFAULT_AGENT_CHOICE}" ]] && HELPER_CI_ARGS+=(--default-agent "${DEFAULT_AGENT_CHOICE}")
  return 0
}

# Az alapértelmezett ágens (`./alespec` — a plugin-beállítás modellhívásai): csak akkor kérdez,
# ha a célprojektben már van MÁSIK telepített platform; egy platformnál az az alapértelmezett.
# A választás a `.alespec-env/agent.local.env`-be kerül (nem követett, fejlesztőnként).
ask_default_agent() {
  [[ -n "${DEFAULT_AGENT_CHOICE}" || "${NON_INTERACTIVE}" -eq 1 || -z "${PROJECT_PATH}" ]] && return 0
  local current="${PLATFORM_CHOICE%-legacy}" others=() p v
  for p in claude antigravity codex copilot cursor; do
    [[ "${p}" == "${current}" ]] && continue
    v="$(installed_version "${p}")"
    [[ -n "${v}" ]] && others+=("${p}")
  done
  [[ ${#others[@]} -eq 0 ]] && return 0
  local options=("${current}" "${others[@]}") saved="" i choice
  if [[ -f "${PROJECT_PATH}/.alespec-env/agent.local.env" ]]; then
    saved="$(sed -n 's/^ALESPEC_DEFAULT_AGENT=//p' "${PROJECT_PATH}/.alespec-env/agent.local.env" | tail -1)"
  fi
  step "Step 2/e: The default agent of ./alespec"
  echo ""
  echo -e "  ${GRAY}The project has more than one agent platform. ./alespec (the project's command line) calls one of them${RESET}"
  echo -e "  ${GRAY}non-interactively when the plugin setup needs a model; the choice is yours only (not tracked).${RESET}"
  echo ""
  for i in "${!options[@]}"; do
    local mark=""
    [[ "${options[$i]}" == "${saved:-${current}}" ]] && mark=" ${GRAY}[default]${RESET}"
    echo -e "  ${CYAN}$((i + 1)))${RESET} ${options[$i]}${mark}"
  done
  echo ""
  while true; do
    echo -ne "  ${MAGENTA}❯${RESET} Choice [1-${#options[@]}, Enter = default]: "
    read -r choice
    if [[ -z "${choice}" ]]; then
      DEFAULT_AGENT_CHOICE="${saved:-${current}}"; break
    fi
    if [[ "${choice}" =~ ^[0-9]+$ ]] && (( choice >= 1 && choice <= ${#options[@]} )); then
      DEFAULT_AGENT_CHOICE="${options[$((choice - 1))]}"; break
    fi
  done
  return 0
}

# Nyelvi kód → ember-olvasható címke.
lang_label() {
  case "$1" in
    en) printf 'English' ;;
    hu) printf 'Hungarian' ;;
    *)  printf '%s' "$1" ;;
  esac
}

# ── A keret fájljainak összevetése és a telepítés ───────────────────────────
# A helper (`--plan`) összeveti a telepítendő fájlokat a projekttel és a platformok
# `alespec-install.json` fájllistájával, és kiírja, mi ütközik; a shell csak kérdez.
# Így a `.sh` és a `.ps1` nem térhet el: a döntés logikája egy helyen, a helperben él.
#   - helyben módosított keretfájl: felülír mindet / megtart mindet / megszakít
#     (nem interaktívan `--force` nélkül megáll, `--force`-szal felülír);
#   - ütköző, nem a keret által írt fájl: kihagyja / megszakít — felülírást nem kínál,
#     a `--force` sem írja felül;
#   - régi, fájllista nélküli telepítés: megáll, a törlendő keret-mappák listájával.

# Egy `kulcs=érték` mező a helper `PLAN …` összesítő sorából.
plan_value() {
  printf '%s\n' "$1" | tr ' ' '\n' | grep "^$2=" | cut -d= -f2
}

# A helper `--plan` futása: a listákat a helper maga írja ki (a hibakimenetre), a standard
# kimenetén csak az összesítő sor áll — ez kerül a `PLAN_SUMMARY`-be.
run_helper_plan() {
  if ! PLAN_SUMMARY="$("$@" --plan)"; then
    printf '%s\n' "${PLAN_SUMMARY}"
    error "An error occurred while copying the files!"
    exit 1
  fi
  PLAN_SUMMARY="$(printf '%s\n' "${PLAN_SUMMARY}" | grep '^PLAN ' | tail -n 1)"
}

run_helper_install() {
  local success_msg="$1"
  local helper=(python3 "${SCRIPT_DIR}/prompts/scripts/install-helper.py" "${PLATFORM_CHOICE}" "${SCRIPT_DIR}" "${PROJECT_PATH}" "${PROMPT_LANG_CHOICE}" "${PROJECT_LANG_CHOICE}" "${HELPER_CI_ARGS[@]}")
  local decision=() answer=""

  run_helper_plan "${helper[@]}"
  if [[ "$(plan_value "${PLAN_SUMMARY}" legacy)" != "0" ]]; then
    error "Old installation (no file list): delete the framework folders listed above, then install again."
    exit 1
  fi

  if [[ "$(plan_value "${PLAN_SUMMARY}" conflicts)" != "0" ]]; then
    if [[ "${NON_INTERACTIVE}" -eq 1 ]]; then
      error "Conflicting files: the framework does not overwrite files of the project, not even with --force."
      echo -e "  ${GRAY}Rename the files above (the framework uses their names), or run the"
      echo -e "  installer interactively and skip them.${RESET}"
      exit 1
    fi
    echo -ne "    ${YELLOW}?${RESET} Skip them (the rest of the framework is installed), or abort? [${BOLD}s${RESET}/${BOLD}a${RESET}]: "
    read -r answer
    case "$(lower "${answer}")" in
      s|skip|k|kihagyás|kihagyas) decision+=(--on-conflict skip) ;;
      *) error "Installation aborted."; exit 1 ;;
    esac
  fi

  if [[ "$(plan_value "${PLAN_SUMMARY}" modified)" != "0" ]]; then
    if [[ "${NON_INTERACTIVE}" -eq 1 ]]; then
      if [[ "${FORCE}" -ne 1 ]]; then
        error "Locally modified framework files: not overwritten in non-interactive mode."
        echo -e "  ${GRAY}Pass ${BOLD}--force${RESET}${GRAY} if you overwrite them on purpose, or run the"
        echo -e "  installer interactively and keep them.${RESET}"
        exit 1
      fi
      warn "Overwriting (--force): the locally modified framework files above."
      decision+=(--on-modified overwrite)
    else
      echo -ne "    ${YELLOW}?${RESET} Overwrite all, keep all (the rest is updated), or abort? [${BOLD}o${RESET}/${BOLD}k${RESET}/${BOLD}a${RESET}]: "
      read -r answer
      case "$(lower "${answer}")" in
        o|overwrite|f|felülírás|feluliras) decision+=(--on-modified overwrite) ;;
        k|keep|t|megtartás|megtartas) decision+=(--on-modified keep) ;;
        *) error "Installation aborted."; exit 1 ;;
      esac
    fi
  fi

  # Eltérő Copilot-modell a .github/copilot/settings.json-ban: a keret értéke (a költség ezen
  # múlik) vagy a projekté. A kapcsoló erősebb a --force-nál; nem interaktívan --force nélkül
  # a telepítés NEM áll meg, hanem megtartja (jelöletlenül) és figyelmeztet.
  local cs_differ cs_project
  cs_differ="$(plan_value "${PLAN_SUMMARY}" copilot_settings)"
  cs_project="$(plan_value "${PLAN_SUMMARY}" copilot_project)"
  if [[ "${COPILOT_SETTINGS_CHOICE}" == "overwrite" ]]; then
    decision+=(--on-copilot-settings overwrite-project)
  elif [[ "${COPILOT_SETTINGS_CHOICE}" == "keep" ]]; then
    decision+=(--on-copilot-settings keep)
  elif [[ "${cs_differ:-0}" != "0" || "${cs_project:-0}" != "0" ]]; then
    if [[ "${NON_INTERACTIVE}" -eq 1 ]]; then
      if [[ "${FORCE}" -eq 1 ]]; then
        warn "Overwriting (--force): the different Copilot model (the one kept earlier by the project stays; to overwrite: --on-copilot-settings overwrite)."
        decision+=(--on-copilot-settings overwrite)
      else
        warn "Different Copilot model: kept (non-interactive mode, without --force). To overwrite: --on-copilot-settings overwrite or --force."
      fi
    else
      echo -e "    The framework runs the main Copilot session with a cheaper model; the key(s) above say otherwise."
      echo -ne "    ${YELLOW}?${RESET} Overwrite with the framework value (recommended), or keep the project value? [${BOLD}o${RESET}/${BOLD}k${RESET}]: "
      read -r answer
      case "$(lower "${answer}")" in
        ""|o|overwrite|f|felülírás|feluliras) decision+=(--on-copilot-settings overwrite-project) ;;
        k|keep|t|megtartás|megtartas) decision+=(--on-copilot-settings keep) ;;
        *) error "Installation aborted."; exit 1 ;;
      esac
    fi
  fi

  info "Copying files and configuring models..."
  if "${helper[@]}" ${decision[@]+"${decision[@]}"}; then
    success "${success_msg}"
    INSTALL_STATUS="done"
  else
    error "An error occurred while copying the files!"
    exit 1
  fi
}

# ── Eltávolítás (`--uninstall`) ─────────────────────────────────────────────
# A fájllista alapján: a változatlan keretfájl törlődik, a módosított és a projekt
# fájljai maradnak (listázva). Interaktívan egy kérdés a lista után; nem interaktívan
# megerősítés nélkül fut (csak újratelepítéssel visszahozható fájlt töröl).
uninstall_platform() {
  local helper=(python3 "${SCRIPT_DIR}/prompts/scripts/install-helper.py" "${PLATFORM_CHOICE}" "${SCRIPT_DIR}" "${PROJECT_PATH}" --uninstall)
  local answer=""
  step "Uninstall"
  echo ""
  run_helper_plan "${helper[@]}"
  if [[ "$(plan_value "${PLAN_SUMMARY}" missing)" != "0" ]]; then
    error "Nothing to remove: there is no ale-spec installation for this platform in this project."
    exit 1
  fi
  if [[ "$(plan_value "${PLAN_SUMMARY}" legacy)" != "0" ]]; then
    error "Old installation (no file list): delete the framework folders listed above by hand."
    exit 1
  fi
  if [[ "${NON_INTERACTIVE}" -ne 1 ]]; then
    echo -ne "    ${YELLOW}?${RESET} Delete the framework files above? [${BOLD}y${RESET}/${BOLD}n${RESET}]: "
    read -r answer
    case "$(lower "${answer}")" in
      y|yes|i|igen) ;;
      *) error "Uninstall aborted."; exit 1 ;;
    esac
  fi
  if "${helper[@]}"; then
    success "Uninstall complete."
  else
    error "An error occurred during the uninstall!"
    exit 1
  fi
}

# Igaz, ha a megadott mappák közül legalább egy már létezik és nem üres.
has_existing_content() {
  local dir=""
  for dir in "$@"; do
    if [[ -d "${dir}" ]] && [[ -n "$(ls -A "${dir}" 2>/dev/null)" ]]; then
      return 0
    fi
  done
  return 1
}

# ── Codex ↔ Antigravity kölcsönös kizárás ─────────────────────────────────────
# A Codex és az Antigravity UGYANAZT a .agents/skills/ mappát használja, ezért
# egy projektbe csak az egyik telepíthető értelmesen. Ha a másik platform egyedi
# markere (.codex/agents vagy .agents/agents) már létezik, figyelmeztet és rákérdez.
# Argumentumok: <másik-platform-marker-mappa> <másik-platform-neve>
check_mutual_exclusion() {
  local other_marker="$1"
  local other_name="$2"

  if has_existing_content "${other_marker}"; then
    echo ""
    warn "It looks like ${BOLD}${other_name}${RESET} is already installed in this project."
    echo -e "  ${GRAY}Codex and Antigravity use the shared ${BOLD}.agents/skills/${RESET}${GRAY} folder,"
    echo -e "  so continuing may overwrite the skills of ${other_name}.${RESET}"
    if [[ "${NON_INTERACTIVE}" -eq 1 ]]; then
      if [[ "${FORCE}" -eq 1 ]]; then
        warn "Continuing (--force)."
        return 0
      fi
      error "Stopping in non-interactive mode. Pass --force if you overwrite on purpose."
      exit 1
    fi
    echo -ne "    ${YELLOW}?${RESET} Do you really want to continue? [${BOLD}y${RESET}/${BOLD}n${RESET}]: "
    local answer=""
    read -r answer
    case "$(lower "${answer}")" in
      y|yes|i|igen)
        return 0
        ;;
      *)
        error "Installation aborted."
        exit 1
        ;;
    esac
  fi
}

# ── Google Antigravity Telepítés ──────────────────────────────
install_antigravity() {

  # ── Codex ↔ Antigravity kölcsönös kizárás ──
  check_mutual_exclusion "${PROJECT_PATH}/.codex/agents" "Codex CLI"


  # ── Agents & Skills ──
  echo ""
  echo -e "  ${BLUE}📦 Installing Antigravity agents and skills${RESET}"
  separator

  run_helper_install "Antigravity agents and skills configured and copied successfully!"
}

# ── Claude Code Telepítés ─────────────────────────────────────
install_claude() {


  # ── Agents & Skills ──
  echo ""
  echo -e "  ${BLUE}📦 Installing Claude agents and skills (.claude/)${RESET}"
  separator

  run_helper_install "Claude agents and skills configured and copied successfully!"
}

# ── GitHub Copilot Telepítés ──────────────────────────────────
install_copilot() {


  # ── Agents & Skills ──
  echo ""
  echo -e "  ${BLUE}📦 Installing Copilot agents and skills (.github/)${RESET}"
  separator

  run_helper_install "Copilot agents and skills configured and copied successfully!"
}

# ── Cursor Telepítés ──────────────────────────────────────────
install_cursor() {


  # ── Agents & Skills ──
  echo ""
  echo -e "  ${BLUE}📦 Installing Cursor subagents and skills (.cursor/)${RESET}"
  separator

  run_helper_install "Cursor rules and commands configured and copied successfully!"
}

# ── Codex CLI Telepítés ───────────────────────────────────────
install_codex() {

  # ── Codex ↔ Antigravity kölcsönös kizárás ──
  check_mutual_exclusion "${PROJECT_PATH}/.agents/agents" "Google Antigravity CLI"

  # ── .codex létezik, de nem mappa (stray fájl/hivatkozás) ──
  if [[ -e "${PROJECT_PATH}/.codex" && ! -d "${PROJECT_PATH}/.codex" ]]; then
    warn "${DIM}${PROJECT_PATH}/.codex${RESET} exists, but it is not a folder (a file or a link)."
    echo -e "  ${GRAY}For the Codex installation it must be a folder.${RESET}"
    echo -ne "    ${YELLOW}?${RESET} Remove it and create it as a folder? [${BOLD}y${RESET}/${BOLD}n${RESET}]: "
    local codex_rm=""
    read -r codex_rm
    case "$(lower "${codex_rm}")" in
      y|yes|i|igen)
        rm -f "${PROJECT_PATH}/.codex"
        ;;
      *)
        error "Installation aborted. Delete or rename the .codex file, then run again."
        exit 1
        ;;
    esac
  fi


  # ── Agents & Skills ──
  echo ""
  echo -e "  ${BLUE}📦 Installing Codex subagents (.codex/agents/) and skills (.agents/skills/)${RESET}"
  separator

  run_helper_install "Codex subagents (TOML) and skills configured and copied successfully!"
}

# ── 3. lépés: Másolás és Konfigurálás (Orchestrator) ─────────────────────────
install_platforms() {
  step "Step 3: Installation"
  echo ""

  if [[ "${PLATFORM_CHOICE}" == antigravity* ]]; then
    install_antigravity
  elif [[ "${PLATFORM_CHOICE}" == "claude" ]]; then
    install_claude
  elif [[ "${PLATFORM_CHOICE}" == "cursor" ]]; then
    install_cursor
  elif [[ "${PLATFORM_CHOICE}" == "codex" ]]; then
    install_codex
  else
    install_copilot
  fi
}

# ── Összefoglaló ────────────────────────────────────────────────────────────
show_summary() {
  echo ""
  separator
  echo ""

  echo -e "  ${GREEN}${BOLD}🎉 Installation complete!${RESET}"
  echo ""
  echo -e "  ${WHITE}Project:${RESET}  ${BOLD}${PROJECT_PATH}${RESET}"

  # ── Nyelvi visszajelzés (12.3 / LG2) ──
  # Ez az EGYETLEN hely, ahol a felhasználó szembesül a nyelvi választásával:
  # a projektbe semmilyen nyelvi mező nem kerül (LG17), tehát utólag sehol nem
  # tudja megnézni, mit választott. Ezért nem elhagyható kozmetika.
  echo -e "  ${WHITE}Prompt language:${RESET}  ${BOLD}$(lang_label "${PROMPT_LANG_CHOICE}")${RESET} ${GRAY}(what the agent reads)${RESET}"
  echo -e "  ${WHITE}Project language:${RESET} ${BOLD}$(lang_label "${PROJECT_LANG_CHOICE}")${RESET} ${GRAY}(what the agent writes: spec.md, plan.md, reports, answers)${RESET}"
  echo ""
  echo -e "  ${YELLOW}⚠${RESET}  ${GRAY}Both languages are ${BOLD}hard-wired${RESET}${GRAY} into the installed prompts."
  echo -e "     The project has no language setting, so switching is only possible by ${BOLD}reinstalling${RESET}${GRAY}.${RESET}"

  # ── A git-szolgáltató ──
  echo ""
  if [[ -n "${GIT_PROVIDER_CHOICE}" ]]; then
    local kept=""
    [[ "${GIT_PROVIDER_KEPT}" -eq 1 ]] && kept=" ${GRAY}(kept from the previous installation)${RESET}"
    echo -e "  ${WHITE}Git provider:${RESET} ${BOLD}$(provider_label "${GIT_PROVIDER_CHOICE}")${RESET}${kept}"
  else
    echo -e "  ${WHITE}Git provider:${RESET} ${BOLD}not decided${RESET} ${GRAY}(/as-project-setup asks; to set it: --git-provider)${RESET}"
  fi

  # ── A ciklusvég üzemmódja ──
  # Ugyanaz a logika, mint a nyelveknél: a projektbe nem kerül `CI agent` mező,
  # tehát a felhasználó utólag sehol nem tudja megnézni, mit választott.
  if [[ "${SDD_MODE_CHOICE}" == "centralized" ]]; then
    echo ""
    if [[ "${CI_AGENT_CHOICE}" == "none" ]]; then
      echo -e "  ${WHITE}Cycle end:${RESET} ${BOLD}centralized${RESET} ${GRAY}(after the PR, the rules of the platform take it)${RESET}"
      echo -e "  ${WHITE}CI agent:${RESET}  ${BOLD}none${RESET} ${GRAY}(rule-based: ale-spec does not run on CI, the rules of the platform take the PR)${RESET}"
    else
      echo -e "  ${WHITE}Cycle end:${RESET} ${BOLD}centralized${RESET} ${GRAY}(the review and the merge run on CI/CD)${RESET}"
      echo -e "  ${WHITE}CI agent:${RESET}  ${BOLD}${CI_AGENT_CHOICE}${RESET} ${GRAY}(hard-wired into the ${BOLD}.ci/${RESET}${GRAY} entry points)${RESET}"
    fi
    if [[ "${CI_AGENT_CHOICE}" == "antigravity" ]]; then
      echo -e "  ${WHITE}Permissions:${RESET} ${BOLD}${CI_AGENT_PERMISSIONS_CHOICE:-rules}${RESET} ${GRAY}(the commands of the project: AS_CI_ALLOWED_COMMANDS)${RESET}"
    fi
    echo ""
    echo -e "  ${GRAY}The ${DIM}${PROJECT_PATH}/.ci/${RESET}${GRAY} folder is ${BOLD}owned by the framework${RESET}${GRAY} — it is overwritten on reinstall,"
    echo -e "  so do not edit it. What is yours (secrets, runner pool, organization rules)"
    echo -e "  lives in the pipeline file, which the installer ${BOLD}never overwrites${RESET}${GRAY}.${RESET}"
  fi

  # ── Gyakorló mód ──
  if [[ "${TRAINING_MODE}" -eq 1 ]]; then
    echo ""
    echo -e "  ${RED}${BOLD}TRAINING MODE — DO NOT USE IN PRODUCTION. 02–05, quick-flow, 07-validate and validate-quick-flow are the short training versions (the model decides instead of asking; at most two validation rounds; open items are accepted).${RESET}"
  fi

  if [[ "${PLATFORM_CHOICE}" == antigravity* ]]; then
    local agent_format="agent.md" agent_label="Google Antigravity CLI"
    if [[ "${PLATFORM_CHOICE}" == "antigravity-legacy" ]]; then
      agent_format="agent.json"
      agent_label="Google Antigravity CLI — legacy (deprecated)"
    fi
    echo -e "  ${WHITE}Platform:${RESET} ${BOLD}${agent_label}${RESET}"
    echo ""
    echo -e "  ${GRAY}The installed structure:${RESET}"
    echo -e "  ${DIM}${PROJECT_PATH}/.agents/"
    echo -e "  ├── agents/        ${CYAN}(<name>/${agent_format} — agent definitions with model configuration)${RESET}${DIM}"
    echo -e "  └── skills/        ${CYAN}(phase skills, SKILL.md)${RESET}"
    echo ""
    separator
    echo ""
    echo -e "  ${GRAY}To start, launch the Antigravity CLI in your project,"
    echo -e "  and ask it to run the ${CYAN}as-project-setup${GRAY} skill.${RESET}"
  elif [[ "${PLATFORM_CHOICE}" == "claude" ]]; then
    echo -e "  ${WHITE}Platform:${RESET} ${BOLD}Claude Code${RESET}"
    echo ""
    echo -e "  ${GRAY}The installed structure:${RESET}"
    echo -e "  ${DIM}${PROJECT_PATH}/.claude/"
    echo -e "  ├── agents/        ${CYAN}(agent MD files with model configuration)${RESET}${DIM}"
    echo -e "  └── skills/        ${CYAN}(phase skills, SKILL.md)${RESET}"
    echo ""
    separator
    echo ""
    echo -e "  ${GRAY}To start, launch Claude Code in your project,"
    echo -e "  and run the ${CYAN}as-project-setup${GRAY} skill.${RESET}"
  elif [[ "${PLATFORM_CHOICE}" == "cursor" ]]; then
    echo -e "  ${WHITE}Platform:${RESET} ${BOLD}Cursor${RESET}"
    echo ""
    echo -e "  ${GRAY}The installed structure:${RESET}"
    echo -e "  ${DIM}${PROJECT_PATH}/.cursor/"
    echo -e "  ├── agents/        ${CYAN}(subagent MD files with model + effort + readonly configuration)${RESET}${DIM}"
    echo -e "  └── skills/        ${CYAN}(phase skills, SKILL.md)${RESET}"
    echo ""
    echo -e "  ${DIM}${GRAY}Note: the \`model\` field of a subagent takes effect natively; \`effort\` is"
    echo -e "  a visible recommendation (Cursor skips frontmatter keys it does not know).${RESET}"
    echo ""
    separator
    echo ""
    echo -e "  ${GRAY}To start, launch the Cursor Agent CLI (${CYAN}agent${GRAY}) in your project,"
    echo -e "  and ask it to run the ${CYAN}as-project-setup${GRAY} skill.${RESET}"
  elif [[ "${PLATFORM_CHOICE}" == "codex" ]]; then
    echo -e "  ${WHITE}Platform:${RESET} ${BOLD}Codex CLI${RESET}"
    echo ""
    echo -e "  ${GRAY}The installed structure:${RESET}"
    echo -e "  ${DIM}${PROJECT_PATH}/.codex/"
    echo -e "  ├── agents/        ${CYAN}(subagent TOML files with model + reasoning-effort + sandbox configuration)${RESET}${DIM}"
    echo -e "  └── scripts/       ${CYAN}(helper scripts)${RESET}${DIM}"
    echo -e "  ${PROJECT_PATH}/.agents/"
    echo -e "  └── skills/        ${CYAN}(skill SKILL.md files — Codex reads the project skills from here)${RESET}"
    echo ""
    echo -e "  ${DIM}${GRAY}Note: the \`model\` and \`model_reasoning_effort\` fields of a subagent"
    echo -e "  take effect natively. The skills use the .agents/skills/ folder SHARED with"
    echo -e "  Antigravity — only one of the two can be installed into the same project.${RESET}"
    echo ""
    separator
    echo ""
    echo -e "  ${GRAY}To start, launch the Codex CLI in your project,"
    echo -e "  and ask it to run the ${CYAN}as-project-setup${GRAY} skill.${RESET}"
  else
    echo -e "  ${WHITE}Platform:${RESET} ${BOLD}GitHub Copilot (CLI & IDE)${RESET}"
    echo ""
    echo -e "  ${GRAY}The installed structure:${RESET}"
    echo -e "  ${DIM}${PROJECT_PATH}/.github/"
    echo -e "  ├── agents/        ${CYAN}(*.agent.md files with model configuration)${RESET}${DIM}"
    echo -e "  └── skills/        ${CYAN}(phase skills, as-<name>/SKILL.md)${RESET}"
    echo ""
    separator
    echo ""
    echo -e "  ${GRAY}To start, in the Copilot Chat window or in the Copilot CLI"
    echo -e "  call the ${CYAN}/as-project-setup${GRAY} skill!${RESET}"
  fi
  # A futó ágens-munkamenetek a skilleket és az ágenseket csak induláskor töltik be.
  echo ""
  echo -e "  ${ORANGE}${BOLD}⚠  RESTART EVERY AGENT in the target project.${RESET}"
  echo -e "  ${GRAY}Running agent sessions (CLI and IDE chat windows) load the skills and agents only when they"
  echo -e "  start: close them and start them again in ${BOLD}${PROJECT_PATH}${RESET}${GRAY}.${RESET}"
  echo ""
}

# ── Használat (LG20) ────────────────────────────────────────────────────────
usage() {
  cat <<'USAGE'
AleSpec installer

Usage:
  ./install.sh                      interactive mode (unchanged, this is the default)
  ./install.sh [options]            non-interactive / partly pre-filled mode

Options:
  --platform <name>      claude | codex | antigravity | cursor | copilot
                         | antigravity-legacy (deprecated: agent.json, for agy CLIs
                         before 1.2.11 — only with --force)
  --prompt-lang <lang>   hu | en    — the language of the agent INSTRUCTIONS (default: en)
  --project-lang <lang>  hu | en    — what the agent WRITES into the project  (default: en)
  --path <path>          the folder of the target project
  --force                overwrites the locally modified framework files (without it,
                         non-interactive mode STOPS); it does not overwrite the
                         conflicting files of the project either; it overwrites a different
                         Copilot model, but not the one the project kept earlier
  --on-copilot-settings <overwrite|keep>
                         a different model / effortLevel key in .github/copilot/settings.json:
                         overwrite — the framework value (the kept one too), keep —
                         the project value stays, permanently; stronger than --force
  --uninstall            removes the platform based on the file list (the modified
                         framework files and the files of the project stay); without
                         --platform and --path it asks interactively; when no agent is
                         left in the project, it is taken off the list of installations
  --update-all           updates every ale-spec installation on this machine (the list in
                         the `history` file of this clone), each with its own settings, without
                         questions; with --path only the agents of that project. At the end it
                         lists what was not updated and why (old installation, conflicting or
                         locally modified framework files, newer than the source). Only --path
                         can go with it.
  --sdd-mode <mode>      isolated | centralized                       (default: isolated)
                         `centralized` creates the `.ci/` folder
  --ci-agent <name>      claude-code | cursor | copilot | antigravity | command | none
                         REQUIRED with `--sdd-mode centralized`.
                         `none` = rule-based: ale-spec does not run on CI, the rules of
                         the platform take the PR (`.ci/` holds only a README).
                         `antigravity` is the `agy` CLI (`agy -p`, 1.2.11+).
  --ci-agent-command <s> the command template of the `command` branch, with the `{prompt}` placeholder
  --git-provider <name>  github | gitlab | bitbucket-cloud | bitbucket-server | local
                         where the git repository is hosted (azure: not implemented yet).
                         Without it the value of the previous installation is kept; if
                         there is none, it is not decided, and /as-project-setup asks.
                         `--sdd-mode centralized` needs github or gitlab.
  --ci-agent-permissions <m>  rules | skip   (default: rules; only with `--ci-agent antigravity`)
                         rules: a rule list merged into the settings.json of the runner
                         (the commands of the project: AS_CI_ALLOWED_COMMANDS env var);
                         skip: --dangerously-skip-permissions — only on a disposable,
                         isolated runner, with a narrow set of secrets
  --training-mode        training mode: 02–05, quick-flow, 07-validate and validate-quick-flow are
                         installed in a short version (a short fix loop, at most two rounds) that runs in
                         minutes; every cycle file gets a red warning. Isolated, or
                         centralized only with --ci-agent none; a reinstall without it brings back the full
                         versions. Not for real projects.
  --default-agent <p>    claude | antigravity | codex | copilot | cursor — the agent ./alespec calls
                         non-interactively (the plugin setup's model calls); stored per developer in
                         .alespec-env/agent.local.env (not tracked). Without it, with a second platform
                         in the project, the interactive installer asks; otherwise the first installed one.
  --docs-base-url <URL>  the base of the documentation links in the closing messages
                         (default: https://github.com/alerant; also via the
                         environment variable ALESPEC_DOCS_BASE_URL)
  --docs-url-template <s> the full link template, overrides the GitHub form built from
                         the base: with the {ref}, {lang}, {page}, {anchor} placeholders
                         (e.g. GitLab: https://gitlab.example/x/ale-spec/-/blob/{ref}/docs/{lang}/{page}.md#{anchor})
  -h, --help             this help

Notes:
  If you give NO option at all, the interactive path runs. If this clone has already installed
  ale-spec somewhere on this machine, it first asks: 1. install into a new project ·
  2. update the existing installations in bulk (settings unchanged) · 3. reinstall one
  project with new settings. Every installation (with --path too) goes onto the list; the
  environment variable ALESPEC_NO_HISTORY=1 switches the list off.
  If you give only some, the given ones are used and the rest are asked.

  The two language settings are INDEPENDENT, and they are HARD-WIRED into the
  installed prompts — they can only be changed later by reinstalling. The same
  holds for the CI agent: its command is hard-wired into the `.ci/` entry points,
  it is not read from `conventions.md`.

Examples:
  ./install.sh --platform claude --prompt-lang en --project-lang hu --path ~/project
  ./install.sh --uninstall --platform claude --path ~/project
  ./install.sh --update-all
  ./install.sh --update-all --path ~/project
  ./install.sh --platform claude --path ~/training-project --training-mode
  ./install.sh --platform claude --path . --force \
               --sdd-mode centralized --ci-agent claude-code --git-provider gitlab
USAGE
}

# Egy nyelvi flag értékének ellenőrzése (`hu` | `en`).
validate_lang() {
  local value="$1" flag="$2"
  case "${value}" in
    hu|en) return 0 ;;
    *)
      error "The value of ${flag} can only be 'hu' or 'en' (got: '${value}')."
      exit 2
      ;;
  esac
}

parse_args() {
  while [[ $# -gt 0 ]]; do
    case "$1" in
      --platform)
        [[ -n "${2:-}" ]] || { error "--platform is missing its value."; exit 2; }
        case "$2" in
          claude|codex|antigravity|antigravity-legacy|cursor|copilot) PLATFORM_CHOICE="$2" ;;
          *) error "Unknown platform: '$2'. Possible: claude, codex, antigravity, antigravity-legacy (deprecated), cursor, copilot."; exit 2 ;;
        esac
        NON_INTERACTIVE=1; shift 2 ;;
      --prompt-lang)
        [[ -n "${2:-}" ]] || { error "--prompt-lang is missing its value."; exit 2; }
        validate_lang "$2" "--prompt-lang"; PROMPT_LANG_CHOICE="$2"; NON_INTERACTIVE=1; shift 2 ;;
      --project-lang)
        [[ -n "${2:-}" ]] || { error "--project-lang is missing its value."; exit 2; }
        validate_lang "$2" "--project-lang"; PROJECT_LANG_CHOICE="$2"; NON_INTERACTIVE=1; shift 2 ;;
      --path)
        [[ -n "${2:-}" ]] || { error "--path is missing its value."; exit 2; }
        PROJECT_PATH="$2"; NON_INTERACTIVE=1; shift 2 ;;
      --force)
        FORCE=1; NON_INTERACTIVE=1; shift ;;
      --training-mode)
        TRAINING_MODE=1; shift ;;
      --uninstall)
        UNINSTALL=1; shift ;;
      --update-all)
        UPDATE_ALL=1; NON_INTERACTIVE=1; shift ;;
      --on-copilot-settings)
        [[ -n "${2:-}" ]] || { error "--on-copilot-settings is missing its value."; exit 2; }
        case "$2" in
          overwrite|keep) COPILOT_SETTINGS_CHOICE="$2" ;;
          *) error "Unknown --on-copilot-settings value: '$2'. Possible: overwrite, keep."; exit 2 ;;
        esac
        NON_INTERACTIVE=1; shift 2 ;;
      --sdd-mode)
        [[ -n "${2:-}" ]] || { error "--sdd-mode is missing its value."; exit 2; }
        case "$2" in
          isolated|centralized) SDD_MODE_CHOICE="$2" ;;
          *) error "Unknown SDD mode: '$2'. Possible: isolated, centralized."; exit 2 ;;
        esac
        NON_INTERACTIVE=1; shift 2 ;;
      --ci-agent)
        [[ -n "${2:-}" ]] || { error "--ci-agent is missing its value."; exit 2; }
        case "$2" in
          claude-code|cursor|copilot|antigravity|command|none) CI_AGENT_CHOICE="$2" ;;
          *) error "Unknown CI agent: '$2'. Possible: claude-code, cursor, copilot, antigravity, command, none."; exit 2 ;;
        esac
        NON_INTERACTIVE=1; shift 2 ;;
      --ci-agent-permissions)
        [[ -n "${2:-}" ]] || { error "--ci-agent-permissions is missing its value."; exit 2; }
        case "$2" in
          rules|skip) CI_AGENT_PERMISSIONS_CHOICE="$2" ;;
          *) error "Unknown --ci-agent-permissions: '$2'. Possible: rules, skip."; exit 2 ;;
        esac
        NON_INTERACTIVE=1; shift 2 ;;
      --ci-agent-command)
        [[ -n "${2:-}" ]] || { error "--ci-agent-command is missing its value."; exit 2; }
        CI_AGENT_COMMAND_CHOICE="$2"; NON_INTERACTIVE=1; shift 2 ;;
      --git-provider)
        [[ -n "${2:-}" ]] || { error "--git-provider is missing its value."; exit 2; }
        case "$2" in
          github|gitlab|bitbucket-cloud|bitbucket-server|local) GIT_PROVIDER_CHOICE="$2" ;;
          azure) error "Azure DevOps is not implemented yet."; exit 2 ;;
          *) error "Unknown git provider: '$2'. Possible: github, gitlab, bitbucket-cloud, bitbucket-server, local."; exit 2 ;;
        esac
        NON_INTERACTIVE=1; shift 2 ;;
      --default-agent)
        [[ -n "${2:-}" ]] || { error "--default-agent is missing its value."; exit 2; }
        case "$2" in
          claude|antigravity|codex|copilot|cursor) DEFAULT_AGENT_CHOICE="$2" ;;
          *) error "Unknown default agent: '$2'. Possible: claude, antigravity, codex, copilot, cursor."; exit 2 ;;
        esac
        NON_INTERACTIVE=1; shift 2 ;;
      --docs-base-url)
        [[ -n "${2:-}" ]] || { error "--docs-base-url is missing its value."; exit 2; }
        DOCS_BASE_URL_CHOICE="$2"; shift 2 ;;
      --docs-url-template)
        [[ -n "${2:-}" ]] || { error "--docs-url-template is missing its value."; exit 2; }
        DOCS_URL_TEMPLATE_CHOICE="$2"; shift 2 ;;
      -h|--help)
        usage; exit 0 ;;
      *)
        error "Unknown option: '$1'"; echo ""; usage; exit 2 ;;
    esac
  done

  # Az `--update-all` minden telepítést a SAJÁT beállításaival frissít: más telepítési kapcsoló
  # mellette ellentmondás (a `--path` egy projektre szűkít).
  if [[ "${UPDATE_ALL}" -eq 1 ]]; then
    if [[ -n "${PLATFORM_CHOICE}${PROMPT_LANG_CHOICE}${PROJECT_LANG_CHOICE}${SDD_MODE_CHOICE}${CI_AGENT_CHOICE}${CI_AGENT_COMMAND_CHOICE}${CI_AGENT_PERMISSIONS_CHOICE}${GIT_PROVIDER_CHOICE}${DEFAULT_AGENT_CHOICE}${COPILOT_SETTINGS_CHOICE}" \
          || "${UNINSTALL}" -eq 1 || "${TRAINING_MODE}" -eq 1 || "${FORCE}" -eq 1 ]]; then
      error "--update-all keeps the settings of every installation: it can only be combined with --path."
      exit 2
    fi
  fi

  # Nem interaktív módban a hiányzó nyelvi értékek a defaultra esnek (LG7) —
  # a platformot és az útvonalat viszont NEM találjuk ki: azokat vagy flaggel
  # adod meg, vagy interaktívan kérdezzük.
  if [[ "${NON_INTERACTIVE}" -eq 1 ]]; then
    [[ -n "${PROMPT_LANG_CHOICE}" ]]  || PROMPT_LANG_CHOICE="en"
    [[ -n "${PROJECT_LANG_CHOICE}" ]] || PROJECT_LANG_CHOICE="en"
    # A biztonságos irány az alapértelmezés: a hallgatás IZOLÁLT utat
    # jelent, tehát a `.ci/` nem jön létre magától.
    [[ -n "${SDD_MODE_CHOICE}" ]]     || SDD_MODE_CHOICE="isolated"
  fi
  # A hibát ITT kapjuk el, nem éles PR-en.
  if [[ "${SDD_MODE_CHOICE}" == "centralized" && -z "${CI_AGENT_CHOICE}" && "${NON_INTERACTIVE}" -eq 1 ]]; then
    error "With --sdd-mode centralized, --ci-agent is required (claude-code | cursor | copilot | antigravity | command | none)."
    exit 2
  fi
  if [[ "${SDD_MODE_CHOICE}" != "centralized" && -n "${CI_AGENT_CHOICE}" ]]; then
    error "--ci-agent only makes sense with --sdd-mode centralized."
    exit 2
  fi
  if [[ -n "${CI_AGENT_PERMISSIONS_CHOICE}" && -n "${CI_AGENT_CHOICE}" && "${CI_AGENT_CHOICE}" != "antigravity" ]]; then
    error "--ci-agent-permissions only makes sense with --ci-agent antigravity."
    exit 2
  fi
  if [[ -n "${CI_AGENT_PERMISSIONS_CHOICE}" && "${SDD_MODE_CHOICE}" != "centralized" ]]; then
    error "--ci-agent-permissions only makes sense with --sdd-mode centralized --ci-agent antigravity."
    exit 2
  fi
  if [[ -n "${CI_AGENT_COMMAND_CHOICE}" && "${CI_AGENT_CHOICE}" == "none" ]]; then
    error "--ci-agent-command only makes sense with --ci-agent command (with none, ale-spec does not run on CI)."
    exit 2
  fi
  if [[ "${CI_AGENT_CHOICE}" == "command" && -z "${CI_AGENT_COMMAND_CHOICE}" && "${NON_INTERACTIVE}" -eq 1 ]]; then
    error "With --ci-agent command, --ci-agent-command is required (with the {prompt} placeholder)."
    exit 2
  fi

  # A `--path` ellenőrzése: nem interaktív módban nem kérdezhetünk vissza.
  if [[ -n "${PROJECT_PATH}" ]]; then
    if [[ ! -d "${PROJECT_PATH}" ]]; then
      error "The given target project does not exist: ${PROJECT_PATH}"
      exit 2
    fi
    PROJECT_PATH="$(cd "${PROJECT_PATH}" && pwd)"
  fi
}

# ── Főprogram ───────────────────────────────────────────────────────────────
# A Python-parancs: a keret scriptjeinek legalább 3.9 kell (`str.removeprefix`). A puszta
# meglét nem elég — futtatva ellenőrizzük, a verzióval együtt.
check_python() {
  if ! command -v python3 >/dev/null 2>&1; then
    error "Python was not found on the system! The framework needs at least Python 3.9 (python3)."
    exit 1
  fi
  local ver
  if ! ver="$(python3 -c 'import sys; print("%d.%d" % sys.version_info[:2]); sys.exit(0 if sys.version_info >= (3, 9) else 1)' 2>/dev/null)"; then
    error "Python is too old or cannot be run (python3: ${ver:-does not run}) — the framework needs at least Python 3.9."
    exit 1
  fi
}

# The other tools of the framework (after Python): from the table of the install helper
# (`--check-prereqs`, the `.ps1` calls the same). It never stops: a missing or old tool is a warning
# (`warn`), one needed only for the PDF export is information (`info`). Without arguments the general
# tools; after the choices the command of the chosen agent and git provider.
check_prerequisites() {
  local level text
  while IFS=$'\t' read -r level text; do
    [[ -n "${level}" ]] || continue
    if [[ "${level}" == "info" ]]; then info "${text}"; else warn "${text}"; fi
  done < <(python3 "${SCRIPT_DIR}/prompts/scripts/install-helper.py" --check-prereqs "$@" 2>/dev/null || true)
}

main() {
  parse_args "$@"
  check_python
  if [[ "${UNINSTALL}" -eq 1 ]]; then
    show_logo
    [[ -n "${PROJECT_PATH}" ]] || ask_project_path
    [[ -n "${PLATFORM_CHOICE}" ]] || ask_agent_platform
    uninstall_platform
    history_helper forget "${PROJECT_PATH}" || true
    return 0
  fi
  if [[ "${UPDATE_ALL}" -eq 1 ]]; then
    show_logo
    run_update_all
  fi
  check_legacy_antigravity_flag
  show_logo
  show_welcome
  check_prerequisites
  [[ "${NON_INTERACTIVE}" -eq 1 ]] || opening_menu
  [[ -n "${PROJECT_PATH}" ]] || ask_project_path
  [[ -n "${PLATFORM_CHOICE}" ]] || ask_agent_platform
  query_git_provider
  ask_languages
  ask_git_provider
  check_git_provider
  ask_sdd_mode
  check_training_mode
  check_git_provider
  check_prerequisites "${PLATFORM_CHOICE}" "${GIT_PROVIDER_CHOICE}"
  ask_default_agent
  build_helper_ci_args
  install_platforms
  # Minden telepítés a gépen lévő telepítések listájára kerül, legutóbbiként (lásd `history`
  # fájl); a tesztek az `ALESPEC_NO_HISTORY=1`-gyel kapcsolják ki.
  [[ -n "${PROJECT_PATH}" ]] && save_history "${PROJECT_PATH}"
  show_summary
}

main "$@"
