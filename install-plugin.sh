#!/usr/bin/env bash
set -euo pipefail

# ─────────────────────────────────────────────────────────────────────────────
# AleSpec plugin installer
# A keret gyári pluginjainak kódját (`prompts/plugins/<név>/`) telepíti egy már telepített
# projekt minden platformjára (`<platform-scripts-mappa>/plugins/<név>/`), vagy eltávolítja.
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
# A `history` fájl közös az `install.sh`-val: a legutóbbi célmappa (`LAST_PROJECT_PATH`).
HISTORY_FILE="${SCRIPT_DIR}/history"
HELPER="${SCRIPT_DIR}/prompts/scripts/install-helper.py"

show_help() {
  cat <<'EOF'
AleSpec plugin installer — installs the CODE of a factory plugin of this repository
(prompts/plugins/<name>/) into every installed platform of a project. It never creates
an instance: instances are created, configured and switched on/off in the project with
./alespec plugin (setup <code>, update, enable, disable, delete).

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
                every installed platform of the project.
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

load_last_project_path() {
  [[ -f "${HISTORY_FILE}" ]] || return 0
  local line
  line="$(grep -E '^LAST_PROJECT_PATH=' "${HISTORY_FILE}" 2>/dev/null | tail -n 1)"
  [[ -n "${line}" ]] || return 0
  printf '%s' "${line#LAST_PROJECT_PATH=}"
}

# A célmappa visszaírása a `history`-ba; a többi sor (az `install.sh` `LAST_PLATFORM`-ja,
# `LAST_INSTALL`-ja) marad.
save_history() {
  local path="$1" tmp="${HISTORY_FILE}.tmp.$$"
  {
    if [[ -f "${HISTORY_FILE}" ]]; then
      grep -v -E '^LAST_PROJECT_PATH=' "${HISTORY_FILE}" 2>/dev/null || true
    else
      echo "# AleSpec installation history — generated automatically, do not edit by hand."
      echo "# The installer fills in the default target folder from this on the next run."
    fi
    echo "LAST_PROJECT_PATH=${path}"
  } > "${tmp}" 2>/dev/null && mv "${tmp}" "${HISTORY_FILE}" 2>/dev/null \
    || { rm -f "${tmp}"; warn "Could not save the installation history (${HISTORY_FILE})."; }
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
ask_project_path() {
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
  while true; do
    echo -ne "  ${MAGENTA}❯${RESET} Project folder: "
    if ! read -e -r answer; then
      echo ""
      error "No input — cancelled."
      exit 1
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
  echo -e "  Into: ${PROJECT_PATH} (every installed platform)"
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
