#!/usr/bin/env bash
set -euo pipefail

# ─────────────────────────────────────────────────────────────────────────────
# AleSpec Installer
# Telepíti az AleSpec agent-eket és skill-eket a célprojektbe symlink-ekkel.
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
PLATFORM_CHOICE="" # "antigravity" · "antigravity-legacy" · "claude" · "cursor" · "copilot" · "codex"
INSTALL_STATUS=""  # "done" vagy "skipped" (ütközés esetén kihagyva)

# ── Nyelvi választás (LG1/LG7) ──────────────────────────────────────────────
# KÉT FÜGGETLEN tengely, mindkettő `hu` | `en`, és ORTOGONÁLISAK:
#   PROMPT_LANG_CHOICE  — milyen nyelvű INSTRUKCIÓT kap az ágens (default: en)
#   PROJECT_LANG_CHOICE — milyen nyelven ÍR a projektbe és a felhasználónak (default: hu)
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

# ── Segédfüggvények ─────────────────────────────────────────────────────────
info()    { echo -e "  ${CYAN}ℹ${RESET}  $*"; }

# ── Telepítési előzmény (`history` fájl) ────────────────────────────────────
# A legutóbbi célprojekt útvonalát a repo gyökerében lévő `history` fájlban
# tartjuk, hogy újrafuttatáskor ne kelljen újra begépelni (előre kitöltve
# jelenik meg, Enterrel elfogadható, nyilakkal szerkeszthető). A fájl GÉPFÜGGŐ
# — lokális útvonalat tartalmaz —, ezért a `.gitignore` kizárja.

load_last_project_path() {
  [[ -f "${HISTORY_FILE}" ]] || return 0
  local line
  line="$(grep -E '^LAST_PROJECT_PATH=' "${HISTORY_FILE}" 2>/dev/null | tail -n 1)"
  [[ -n "${line}" ]] || return 0
  printf '%s' "${line#LAST_PROJECT_PATH=}"
}

save_history() {
  local path="$1" platform="$2"
  {
    echo "# AleSpec telepítési előzmény — automatikusan generált, ne szerkeszd kézzel."
    echo "# Ebből tölti ki a telepítő az alapértelmezett célmappát újrafuttatáskor."
    echo "LAST_PROJECT_PATH=${path}"
    # Mindkét Antigravity-kulcs (`antigravity`, `antigravity-legacy`) így kerül be. A
    # mezőt a telepítő nem olvassa vissza: egy régi előzmény `antigravity` értéke
    # tehát nem választ helyetted sort — és ha egyszer visszaolvasnánk, az új
    # (`agent.md`) sort kell jelentenie, a régi formátumot ne kapja meg senki
    # véletlenül.
    echo "LAST_PLATFORM=${platform}"
    echo "LAST_INSTALL=$(date '+%Y-%m-%d %H:%M:%S')"
  } > "${HISTORY_FILE}" 2>/dev/null || warn "A telepítési előzményt nem sikerült elmenteni (${HISTORY_FILE})."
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
  echo -e "  ${DIM}${GRAY}v1.2 · Telepítő${RESET}"
  echo ""
  separator
}

# ── Üdvözlés ────────────────────────────────────────────────────────────────
show_welcome() {
  echo ""
  echo -e "  ${WHITE}${BOLD}Üdvözöllek az AleSpec telepítőben!${RESET}"
  echo ""
  echo -e "  ${GRAY}Ez a script beállítja az AleSpec agent-eket és skill-eket"
  echo -e "  a célprojektedben symlink-ek segítségével.${RESET}"
  echo ""
  echo -e "  ${DIM}AleSpec forrás: ${CYAN}${SCRIPT_DIR}${RESET}"
  echo ""
  separator
}

# ── 1. lépés: Projekt mappa bekérése ────────────────────────────────────────
ask_project_path() {
  step "1. lépés: Projekt mappa"
  echo ""
  echo -e "  ${GRAY}Add meg a célprojekt gyökérmappáját."
  echo -e "  ${DIM}💡 Tipp: Az útvonal megadása során használhatod a ${BOLD}Tab${RESET}${DIM} billentyűt"
  echo -e "     az automatikus kiegészítéshez, vagy nyomd meg ${BOLD}kétszer a Tab-ot${RESET}${DIM}"
  echo -e "     az aktuális könyvtár tartalmának kilistázásához.${RESET}"
  echo ""

  local project_path=""
  local last_path
  last_path="$(load_last_project_path)"

  if [[ -n "${last_path}" ]]; then
    if [[ -d "${last_path}" ]]; then
      echo -e "  ${GRAY}Legutóbbi telepítés helye előre kitöltve — ${BOLD}Enter${RESET}${GRAY} = elfogadás, vagy írd át.${RESET}"
    else
      echo -e "  ${GRAY}A legutóbbi telepítési hely már nem létezik (${last_path}) — add meg az újat.${RESET}"
      last_path=""
    fi
    echo ""
  fi

  while true; do
    echo -ne "  ${MAGENTA}❯${RESET} Projekt mappa: "
    read -e -i "${last_path}" -r project_path

    # Tilde kifejtés
    project_path="${project_path/#\~/$HOME}"

    # Trailing slash eltávolítás
    project_path="${project_path%/}"

    if [[ -z "${project_path}" ]]; then
      warn "Kérlek adj meg egy útvonalat."
      continue
    fi

    if [[ ! -d "${project_path}" ]]; then
      error "A mappa nem létezik: ${project_path}"
      echo -e "  ${GRAY}Kérlek adj meg egy létező mappát.${RESET}"
      continue
    fi

    # Ellenőrzés: ne saját magát telepítse
    if [[ "$(realpath "${project_path}")" == "$(realpath "${SCRIPT_DIR}")" ]]; then
      error "Nem telepítheted az AleSpec-et önmagába!"
      continue
    fi

    echo ""
    success "Célprojekt: ${BOLD}${project_path}${RESET}"
    break
  done

  PROJECT_PATH="${project_path}"
}

# ── Az Antigravity két sora (agent.md / agent.json) ─────────────────────────
# Az `agy` 1.2.11-től tölti be megbízhatóan a projekt `.agents/agents/` Markdown-
# ágenseit (`agent.md`); a régi `agent.json`-t mérve NEM (2026-10-06, agy 1.3.0).
# Ezért két sor él: az új és a deprecated régi. A választást a felhasználó teszi;
# ha az `agy` a PATH-on van, a verziójához illő sort „(ajánlott)” jelöléssel látjuk el.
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
  echo -e "  ${YELLOW}⚠${RESET}  A régi Antigravity-formátum (agent.json) az agy ${AGY_MD_MIN_VERSION}-től nem kompatibilis:"
  echo -e "    a CLI nem tölti be, a subagentek nem lesznek hívhatók, és az ágens a promptjukat"
  echo -e "    maga írja újra — rövidítve, a szabályok egy részével."
}

# Nem-interaktív `--platform antigravity-legacy`: figyelmeztetés a stderr-re, és
# folytatás csak `--force` mellett — egy szkriptelt telepítés se kapjon csendben
# nem működő ágenseket.
check_legacy_antigravity_flag() {
  [[ "${PLATFORM_CHOICE}" == "antigravity-legacy" ]] || return 0
  legacy_antigravity_warning >&2
  if [[ "${FORCE}" -ne 1 ]]; then
    error "A régi Antigravity-sor (deprecated) csak --force mellett telepíthető." >&2
    exit 2
  fi
  warn "Folytatás a régi sorral (--force)." >&2
}

# ── 2. lépés: Agent platform választó ───────────────────────────────────────
ask_agent_platform() {
  step "2. lépés: Agent platform kiválasztása"
  echo ""

  local agy_version="" mark_new="" mark_legacy=""
  agy_version="$(detect_agy_version)"
  if [[ -n "${agy_version}" ]]; then
    echo -e "  ${GRAY}Telepített Antigravity CLI: ${BOLD}agy ${agy_version}${RESET}"
    if version_ge "${agy_version}" "${AGY_MD_MIN_VERSION}"; then
      mark_new=" ${GREEN}(ajánlott)${RESET}"
    else
      mark_legacy=" ${GREEN}(ajánlott)${RESET}"
    fi
    echo ""
  fi

  echo -e "  ${GRAY}Melyik AI agent platformot használod?${RESET}"
  echo ""
  echo -e "  ${CYAN}1)${RESET} ${GREEN}●${RESET} Google Antigravity CLI (agy ${AGY_MD_MIN_VERSION} vagy újabb)${mark_new}"
  echo -e "  ${CYAN}2)${RESET} ${GREEN}●${RESET} Google Antigravity CLI — régi, agy ${AGY_MD_MIN_VERSION} előtti (deprecated)${mark_legacy}"
  echo -e "  ${CYAN}3)${RESET} ${GRAY}○${RESET} Google Gemini CLI"
  echo -e "  ${CYAN}4)${RESET} ${GREEN}●${RESET} Claude Code"
  echo -e "  ${CYAN}5)${RESET} ${GREEN}●${RESET} Cursor"
  echo -e "  ${CYAN}6)${RESET} ${GREEN}●${RESET} GitHub Copilot (CLI & IDE)"
  echo -e "  ${CYAN}7)${RESET} ${GREEN}●${RESET} Codex CLI"
  echo ""

  local choice="" confirm=""
  while true; do
    echo -ne "  ${MAGENTA}❯${RESET} Választás [1-7]: "
    read -r choice

    case "${choice}" in
      1)
        PLATFORM_CHOICE="antigravity"
        break
        ;;
      2)
        echo ""
        legacy_antigravity_warning
        echo -ne "  Biztosan a régi változat kell? [i/${BOLD}N${RESET}]: "
        read -r confirm
        case "${confirm,,}" in
          i|igen)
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
        echo -e "  ${ORANGE}🚧  Még nincs implementálva.${RESET}"
        echo ""
        echo -e "  ${GRAY}Jelenleg a ${GREEN}Google Antigravity CLI${GRAY}, a ${GREEN}Claude Code${GRAY}, a ${GREEN}Cursor${GRAY}, a ${GREEN}GitHub Copilot${GRAY} és a ${GREEN}Codex CLI${GRAY} támogatott."
        echo -e "  A többi platform hamarosan érkezik!${RESET}"
        echo ""
        separator
        echo ""
        exit 0
        ;;
      *)
        warn "Kérlek válassz 1-7 közötti számot."
        ;;
    esac
  done

  echo ""
  if [[ "${PLATFORM_CHOICE}" == "antigravity" ]]; then
    success "Platform: ${BOLD}Google Antigravity CLI${RESET}"
  elif [[ "${PLATFORM_CHOICE}" == "antigravity-legacy" ]]; then
    success "Platform: ${BOLD}Google Antigravity CLI — régi (deprecated)${RESET}"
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
    warn "A ${BOLD}Codex CLI${RESET} és a ${BOLD}Google Antigravity CLI${RESET} a közös ${BOLD}.agents/skills/${RESET} mappát használja."
    echo -e "  ${GRAY}Ezért egy projektbe gyakorlatilag csak az egyik telepíthető — ha ezt"
    echo -e "  telepíted, a másikat ugyanebbe a projektbe később már nem tudod.${RESET}"
  fi
}

# ── 2/b. lépés: Nyelvi választás (LG1/LG7) ──────────────────────────────────
# A két tengely FÜGGETLEN. A leggyakoribb eset — és a default — az `EN` prompt +
# `HU` projekt: az angol instrukció olcsóbb (tokenben) és a gyenge modellek
# pontosabban követik, miközben a leadott dokumentáció magyar marad.
ask_languages() {
  # Flaggel megadott értéket nem kérdezünk újra (12.4: részleges flag-megadás).
  if [[ -n "${PROMPT_LANG_CHOICE}" && -n "${PROJECT_LANG_CHOICE}" ]]; then
    return 0
  fi

  step "2/b. lépés: Nyelvek kiválasztása"
  echo ""
  echo -e "  ${GRAY}Két külön beállítás — nem ugyanaz, és nem is kell egyezniük.${RESET}"
  echo ""

  local choice=""

  if [[ -z "${PROMPT_LANG_CHOICE}" ]]; then
    echo -e "  ${WHITE}Milyen nyelvűek legyenek a PROMPTOK?${RESET}"
    echo -e "  ${GRAY}(amit az ágens olvas — a te dokumentumaidat nem érinti)${RESET}"
    echo ""
    echo -e "  ${CYAN}1)${RESET} English ${GRAY}[alapértelmezett]${RESET}"
    echo -e "  ${CYAN}2)${RESET} Magyar"
    echo ""
    while true; do
      echo -ne "  ${MAGENTA}❯${RESET} Választás [1-2, Enter = 1]: "
      read -r choice
      case "${choice}" in
        ""|1) PROMPT_LANG_CHOICE="en"; break ;;
        2)    PROMPT_LANG_CHOICE="hu"; break ;;
        *)    warn "Kérlek válassz 1 vagy 2 közül." ;;
      esac
    done
    echo ""
  fi

  if [[ -z "${PROJECT_LANG_CHOICE}" ]]; then
    echo -e "  ${WHITE}Milyen nyelvű legyen a PROJEKT?${RESET}"
    echo -e "  ${GRAY}(amit az ágens ÍR: spec.md, plan.md, riportok, és amit neked válaszol)${RESET}"
    echo ""
    echo -e "  ${CYAN}1)${RESET} Magyar ${GRAY}[alapértelmezett]${RESET}"
    echo -e "  ${CYAN}2)${RESET} English"
    echo ""
    while true; do
      echo -ne "  ${MAGENTA}❯${RESET} Választás [1-2, Enter = 1]: "
      read -r choice
      case "${choice}" in
        ""|1) PROJECT_LANG_CHOICE="hu"; break ;;
        2)    PROJECT_LANG_CHOICE="en"; break ;;
        *)    warn "Kérlek válassz 1 vagy 2 közül." ;;
      esac
    done
    echo ""
  fi

  success "Prompt nyelve: ${BOLD}$(lang_label "${PROMPT_LANG_CHOICE}")${RESET} · Projekt nyelve: ${BOLD}$(lang_label "${PROJECT_LANG_CHOICE}")${RESET}"

  # A §10 óta a kapu-scriptek a `lang-keys.json`-ból illesztenek, tehát az
  # ARTEFAKTUM-oldal nyelvhelyes. Ami magyar maradt (LG10), az a KONZOL-üzenet —
  # ezt `projekt = English` mellett ki kell mondani, hogy ne érje meglepetés.
  if [[ "${PROJECT_LANG_CHOICE}" == "en" ]]; then
    echo ""
    warn "A projekt nyelve ${BOLD}English${RESET}: a kapu-scriptek ${BOLD}konzol-üzenetei${RESET} magyarok."
    echo -e "  ${GRAY}Az artefaktumokat ez nem érinti — a kapuk a telepített lang-keys.json"
    echo -e "  angol szekciónevei szerint illesztenek és írnak. Csak a futtatónak szóló"
    echo -e "  kimenet marad magyar.${RESET}"
  fi
}

# ── 2/c. lépés: A ciklusvég üzemmódja és a CI-ágens ────────────────
# Két kérdés, a másodikat csak a központosított válasz nyitja meg. Izolált
# válasznál a `.ci/` mappa NEM jön létre — a hiánya is információ: a
# `00-project-setup` kereszt-ellenőrzése ezt veti össze az `SDD mode` mezővel.
ask_sdd_mode() {
  # Flaggel megadott értéket nem kérdezünk újra (12.4).
  if [[ -n "${SDD_MODE_CHOICE}" ]]; then
    return 0
  fi

  step "2/c. lépés: Hogyan zárul egy ciklus?"
  echo ""
  echo -e "  ${GRAY}Ez dönti el, hogy a kódreview és a merge a te gépeden fut-e, vagy a CI/CD-n.${RESET}"
  echo ""
  echo -e "  ${CYAN}1)${RESET} Izolált ${GRAY}— minden a fejlesztő gépén fut [alapértelmezett]${RESET}"
  echo -e "  ${CYAN}2)${RESET} Központosított ${GRAY}— a PR feladása után a review és a merge a CI/CD-n fut${RESET}"
  echo ""
  local choice=""
  while true; do
    echo -ne "  ${MAGENTA}❯${RESET} Választás [1-2, Enter = 1]: "
    read -r choice
    case "${choice}" in
      ""|1) SDD_MODE_CHOICE="isolated"; break ;;
      2)    SDD_MODE_CHOICE="centralized"; break ;;
      *)    warn "Kérlek válassz 1 vagy 2 közül." ;;
    esac
  done
  echo ""

  if [[ "${SDD_MODE_CHOICE}" != "centralized" ]]; then
    success "Ciklusvég: ${BOLD}izolált${RESET} ${GRAY}(a .ci/ mappa nem jön létre)${RESET}"
    return 0
  fi

  [[ -n "${CI_AGENT_CHOICE}" ]] && return 0

  echo -e "  ${WHITE}Melyik ágens fusson a CI-n?${RESET}"
  echo -e "  ${GRAY}(a parancsa BEDRÓTOZÓDIK a .ci/ belépőibe — váltani újratelepítéssel lehet)${RESET}"
  echo ""
  echo -e "  ${CYAN}1)${RESET} claude-code  ${GRAY}claude -p … --permission-mode acceptEdits${RESET}"
  echo -e "  ${CYAN}2)${RESET} cursor       ${GRAY}cursor-agent -p … --force${RESET}"
  echo -e "  ${CYAN}3)${RESET} copilot      ${GRAY}copilot -p … --allow-all-tools${RESET}"
  echo -e "  ${CYAN}4)${RESET} antigravity  ${GRAY}agy -p … --output-format stream-json (szabálylista a futtatón)${RESET}"
  echo -e "  ${CYAN}5)${RESET} command      ${GRAY}saját parancs (a platform esemény-vezérelt integrációja, stb.)${RESET}"
  echo ""
  while true; do
    echo -ne "  ${MAGENTA}❯${RESET} Választás [1-5]: "
    read -r choice
    case "${choice}" in
      1) CI_AGENT_CHOICE="claude-code"; break ;;
      2) CI_AGENT_CHOICE="cursor"; break ;;
      3) CI_AGENT_CHOICE="copilot"; break ;;
      4) CI_AGENT_CHOICE="antigravity"; break ;;
      5) CI_AGENT_CHOICE="command"; break ;;
      *) warn "Kérlek válassz 1 és 5 közül." ;;
    esac
  done
  echo ""

  if [[ "${CI_AGENT_CHOICE}" == "antigravity" && -z "${CI_AGENT_PERMISSIONS_CHOICE}" ]]; then
    echo -e "  ${WHITE}Az agy engedély-módja?${RESET}"
    echo -e "  ${CYAN}1)${RESET} rules  ${GRAY}szabálylista a futtató settings.json-jában (ajánlott)${RESET}"
    echo -e "  ${CYAN}2)${RESET} skip   ${GRAY}--dangerously-skip-permissions — csak eldobható, izolált futtatón${RESET}"
    echo ""
    while true; do
      echo -ne "  ${MAGENTA}❯${RESET} Választás [1-2]: "
      read -r choice
      case "${choice}" in
        1|"") CI_AGENT_PERMISSIONS_CHOICE="rules"; break ;;
        2) CI_AGENT_PERMISSIONS_CHOICE="skip"; break ;;
        *) warn "Kérlek válassz 1 és 2 közül." ;;
      esac
    done
    echo ""
  fi

  if [[ "${CI_AGENT_CHOICE}" == "command" ]]; then
    echo -e "  ${WHITE}Mi legyen a parancs sablonja?${RESET}"
    echo -e "  ${GRAY}(a ${BOLD}{prompt}${RESET}${GRAY} helyőrző a skill-hívás szövegére oldódik)${RESET}"
    echo ""
    while true; do
      echo -ne "  ${MAGENTA}❯${RESET} Sablon: "
      read -r CI_AGENT_COMMAND_CHOICE
      if [[ "${CI_AGENT_COMMAND_CHOICE}" == *"{prompt}"* ]]; then break; fi
      warn "A sablonnak tartalmaznia kell a {prompt} helyőrzőt."
    done
    echo ""
  fi

  success "Ciklusvég: ${BOLD}központosított${RESET} · CI-ágens: ${BOLD}${CI_AGENT_CHOICE}${RESET}"
}

# A CI-flagek átadása az install-helper.py-nak. A tömb SOHA nem üres (az
# `--sdd-mode` mindig benne van), ezért `set -u` mellett is biztonságos.
HELPER_CI_ARGS=()
build_helper_ci_args() {
  HELPER_CI_ARGS=(--sdd-mode "${SDD_MODE_CHOICE:-isolated}")
  [[ -n "${CI_AGENT_CHOICE}" ]] && HELPER_CI_ARGS+=(--ci-agent "${CI_AGENT_CHOICE}")
  [[ -n "${CI_AGENT_COMMAND_CHOICE}" ]] && HELPER_CI_ARGS+=(--ci-agent-command "${CI_AGENT_COMMAND_CHOICE}")
  [[ -n "${CI_AGENT_PERMISSIONS_CHOICE}" ]] && HELPER_CI_ARGS+=(--ci-agent-permissions "${CI_AGENT_PERMISSIONS_CHOICE}")
  [[ -n "${DOCS_BASE_URL_CHOICE}" ]] && HELPER_CI_ARGS+=(--docs-base-url "${DOCS_BASE_URL_CHOICE}")
  [[ -n "${DOCS_URL_TEMPLATE_CHOICE}" ]] && HELPER_CI_ARGS+=(--docs-url-template "${DOCS_URL_TEMPLATE_CHOICE}")
  return 0
}

# Nyelvi kód → ember-olvasható címke.
lang_label() {
  case "$1" in
    en) printf 'English' ;;
    hu) printf 'Magyar' ;;
    *)  printf '%s' "$1" ;;
  esac
}

# ── Ütközés kezelés ─────────────────────────────────────────────────────────
# Visszatérési értékek: 0=felülír, 1=kihagy, 2=abort
handle_conflict() {
  local target="$1"
  local type="$2" # "mappa" vagy "symlink" vagy "fájl"

  warn "Már létezik: ${DIM}${target}${RESET} (${type})"
  echo -ne "    ${YELLOW}?${RESET} Felülírás / Kihagyás / Megszakítás? [${BOLD}f${RESET}/${BOLD}k${RESET}/${BOLD}m${RESET}]: "
  local answer=""
  read -r answer

  case "${answer,,}" in
    f|felülírás|feluliras)
      return 0
      ;;
    k|kihagyás|kihagyas)
      return 1
      ;;
    m|megszakítás|megszakitas)
      return 2
      ;;
    *)
      warn "Nem értem, kihagyom."
      return 1
      ;;
  esac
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

# Ütközés esetén rákérdez, és beállítja $CONFLICT_ANSWER-t (0=felülír, 1=kihagy, 2=megszakít).
# A hívó felelőssége az exit / return / folytatás a válasz alapján.
ask_conflict() {
  local target="$1"
  local type="$2"

  # Nem interaktív módban NEM kérdezünk és NEM írunk felül csendben (LG20):
  # `--force` nélkül megállunk. A csendes felülírás pont az a hibaosztály,
  # ami miatt egy scriptelt telepítés visszafordíthatatlan kárt okozhat.
  if [[ "${NON_INTERACTIVE}" -eq 1 ]]; then
    if [[ "${FORCE}" -eq 1 ]]; then
      CONFLICT_ANSWER=0
      warn "Felülírás (--force): ${DIM}${target}${RESET} (${type})"
    else
      error "Már létezik: ${target} (${type})."
      echo -e "  ${GRAY}Nem interaktív módban nem írom felül. Adj meg ${BOLD}--force${RESET}${GRAY}-ot,"
      echo -e "  vagy futtasd a scriptet flagek nélkül, interaktív módban.${RESET}"
      exit 1
    fi
    return 0
  fi

  CONFLICT_ANSWER=0
  handle_conflict "${target}" "${type}" || CONFLICT_ANSWER=$?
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
    warn "Úgy tűnik, a(z) ${BOLD}${other_name}${RESET} már telepítve van ebbe a projektbe."
    echo -e "  ${GRAY}A Codex és az Antigravity a közös ${BOLD}.agents/skills/${RESET}${GRAY} mappát használja,"
    echo -e "  ezért a folytatás felülírhatja a(z) ${other_name} skilljeit.${RESET}"
    if [[ "${NON_INTERACTIVE}" -eq 1 ]]; then
      if [[ "${FORCE}" -eq 1 ]]; then
        warn "Folytatás (--force)."
        return 0
      fi
      error "Nem interaktív módban megállok. Adj meg --force-ot, ha tudatosan felülírod."
      exit 1
    fi
    echo -ne "    ${YELLOW}?${RESET} Biztosan folytatod? [${BOLD}i${RESET}/${BOLD}n${RESET}]: "
    local answer=""
    read -r answer
    case "${answer,,}" in
      i|igen)
        return 0
        ;;
      *)
        error "Telepítés megszakítva."
        exit 1
        ;;
    esac
  fi
}

# ── Google Antigravity Telepítés ──────────────────────────────
install_antigravity() {
  local agents_dest="${PROJECT_PATH}/.agents/agents"
  local skills_dest="${PROJECT_PATH}/.agents/skills"

  # ── Codex ↔ Antigravity kölcsönös kizárás ──
  check_mutual_exclusion "${PROJECT_PATH}/.codex/agents" "Codex CLI"

  # ── .agents mappa létrehozás ──
  if [[ ! -d "${PROJECT_PATH}/.agents" ]]; then
    mkdir -p "${PROJECT_PATH}/.agents"
    success ".agents/ mappa létrehozva"
  fi

  # ── Ütközés ellenőrzés ──
  if has_existing_content "${agents_dest}" "${skills_dest}"; then
    ask_conflict ".agents/agents és .agents/skills" "mappa"
    case "${CONFLICT_ANSWER}" in
      1)
        warn "Antigravity telepítés kihagyva, a meglévő fájlok érintetlenek."
        INSTALL_STATUS="skipped"
        return 0
        ;;
      2)
        error "Telepítés megszakítva."
        exit 1
        ;;
    esac
  fi

  # ── Agents & Skills ──
  echo ""
  echo -e "  ${BLUE}📦 Antigravity Agent-ek és Skill-ek telepítése${RESET}"
  separator

  info "Fájlok másolása és modellek konfigurálása..."
  if python3 "${SCRIPT_DIR}/prompts/scripts/install-helper.py" "${PLATFORM_CHOICE}" "${SCRIPT_DIR}" "${PROJECT_PATH}" "${PROMPT_LANG_CHOICE}" "${PROJECT_LANG_CHOICE}" "${HELPER_CI_ARGS[@]}"; then
    success "Antigravity ágensek és skillek sikeresen konfigurálva és másolva!"
    INSTALL_STATUS="done"
  else
    error "Hiba történt a fájlok másolása során!"
    exit 1
  fi
}

# ── Claude Code Telepítés ─────────────────────────────────────
install_claude() {
  local agents_dest="${PROJECT_PATH}/.claude/agents"
  local skills_dest="${PROJECT_PATH}/.claude/skills"

  # ── .claude mappa létrehozás ──
  if [[ ! -d "${PROJECT_PATH}/.claude" ]]; then
    mkdir -p "${PROJECT_PATH}/.claude"
    success ".claude/ mappa létrehozva"
  fi

  # ── Ütközés ellenőrzés ──
  if has_existing_content "${agents_dest}" "${skills_dest}"; then
    ask_conflict ".claude/agents és .claude/skills" "mappa"
    case "${CONFLICT_ANSWER}" in
      1)
        warn "Claude telepítés kihagyva, a meglévő fájlok érintetlenek."
        INSTALL_STATUS="skipped"
        return 0
        ;;
      2)
        error "Telepítés megszakítva."
        exit 1
        ;;
    esac
  fi

  # ── Agents & Skills ──
  echo ""
  echo -e "  ${BLUE}📦 Claude Agent-ek és Skill-ek telepítése (.claude/)${RESET}"
  separator

  info "Fájlok másolása és modellek konfigurálása..."
  if python3 "${SCRIPT_DIR}/prompts/scripts/install-helper.py" "claude" "${SCRIPT_DIR}" "${PROJECT_PATH}" "${PROMPT_LANG_CHOICE}" "${PROJECT_LANG_CHOICE}" "${HELPER_CI_ARGS[@]}"; then
    success "Claude ágensek és skillek sikeresen konfigurálva és másolva!"
    INSTALL_STATUS="done"
  else
    error "Hiba történt a fájlok másolása során!"
    exit 1
  fi
}

# ── GitHub Copilot Telepítés ──────────────────────────────────
install_copilot() {
  local agents_dest="${PROJECT_PATH}/.github/agents"
  local skills_dest="${PROJECT_PATH}/.github/skills"
  # a régi alak (utasításfájlok) — a telepítő eltávolítja a keret fájljait belőle
  local instructions_dest="${PROJECT_PATH}/.github/instructions"

  # ── .github mappa létrehozás ──
  if [[ ! -d "${PROJECT_PATH}/.github" ]]; then
    mkdir -p "${PROJECT_PATH}/.github"
    success ".github/ mappa létrehozva"
  fi

  # ── Ütközés ellenőrzés ──
  if has_existing_content "${agents_dest}" "${skills_dest}" "${instructions_dest}"; then
    ask_conflict ".github/agents és .github/skills" "mappa"
    case "${CONFLICT_ANSWER}" in
      1)
        warn "Copilot telepítés kihagyva, a meglévő fájlok érintetlenek."
        INSTALL_STATUS="skipped"
        return 0
        ;;
      2)
        error "Telepítés megszakítva."
        exit 1
        ;;
    esac
  fi

  # ── Agents & Skills ──
  echo ""
  echo -e "  ${BLUE}📦 Copilot ágensek és skillek telepítése (.github/)${RESET}"
  separator

  info "Fájlok másolása és modellek konfigurálása..."
  if python3 "${SCRIPT_DIR}/prompts/scripts/install-helper.py" "copilot" "${SCRIPT_DIR}" "${PROJECT_PATH}" "${PROMPT_LANG_CHOICE}" "${PROJECT_LANG_CHOICE}" "${HELPER_CI_ARGS[@]}"; then
    success "Copilot ágensek és skillek sikeresen konfigurálva és másolva!"
    INSTALL_STATUS="done"
  else
    error "Hiba történt a fájlok másolása során!"
    exit 1
  fi
}

# ── Cursor Telepítés ──────────────────────────────────────────
install_cursor() {
  local agents_dest="${PROJECT_PATH}/.cursor/agents"
  local skills_dest="${PROJECT_PATH}/.cursor/skills"

  # ── .cursor mappa létrehozás ──
  if [[ ! -d "${PROJECT_PATH}/.cursor" ]]; then
    mkdir -p "${PROJECT_PATH}/.cursor"
    success ".cursor/ mappa létrehozva"
  fi

  # ── Ütközés ellenőrzés ──
  if has_existing_content "${agents_dest}" "${skills_dest}"; then
    ask_conflict ".cursor/agents és .cursor/skills" "mappa"
    case "${CONFLICT_ANSWER}" in
      1)
        warn "Cursor telepítés kihagyva, a meglévő fájlok érintetlenek."
        INSTALL_STATUS="skipped"
        return 0
        ;;
      2)
        error "Telepítés megszakítva."
        exit 1
        ;;
    esac
  fi

  # ── Agents & Skills ──
  echo ""
  echo -e "  ${BLUE}📦 Cursor Subagent-ek és Skill-ek telepítése (.cursor/)${RESET}"
  separator

  info "Fájlok másolása és modellek konfigurálása..."
  if python3 "${SCRIPT_DIR}/prompts/scripts/install-helper.py" "cursor" "${SCRIPT_DIR}" "${PROJECT_PATH}" "${PROMPT_LANG_CHOICE}" "${PROJECT_LANG_CHOICE}" "${HELPER_CI_ARGS[@]}"; then
    success "Cursor rule-ok és command-ok sikeresen konfigurálva és másolva!"
    INSTALL_STATUS="done"
  else
    error "Hiba történt a fájlok másolása során!"
    exit 1
  fi
}

# ── Codex CLI Telepítés ───────────────────────────────────────
install_codex() {
  local agents_dest="${PROJECT_PATH}/.codex/agents"
  local skills_dest="${PROJECT_PATH}/.agents/skills"

  # ── Codex ↔ Antigravity kölcsönös kizárás ──
  check_mutual_exclusion "${PROJECT_PATH}/.agents/agents" "Google Antigravity CLI"

  # ── .codex létezik, de nem mappa (stray fájl/hivatkozás) ──
  if [[ -e "${PROJECT_PATH}/.codex" && ! -d "${PROJECT_PATH}/.codex" ]]; then
    warn "A ${DIM}${PROJECT_PATH}/.codex${RESET} létezik, de nem mappa (fájl vagy hivatkozás)."
    echo -e "  ${GRAY}A Codex telepítéshez ennek mappának kell lennie.${RESET}"
    echo -ne "    ${YELLOW}?${RESET} Eltávolítsam és mappaként hozzam létre? [${BOLD}i${RESET}/${BOLD}n${RESET}]: "
    local codex_rm=""
    read -r codex_rm
    case "${codex_rm,,}" in
      i|igen)
        rm -f "${PROJECT_PATH}/.codex"
        ;;
      *)
        error "Telepítés megszakítva. Töröld vagy nevezd át a .codex fájlt, majd futtasd újra."
        exit 1
        ;;
    esac
  fi

  # ── .codex mappa létrehozás ──
  if [[ ! -d "${PROJECT_PATH}/.codex" ]]; then
    mkdir -p "${PROJECT_PATH}/.codex"
    success ".codex/ mappa létrehozva"
  fi

  # ── Ütközés ellenőrzés ──
  if has_existing_content "${agents_dest}" "${skills_dest}"; then
    ask_conflict ".codex/agents és .agents/skills" "mappa"
    case "${CONFLICT_ANSWER}" in
      1)
        warn "Codex telepítés kihagyva, a meglévő fájlok érintetlenek."
        INSTALL_STATUS="skipped"
        return 0
        ;;
      2)
        error "Telepítés megszakítva."
        exit 1
        ;;
    esac
  fi

  # ── Agents & Skills ──
  echo ""
  echo -e "  ${BLUE}📦 Codex Subagent-ek (.codex/agents/) és Skill-ek (.agents/skills/) telepítése${RESET}"
  separator

  info "Fájlok másolása és modellek konfigurálása..."
  if python3 "${SCRIPT_DIR}/prompts/scripts/install-helper.py" "codex" "${SCRIPT_DIR}" "${PROJECT_PATH}" "${PROMPT_LANG_CHOICE}" "${PROJECT_LANG_CHOICE}" "${HELPER_CI_ARGS[@]}"; then
    success "Codex subagentek (TOML) és skillek sikeresen konfigurálva és másolva!"
    INSTALL_STATUS="done"
  else
    error "Hiba történt a fájlok másolása során!"
    exit 1
  fi
}

# ── 3. lépés: Másolás és Konfigurálás (Orchestrator) ─────────────────────────
create_symlinks() {
  step "3. lépés: Telepítés"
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

  if [[ "${INSTALL_STATUS}" == "skipped" ]]; then
    echo -e "  ${YELLOW}${BOLD}⚠ Telepítés kihagyva${RESET}"
    echo ""
    echo -e "  ${GRAY}A meglévő fájlokat nem módosítottam. Futtasd újra a scriptet"
    echo -e "  és válaszd a ${BOLD}felülírás${GRAY} opciót, ha frissíteni szeretnéd őket.${RESET}"
    echo ""
    return 0
  fi

  echo -e "  ${GREEN}${BOLD}🎉 Telepítés kész!${RESET}"
  echo ""
  echo -e "  ${WHITE}Projekt:${RESET}  ${BOLD}${PROJECT_PATH}${RESET}"

  # ── Nyelvi visszajelzés (12.3 / LG2) ──
  # Ez az EGYETLEN hely, ahol a felhasználó szembesül a nyelvi választásával:
  # a projektbe semmilyen nyelvi mező nem kerül (LG17), tehát utólag sehol nem
  # tudja megnézni, mit választott. Ezért nem elhagyható kozmetika.
  echo -e "  ${WHITE}Prompt nyelve:${RESET}  ${BOLD}$(lang_label "${PROMPT_LANG_CHOICE}")${RESET} ${GRAY}(amit az ágens olvas)${RESET}"
  echo -e "  ${WHITE}Projekt nyelve:${RESET} ${BOLD}$(lang_label "${PROJECT_LANG_CHOICE}")${RESET} ${GRAY}(amit az ágens ír: spec.md, plan.md, riportok, válaszok)${RESET}"
  echo ""
  echo -e "  ${YELLOW}⚠${RESET}  ${GRAY}Mindkét nyelv ${BOLD}bedrótozódott${RESET}${GRAY} a telepített promptokba."
  echo -e "     A projektben nincs nyelvi beállítás, ezért a váltás csak ${BOLD}újratelepítéssel${RESET}${GRAY} lehetséges.${RESET}"

  # ── A ciklusvég üzemmódja ──
  # Ugyanaz a logika, mint a nyelveknél: a projektbe nem kerül `CI agent` mező,
  # tehát a felhasználó utólag sehol nem tudja megnézni, mit választott.
  if [[ "${SDD_MODE_CHOICE}" == "centralized" ]]; then
    echo ""
    echo -e "  ${WHITE}Ciklusvég:${RESET} ${BOLD}központosított${RESET} ${GRAY}(a review és a merge a CI/CD-n fut)${RESET}"
    echo -e "  ${WHITE}CI-ágens:${RESET}  ${BOLD}${CI_AGENT_CHOICE}${RESET} ${GRAY}(bedrótozva a ${BOLD}.ci/${RESET}${GRAY} belépőibe)${RESET}"
    if [[ "${CI_AGENT_CHOICE}" == "antigravity" ]]; then
      echo -e "  ${WHITE}Engedélyek:${RESET} ${BOLD}${CI_AGENT_PERMISSIONS_CHOICE:-rules}${RESET} ${GRAY}(a projekt parancsai: AS_CI_ALLOWED_COMMANDS)${RESET}"
    fi
    echo ""
    echo -e "  ${GRAY}A ${DIM}${PROJECT_PATH}/.ci/${RESET}${GRAY} mappa ${BOLD}keret-tulajdon${RESET}${GRAY} — újratelepítéskor felülíródik,"
    echo -e "  ezért ne szerkeszd. Ami a tiéd (titkok, runner pool, szervezeti szabály),"
    echo -e "  az a pipeline-fájlban él, amit a telepítő ${BOLD}soha nem ír felül${RESET}${GRAY}.${RESET}"
  fi

  if [[ "${PLATFORM_CHOICE}" == antigravity* ]]; then
    local agent_format="agent.md" agent_label="Google Antigravity CLI"
    if [[ "${PLATFORM_CHOICE}" == "antigravity-legacy" ]]; then
      agent_format="agent.json"
      agent_label="Google Antigravity CLI — régi (deprecated)"
    fi
    echo -e "  ${WHITE}Platform:${RESET} ${BOLD}${agent_label}${RESET}"
    echo ""
    echo -e "  ${GRAY}A telepített struktúra:${RESET}"
    echo -e "  ${DIM}${PROJECT_PATH}/.agents/"
    echo -e "  ├── agents/        ${CYAN}(<név>/${agent_format} — ágens-definíciók modell-konfigurációval)${RESET}${DIM}"
    echo -e "  └── skills/        ${CYAN}(fázis-skillek, SKILL.md)${RESET}"
    echo ""
    separator
    echo ""
    echo -e "  ${GRAY}Kezdéshez indítsd el az Antigravity CLI-t a projektedben,"
    echo -e "  és kérd a ${CYAN}as-project-setup${GRAY} skill futtatását.${RESET}"
  elif [[ "${PLATFORM_CHOICE}" == "claude" ]]; then
    echo -e "  ${WHITE}Platform:${RESET} ${BOLD}Claude Code${RESET}"
    echo ""
    echo -e "  ${GRAY}A telepített struktúra:${RESET}"
    echo -e "  ${DIM}${PROJECT_PATH}/.claude/"
    echo -e "  ├── agents/        ${CYAN}(agent MD fájlok modell-konfigurációval)${RESET}${DIM}"
    echo -e "  └── skills/        ${CYAN}(fázis-skillek, SKILL.md)${RESET}"
    echo ""
    separator
    echo ""
    echo -e "  ${GRAY}Kezdéshez indítsd el a Claude Code-ot a projektedben,"
    echo -e "  és futtasd a ${CYAN}as-project-setup${GRAY} skillt.${RESET}"
  elif [[ "${PLATFORM_CHOICE}" == "cursor" ]]; then
    echo -e "  ${WHITE}Platform:${RESET} ${BOLD}Cursor${RESET}"
    echo ""
    echo -e "  ${GRAY}A telepített struktúra:${RESET}"
    echo -e "  ${DIM}${PROJECT_PATH}/.cursor/"
    echo -e "  ├── agents/        ${CYAN}(subagent MD fájlok model + effort + readonly konfigurációval)${RESET}${DIM}"
    echo -e "  └── skills/        ${CYAN}(fázis-skillek, SKILL.md)${RESET}"
    echo ""
    echo -e "  ${DIM}${GRAY}Megjegyzés: a subagent \`model\` mezője natívan hat; az \`effort\`"
    echo -e "  látható ajánlás (a Cursor a nem ismert frontmatter-kulcsot kihagyja).${RESET}"
    echo ""
    separator
    echo ""
    echo -e "  ${GRAY}Kezdéshez indítsd el a Cursor Agent CLI-t (${CYAN}agent${GRAY}) a projektedben,"
    echo -e "  és kérd a ${CYAN}as-project-setup${GRAY} skill futtatását.${RESET}"
  elif [[ "${PLATFORM_CHOICE}" == "codex" ]]; then
    echo -e "  ${WHITE}Platform:${RESET} ${BOLD}Codex CLI${RESET}"
    echo ""
    echo -e "  ${GRAY}A telepített struktúra:${RESET}"
    echo -e "  ${DIM}${PROJECT_PATH}/.codex/"
    echo -e "  ├── agents/        ${CYAN}(subagent TOML fájlok model + reasoning-effort + sandbox konfigurációval)${RESET}${DIM}"
    echo -e "  └── scripts/       ${CYAN}(helper scriptek)${RESET}${DIM}"
    echo -e "  ${PROJECT_PATH}/.agents/"
    echo -e "  └── skills/        ${CYAN}(skill SKILL.md fájlok — a Codex innen olvassa a projekt-skilleket)${RESET}"
    echo ""
    echo -e "  ${DIM}${GRAY}Megjegyzés: a subagent \`model\` és \`model_reasoning_effort\` mezője"
    echo -e "  natívan hat. A skillek az Antigravity-vel KÖZÖS .agents/skills/ mappát"
    echo -e "  használják — ugyanabba a projektbe a kettő közül csak az egyik telepíthető.${RESET}"
    echo ""
    separator
    echo ""
    echo -e "  ${GRAY}Kezdéshez indítsd el a Codex CLI-t a projektedben,"
    echo -e "  és kérd a ${CYAN}as-project-setup${GRAY} skill futtatását.${RESET}"
  else
    echo -e "  ${WHITE}Platform:${RESET} ${BOLD}GitHub Copilot (CLI & IDE)${RESET}"
    echo ""
    echo -e "  ${GRAY}A telepített struktúra:${RESET}"
    echo -e "  ${DIM}${PROJECT_PATH}/.github/"
    echo -e "  ├── agents/        ${CYAN}(*.agent.md fájlok modell-konfigurációval)${RESET}${DIM}"
    echo -e "  └── skills/        ${CYAN}(fázis-skillek, as-<név>/SKILL.md)${RESET}"
    echo ""
    separator
    echo ""
    echo -e "  ${GRAY}Kezdéshez a Copilot Chat ablakban vagy a Copilot CLI-ben"
    echo -e "  hívd meg a ${CYAN}/as-project-setup${GRAY} skillt a kezdéshez!${RESET}"
  fi
  echo ""
}

# ── Használat (LG20) ────────────────────────────────────────────────────────
usage() {
  cat <<'USAGE'
AleSpec telepítő

Használat:
  ./install.sh                      interaktív mód (változatlan, ez a default)
  ./install.sh [flagek]             nem interaktív / részlegesen előre kitöltött mód

Flagek:
  --platform <név>       claude | codex | antigravity | cursor | copilot
                         | antigravity-legacy (deprecated: agent.json, az agy
                         1.2.11 előtti CLI-knek — csak --force mellett)
  --prompt-lang <nyelv>  hu | en    — az ágens INSTRUKCIÓINAK nyelve   (default: en)
  --project-lang <nyelv> hu | en    — amit az ágens ÍR a projektbe     (default: hu)
  --path <útvonal>       a célprojekt könyvtára
  --force                ütközésnél felülír (enélkül nem interaktív módban MEGÁLL)
  --sdd-mode <mód>       isolated | centralized                       (default: isolated)
                         `centralized` esetén jön létre a `.ci/` mappa
  --ci-agent <név>       claude-code | cursor | copilot | antigravity | command
                         KÖTELEZŐ `--sdd-mode centralized` mellett.
                         Az `antigravity` az `agy` CLI (`agy -p`, 1.2.11+).
  --ci-agent-command <s> a `command` ág parancs-sablonja, `{prompt}` helyőrzővel
  --ci-agent-permissions <m>  rules | skip   (default: rules; csak `--ci-agent antigravity` mellett)
                         rules: a futtató settings.json-jába összefésült szabálylista
                         (a projekt parancsai: AS_CI_ALLOWED_COMMANDS env var);
                         skip: --dangerously-skip-permissions — csak eldobható,
                         izolált futtatón, szűk secret-körrel
  --docs-base-url <URL>  a záró üzenetek dokumentáció-linkjének alapja
                         (default: https://github.com/berkiadamalerant; környezeti
                         változóval is: ALESPEC_DOCS_BASE_URL)
  --docs-url-template <s> a teljes link-sablon, felülírja az alapból képzett GitHub-
                         alakot: {ref}, {lang}, {page}, {anchor} helyőrzőkkel
                         (pl. GitLab: https://gitlab.example/x/ale-spec/-/blob/{ref}/docs/{lang}/{page}.md#{anchor})
  -h, --help             ez a súgó

Megjegyzés:
  Ha EGYETLEN flaget sem adsz meg, a régi interaktív út fut változatlanul.
  Ha csak néhányat adsz meg, a megadottakat használom, a többit megkérdezem.

  A két nyelvi beállítás FÜGGETLEN, és a telepített promptokba BEDRÓTOZÓDIK —
  utólag csak újratelepítéssel változtatható. Ugyanez igaz a CI-ágensre: a
  parancsa a `.ci/` belépőibe drótozódik be, nem a `conventions.md`-ből olvassuk.

Példa:
  ./install.sh --platform claude --prompt-lang en --project-lang hu --path ~/projekt
  ./install.sh --platform claude --path . --force \
               --sdd-mode centralized --ci-agent claude-code
USAGE
}

# Egy nyelvi flag értékének ellenőrzése (`hu` | `en`).
validate_lang() {
  local value="$1" flag="$2"
  case "${value}" in
    hu|en) return 0 ;;
    *)
      error "A(z) ${flag} értéke csak 'hu' vagy 'en' lehet (kaptam: '${value}')."
      exit 2
      ;;
  esac
}

parse_args() {
  while [[ $# -gt 0 ]]; do
    case "$1" in
      --platform)
        [[ -n "${2:-}" ]] || { error "A --platform után hiányzik az érték."; exit 2; }
        case "$2" in
          claude|codex|antigravity|antigravity-legacy|cursor|copilot) PLATFORM_CHOICE="$2" ;;
          *) error "Ismeretlen platform: '$2'. Lehetséges: claude, codex, antigravity, antigravity-legacy (deprecated), cursor, copilot."; exit 2 ;;
        esac
        NON_INTERACTIVE=1; shift 2 ;;
      --prompt-lang)
        [[ -n "${2:-}" ]] || { error "A --prompt-lang után hiányzik az érték."; exit 2; }
        validate_lang "$2" "--prompt-lang"; PROMPT_LANG_CHOICE="$2"; NON_INTERACTIVE=1; shift 2 ;;
      --project-lang)
        [[ -n "${2:-}" ]] || { error "A --project-lang után hiányzik az érték."; exit 2; }
        validate_lang "$2" "--project-lang"; PROJECT_LANG_CHOICE="$2"; NON_INTERACTIVE=1; shift 2 ;;
      --path)
        [[ -n "${2:-}" ]] || { error "A --path után hiányzik az érték."; exit 2; }
        PROJECT_PATH="$2"; NON_INTERACTIVE=1; shift 2 ;;
      --force)
        FORCE=1; NON_INTERACTIVE=1; shift ;;
      --sdd-mode)
        [[ -n "${2:-}" ]] || { error "A --sdd-mode után hiányzik az érték."; exit 2; }
        case "$2" in
          isolated|centralized) SDD_MODE_CHOICE="$2" ;;
          *) error "Ismeretlen SDD mode: '$2'. Lehetséges: isolated, centralized."; exit 2 ;;
        esac
        NON_INTERACTIVE=1; shift 2 ;;
      --ci-agent)
        [[ -n "${2:-}" ]] || { error "A --ci-agent után hiányzik az érték."; exit 2; }
        case "$2" in
          claude-code|cursor|copilot|antigravity|command) CI_AGENT_CHOICE="$2" ;;
          *) error "Ismeretlen CI agent: '$2'. Lehetséges: claude-code, cursor, copilot, antigravity, command."; exit 2 ;;
        esac
        NON_INTERACTIVE=1; shift 2 ;;
      --ci-agent-permissions)
        [[ -n "${2:-}" ]] || { error "A --ci-agent-permissions után hiányzik az érték."; exit 2; }
        case "$2" in
          rules|skip) CI_AGENT_PERMISSIONS_CHOICE="$2" ;;
          *) error "Ismeretlen --ci-agent-permissions: '$2'. Lehetséges: rules, skip."; exit 2 ;;
        esac
        NON_INTERACTIVE=1; shift 2 ;;
      --ci-agent-command)
        [[ -n "${2:-}" ]] || { error "A --ci-agent-command után hiányzik az érték."; exit 2; }
        CI_AGENT_COMMAND_CHOICE="$2"; NON_INTERACTIVE=1; shift 2 ;;
      --docs-base-url)
        [[ -n "${2:-}" ]] || { error "A --docs-base-url után hiányzik az érték."; exit 2; }
        DOCS_BASE_URL_CHOICE="$2"; shift 2 ;;
      --docs-url-template)
        [[ -n "${2:-}" ]] || { error "A --docs-url-template után hiányzik az érték."; exit 2; }
        DOCS_URL_TEMPLATE_CHOICE="$2"; shift 2 ;;
      -h|--help)
        usage; exit 0 ;;
      *)
        error "Ismeretlen kapcsoló: '$1'"; echo ""; usage; exit 2 ;;
    esac
  done

  # Nem interaktív módban a hiányzó nyelvi értékek a defaultra esnek (LG7) —
  # a platformot és az útvonalat viszont NEM találjuk ki: azokat vagy flaggel
  # adod meg, vagy interaktívan kérdezzük.
  if [[ "${NON_INTERACTIVE}" -eq 1 ]]; then
    [[ -n "${PROMPT_LANG_CHOICE}" ]]  || PROMPT_LANG_CHOICE="en"
    [[ -n "${PROJECT_LANG_CHOICE}" ]] || PROJECT_LANG_CHOICE="hu"
    # A biztonságos irány az alapértelmezés: a hallgatás IZOLÁLT utat
    # jelent, tehát a `.ci/` nem jön létre magától.
    [[ -n "${SDD_MODE_CHOICE}" ]]     || SDD_MODE_CHOICE="isolated"
  fi

  # A hibát ITT kapjuk el, nem éles PR-en.
  if [[ "${SDD_MODE_CHOICE}" == "centralized" && -z "${CI_AGENT_CHOICE}" && "${NON_INTERACTIVE}" -eq 1 ]]; then
    error "A --sdd-mode centralized mellett a --ci-agent kötelező (claude-code | cursor | copilot | antigravity | command)."
    exit 2
  fi
  if [[ "${SDD_MODE_CHOICE}" != "centralized" && -n "${CI_AGENT_CHOICE}" ]]; then
    error "A --ci-agent csak --sdd-mode centralized mellett értelmes."
    exit 2
  fi
  if [[ -n "${CI_AGENT_PERMISSIONS_CHOICE}" && -n "${CI_AGENT_CHOICE}" && "${CI_AGENT_CHOICE}" != "antigravity" ]]; then
    error "A --ci-agent-permissions csak --ci-agent antigravity mellett értelmes."
    exit 2
  fi
  if [[ -n "${CI_AGENT_PERMISSIONS_CHOICE}" && "${SDD_MODE_CHOICE}" != "centralized" ]]; then
    error "A --ci-agent-permissions csak --sdd-mode centralized --ci-agent antigravity mellett értelmes."
    exit 2
  fi
  if [[ "${CI_AGENT_CHOICE}" == "command" && -z "${CI_AGENT_COMMAND_CHOICE}" && "${NON_INTERACTIVE}" -eq 1 ]]; then
    error "A --ci-agent command mellett a --ci-agent-command kötelező ({prompt} helyőrzővel)."
    exit 2
  fi

  # A `--path` ellenőrzése: nem interaktív módban nem kérdezhetünk vissza.
  if [[ -n "${PROJECT_PATH}" ]]; then
    if [[ ! -d "${PROJECT_PATH}" ]]; then
      error "A megadott célprojekt nem létezik: ${PROJECT_PATH}"
      exit 2
    fi
    PROJECT_PATH="$(cd "${PROJECT_PATH}" && pwd)"
  fi
}

# ── Főprogram ───────────────────────────────────────────────────────────────
main() {
  parse_args "$@"
  check_legacy_antigravity_flag
  show_logo
  show_welcome
  [[ -n "${PROJECT_PATH}" ]] || ask_project_path
  [[ -n "${PLATFORM_CHOICE}" ]] || ask_agent_platform
  ask_languages
  ask_sdd_mode
  build_helper_ci_args
  create_symlinks
  # A célmappa megjegyzése a következő futtatáshoz (lásd `history` fájl).
  [[ -n "${PROJECT_PATH}" ]] && save_history "${PROJECT_PATH}" "${PLATFORM_CHOICE}"
  show_summary
}

main "$@"
