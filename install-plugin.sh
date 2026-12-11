#!/usr/bin/env bash
set -euo pipefail

# ─────────────────────────────────────────────────────────────────────────────
# AleSpec plugin installer
# A keret gyári pluginjainak kódját (`prompts/plugins/<név>/`) telepíti egy már telepített
# projektbe (`.alespec-plugins/src/<név>/`, minden ágensé közösen), vagy eltávolítja.
# Csak kódot: a példányt a projektben a `./alespec plugin setup <kód>` hozza létre. A logika az
# `install-helper.py --plugin` alatt él (a `install-plugin.ps1` ugyanazt hívja); ez a fájl a
# felület: a súgó, a kapcsolók, az interaktív mód. A kiírás angol. Bash 3.2-kompatibilis
# (a macOS gyári bash-e): nincs asszociatív tömb, kisbetűsítő kifejtés, `read -i`.
# ─────────────────────────────────────────────────────────────────────────────

if [[ -n "${NO_COLOR:-}" ]]; then
  RESET='' BOLD='' DIM='' RED='' GREEN='' YELLOW='' CYAN='' MAGENTA='' GRAY='' BLUE=''
else
  RESET='\033[0m' BOLD='\033[1m' DIM='\033[2m'
  RED='\033[38;5;196m' GREEN='\033[38;5;82m' YELLOW='\033[38;5;220m' CYAN='\033[38;5;45m'
  MAGENTA='\033[38;5;213m' GRAY='\033[38;5;245m' BLUE='\033[38;5;75m'
fi

info()    { echo -e "  ${CYAN}ℹ${RESET}  $*"; }
success() { echo -e "  ${GREEN}✔${RESET}  $*"; }
warn()    { echo -e "  ${YELLOW}⚠${RESET}  $*"; }
error()   { echo -e "  ${RED}✖${RESET}  $*" >&2; }
step()    { echo ""; echo -e "  ${BLUE}▸${RESET} ${BOLD}$*${RESET}"; }

# ── Logo (ugyanaz, mint az `install.sh`-ban) ─────────────────────────────────
LOGO_LINES=16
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
  echo -e "  ${DIM}Spec-Driven Development Framework${RESET}"
  echo -e "  ${DIM}${GRAY}Plugin installer${RESET}"
  echo ""
}

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# A `history` fájl közös az `install.sh`-val: a gépen telepített projektek listája, a legutóbbi jelölve.
HISTORY_FILE="${SCRIPT_DIR}/history"
HELPER="${SCRIPT_DIR}/prompts/scripts/install-helper.py"

show_help() {
  cat <<'EOF'
AleSpec plugin installer — installs the CODE of a factory plugin of this repository
(prompts/plugins/<name>/) into a project (.alespec-plugins/src/<name>/, shared by every agent). It never creates
an instance: instances are created, configured and switched on/off in the project with
./alespec plugin (setup <code>, update, enable, disable, unset).

Usage:
  ./install-plugin.sh [--path <dir>]               interactive mode
  ./install-plugin.sh --list [--path <dir>]        list the factory plugins and their status
  ./install-plugin.sh <name>... [--path <dir>]     install (or update) plugins, non-interactive
  ./install-plugin.sh --uninstall <name> [--path <dir>]
                                                   remove the code of a plugin; the instances
                                                   built on it stay (they belong to the project)

Modes:
  interactive   Asks for the target folder (the last one used by install.sh or by this
                script is offered: Enter accepts it), lists every factory plugin with its
                status in two tick columns: Install (green) for the not yet installed ones,
                Update (yellow) for an installed one with a newer version ("<new> available")
                or with code changed under the same version number ("changed in the
                source"); an up-to-date one has no box: in a terminal the
                arrow keys (or j/k) move and Space toggles [x]; with redirected input a
                number toggles it; a = all (install and update), Enter = continue, q = quit. After a confirmation the code goes into
                the project (.alespec-plugins/src/, shared by every agent).
  --list        Prints the list (number, name, type, version, description, status:
                "installed (1.0.0)", "installed (1.0.0, 1.1.0 available)", or per platform
                "installed: claude, codex (1.0.0)") and exits.

Options:
  --path <dir>        The target project (it must already have the framework: run
                      install.sh first). Without it the last folder from the history file.
  --list              Non-interactive list, then exit.
  --uninstall <name>  Remove the code of a plugin (repeatable).
  -h, --help          This help.

Plugins come only from this repository; there is no other source (no --from).
The framework installer (install.sh) installs sonar-local, mcp and agent by default.

Examples:
  ./install-plugin.sh --list --path ~/work/my-app
  ./install-plugin.sh semgrep webhook --path ~/work/my-app
  ./install-plugin.sh --uninstall sonar-local --path ~/work/my-app

Next step after an install, in the project's root: ./alespec plugin setup <code> (creating an instance).
EOF
}

# A gépen lévő telepítések listája (`history`): a legutóbbit kínálja fel, a választott mappát
# legutóbbiként visszaírja — az `install-helper.py --history` alparancsain át (közös az `install.sh`-val).
load_last_project_path() {
  python3 "${HELPER}" --history last "${HISTORY_FILE}" 2>/dev/null || true
}

save_history() {
  python3 "${HELPER}" --history add "${HISTORY_FILE}" "$1" \
    || warn "Could not save the installation history (${HISTORY_FILE})."
}

helper() {
  python3 "${HELPER}" --plugin "$@"
}

# ── Kapcsolók ────────────────────────────────────────────────────────────────
PROJECT_PATH=""
LIST=0
NAMES=()
UNINSTALL=()

parse_args() {
  while [[ $# -gt 0 ]]; do
    case "$1" in
      -h|--help)
        show_help
        exit 0
        ;;
      --list)
        LIST=1
        shift
        ;;
      --path)
        if [[ $# -lt 2 || -z "$2" ]]; then
          error "--path needs a folder."
          exit 2
        fi
        PROJECT_PATH="$2"
        shift 2
        ;;
      --uninstall)
        if [[ $# -lt 2 || -z "$2" || "$2" == -* ]]; then
          error "--uninstall needs a plugin name."
          exit 2
        fi
        UNINSTALL+=("$2")
        shift 2
        ;;
      --from|--from=*)
        error "There is no --from: plugins are installed only from the factory plugins of this repository (prompts/plugins/)."
        exit 2
        ;;
      -*)
        error "Unknown option: $1 (see --help)"
        exit 2
        ;;
      *)
        NAMES+=("$1")
        shift
        ;;
    esac
  done
  if [[ ${#UNINSTALL[@]} -gt 0 && ( ${#NAMES[@]} -gt 0 || ${LIST} -eq 1 ) ]]; then
    error "Give either plugin names to install, --uninstall or --list, not several of them."
    exit 2
  fi
  if [[ ${LIST} -eq 1 && ${#NAMES[@]} -gt 0 ]]; then
    error "Give either plugin names to install, --uninstall or --list, not several of them."
    exit 2
  fi
}

# A célmappa nem interaktív módban: a `--path`, különben a `history` mappája.
resolve_path() {
  if [[ -z "${PROJECT_PATH}" ]]; then
    PROJECT_PATH="$(load_last_project_path)"
    if [[ -z "${PROJECT_PATH}" ]]; then
      error "No target folder: give --path <dir> (there is no earlier installation in the history file)."
      exit 2
    fi
    info "Target folder from the history file: ${PROJECT_PATH}"
  fi
  PROJECT_PATH="${PROJECT_PATH/#\~/$HOME}"
  PROJECT_PATH="${PROJECT_PATH%/}"
}

# ── Interaktív mód ───────────────────────────────────────────────────────────
# Az 1. lépés terminálon: a `history` projektjei listában (a közös `install-helper.py --history` rajzolja,
# `--mode project`): csak a projektmappák, ágens-sorok nélkül — a plugin kódja és példányai a projekt minden
# ágensének közösek. Enter: a projekt lesz a célmappa;
# az utolsó sor: a mappa kézzel (a szöveges kérdés); q: kilépés. Kimenet: a `TREE_PATH` (üres = kézzel).
history_tree() {
  python3 "${HELPER}" --history "$1" "${HISTORY_FILE}" "${@:2}"
}

TREE_PATH=""
pick_project_tree() {
  local out total cursor=1 msg="" frame key rest pick rows
  TREE_PATH=""
  out="$(history_tree rows "${SCRIPT_DIR}" --mode project 2>/dev/null)" || return 1
  total="$(printf '%s\n' "${out}" | sed -n 's/^ROWS n=\([0-9]*\).*/\1/p')"
  # csak a „nincs a listán” sor (nincs élő projekt) → nincs mit választani, marad a szöveges kérdés
  [[ -n "${total}" && "${total}" -gt 1 ]] || return 1
  printf '\033[?25l\033[H\033[2J'
  trap 'printf "\033[?25h"' EXIT
  while true; do
    frame="$(
      show_logo
      step "Step 1: Project folder"
      echo ""
      echo -e "  ${GRAY}Choose the project the plugin goes into (its code is shared by all its agents), or the last row to enter the folder.${RESET}"
      echo ""
      history_tree draw "${SCRIPT_DIR}" --mode project --cursor "${cursor}"
      echo ""
      echo -e "  ${GRAY}${BOLD}↑/↓${RESET}${GRAY} move, ${BOLD}Enter${RESET}${GRAY} = choose, ${BOLD}q${RESET}${GRAY} = quit.${RESET}"
      if [[ -n "${msg}" ]]; then warn "${msg}"; else echo ""; fi
    )"
    # ha a kép (a logóval) magasabb a terminálnál, a régi fölé írás szétcsúszna: akkor teljes törlés
    rows="$(stty size </dev/tty 2>/dev/null | cut -d' ' -f1)"
    if [[ -n "${rows}" ]] && (( $(printf '%s\n' "${frame}" | wc -l) >= rows )); then
      printf '\033[H\033[2J\033[3J%s' "${frame}"
    else
      printf '\033[H%s\033[J' "${frame//$'\n'/$'\033[K\n'}"
    fi
    msg=""
    key=""
    IFS= read -rsn1 key || { printf '\033[?25h\n'; error "No input — cancelled."; exit 1; }
    if [[ "${key}" == $'\033' ]]; then
      IFS= read -rsn1 -t 1 rest || rest=""
      if [[ "${rest}" == "[" || "${rest}" == "O" ]]; then
        IFS= read -rsn1 -t 1 rest || rest=""
        case "${rest}" in A) key="up" ;; B) key="down" ;; *) key="other" ;; esac
      else
        key="other"   # a magában álló Esc: itt nincs előző képernyő
      fi
    fi
    case "${key}" in
      up|k|K)   (( cursor > 1 )) && cursor=$((cursor - 1)) || cursor=${total} ;;
      down|j|J) (( cursor < total )) && cursor=$((cursor + 1)) || cursor=1 ;;
      "")
        pick="$(history_tree pick "${SCRIPT_DIR}" --mode project --row "${cursor}" | grep '^PICK ' | tail -n 1)"
        if [[ "${pick}" == "PICK none" ]]; then
          msg="Choose a project row, or the last row."
        else
          pick="${pick#PICK path=}"
          TREE_PATH="${pick%%$'\t'*}"
          break
        fi
        ;;
      q|Q) printf '\033[?25h\033[H\033[2J'; info "Cancelled."; exit 0 ;;
      *) ;;
    esac
  done
  printf '\033[?25h\033[H\033[2J'
  return 0
}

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

# Az 1. lépés: terminálon a fa; a „nincs a listán” sor után a kézi megadás, ahonnan az Esc visszavisz a fára.
ask_project_path() {
  local tree=0
  while true; do
    tree=0
    if [[ -t 0 && -t 1 ]] && pick_project_tree; then
      tree=1
      if [[ -n "${TREE_PATH}" ]]; then
        show_logo
        step "Step 1: Project folder"
        echo -e "  ${GRAY}Project folder: ${BOLD}${TREE_PATH}${RESET}"
        PROJECT_PATH="${TREE_PATH}"
        return 0
      fi
      show_logo
    fi
    ask_project_path_text "${tree}" && return 0
  done
}

# A kézi megadás; `$1` = 1, ha a fáról jöttünk (akkor az Esc visszalép: 1-es visszatérés).
ask_project_path_text() {
  local from_tree="$1"
  step "Step 1: Project folder"
  local last_path answer
  last_path="$(load_last_project_path)"
  if [[ -n "${last_path}" ]]; then
    if [[ -d "${last_path}" ]]; then
      echo -e "  ${GRAY}Last installation location: ${BOLD}${last_path}${RESET}"
      echo -e "  ${GRAY}Press ${BOLD}Enter${RESET}${GRAY} to accept it, or enter another one.${RESET}"
    else
      echo -e "  ${GRAY}The last installation location no longer exists (${last_path}) — enter a new one.${RESET}"
      last_path=""
    fi
  fi
  if [[ "${from_tree}" == 1 ]]; then
    echo -e "  ${GRAY}${BOLD}Esc${RESET}${GRAY} = back to the list.${RESET}"
  fi
  local rc
  while true; do
    if [[ "${from_tree}" == 1 ]]; then
      rc=0
      read_path_line "  ${MAGENTA}❯${RESET} Project folder: " || rc=$?
      [[ ${rc} -eq 2 ]] && return 1
      [[ ${rc} -eq 1 ]] && { error "No input — cancelled."; exit 1; }
      answer="${REPLY_LINE}"
    else
      echo -ne "  ${MAGENTA}❯${RESET} Project folder: "
      if ! read -e -r answer; then
        echo ""
        error "No input — cancelled."
        exit 1
      fi
    fi
    if [[ -z "${answer}" && -n "${last_path}" ]]; then
      answer="${last_path}"
    fi
    answer="${answer/#\~/$HOME}"
    answer="${answer%/}"
    if [[ -z "${answer}" ]]; then
      warn "Please enter a path."
      continue
    fi
    if [[ ! -d "${answer}" ]]; then
      warn "The folder does not exist: ${answer}"
      continue
    fi
    PROJECT_PATH="$(cd "${answer}" && pwd)"
    return 0
  done
}

contains() {
  local needle="$1" x
  shift
  for x in "$@"; do
    [[ "$x" == "$needle" ]] && return 0
  done
  return 1
}

interactive() {
  local asked=0
  if [[ -z "${PROJECT_PATH}" ]]; then
    ask_project_path
    asked=1
  else
    resolve_path
  fi
  # a lista: a telepített keret nélküli mappán itt áll meg (exit 3)
  local rc=0 rows
  rows="$(helper names "${SCRIPT_DIR}" "${PROJECT_PATH}")" || rc=$?
  if [[ ${rc} -ne 0 ]]; then
    exit "${rc}"
  fi
  local nums=() names=() selectable=() n name sel
  while IFS=$'\t' read -r n name sel; do
    [[ -n "${n}" ]] || continue
    nums+=("${n}")
    names+=("${name}")
    selectable+=("${sel}")
  done <<< "${rows}"

  local picked=() answer i joined
  # Terminálon nyilas kijelölő (↑/↓ vagy j/k, szóköz = pipa, a = mind, Enter = tovább, q = kilép);
  # átirányított bemenetnél (szkript, teszt) a számos mód.
  if [[ -t 0 && -t 1 ]]; then
    local cursor=1 key rest msg="" total=${#names[@]} frame
    # villogás nélkül: a kép előbb egy változóba áll össze (a segéd hívása alatt a régi kép
    # látszik), utána egy kiírással a régi fölé — a sorok végén `\033[K`, a maradék `\033[J`;
    # a terminál kurzora a kijelölés alatt rejtve, kilépéskor visszaáll
    printf '\033[?25l\033[H\033[2J'
    trap 'printf "\033[?25h"' EXIT
    while true; do
      joined=""
      if [[ ${#picked[@]} -gt 0 ]]; then
        joined="$(IFS=,; echo "${picked[*]}")"
      fi
      frame="$(
        # a logó a kijelölő képén is fent marad, ha a terminál elég magas (különben görgetne)
        if (( $(tput lines 2>/dev/null || echo 0) >= total + LOGO_LINES + 14 )); then show_logo; fi
        step "Step 2: Plugins"
        echo ""
        helper list "${SCRIPT_DIR}" "${PROJECT_PATH}" --marked "${joined}" --cursor "${cursor}"
        echo ""
        echo -e "  ${GRAY}${BOLD}↑/↓${RESET}${GRAY} move, ${BOLD}Space${RESET}${GRAY} tick or untick (${GREEN}Install${RESET}${GRAY}: not installed yet, ${YELLOW}Update${RESET}${GRAY}: a newer one), ${BOLD}a${RESET}${GRAY} = all,"
        echo -e "  ${BOLD}Enter${RESET}${GRAY} = continue, ${BOLD}q${RESET}${GRAY} = quit.${RESET}"
        if [[ -n "${msg}" ]]; then warn "${msg}"; else echo ""; fi
      )"
      printf '\033[H%s\033[J' "${frame//$'\n'/$'\033[K\n'}"
      msg=""
      IFS= read -rsn1 key || { echo ""; error "No input — cancelled."; exit 1; }
      if [[ "${key}" == $'\033' ]]; then
        IFS= read -rsn2 rest || rest=""
        key="${key}${rest}"
      fi
      case "${key}" in
        $'\033[A'|k) (( cursor > 1 )) && cursor=$((cursor - 1)) || cursor=${total} ;;
        $'\033[B'|j) (( cursor < total )) && cursor=$((cursor + 1)) || cursor=1 ;;
        " ")
          i=$((cursor - 1)); name="${names[$i]}"
          if [[ "${selectable[$i]}" != "1" ]]; then
            msg="${name} is up to date — nothing to install or update."
          elif contains "${name}" "${picked[@]+"${picked[@]}"}"; then
            local rest_picked=() x
            for x in "${picked[@]}"; do
              [[ "${x}" != "${name}" ]] && rest_picked+=("${x}")
            done
            picked=("${rest_picked[@]+"${rest_picked[@]}"}")
          else
            picked+=("${name}")
          fi
          ;;
        a|A)
          picked=()
          for ((i = 0; i < total; i++)); do
            [[ "${selectable[$i]}" == "1" ]] && picked+=("${names[$i]}")
          done
          ;;
        q|Q) echo ""; info "Cancelled — nothing was installed."; exit 0 ;;
        "") break ;;
      esac
    done
    printf '\033[?25h\n'
  else
  step "Step 2: Plugins"
  while true; do
    echo ""
    joined=""
    if [[ ${#picked[@]} -gt 0 ]]; then
      joined="$(IFS=,; echo "${picked[*]}")"
    fi
    helper list "${SCRIPT_DIR}" "${PROJECT_PATH}" --marked "${joined}"
    echo ""
    echo -e "  ${GRAY}Type a number to tick or untick a plugin (${GREEN}Install${RESET}${GRAY}: not installed yet, ${YELLOW}Update${RESET}${GRAY}: a newer one), ${BOLD}a${RESET}${GRAY} = all,"
    echo -e "  ${BOLD}Enter${RESET}${GRAY} = continue, ${BOLD}q${RESET}${GRAY} = quit.${RESET}"
    echo -ne "  ${MAGENTA}❯${RESET} Choice: "
    if ! read -r answer; then
      echo ""
      error "No input — cancelled."
      exit 1
    fi
    answer="$(printf '%s' "${answer}" | tr '[:upper:]' '[:lower:]' | tr -d '[:space:]')"
    if [[ -z "${answer}" ]]; then
      break
    fi
    if [[ "${answer}" == "q" ]]; then
      info "Cancelled — nothing was installed."
      exit 0
    fi
    if [[ "${answer}" == "a" ]]; then
      picked=()
      for ((i = 0; i < ${#names[@]}; i++)); do
        [[ "${selectable[$i]}" == "1" ]] && picked+=("${names[$i]}")
      done
      continue
    fi
    if [[ "${answer}" =~ ^[0-9]+$ ]] && (( 10#${answer} >= 1 && 10#${answer} <= ${#names[@]} )); then
      i=$((10#${answer} - 1))
      name="${names[$i]}"
      if [[ "${selectable[$i]}" != "1" ]]; then
        warn "${name} is up to date — nothing to install or update."
        continue
      fi
      if contains "${name}" "${picked[@]+"${picked[@]}"}"; then
        local rest=() x
        for x in "${picked[@]}"; do
          [[ "${x}" != "${name}" ]] && rest+=("${x}")
        done
        picked=("${rest[@]+"${rest[@]}"}")
      else
        picked+=("${name}")
      fi
      continue
    fi
    warn "Unknown choice: ${answer} (a number, a, Enter or q)"
  done
  fi

  if [[ ${#picked[@]} -eq 0 ]]; then
    info "Nothing selected — nothing was installed."
    [[ ${asked} -eq 1 ]] && save_history "${PROJECT_PATH}"
    exit 0
  fi

  step "Step 3: Confirmation"
  echo -e "  Install (code only): ${BOLD}${picked[*]}${RESET}"
  echo -e "  Into: ${PROJECT_PATH} (.alespec-plugins/src/, shared by every agent)"
  echo -ne "  ${MAGENTA}❯${RESET} Continue? [Y/n]: "
  if ! read -r answer; then
    answer="n"
  fi
  answer="$(printf '%s' "${answer}" | tr '[:upper:]' '[:lower:]')"
  if [[ -n "${answer}" && "${answer}" != "y" && "${answer}" != "yes" ]]; then
    info "Cancelled — nothing was installed."
    exit 0
  fi
  step "Installing"
  rc=0
  helper install "${SCRIPT_DIR}" "${PROJECT_PATH}" "${picked[@]}" || rc=$?
  # a célmappa megjegyzése — csak az interaktívan megadotté (a `--path` nem írja a `history`-t)
  if [[ ${asked} -eq 1 ]]; then
    save_history "${PROJECT_PATH}"
  fi
  exit "${rc}"
}

main() {
  parse_args "$@"
  if ! command -v python3 >/dev/null 2>&1; then
    error "Python was not found on the system! The framework needs at least Python 3.9 (python3)."
    exit 1
  fi
  show_logo
  if [[ ${LIST} -eq 0 && ${#NAMES[@]} -eq 0 && ${#UNINSTALL[@]} -eq 0 ]]; then
    # argumentum nélkül (vagy csak `--path`-szal) interaktív
    interactive
  fi
  resolve_path
  local rc=0
  if [[ ${LIST} -eq 1 ]]; then
    helper list "${SCRIPT_DIR}" "${PROJECT_PATH}" || rc=$?
  elif [[ ${#UNINSTALL[@]} -gt 0 ]]; then
    helper uninstall "${SCRIPT_DIR}" "${PROJECT_PATH}" "${UNINSTALL[@]}" || rc=$?
  else
    helper install "${SCRIPT_DIR}" "${PROJECT_PATH}" "${NAMES[@]}" || rc=$?
  fi
  exit "${rc}"
}

main "$@"
