# ─────────────────────────────────────────────────────────────────────────────
# AleSpec Installer (Windows PowerShell)
# Telepíti az AleSpec agent-eket és skill-eket a célprojektbe.
# Supports: Google Antigravity CLI, Claude Code, GitHub Copilot (CLI & IDE)
#
# Nem interaktív mód (LG20): ha EGYETLEN paramétert sem adsz meg, a régi
# interaktív út fut változatlanul. Részleges megadásnál a megadottakat
# használjuk, a többit interaktívan kérdezzük.
#   .\install.ps1 -Platform claude -PromptLang en -ProjectLang hu -Path C:\projekt
# ─────────────────────────────────────────────────────────────────────────────
# `CmdletBinding`: egy elgépelt vagy ismeretlen paraméterre maga a PowerShell áll meg
# hibával — enélkül csendben kimaradna, és a telepítő interaktív módba lépne (CI-ben a
# bemenetre várva akadna el); az `install.sh` ugyanerre `exit 2`-vel áll meg.
[CmdletBinding()]
param(
    # Az `antigravity-legacy` deprecated (agent.json, az agy 1.2.11 előtti CLI-knek):
    # csak -Force mellett telepít.
    [ValidateSet("claude", "codex", "antigravity", "antigravity-legacy", "cursor", "copilot")]
    [string]$Platform = "",

    # Az ágens INSTRUKCIÓINAK nyelve (default: en) — LG7
    [ValidateSet("hu", "en")]
    [string]$PromptLang = "",

    # Amit az ágens ÍR a projektbe és neked (default: hu) — LG7
    [ValidateSet("hu", "en")]
    [string]$ProjectLang = "",

    [string]$Path = "",

    # A helyben módosított keretfájlokat felülírja. Enélkül nem interaktív módban
    # MEGÁLLUNK — a csendes felülírás visszafordíthatatlan kárt okozhat egy scriptelt
    # telepítésben. A projekt saját, ütköző fájljait ez sem írja felül.
    [switch]$Force,

    # A .github/copilot/settings.json eltérő `model` / `effortLevel` kulcsa: `overwrite` — a
    # keret értéke (a korábban megtartottat is), `keep` — a projekt értéke marad, tartósan.
    # Erősebb a -Force-nál.
    [ValidateSet("overwrite", "keep")]
    [string]$OnCopilotSettings = "",

    # A platform eltávolítása a fájllista alapján (a módosított keretfájlok és a
    # projekt fájljai maradnak). -Platform és -Path nélkül interaktívan kérdez.
    [switch]$Uninstall,

    # A ciklusvég üzemmódja. `centralized` esetén jön létre a `.ci/`
    # mappa a projekt gyökerében; `isolated` esetén nem.
    [ValidateSet("isolated", "centralized")]
    [string]$SddMode = "",

    # A CI-ben futó ágens. BUILD-TIME dől el és BEDRÓTOZÓDIK a `.ci/` belépőibe
    # — nem a `conventions.md` futásidejű mezője. Az `antigravity` az `agy` CLI
    # print módja (`agy -p`, 1.2.11+).
    [ValidateSet("claude-code", "cursor", "copilot", "antigravity", "command")]
    [string]$CiAgent = "",

    # A `command` ág parancs-sablonja, `{prompt}` helyőrzővel.
    [string]$CiAgentCommand = "",

    # Az `antigravity` ág engedély-módja (csak `-CiAgent antigravity` mellett):
    # `rules` = a futtató settings.json-jába összefésült szabálylista (az alap),
    # `skip` = --dangerously-skip-permissions (csak eldobható, izolált futtatón).
    [ValidateSet("rules", "skip")]
    [string]$CiAgentPermissions = "",

    # A záró üzenetek dokumentáció-linkjének alapja (üresen: az install-helper.py
    # alapértéke, vagy az ALESPEC_DOCS_BASE_URL környezeti változó).
    [string]$DocsBaseUrl = "",

    # A teljes link-sablon ({ref}, {lang}, {page}, {anchor}) — felülírja a GitHub-alakot.
    [string]$DocsUrlTemplate = "",

    [switch]$Help
)

# ── Színek és stílusok ──────────────────────────────────────────────────────
$ESC = [char]27
$RESET = "$ESC[0m"
$BOLD = "$ESC[1m"
$DIM = "$ESC[2m"
$ITALIC = "$ESC[3m"
$UNDERLINE = "$ESC[4m"

$RED = "$ESC[38;5;196m"
$GREEN = "$ESC[38;5;82m"
$YELLOW = "$ESC[38;5;220m"
$BLUE = "$ESC[38;5;75m"
$CYAN = "$ESC[38;5;45m"
$MAGENTA = "$ESC[38;5;213m"
$ORANGE = "$ESC[38;5;208m"
$WHITE = "$ESC[38;5;255m"
$GRAY = "$ESC[38;5;245m"

$BG_GREEN = "$ESC[48;5;22m"
$BG_RED = "$ESC[48;5;52m"
$BG_BLUE = "$ESC[48;5;24m"

# ── AleSpec repo detekció ─────────────────────────────────────────────────
$SCRIPT_DIR = $PSScriptRoot
if ([string]::IsNullOrEmpty($SCRIPT_DIR)) {
    $SCRIPT_DIR = Get-Location
}
$HISTORY_FILE = Join-Path $SCRIPT_DIR "history"

# ── Telepitesi elozmeny (history fajl) ──────────────────────────────────────
# A legutobbi celprojekt utvonalat a repo gyokereben levo `history` fajlban
# taroljuk, hogy ujrafuttataskor ne kelljen ujra begepelni. A fajl GEPFUGGO
# (lokalis utvonalat tartalmaz), ezert a .gitignore kizarja.

function Get-LastProjectPath {
    if (-not (Test-Path $HISTORY_FILE -PathType Leaf)) { return "" }
    $line = Get-Content $HISTORY_FILE -ErrorAction SilentlyContinue |
        Where-Object { $_ -match '^LAST_PROJECT_PATH=' } | Select-Object -Last 1
    if ([string]::IsNullOrWhiteSpace($line)) { return "" }
    return $line -replace '^LAST_PROJECT_PATH=', ''
}

function Save-History {
    param([string]$Path, [string]$Platform)
    try {
        @(
            "# AleSpec telepitesi elozmeny - automatikusan generalt, ne szerkeszd kezzel.",
            "# Ebbol tolti ki a telepito az alapertelmezett celmappat ujrafuttataskor.",
            "LAST_PROJECT_PATH=$Path",
            # Mindkét Antigravity-kulcs így kerül be. A mezőt a telepítő nem olvassa
            # vissza; ha egyszer visszaolvasnánk, a régi `antigravity` érték az új
            # (`agent.md`) sort jelenti.
            "LAST_PLATFORM=$Platform",
            "LAST_INSTALL=$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')"
        ) | Set-Content -Path $HISTORY_FILE -Encoding UTF8
    } catch {
        Write-Warn "A telepitesi elozmenyt nem sikerult elmenteni ($HISTORY_FILE)."
    }
}

# A prompt-forrásmappákat NEM itt oldjuk fel: a nyelvenkénti fát
# (`prompts/skills-<lang>` stb.) az install-helper.py `_lang_subdir()`-je
# választja ki. Korábban itt három változó állt, de egyik sem volt használatban.
# Globális állapot változók
$PROJECT_PATH = ""
$PATH_ASKED = $false  # $true, ha a célmappát az 1. lépés kérdezte — csak akkor íródik a `history`
$PLATFORM_CHOICE = "" # "antigravity" · "antigravity-legacy" · "claude" · "cursor" · "copilot" · "codex"
$INSTALL_STATUS = ""  # "done", ha a telepítés lefutott
$PYTHON_CMD = ""
$PYTHON_EXE = ""
$PYTHON_PRE = @()

# ── Nyelvi választás (LG1/LG7) ──────────────────────────────────────────────
# KÉT FÜGGETLEN tengely, mindkettő `hu` | `en`:
#   PROMPT_LANG_CHOICE  — milyen nyelvű INSTRUKCIÓT kap az ágens (default: en)
#   PROJECT_LANG_CHOICE — milyen nyelven ÍR a projektbe és a felhasználónak (default: hu)
# Mindkettő BUILD-TIME dől el és bedrótozódik a telepített promptba (LG2); a
# projektben semmilyen nyelvi mező nem marad (LG17), tehát utólag csak
# újratelepítéssel változtatható. Ezért írja ki a záró összefoglaló hangosan.
$PROMPT_LANG_CHOICE = ""
$PROJECT_LANG_CHOICE = ""

# ── A ciklusvég üzemmódja és a CI-ágens ────────────────────────────
# Ugyanaz a logika, mint a nyelveknél: BUILD-TIME dől el és bedrótozódik. Azért
# nem futásidejű `conventions.md`-mező, mert egy átformázott markdown-szekció
# NÉMÁN üres értéket adott volna vissza — a CI legdrágább pontján.
$SDD_MODE_CHOICE = ""
$CI_AGENT_CHOICE = ""
$CI_AGENT_COMMAND_CHOICE = ""
$CI_AGENT_PERMISSIONS_CHOICE = ""
$HELPER_CI_ARGS = @()

$NON_INTERACTIVE = $false
$FORCE_OVERWRITE = $false
$COPILOT_SETTINGS_CHOICE = ""

# ── Segédfüggvények ─────────────────────────────────────────────────────────
function Write-Info { param([string]$msg) Write-Host "  ${CYAN}ℹ${RESET}  $msg" }
function Write-Success { param([string]$msg) Write-Host "  ${GREEN}✔${RESET}  $msg" }
function Write-Warn { param([string]$msg) Write-Host "  ${YELLOW}⚠${RESET}  $msg" }
function Write-Error { param([string]$msg) Write-Host "  ${RED}✖${RESET}  $msg" }
function Write-Step { param([string]$msg) Write-Host "`n  ${BLUE}▸${RESET} ${BOLD}$msg${RESET}" }

function Write-Separator {
    Write-Host "  ${DIM}$("-" * 68)${RESET}"
}

# ── Logo ────────────────────────────────────────────────────────────────────
function Show-Logo {
    Write-Host ""
    Write-Host "${BOLD}${CYAN}"
    Write-Host "    ╔══════════════════════════════════════════════════════════════╗"
    Write-Host "    ║                                                              ║"
    Write-Host "    ║    █████╗ ██╗     ███████╗███████╗██████╗ ███████╗ ██████╗   ║"
    Write-Host "    ║   ██╔══██╗██║     ██╔════╝██╔════╝██╔══██╗██╔════╝██╔════╝   ║"
    Write-Host "    ║   ███████║██║     █████╗  ███████╗██████╔╝█████╗  ██║        ║"
    Write-Host "    ║   ██╔══██║██║     ██╔══╝  ╚════██║██╔═══╝ ██╔══╝  ██║        ║"
    Write-Host "    ║   ██║  ██║███████╗███████╗███████║██║     ███████╗╚██████╗   ║"
    Write-Host "    ║   ╚═╝  ╚═╝╚══════╝╚══════╝╚══════╝╚═╝     ╚══════╝ ╚═════╝   ║"
    Write-Host "    ║                                                              ║"
    Write-Host "    ╚══════════════════════════════════════════════════════════════╝"
    Write-Host "${RESET}"
    Write-Host "  ${DIM}${WHITE}Spec-Driven Development Framework${RESET}"
    Write-Host "  ${DIM}${GRAY}v1.2 · Telepítő${RESET}"
    Write-Host ""
    Write-Separator
}

# ── Üdvözlés ────────────────────────────────────────────────────────────────
function Show-Welcome {
    Write-Host ""
    Write-Host "  ${WHITE}${BOLD}Üdvözöllek az AleSpec telepítőben!${RESET}"
    Write-Host ""
    Write-Host "  ${GRAY}Ez a script beállítja az AleSpec agent-eket és skill-eket"
    Write-Host "  a célprojektedben (a fájlokat a projektbe másolja).${RESET}"
    Write-Host ""
    Write-Host "  ${DIM}AleSpec forrás: ${CYAN}${SCRIPT_DIR}${RESET}"
    Write-Host ""
    Write-Separator
}

# ── 1. lépés: Projekt mappa bekérése ────────────────────────────────────────
function Ask-ProjectPath {
    Write-Step "1. lépés: Projekt mappa"
    Write-Host ""
    Write-Host "  ${GRAY}Add meg a célprojekt gyökérmappáját."
    Write-Host "  ${DIM}💡 Tipp: Az útvonal megadása során használhatod a ${BOLD}Tab${RESET}${DIM} billentyűt"
    Write-Host "     az automatikus kiegészítéshez.${RESET}"
    Write-Host ""

    $last_path = Get-LastProjectPath
    if (-not [string]::IsNullOrWhiteSpace($last_path)) {
        if (Test-Path $last_path -PathType Container) {
            Write-Host "  ${GRAY}Legutóbbi telepítés helye: ${BOLD}${last_path}${RESET}"
            Write-Host "  ${GRAY}Nyomj ${BOLD}Enter${RESET}${GRAY}-t az elfogadásához, vagy adj meg másikat.${RESET}"
            Write-Host ""
        } else {
            Write-Host "  ${GRAY}A legutóbbi telepítési hely már nem létezik (${last_path}) — add meg az újat.${RESET}"
            Write-Host ""
            $last_path = ""
        }
    }

    while ($true) {
        Write-Host -NoNewline "  ${MAGENTA}❯${RESET} Projekt mappa: "
        $project_path = Read-Host

        # Üres bevitel = a legutóbbi telepítési hely elfogadása
        if ([string]::IsNullOrWhiteSpace($project_path) -and -not [string]::IsNullOrWhiteSpace($last_path)) {
            $project_path = $last_path
        }

        # Tilde kifejtés
        if ($project_path -like "~*") {
            $home_dir = $env:USERPROFILE
            if ($project_path -eq "~") {
                $project_path = $home_dir
            } else {
                $project_path = Join-Path $home_dir ($project_path.Substring(2))
            }
        }

        # Trailing slash eltávolítás
        if ($project_path.EndsWith("\") -or $project_path.EndsWith("/")) {
            $project_path = $project_path.Substring(0, $project_path.Length - 1)
        }

        if ([string]::IsNullOrWhiteSpace($project_path)) {
            Write-Warn "Kérlek adj meg egy útvonalat."
            continue
        }

        if (-not (Test-Path $project_path -PathType Container)) {
            Write-Error "A mappa nem létezik: ${project_path}"
            Write-Host "  ${GRAY}Kérlek adj meg egy létező mappát.${RESET}"
            continue
        }

        # Ellenőrzés: ne saját magát telepítse
        $real_project_path = [System.IO.Path]::GetFullPath($project_path)
        $real_script_dir = [System.IO.Path]::GetFullPath($SCRIPT_DIR)
        if ($real_project_path -eq $real_script_dir) {
            Write-Error "Nem telepítheted az AleSpec-et önmagába!"
            continue
        }

        Write-Host ""
        Write-Success "Célprojekt: ${BOLD}${project_path}${RESET}"
        break
    }

    $script:PROJECT_PATH = $project_path
    $script:PATH_ASKED = $true
}

# ── Az Antigravity két sora (agent.md / agent.json) ─────────────────────────
# Az `agy` 1.2.11-től tölti be megbízhatóan a projekt `.agents/agents/` Markdown-
# ágenseit (`agent.md`); a régi `agent.json`-t mérve NEM (2026-10-06, agy 1.3.0).
# Ezért két sor él: az új és a deprecated régi. A választást a felhasználó teszi;
# ha az `agy` a PATH-on van, a verziójához illő sort „(ajánlott)” jelöléssel látjuk el.
$AGY_MD_MIN_VERSION = "1.2.11"

# Az `agy` verziója (pl. `1.3.0`), vagy üres, ha nem érhető el.
function Get-AgyVersion {
    if (-not (Get-Command "agy" -ErrorAction SilentlyContinue)) { return "" }
    try {
        $out = (& agy --version 2>$null) -join " "
        if ($out -match '(\d+\.\d+\.\d+)') { return $Matches[1] }
    } catch { }
    return ""
}

# A régi sor figyelmeztetése; `-ToStdErr` mellett a standard hibakimenetre.
function Write-LegacyAntigravityWarning {
    param([switch]$ToStdErr)
    $lines = @(
        "  ⚠  A régi Antigravity-formátum (agent.json) az agy $AGY_MD_MIN_VERSION-től nem kompatibilis:",
        "    a CLI nem tölti be, a subagentek nem lesznek hívhatók, és az ágens a promptjukat",
        "    maga írja újra — rövidítve, a szabályok egy részével."
    )
    foreach ($l in $lines) {
        if ($ToStdErr) { [Console]::Error.WriteLine($l) } else { Write-Host "${YELLOW}$l${RESET}" }
    }
}

# Nem-interaktív `-Platform antigravity-legacy`: figyelmeztetés a stderr-re, és
# folytatás csak `-Force` mellett — egy szkriptelt telepítés se kapjon csendben
# nem működő ágenseket.
function Test-LegacyAntigravityParam {
    if ($script:PLATFORM_CHOICE -ne "antigravity-legacy") { return }
    Write-LegacyAntigravityWarning -ToStdErr
    if (-not $script:FORCE_OVERWRITE) {
        [Console]::Error.WriteLine("  ✖  A régi Antigravity-sor (deprecated) csak -Force mellett telepíthető.")
        exit 2
    }
    [Console]::Error.WriteLine("  ⚠  Folytatás a régi sorral (-Force).")
}

# ── 2. lépés: Agent platform választó ───────────────────────────────────────
function Ask-AgentPlatform {
    Write-Step "2. lépés: Agent platform kiválasztása"
    Write-Host ""

    $mark_new = ""
    $mark_legacy = ""
    $agy_version = Get-AgyVersion
    if ($agy_version) {
        Write-Host "  ${GRAY}Telepített Antigravity CLI: ${BOLD}agy $agy_version${RESET}"
        if ([version]$agy_version -ge [version]$AGY_MD_MIN_VERSION) {
            $mark_new = " ${GREEN}(ajánlott)${RESET}"
        } else {
            $mark_legacy = " ${GREEN}(ajánlott)${RESET}"
        }
        Write-Host ""
    }

    Write-Host "  ${GRAY}Melyik AI agent platformot használod?${RESET}"
    Write-Host ""
    Write-Host "  ${CYAN}1)${RESET} ${GREEN}●${RESET} Google Antigravity CLI (agy $AGY_MD_MIN_VERSION vagy újabb)$mark_new"
    Write-Host "  ${CYAN}2)${RESET} ${GREEN}●${RESET} Google Antigravity CLI — régi, agy $AGY_MD_MIN_VERSION előtti (deprecated)$mark_legacy"
    Write-Host "  ${CYAN}3)${RESET} ${GRAY}○${RESET} Google Gemini CLI"
    Write-Host "  ${CYAN}4)${RESET} ${GREEN}●${RESET} Claude Code"
    Write-Host "  ${CYAN}5)${RESET} ${GREEN}●${RESET} Cursor"
    Write-Host "  ${CYAN}6)${RESET} ${GREEN}●${RESET} GitHub Copilot (CLI & IDE)"
    Write-Host "  ${CYAN}7)${RESET} ${GREEN}●${RESET} Codex CLI"
    Write-Host ""

    $choice = ""
    while ($true) {
        Write-Host -NoNewline "  ${MAGENTA}❯${RESET} Választás [1-7]: "
        $choice = Read-Host

        switch ($choice) {
            "1" {
                $script:PLATFORM_CHOICE = "antigravity"
                break
            }
            "2" {
                Write-Host ""
                Write-LegacyAntigravityWarning
                Write-Host -NoNewline "  Biztosan a régi változat kell? [i/${BOLD}N${RESET}]: "
                $confirm = Read-Host
                if ($confirm -eq "i" -or $confirm -eq "igen") {
                    $script:PLATFORM_CHOICE = "antigravity-legacy"
                } else {
                    Write-Host ""
                }
                break
            }
            "4" {
                $script:PLATFORM_CHOICE = "claude"
                break
            }
            "5" {
                $script:PLATFORM_CHOICE = "cursor"
                break
            }
            "6" {
                $script:PLATFORM_CHOICE = "copilot"
                break
            }
            "7" {
                $script:PLATFORM_CHOICE = "codex"
                break
            }
            "3" {
                Write-Host ""
                Write-Separator
                Write-Host ""
                Write-Host "  ${ORANGE}🚧  Még nincs implementálva.${RESET}"
                Write-Host ""
                Write-Host "  ${GRAY}Jelenleg a ${GREEN}Google Antigravity CLI${GRAY}, a ${GREEN}Claude Code${GRAY}, a ${GREEN}Cursor${GRAY}, a ${GREEN}GitHub Copilot${GRAY} és a ${GREEN}Codex CLI${GRAY} támogatott."
                Write-Host "  A többi platform hamarosan érkezik!${RESET}"
                Write-Host ""
                Write-Separator
                Write-Host ""
                exit 0
            }
            default {
                Write-Warn "Kérlek válassz 1-7 közötti számot."
            }
        }
        if ($script:PLATFORM_CHOICE) { break }
    }

    Write-Host ""
    if ($script:PLATFORM_CHOICE -eq "antigravity") {
        Write-Success "Platform: ${BOLD}Google Antigravity CLI${RESET}"
    } elseif ($script:PLATFORM_CHOICE -eq "antigravity-legacy") {
        Write-Success "Platform: ${BOLD}Google Antigravity CLI — régi (deprecated)${RESET}"
    } elseif ($script:PLATFORM_CHOICE -eq "claude") {
        Write-Success "Platform: ${BOLD}Claude Code${RESET}"
    } elseif ($script:PLATFORM_CHOICE -eq "cursor") {
        Write-Success "Platform: ${BOLD}Cursor${RESET}"
    } elseif ($script:PLATFORM_CHOICE -eq "codex") {
        Write-Success "Platform: ${BOLD}Codex CLI${RESET}"
    } else {
        Write-Success "Platform: ${BOLD}GitHub Copilot${RESET}"
    }

    # ── Codex ↔ Antigravity kölcsönös kizárás — előzetes figyelmeztetés ──
    if ($script:PLATFORM_CHOICE -eq "codex" -or $script:PLATFORM_CHOICE -like "antigravity*") {
        Write-Host ""
        Write-Warn "A ${BOLD}Codex CLI${RESET} és a ${BOLD}Google Antigravity CLI${RESET} a közös ${BOLD}.agents/skills/${RESET} mappát használja."
        Write-Host "  ${GRAY}Ezért egy projektbe gyakorlatilag csak az egyik telepíthető — ha ezt"
        Write-Host "  telepíted, a másikat ugyanebbe a projektbe később már nem tudod.${RESET}"
    }
}

# Nyelvi kód → ember-olvasható címke.
function Get-LangLabel {
    param([string]$code)
    switch ($code) {
        "en" { return "English" }
        "hu" { return "Magyar" }
        default { return $code }
    }
}

# ── 2/b. lépés: Nyelvi választás (LG1/LG7) ──────────────────────────────────
# A két tengely FÜGGETLEN. A default az `EN` prompt + `HU` projekt: az angol
# instrukció olcsóbb tokenben és a gyenge modellek pontosabban követik,
# miközben a leadott dokumentáció magyar marad.
function Ask-Languages {
    # Paraméterrel megadott értéket nem kérdezünk újra.
    if (-not [string]::IsNullOrWhiteSpace($script:PROMPT_LANG_CHOICE) -and
        -not [string]::IsNullOrWhiteSpace($script:PROJECT_LANG_CHOICE)) {
        return
    }

    Write-Step "2/b. lépés: Nyelvek kiválasztása"
    Write-Host ""
    Write-Host "  ${GRAY}Két külön beállítás — nem ugyanaz, és nem is kell egyezniük.${RESET}"
    Write-Host ""

    if ([string]::IsNullOrWhiteSpace($script:PROMPT_LANG_CHOICE)) {
        Write-Host "  ${WHITE}Milyen nyelvűek legyenek a PROMPTOK?${RESET}"
        Write-Host "  ${GRAY}(amit az ágens olvas — a te dokumentumaidat nem érinti)${RESET}"
        Write-Host ""
        Write-Host "  ${CYAN}1)${RESET} English ${GRAY}[alapértelmezett]${RESET}"
        Write-Host "  ${CYAN}2)${RESET} Magyar"
        Write-Host ""
        while ($true) {
            Write-Host -NoNewline "  ${MAGENTA}❯${RESET} Választás [1-2, Enter = 1]: "
            $choice = Read-Host
            if ([string]::IsNullOrWhiteSpace($choice) -or $choice -eq "1") { $script:PROMPT_LANG_CHOICE = "en"; break }
            if ($choice -eq "2") { $script:PROMPT_LANG_CHOICE = "hu"; break }
            Write-Warn "Kérlek válassz 1 vagy 2 közül."
        }
        Write-Host ""
    }

    if ([string]::IsNullOrWhiteSpace($script:PROJECT_LANG_CHOICE)) {
        Write-Host "  ${WHITE}Milyen nyelvű legyen a PROJEKT?${RESET}"
        Write-Host "  ${GRAY}(amit az ágens ÍR: spec.md, plan.md, riportok, és amit neked válaszol)${RESET}"
        Write-Host ""
        Write-Host "  ${CYAN}1)${RESET} Magyar ${GRAY}[alapértelmezett]${RESET}"
        Write-Host "  ${CYAN}2)${RESET} English"
        Write-Host ""
        while ($true) {
            Write-Host -NoNewline "  ${MAGENTA}❯${RESET} Választás [1-2, Enter = 1]: "
            $choice = Read-Host
            if ([string]::IsNullOrWhiteSpace($choice) -or $choice -eq "1") { $script:PROJECT_LANG_CHOICE = "hu"; break }
            if ($choice -eq "2") { $script:PROJECT_LANG_CHOICE = "en"; break }
            Write-Warn "Kérlek válassz 1 vagy 2 közül."
        }
        Write-Host ""
    }

    $pl = Get-LangLabel $script:PROMPT_LANG_CHOICE
    $jl = Get-LangLabel $script:PROJECT_LANG_CHOICE
    Write-Success "Prompt nyelve: ${BOLD}$pl${RESET} · Projekt nyelve: ${BOLD}$jl${RESET}"
}

# ── 2/c. lépés: A ciklusvég üzemmódja és a CI-ágens ────────────────
# Két kérdés, a másodikat csak a központosított válasz nyitja meg. Izolált
# válasznál a `.ci/` mappa NEM jön létre — a hiánya is információ: a
# `00-project-setup` kereszt-ellenőrzése ezt veti össze az `SDD mode` mezővel.
function Ask-SddMode {
    if (-not [string]::IsNullOrWhiteSpace($script:SDD_MODE_CHOICE)) { return }

    Write-Step "2/c. lépés: Hogyan zárul egy ciklus?"
    Write-Host ""
    Write-Host "  ${GRAY}Ez dönti el, hogy a kódreview és a merge a te gépeden fut-e, vagy a CI/CD-n.${RESET}"
    Write-Host ""
    Write-Host "  ${CYAN}1)${RESET} Izolált ${GRAY}- minden a fejlesztő gépén fut [alapértelmezett]${RESET}"
    Write-Host "  ${CYAN}2)${RESET} Központosított ${GRAY}- a PR feladása után a review és a merge a CI/CD-n fut${RESET}"
    Write-Host ""
    while ($true) {
        Write-Host -NoNewline "  ${MAGENTA}>${RESET} Választás [1-2, Enter = 1]: "
        $choice = Read-Host
        if ([string]::IsNullOrWhiteSpace($choice) -or $choice -eq "1") { $script:SDD_MODE_CHOICE = "isolated"; break }
        if ($choice -eq "2") { $script:SDD_MODE_CHOICE = "centralized"; break }
        Write-Warn "Kérlek válassz 1 vagy 2 közül."
    }
    Write-Host ""

    if ($script:SDD_MODE_CHOICE -ne "centralized") {
        Write-Success "Ciklusvég: ${BOLD}izolált${RESET} ${GRAY}(a .ci/ mappa nem jön létre)${RESET}"
        return
    }

    if (-not [string]::IsNullOrWhiteSpace($script:CI_AGENT_CHOICE)) { return }

    Write-Host "  ${WHITE}Melyik ágens fusson a CI-n?${RESET}"
    Write-Host "  ${GRAY}(a parancsa BEDRÓTOZÓDIK a .ci/ belépőibe - váltani újratelepítéssel lehet)${RESET}"
    Write-Host ""
    Write-Host "  ${CYAN}1)${RESET} claude-code  ${GRAY}claude -p ... --permission-mode acceptEdits${RESET}"
    Write-Host "  ${CYAN}2)${RESET} cursor       ${GRAY}cursor-agent -p ... --force${RESET}"
    Write-Host "  ${CYAN}3)${RESET} copilot      ${GRAY}copilot -p ... --allow-all-tools${RESET}"
    Write-Host "  ${CYAN}4)${RESET} antigravity  ${GRAY}agy -p ... --output-format stream-json (szabálylista a futtatón)${RESET}"
    Write-Host "  ${CYAN}5)${RESET} command      ${GRAY}saját parancs (a platform esemény-vezérelt integrációja, stb.)${RESET}"
    Write-Host ""
    while ($true) {
        Write-Host -NoNewline "  ${MAGENTA}>${RESET} Választás [1-5]: "
        $choice = Read-Host
        switch ($choice) {
            "1" { $script:CI_AGENT_CHOICE = "claude-code" }
            "2" { $script:CI_AGENT_CHOICE = "cursor" }
            "3" { $script:CI_AGENT_CHOICE = "copilot" }
            "4" { $script:CI_AGENT_CHOICE = "antigravity" }
            "5" { $script:CI_AGENT_CHOICE = "command" }
            default { Write-Warn "Kérlek válassz 1 és 5 közül." }
        }
        if (-not [string]::IsNullOrWhiteSpace($script:CI_AGENT_CHOICE)) { break }
    }
    Write-Host ""

    if ($script:CI_AGENT_CHOICE -eq "antigravity" -and [string]::IsNullOrWhiteSpace($script:CI_AGENT_PERMISSIONS_CHOICE)) {
        Write-Host "  ${WHITE}Az agy engedély-módja?${RESET}"
        Write-Host "  ${CYAN}1)${RESET} rules  ${GRAY}szabálylista a futtató settings.json-jában (ajánlott)${RESET}"
        Write-Host "  ${CYAN}2)${RESET} skip   ${GRAY}--dangerously-skip-permissions - csak eldobható, izolált futtatón${RESET}"
        Write-Host ""
        while ($true) {
            Write-Host -NoNewline "  ${MAGENTA}>${RESET} Választás [1-2]: "
            $choice = Read-Host
            switch ($choice) {
                "1" { $script:CI_AGENT_PERMISSIONS_CHOICE = "rules" }
                ""  { $script:CI_AGENT_PERMISSIONS_CHOICE = "rules" }
                "2" { $script:CI_AGENT_PERMISSIONS_CHOICE = "skip" }
                default { Write-Warn "Kérlek válassz 1 és 2 közül." }
            }
            if (-not [string]::IsNullOrWhiteSpace($script:CI_AGENT_PERMISSIONS_CHOICE)) { break }
        }
        Write-Host ""
    }

    if ($script:CI_AGENT_CHOICE -eq "command") {
        Write-Host "  ${WHITE}Mi legyen a parancs sablonja?${RESET}"
        Write-Host "  ${GRAY}(a ${BOLD}{prompt}${RESET}${GRAY} helyőrző a skill-hívás szövegére oldódik)${RESET}"
        Write-Host ""
        while ($true) {
            Write-Host -NoNewline "  ${MAGENTA}>${RESET} Sablon: "
            $tmpl = Read-Host
            if ($tmpl -like "*{prompt}*") { $script:CI_AGENT_COMMAND_CHOICE = $tmpl; break }
            Write-Warn "A sablonnak tartalmaznia kell a {prompt} helyőrzőt."
        }
        Write-Host ""
    }

    Write-Success "Ciklusvég: ${BOLD}központosított${RESET} · CI-ágens: ${BOLD}$($script:CI_AGENT_CHOICE)${RESET}"
}

# A CI-flagek átadása az install-helper.py-nak. A tömb SOHA nem üres (az
# `--sdd-mode` mindig benne van).
function Build-HelperCiArgs {
    $mode = $script:SDD_MODE_CHOICE
    if ([string]::IsNullOrWhiteSpace($mode)) { $mode = "isolated" }
    $args_list = @("--sdd-mode", $mode)
    if (-not [string]::IsNullOrWhiteSpace($script:CI_AGENT_CHOICE)) {
        $args_list += @("--ci-agent", $script:CI_AGENT_CHOICE)
    }
    if (-not [string]::IsNullOrWhiteSpace($script:CI_AGENT_COMMAND_CHOICE)) {
        $args_list += @("--ci-agent-command", $script:CI_AGENT_COMMAND_CHOICE)
    }
    if (-not [string]::IsNullOrWhiteSpace($script:CI_AGENT_PERMISSIONS_CHOICE)) {
        $args_list += @("--ci-agent-permissions", $script:CI_AGENT_PERMISSIONS_CHOICE)
    }
    if (-not [string]::IsNullOrWhiteSpace($DocsBaseUrl)) {
        $args_list += @("--docs-base-url", $DocsBaseUrl)
    }
    if (-not [string]::IsNullOrWhiteSpace($DocsUrlTemplate)) {
        $args_list += @("--docs-url-template", $DocsUrlTemplate)
    }
    # a kiválasztott Python-parancs a telepített fába (a scriptek hívás-előtagja)
    if (-not [string]::IsNullOrWhiteSpace($script:PYTHON_CMD) -and $script:PYTHON_CMD -ne "python3") {
        $args_list += @("--python-cmd", $script:PYTHON_CMD)
    }
    $script:HELPER_CI_ARGS = $args_list
}

# Igaz, ha a megadott mappák közül legalább egy már létezik és nem üres.
function Has-ExistingContent {
    param(
        [string[]]$dirs
    )
    foreach ($dir in $dirs) {
        if (Test-Path $dir -PathType Container) {
            $items = Get-ChildItem -Path $dir -ErrorAction SilentlyContinue
            if ($items) {
                return $true
            }
        }
    }
    return $false
}

# ── A keret fájljainak összevetése és a telepítés ───────────────────────────
# A helper (`--plan`) összeveti a telepítendő fájlokat a projekttel és a platformok
# `alespec-install.json` fájllistájával, és kiírja, mi ütközik; a script csak kérdez.
# Így a `.ps1` és a `.sh` nem térhet el: a döntés logikája egy helyen, a helperben él.
#   - helyben módosított keretfájl: felülír mindet / megtart mindet / megszakít
#     (nem interaktívan `-Force` nélkül megáll, `-Force`-szal felülír);
#   - ütköző, nem a keret által írt fájl: kihagyja / megszakít — felülírást nem kínál,
#     a `-Force` sem írja felül;
#   - régi, fájllista nélküli telepítés: megáll, a törlendő keret-mappák listájával.

# A helper `--plan` futása: a listákat a helper maga írja ki (a hibakimenetre), a standard
# kimenetén csak az összesítő sor áll; visszaad: a `PLAN …` sor mezői (hashtable).
function Invoke-HelperPlan {
    param([string[]]$HelperArgs)
    $helper_script = Join-Path $SCRIPT_DIR "prompts/scripts/install-helper.py"
    $pre = $script:PYTHON_PRE
    $out = & $script:PYTHON_EXE @pre $helper_script @HelperArgs --plan
    if ($LASTEXITCODE -ne 0) {
        $out | ForEach-Object { Write-Host $_ }
        Write-Error "Hiba történt a fájlok másolása során!"
        exit 1
    }
    $plan = @{}
    $line = @($out | Where-Object { $_ -like "PLAN *" }) | Select-Object -Last 1
    foreach ($pair in ("$line" -split ' ')) {
        if ($pair -match '^([a-z_]+)=(\S+)$') { $plan[$Matches[1]] = $Matches[2] }
    }
    return $plan
}

function Invoke-HelperInstall {
    param([string]$SuccessMessage)
    $ci_args = $script:HELPER_CI_ARGS
    $base = @($script:PLATFORM_CHOICE, $SCRIPT_DIR, $script:PROJECT_PATH, $script:PROMPT_LANG_CHOICE, $script:PROJECT_LANG_CHOICE) + @($ci_args)
    $decision = @()

    $plan = Invoke-HelperPlan -HelperArgs $base
    if ($plan["legacy"] -ne "0") {
        Write-Error "Régi telepítés (nincs fájllista): töröld a fenti keret-mappákat, majd telepíts újra."
        exit 1
    }

    if ($plan["conflicts"] -ne "0") {
        if ($script:NON_INTERACTIVE) {
            Write-Error "Ütköző fájlok: a keret a projekt saját fájljait nem írja felül, -Force mellett sem."
            Write-Host "  ${GRAY}Nevezd át a fenti fájlokat (a keret neveit ő használja), vagy futtasd a"
            Write-Host "  telepítőt interaktívan, és hagyd ki őket.${RESET}"
            exit 1
        }
        Write-Host -NoNewline "    ${YELLOW}?${RESET} Kihagyod ezeket (a keret többi része települ), vagy megszakítod? [${BOLD}k${RESET}/${BOLD}m${RESET}]: "
        $answer = Read-Host
        if ("$answer".ToLower() -in @("k", "kihagyás", "kihagyas")) {
            $decision += @("--on-conflict", "skip")
        } else {
            Write-Error "Telepítés megszakítva."
            exit 1
        }
    }

    if ($plan["modified"] -ne "0") {
        if ($script:NON_INTERACTIVE) {
            if (-not $script:FORCE_OVERWRITE) {
                Write-Error "Helyben módosított keretfájlok: nem interaktív módban nem írom felül őket."
                Write-Host "  ${GRAY}Adj meg ${BOLD}-Force${RESET}${GRAY}-ot, ha tudatosan felülírod, vagy futtasd a"
                Write-Host "  telepítőt interaktívan, és tartsd meg őket.${RESET}"
                exit 1
            }
            Write-Warn "Felülírás (-Force): a fenti, helyben módosított keretfájlok."
            $decision += @("--on-modified", "overwrite")
        } else {
            Write-Host -NoNewline "    ${YELLOW}?${RESET} Felülírod mindet, megtartod mindet (a többi frissül), vagy megszakítod? [${BOLD}f${RESET}/${BOLD}t${RESET}/${BOLD}m${RESET}]: "
            $answer = "$(Read-Host)".ToLower()
            if ($answer -in @("f", "felülírás", "feluliras")) {
                $decision += @("--on-modified", "overwrite")
            } elseif ($answer -in @("t", "megtartás", "megtartas")) {
                $decision += @("--on-modified", "keep")
            } else {
                Write-Error "Telepítés megszakítva."
                exit 1
            }
        }
    }

    # Eltérő Copilot-modell a .github/copilot/settings.json-ban: a keret értéke (a költség ezen
    # múlik) vagy a projekté. A kapcsoló erősebb a -Force-nál; nem interaktívan -Force nélkül
    # a telepítés NEM áll meg, hanem megtartja (jelöletlenül) és figyelmeztet.
    $cs_differ = "$($plan['copilot_settings'])"; $cs_project = "$($plan['copilot_project'])"
    if ($script:COPILOT_SETTINGS_CHOICE -eq "overwrite") {
        $decision += @("--on-copilot-settings", "overwrite-project")
    } elseif ($script:COPILOT_SETTINGS_CHOICE -eq "keep") {
        $decision += @("--on-copilot-settings", "keep")
    } elseif (($cs_differ -and $cs_differ -ne "0") -or ($cs_project -and $cs_project -ne "0")) {
        if ($script:NON_INTERACTIVE) {
            if ($script:FORCE_OVERWRITE) {
                Write-Warn "Felülírás (-Force): az eltérő Copilot-modell (a projekt által korábban megtartott marad; felülírni: -OnCopilotSettings overwrite)."
                $decision += @("--on-copilot-settings", "overwrite")
            } else {
                Write-Warn "Eltérő Copilot-modell: megtartom (nem interaktív mód, -Force nélkül). Felülírni: -OnCopilotSettings overwrite vagy -Force."
            }
        } else {
            Write-Host "    A keret a Copilot fő munkamenetét olcsóbb modellel futtatja; a fenti kulcs(ok) mást mondanak."
            Write-Host -NoNewline "    ${YELLOW}?${RESET} Felülírod a keret értékével (ajánlott), vagy megtartod a projektét? [${BOLD}f${RESET}/${BOLD}t${RESET}]: "
            $answer = "$(Read-Host)".ToLower()
            if ($answer -in @("", "f", "felülírás", "feluliras")) {
                $decision += @("--on-copilot-settings", "overwrite-project")
            } elseif ($answer -in @("t", "megtartás", "megtartas")) {
                $decision += @("--on-copilot-settings", "keep")
            } else {
                Write-Error "Telepítés megszakítva."
                exit 1
            }
        }
    }

    Write-Info "Fájlok másolása és modellek konfigurálása..."
    $helper_script = Join-Path $SCRIPT_DIR "prompts/scripts/install-helper.py"
    # A splatting egyertelmu alakja: elobb lokalis valtozoba, aztan @all_args.
    $all_args = $base + $decision
    $pre = $script:PYTHON_PRE
    & $script:PYTHON_EXE @pre $helper_script @all_args
    if ($LASTEXITCODE -eq 0) {
        Write-Success $SuccessMessage
        $script:INSTALL_STATUS = "done"
    } else {
        Write-Error "Hiba történt a fájlok másolása során!"
        exit 1
    }
}

# ── Eltávolítás (`-Uninstall`) ──────────────────────────────────────────────
# A fájllista alapján: a változatlan keretfájl törlődik, a módosított és a projekt
# fájljai maradnak (listázva). Interaktívan egy kérdés a lista után; nem interaktívan
# megerősítés nélkül fut (csak újratelepítéssel visszahozható fájlt töröl).
function Invoke-Uninstall {
    $base = @($script:PLATFORM_CHOICE, $SCRIPT_DIR, $script:PROJECT_PATH, "--uninstall")
    Write-Step "Eltávolítás"
    Write-Host ""
    $plan = Invoke-HelperPlan -HelperArgs $base
    if ($plan["missing"] -ne "0") {
        Write-Error "Nincs mit eltávolítani: ehhez a platformhoz nincs ale-spec telepítés ebben a projektben."
        exit 1
    }
    if ($plan["legacy"] -ne "0") {
        Write-Error "Régi telepítés (nincs fájllista): a fenti keret-mappákat kézzel töröld."
        exit 1
    }
    if (-not $script:NON_INTERACTIVE) {
        Write-Host -NoNewline "    ${YELLOW}?${RESET} Törlöd a fenti keretfájlokat? [${BOLD}i${RESET}/${BOLD}n${RESET}]: "
        $answer = Read-Host
        if (-not ("$answer".ToLower() -in @("i", "igen"))) {
            Write-Error "Eltávolítás megszakítva."
            exit 1
        }
    }
    $helper_script = Join-Path $SCRIPT_DIR "prompts/scripts/install-helper.py"
    $pre = $script:PYTHON_PRE
    & $script:PYTHON_EXE @pre $helper_script @base
    if ($LASTEXITCODE -eq 0) {
        Write-Success "Eltávolítás kész."
    } else {
        Write-Error "Hiba történt az eltávolítás során!"
        exit 1
    }
}

# ── Codex ↔ Antigravity kölcsönös kizárás ─────────────────────────────────────
# A Codex és az Antigravity UGYANAZT a .agents/skills/ mappát használja, ezért
# egy projektbe csak az egyik telepíthető értelmesen. Ha a másik platform egyedi
# markere (.codex/agents vagy .agents/agents) már létezik, figyelmeztet és rákérdez.
function Check-MutualExclusion {
    param(
        [string]$other_marker,
        [string]$other_name
    )

    if (Has-ExistingContent @($other_marker)) {
        Write-Host ""
        Write-Warn "Úgy tűnik, a(z) ${BOLD}${other_name}${RESET} már telepítve van ebbe a projektbe."
        Write-Host "  ${GRAY}A Codex és az Antigravity a közös ${BOLD}.agents/skills/${RESET}${GRAY} mappát használja,"
        Write-Host "  ezért a folytatás felülírhatja a(z) ${other_name} skilljeit.${RESET}"
        if ($script:NON_INTERACTIVE) {
            if ($script:FORCE_OVERWRITE) {
                Write-Warn "Folytatás (-Force)."
                return
            }
            Write-Error "Nem interaktív módban megállok. Adj meg -Force-ot, ha tudatosan felülírod."
            exit 1
        }
        Write-Host -NoNewline "    ${YELLOW}?${RESET} Biztosan folytatod? [${BOLD}i${RESET}/${BOLD}n${RESET}]: "
        $answer = Read-Host
        switch ($answer.ToLower()) {
            "i" { return }
            "igen" { return }
            default {
                Write-Error "Telepítés megszakítva."
                exit 1
            }
        }
    }
}

# ── Google Antigravity Telepítés ──────────────────────────────
function Install-Antigravity {

    # Codex ↔ Antigravity kölcsönös kizárás
    Check-MutualExclusion (Join-Path $script:PROJECT_PATH ".codex/agents") "Codex CLI"


    # Agents & Skills
    Write-Host ""
    Write-Host "  ${BLUE}📦 Antigravity Agent-ek és Skill-ek telepítése${RESET}"
    Write-Separator

    Invoke-HelperInstall -SuccessMessage "Antigravity ágensek és skillek sikeresen konfigurálva és másolva!"
}

# ── Claude Code Telepítés ─────────────────────────────────────
function Install-Claude {


    # Agents & Skills
    Write-Host ""
    Write-Host "  ${BLUE}📦 Claude Agent-ek és Skill-ek telepítése (.claude/)${RESET}"
    Write-Separator

    Invoke-HelperInstall -SuccessMessage "Claude ágensek és skillek sikeresen konfigurálva és másolva!"
}

# ── GitHub Copilot Telepítés ──────────────────────────────────
function Install-Copilot {


    # Agents & Skills
    Write-Host ""
    Write-Host "  ${BLUE}📦 Copilot ágensek és skillek telepítése (.github/)${RESET}"
    Write-Separator

    Invoke-HelperInstall -SuccessMessage "Copilot ágensek és skillek sikeresen konfigurálva és másolva!"
}

# ── Cursor Telepítés ──────────────────────────────────────────
function Install-Cursor {


    # Agents & Skills
    Write-Host ""
    Write-Host "  ${BLUE}📦 Cursor Subagent-ek és Skill-ek telepítése (.cursor/)${RESET}"
    Write-Separator

    Invoke-HelperInstall -SuccessMessage "Cursor rule-ok és command-ok sikeresen konfigurálva és másolva!"
}

# ── Codex CLI Telepítés ───────────────────────────────────────
function Install-Codex {

    # Codex ↔ Antigravity kölcsönös kizárás
    Check-MutualExclusion (Join-Path $script:PROJECT_PATH ".agents/agents") "Google Antigravity CLI"

    $codex_folder = Join-Path $script:PROJECT_PATH ".codex"

    # .codex létezik, de nem mappa (stray fájl/hivatkozás)
    if ((Test-Path $codex_folder) -and -not (Test-Path $codex_folder -PathType Container)) {
        Write-Warn "A ${DIM}$codex_folder${RESET} létezik, de nem mappa (fájl vagy hivatkozás)."
        Write-Host "  ${GRAY}A Codex telepítéshez ennek mappának kell lennie.${RESET}"
        Write-Host -NoNewline "    ${YELLOW}?${RESET} Eltávolítsam és mappaként hozzam létre? [${BOLD}i${RESET}/${BOLD}n${RESET}]: "
        $codex_rm = Read-Host
        switch ($codex_rm.ToLower()) {
            "i" { Remove-Item -Force $codex_folder }
            "igen" { Remove-Item -Force $codex_folder }
            default {
                Write-Error "Telepítés megszakítva. Töröld vagy nevezd át a .codex fájlt, majd futtasd újra."
                exit 1
            }
        }
    }


    # Agents & Skills
    Write-Host ""
    Write-Host "  ${BLUE}📦 Codex Subagent-ek (.codex/agents/) és Skill-ek (.agents/skills/) telepítése${RESET}"
    Write-Separator

    Invoke-HelperInstall -SuccessMessage "Codex subagentek (TOML) és skillek sikeresen konfigurálva és másolva!"
}

# ── 3. lépés: Másolás és Konfigurálás (Orchestrator) ─────────────────────────
function Install-Platforms {
    Write-Step "3. lépés: Telepítés"
    Write-Host ""

    if ($script:PLATFORM_CHOICE -like "antigravity*") {
        Install-Antigravity
    } elseif ($script:PLATFORM_CHOICE -eq "claude") {
        Install-Claude
    } elseif ($script:PLATFORM_CHOICE -eq "cursor") {
        Install-Cursor
    } elseif ($script:PLATFORM_CHOICE -eq "codex") {
        Install-Codex
    } else {
        Install-Copilot
    }
}

# ── Összefoglaló ────────────────────────────────────────────────────────────
function Show-Summary {
    Write-Host ""
    Write-Separator
    Write-Host ""

    Write-Host "  ${GREEN}${BOLD}🎉 Telepítés kész!${RESET}"
    Write-Host ""
    Write-Host "  ${WHITE}Projekt:${RESET}  ${BOLD}$($script:PROJECT_PATH)${RESET}"

    # ── Nyelvi visszajelzés (12.3 / LG2) ──
    # Ez az EGYETLEN hely, ahol a felhasználó szembesül a nyelvi választásával:
    # a projektbe semmilyen nyelvi mező nem kerül (LG17).
    $pl = Get-LangLabel $script:PROMPT_LANG_CHOICE
    $jl = Get-LangLabel $script:PROJECT_LANG_CHOICE
    Write-Host "  ${WHITE}Prompt nyelve:${RESET}  ${BOLD}$pl${RESET} ${GRAY}(amit az ágens olvas)${RESET}"
    Write-Host "  ${WHITE}Projekt nyelve:${RESET} ${BOLD}$jl${RESET} ${GRAY}(amit az ágens ír: spec.md, plan.md, riportok, válaszok)${RESET}"
    Write-Host ""
    Write-Host "  ${YELLOW}⚠${RESET}  ${GRAY}Mindkét nyelv ${BOLD}bedrótozódott${RESET}${GRAY} a telepített promptokba."
    Write-Host "     A projektben nincs nyelvi beállítás, ezért a váltás csak ${BOLD}újratelepítéssel${RESET}${GRAY} lehetséges.${RESET}"

    # ── A ciklusvég üzemmódja ──
    # Ugyanaz a logika, mint a nyelveknél: a projektbe nem kerül `CI agent` mező,
    # tehát a felhasználó utólag sehol nem tudja megnézni, mit választott.
    if ($script:SDD_MODE_CHOICE -eq "centralized") {
        Write-Host ""
        Write-Host "  ${WHITE}Ciklusvég:${RESET} ${BOLD}központosított${RESET} ${GRAY}(a review és a merge a CI/CD-n fut)${RESET}"
        Write-Host "  ${WHITE}CI-ágens:${RESET}  ${BOLD}$($script:CI_AGENT_CHOICE)${RESET} ${GRAY}(bedrótozva a ${BOLD}.ci/${RESET}${GRAY} belépőibe)${RESET}"
        if ($script:CI_AGENT_CHOICE -eq "antigravity") {
            $perm = $script:CI_AGENT_PERMISSIONS_CHOICE
            if ([string]::IsNullOrWhiteSpace($perm)) { $perm = "rules" }
            Write-Host "  ${WHITE}Engedélyek:${RESET} ${BOLD}${perm}${RESET} ${GRAY}(a projekt parancsai: AS_CI_ALLOWED_COMMANDS)${RESET}"
        }
        Write-Host ""
        Write-Host "  ${GRAY}A ${DIM}$($script:PROJECT_PATH)/.ci/${RESET}${GRAY} mappa ${BOLD}keret-tulajdon${RESET}${GRAY} - újratelepítéskor felülíródik,"
        Write-Host "  ezért ne szerkeszd. Ami a tiéd (titkok, runner pool, szervezeti szabály),"
        Write-Host "  az a pipeline-fájlban él, amit a telepítő ${BOLD}soha nem ír felül${RESET}${GRAY}.${RESET}"
    }

    if ($script:PLATFORM_CHOICE -like "antigravity*") {
        $agent_format = "agent.md"
        $agent_label = "Google Antigravity CLI"
        if ($script:PLATFORM_CHOICE -eq "antigravity-legacy") {
            $agent_format = "agent.json"
            $agent_label = "Google Antigravity CLI — régi (deprecated)"
        }
        Write-Host "  ${WHITE}Platform:${RESET} ${BOLD}$agent_label${RESET}"
        Write-Host ""
        Write-Host "  ${GRAY}A telepített struktúra:${RESET}"
        Write-Host "  ${DIM}$($script:PROJECT_PATH)/.agents/"
        Write-Host "  ├── agents/        ${CYAN}(<név>/$agent_format — ágens-definíciók modell-konfigurációval)${RESET}${DIM}"
        Write-Host "  └── skills/        ${CYAN}(fázis-skillek, SKILL.md)${RESET}"
        Write-Host ""
        Write-Separator
        Write-Host ""
        Write-Host "  ${GRAY}Kezdéshez indítsd el az Antigravity CLI-t a projektedben,"
        Write-Host "  és kérd a ${CYAN}as-project-setup${GRAY} skill futtatását.${RESET}"
    } elseif ($script:PLATFORM_CHOICE -eq "claude") {
        Write-Host "  ${WHITE}Platform:${RESET} ${BOLD}Claude Code${RESET}"
        Write-Host ""
        Write-Host "  ${GRAY}A telepített struktúra:${RESET}"
        Write-Host "  ${DIM}$($script:PROJECT_PATH)/.claude/"
        Write-Host "  ├── agents/        ${CYAN}(agent MD fájlok modell-konfigurációval)${RESET}${DIM}"
        Write-Host "  └── skills/        ${CYAN}(fázis-skillek, SKILL.md)${RESET}"
        Write-Host ""
        Write-Separator
        Write-Host ""
        Write-Host "  ${GRAY}Kezdéshez indítsd el a Claude Code-ot a projektedben,"
        Write-Host "  és futtasd a ${CYAN}as-project-setup${GRAY} skillt.${RESET}"
    } elseif ($script:PLATFORM_CHOICE -eq "cursor") {
        Write-Host "  ${WHITE}Platform:${RESET} ${BOLD}Cursor${RESET}"
        Write-Host ""
        Write-Host "  ${GRAY}A telepített struktúra:${RESET}"
        Write-Host "  ${DIM}$($script:PROJECT_PATH)/.cursor/"
        Write-Host "  ├── agents/        ${CYAN}(subagent MD fájlok model + effort + readonly konfigurációval)${RESET}${DIM}"
        Write-Host "  └── skills/        ${CYAN}(fázis-skillek, SKILL.md)${RESET}"
        Write-Host ""
        Write-Host "  ${DIM}${GRAY}Megjegyzés: a subagent ``model`` mezője natívan hat; az ``effort``"
        Write-Host "  látható ajánlás (a Cursor a nem ismert frontmatter-kulcsot kihagyja).${RESET}"
        Write-Host ""
        Write-Separator
        Write-Host ""
        Write-Host "  ${GRAY}Kezdéshez indítsd el a Cursor Agent CLI-t (${CYAN}agent${GRAY}) a projektedben,"
        Write-Host "  és kérd a ${CYAN}as-project-setup${GRAY} skill futtatását.${RESET}"
    } elseif ($script:PLATFORM_CHOICE -eq "codex") {
        Write-Host "  ${WHITE}Platform:${RESET} ${BOLD}Codex CLI${RESET}"
        Write-Host ""
        Write-Host "  ${GRAY}A telepített struktúra:${RESET}"
        Write-Host "  ${DIM}$($script:PROJECT_PATH)/.codex/"
        Write-Host "  ├── agents/        ${CYAN}(subagent TOML fájlok model + reasoning-effort + sandbox konfigurációval)${RESET}${DIM}"
        Write-Host "  └── scripts/       ${CYAN}(helper scriptek)${RESET}${DIM}"
        Write-Host "  $($script:PROJECT_PATH)/.agents/"
        Write-Host "  └── skills/        ${CYAN}(skill SKILL.md fájlok — a Codex innen olvassa a projekt-skilleket)${RESET}"
        Write-Host ""
        Write-Host "  ${DIM}${GRAY}Megjegyzés: a subagent ``model`` és ``model_reasoning_effort`` mezője"
        Write-Host "  natívan hat. A skillek az Antigravity-vel KÖZÖS .agents/skills/ mappát"
        Write-Host "  használják — ugyanabba a projektbe a kettő közül csak az egyik telepíthető.${RESET}"
        Write-Host ""
        Write-Separator
        Write-Host ""
        Write-Host "  ${GRAY}Kezdéshez indítsd el a Codex CLI-t a projektedben,"
        Write-Host "  és kérd a ${CYAN}as-project-setup${GRAY} skill futtatását.${RESET}"
    } else {
        Write-Host "  ${WHITE}Platform:${RESET} ${BOLD}GitHub Copilot (CLI & IDE)${RESET}"
        Write-Host ""
        Write-Host "  ${GRAY}A telepített struktúra:${RESET}"
        Write-Host "  ${DIM}$($script:PROJECT_PATH)/.github/"
        Write-Host "  ├── agents/        ${CYAN}(*.agent.md fájlok modell-konfigurációval)${RESET}${DIM}"
        Write-Host "  └── skills/        ${CYAN}(fázis-skillek, as-<név>/SKILL.md)${RESET}"
        Write-Host ""
        Write-Separator
        Write-Host ""
        Write-Host "  ${GRAY}Kezdéshez a Copilot Chat ablakban vagy a Copilot CLI-ben"
        Write-Host "  hívd meg a ${CYAN}/as-project-setup${GRAY} skillt a kezdéshez!${RESET}"
    }
    Write-Host ""
}

# ── Főprogram ───────────────────────────────────────────────────────────────
# ── Használat (LG20) ────────────────────────────────────────────────────────
function Show-Usage {
    Write-Host @"
AleSpec telepito

Hasznalat:
  .\install.ps1                       interaktiv mod (valtozatlan, ez a default)
  .\install.ps1 [parameterek]         nem interaktiv / reszlegesen elore kitoltott mod

Parameterek:
  -Platform <nev>        claude | codex | antigravity | cursor | copilot
                         | antigravity-legacy (deprecated: agent.json, az agy
                         1.2.11 elotti CLI-knek - csak -Force mellett)
  -PromptLang <nyelv>    hu | en    - az agens INSTRUKCIOINAK nyelve   (default: en)
  -ProjectLang <nyelv>   hu | en    - amit az agens IR a projektbe     (default: hu)
  -Path <utvonal>        a celprojekt konyvtara
  -Force                 a helyben modositott keretfajlokat felulirja (enelkul nem
                         interaktiv modban MEGALL); a projekt sajat, utkozo fajljait
                         ezzel sem irja felul; az eltero Copilot-modellt felulirja, a
                         projekt altal korabban megtartottat nem
  -OnCopilotSettings <overwrite|keep>
                         a .github/copilot/settings.json eltero model / effortLevel
                         kulcsa: overwrite - a keret erteke (a megtartottat is), keep -
                         a projekt erteke marad, tartosan; erosebb a -Force-nal
  -Uninstall             a platform eltavolitasa a fajllista alapjan (a modositott
                         keretfajlok es a projekt fajljai maradnak); a -Platform es a
                         -Path nelkul interaktivan kerdez
  -SddMode <mod>         isolated | centralized                      (default: isolated)
                         `centralized` eseten jon letre a `.ci/` mappa
  -CiAgent <nev>         claude-code | cursor | copilot | antigravity | command
                         KOTELEZO `-SddMode centralized` mellett.
                         Az 'antigravity' az 'agy' CLI ('agy -p', 1.2.11+).
  -CiAgentCommand <s>    a `command` ag parancs-sablonja, `{prompt}` helyorzovel
  -CiAgentPermissions <m> rules | skip   (default: rules; csak '-CiAgent antigravity' mellett)
                         rules: a futtato settings.json-jaba osszefesult szabalylista
                         (a projekt parancsai: AS_CI_ALLOWED_COMMANDS env var);
                         skip: --dangerously-skip-permissions - csak eldobhato,
                         izolalt futtaton, szuk secret-korrel
  -DocsBaseUrl <URL>     a zaro uzenetek dokumentacio-linkjenek alapja
                         (default: https://github.com/berkiadamalerant; kornyezeti
                         valtozoval is: ALESPEC_DOCS_BASE_URL)
  -DocsUrlTemplate <s>   a teljes link-sablon, felulirja a GitHub-alakot:
                         {ref}, {lang}, {page}, {anchor} helyorzokkel
  -Help                  ez a sugo

Megjegyzes:
  Ha EGYETLEN parametert sem adsz meg, a regi interaktiv ut fut valtozatlanul.
  A ket nyelvi beallitas FUGGETLEN, es a telepitett promptokba BEDROTOZODIK -
  utolag csak ujratelepitessel valtoztathato. Ugyanez igaz a CI-agensre: a
  parancsa a `.ci/` belepoibe drotozodik be, nem a `conventions.md`-bol olvassuk.

Pelda:
  .\install.ps1 -Platform claude -PromptLang en -ProjectLang hu -Path C:\projekt
  .\install.ps1 -Uninstall -Platform claude -Path C:\projekt
  .\install.ps1 -Platform claude -Path . -Force -SddMode centralized -CiAgent claude-code
"@
}

# A param() blokk értékeinek átvétele a script-scope állapotba (LG20).
function Initialize-FromParams {
    if ($Help) { Show-Usage; exit 0 }

    if (-not [string]::IsNullOrWhiteSpace($Platform))    { $script:PLATFORM_CHOICE = $Platform;     $script:NON_INTERACTIVE = $true }
    if (-not [string]::IsNullOrWhiteSpace($PromptLang))  { $script:PROMPT_LANG_CHOICE = $PromptLang; $script:NON_INTERACTIVE = $true }
    if (-not [string]::IsNullOrWhiteSpace($ProjectLang)) { $script:PROJECT_LANG_CHOICE = $ProjectLang; $script:NON_INTERACTIVE = $true }
    if ($Force) { $script:FORCE_OVERWRITE = $true; $script:NON_INTERACTIVE = $true }
    if ($OnCopilotSettings) { $script:COPILOT_SETTINGS_CHOICE = $OnCopilotSettings; $script:NON_INTERACTIVE = $true }

    if (-not [string]::IsNullOrWhiteSpace($SddMode))        { $script:SDD_MODE_CHOICE = $SddMode;               $script:NON_INTERACTIVE = $true }
    if (-not [string]::IsNullOrWhiteSpace($CiAgent))        { $script:CI_AGENT_CHOICE = $CiAgent;               $script:NON_INTERACTIVE = $true }
    if (-not [string]::IsNullOrWhiteSpace($CiAgentCommand)) { $script:CI_AGENT_COMMAND_CHOICE = $CiAgentCommand; $script:NON_INTERACTIVE = $true }
    if (-not [string]::IsNullOrWhiteSpace($CiAgentPermissions)) { $script:CI_AGENT_PERMISSIONS_CHOICE = $CiAgentPermissions; $script:NON_INTERACTIVE = $true }

    if (-not [string]::IsNullOrWhiteSpace($Path)) {
        if (-not (Test-Path $Path -PathType Container)) {
            Write-Error "A megadott celprojekt nem letezik: $Path"
            exit 2
        }
        $script:PROJECT_PATH = (Resolve-Path $Path).Path
        $script:NON_INTERACTIVE = $true
    }

    # Nem interaktív módban a hiányzó nyelvi értékek a defaultra esnek (LG7).
    if ($script:NON_INTERACTIVE) {
        if ([string]::IsNullOrWhiteSpace($script:PROMPT_LANG_CHOICE))  { $script:PROMPT_LANG_CHOICE = "en" }
        if ([string]::IsNullOrWhiteSpace($script:PROJECT_LANG_CHOICE)) { $script:PROJECT_LANG_CHOICE = "hu" }
        # A biztonságos irány az alapértelmezés: a hallgatás IZOLÁLT utat
        # jelent, tehát a `.ci/` nem jön létre magától.
        if ([string]::IsNullOrWhiteSpace($script:SDD_MODE_CHOICE))     { $script:SDD_MODE_CHOICE = "isolated" }
    }

    # A hibát ITT kapjuk el, nem éles PR-en.
    if ($script:SDD_MODE_CHOICE -eq "centralized" -and
        [string]::IsNullOrWhiteSpace($script:CI_AGENT_CHOICE) -and $script:NON_INTERACTIVE) {
        Write-Error "A -SddMode centralized mellett a -CiAgent kotelezo (claude-code | cursor | copilot | antigravity | command)."
        exit 2
    }
    if ($script:SDD_MODE_CHOICE -ne "centralized" -and
        -not [string]::IsNullOrWhiteSpace($script:CI_AGENT_CHOICE)) {
        Write-Error "A -CiAgent csak -SddMode centralized mellett ertelmes."
        exit 2
    }
    if (-not [string]::IsNullOrWhiteSpace($script:CI_AGENT_PERMISSIONS_CHOICE) -and
        -not [string]::IsNullOrWhiteSpace($script:CI_AGENT_CHOICE) -and $script:CI_AGENT_CHOICE -ne "antigravity") {
        Write-Error "A -CiAgentPermissions csak -CiAgent antigravity mellett ertelmes."
        exit 2
    }
    if (-not [string]::IsNullOrWhiteSpace($script:CI_AGENT_PERMISSIONS_CHOICE) -and $script:SDD_MODE_CHOICE -ne "centralized") {
        Write-Error "A -CiAgentPermissions csak -SddMode centralized -CiAgent antigravity mellett ertelmes."
        exit 2
    }
    if ($script:CI_AGENT_CHOICE -eq "command" -and
        [string]::IsNullOrWhiteSpace($script:CI_AGENT_COMMAND_CHOICE) -and $script:NON_INTERACTIVE) {
        Write-Error "A -CiAgent command mellett a -CiAgentCommand kotelezo ({prompt} helyorzovel)."
        exit 2
    }
}

function Select-Python {
    $candidates = if ($IsWindows -or $env:OS -eq "Windows_NT") { @("py -3", "python", "python3") } else { @("python3", "python", "py -3") }
    $tooOld = ""
    foreach ($cand in $candidates) {
        $parts = $cand -split " "
        $exe = $parts[0]
        $pre = @()
        if ($parts.Count -gt 1) { $pre = $parts[1..($parts.Count - 1)] }
        if (-not (Get-Command $exe -ErrorAction SilentlyContinue)) { continue }
        $probe = 'import sys; print("%d.%d" % sys.version_info[:2]); sys.exit(0 if sys.version_info >= (3, 9) else 1)'
        $ver = ""
        try { $ver = (& $exe @pre -c $probe 2>$null | Out-String).Trim() } catch { continue }
        if ($LASTEXITCODE -eq 0) {
            $script:PYTHON_EXE = $exe
            $script:PYTHON_PRE = $pre
            $script:PYTHON_CMD = $cand
            return
        }
        if ($ver) { $tooOld = "$cand -> $ver" }
    }
    if ($tooOld) {
        Write-Error "A Python túl régi ($tooOld) — a keret legalább Python 3.9-et kér."
    } else {
        Write-Error "A Python nem található a rendszeren!"
    }
    Write-Host "  ${GRAY}Kérlek telepítsd a Python-t (legalább 3.9) a folytatáshoz! A próbált parancsok: $($candidates -join ', ')${RESET}"
    exit 1
}

function Main {
    Initialize-FromParams
    if (-not $Uninstall) { Test-LegacyAntigravityParam }

    # Python kiválasztása — FUTTATVA, a verzióval együtt (legalább 3.9). A puszta meglét nem
    # elég: Windowson a `python3` gyakran a Microsoft Store stubja. A választott parancsot a
    # telepítő a telepített fába is beírja (a scriptek hívás-előtagja).
    Select-Python

    if ($Uninstall) {
        Show-Logo
        if ([string]::IsNullOrWhiteSpace($script:PROJECT_PATH)) { Ask-ProjectPath }
        if ([string]::IsNullOrWhiteSpace($script:PLATFORM_CHOICE)) { Ask-AgentPlatform }
        Invoke-Uninstall
        return
    }

    Show-Logo
    Show-Welcome
    if ([string]::IsNullOrWhiteSpace($script:PROJECT_PATH)) { Ask-ProjectPath }
    if ([string]::IsNullOrWhiteSpace($script:PLATFORM_CHOICE)) { Ask-AgentPlatform }
    Ask-Languages
    Ask-SddMode
    Build-HelperCiArgs
    Install-Platforms
    # A célmappa megjegyzése a következő futtatáshoz (lásd `history` fájl) — csak az
    # interaktívan megadott célmappáé: a `-Path`-os hívás (tesztek, scriptek, CI) nem írja
    # felül a felhasználó alapértelmezését.
    if ($script:PATH_ASKED -and -not [string]::IsNullOrWhiteSpace($script:PROJECT_PATH)) {
        Save-History -Path $script:PROJECT_PATH -Platform $script:PLATFORM_CHOICE
    }
    Show-Summary
}

Main
