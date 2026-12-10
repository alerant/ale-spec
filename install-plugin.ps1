# -----------------------------------------------------------------------------
# AleSpec plugin installer (Windows PowerShell)
# A keret gyari pluginjainak kodjat (`prompts/plugins/<nev>/`) telepiti egy mar telepitett
# projektbe (`.alespec-plugins/src/<nev>/`, minden agense kozosen), vagy eltavolitja.
# Csak kodot: a peldanyt a projektben a `.\alespec.ps1 plugin setup <kod>` hozza letre. A logika az
# `install-helper.py --plugin` alatt el (az `install-plugin.sh` ugyanazt hivja); ez a fajl a
# felulet. A kiiras angol. Windows PowerShell 5.1-kompatibilis.
# -----------------------------------------------------------------------------
[CmdletBinding()]
param(
    # A telepitendo pluginok nevei (nem interaktiv mod).
    [Parameter(Position = 0, ValueFromRemainingArguments = $true)]
    [string[]]$Names = @(),

    # A celprojekt; nelkule a `history` fajl mappaja (interaktiv modban rakerdez).
    [string]$Path = "",

    # Nem interaktiv lista, utana kilep.
    [switch]$List,

    # Egy plugin kodjanak eltavolitasa (a peldanyok maradnak).
    [string[]]$Uninstall = @(),

    # Nincs ilyen forras: csak azert all itt, hogy a sajat hibauzenetevel alljon meg.
    [string]$From = "",

    [Alias('h')]
    [switch]$Help
)

$ESC = [char]27
if ($env:NO_COLOR) {
    $RESET = ""; $BOLD = ""; $RED = ""; $GREEN = ""; $YELLOW = ""; $CYAN = ""; $MAGENTA = ""; $GRAY = ""; $BLUE = ""
} else {
    $RESET = "$ESC[0m"; $BOLD = "$ESC[1m"
    $RED = "$ESC[38;5;196m"; $GREEN = "$ESC[38;5;82m"; $YELLOW = "$ESC[38;5;220m"; $CYAN = "$ESC[38;5;45m"
    $MAGENTA = "$ESC[38;5;213m"; $GRAY = "$ESC[38;5;245m"; $BLUE = "$ESC[38;5;75m"
}

function Write-Info { param([string]$msg) Write-Host "  ${CYAN}ℹ${RESET}  $msg" }
function Write-Warn { param([string]$msg) Write-Host "  ${YELLOW}⚠${RESET}  $msg" }
function Write-Err { param([string]$msg) Write-Host "  ${RED}✖${RESET}  $msg" }
function Write-Step { param([string]$msg) Write-Host "`n  ${BLUE}▸${RESET} ${BOLD}$msg${RESET}" }

# ── Logo (the same as in install.ps1) ───────────────────────────────────────
$DIM = if ($env:NO_COLOR) { "" } else { "$ESC[2m" }
function Get-LogoLines {
    @("", "${BOLD}${CYAN}") + @(
    "    ╔══════════════════════════════════════════════════════════════╗",
    "    ║                                                              ║",
    "    ║    █████╗ ██╗     ███████╗███████╗██████╗ ███████╗ ██████╗   ║",
    "    ║   ██╔══██╗██║     ██╔════╝██╔════╝██╔══██╗██╔════╝██╔════╝   ║",
    "    ║   ███████║██║     █████╗  ███████╗██████╔╝█████╗  ██║        ║",
    "    ║   ██╔══██║██║     ██╔══╝  ╚════██║██╔═══╝ ██╔══╝  ██║        ║",
    "    ║   ██║  ██║███████╗███████╗███████║██║     ███████╗╚██████╗   ║",
    "    ║   ╚═╝  ╚═╝╚══════╝╚══════╝╚══════╝╚═╝     ╚══════╝ ╚═════╝   ║",
    "    ║                                                              ║",
    "    ╚══════════════════════════════════════════════════════════════╝"
    ) + @("${RESET}", "  ${DIM}Spec-Driven Development Framework${RESET}", "  ${DIM}${GRAY}Plugin installer${RESET}", "")
}
function Show-Logo { Get-LogoLines | ForEach-Object { Write-Host $_ } }

$SCRIPT_DIR = $PSScriptRoot
if ([string]::IsNullOrEmpty($SCRIPT_DIR)) { $SCRIPT_DIR = (Get-Location).Path }
# A `history` fajl kozos az `install.sh` / `install.ps1`-gyel: a gepen telepitett projektek listaja.
$HISTORY_FILE = Join-Path $SCRIPT_DIR "history"
$HELPER = Join-Path (Join-Path (Join-Path $SCRIPT_DIR "prompts") "scripts") "install-helper.py"

function Show-Help {
    @"
AleSpec plugin installer - installs the CODE of a factory plugin of this repository
(prompts/plugins/<name>/) into a project (.alespec-plugins/src/<name>/, shared by every agent). It never creates
an instance: instances are created, configured and switched on/off in the project with
.\alespec.ps1 plugin (setup <code>, update, enable, disable, unset).

Usage:
  .\install-plugin.ps1 [-Path <dir>]                interactive mode
  .\install-plugin.ps1 -List [-Path <dir>]          list the factory plugins and their status
  .\install-plugin.ps1 <name>... [-Path <dir>]      install (or update) plugins, non-interactive
  .\install-plugin.ps1 -Uninstall <name> [-Path <dir>]
                                                    remove the code of a plugin; the instances
                                                    built on it stay (they belong to the project)

Modes:
  interactive   Asks for the target folder (the last one used by install.ps1 or by this
                script is offered: Enter accepts it), lists every factory plugin with its
                status in two tick columns: Install (green) for the not yet installed ones,
                Update (yellow) for an installed one with a newer version ("<new> available")
                or with code changed under the same version number ("changed in the
                source"); an up-to-date one has no box: in a terminal the
                arrow keys (or j/k) move and Space toggles [x]; with redirected input a
                number toggles it; a = all (install and update), Enter = continue, q = quit. After a confirmation the code goes into
                the project (.alespec-plugins/src/, shared by every agent).
  -List         Prints the list (number, name, type, version, description, status:
                "installed (1.0.0)", "installed (1.0.0, 1.1.0 available)", or per platform
                "installed: claude, codex (1.0.0)") and exits.

Parameters:
  -Path <dir>         The target project (it must already have the framework: run
                      install.ps1 first). Without it the last folder from the history file.
  -List               Non-interactive list, then exit.
  -Uninstall <name>   Remove the code of a plugin (several: -Uninstall a,b).
  -Help, -h           This help.

Plugins come only from this repository; there is no other source (no -From).
The framework installer (install.ps1) installs sonar-local, mcp and agent by default.

Examples:
  .\install-plugin.ps1 -List -Path C:\work\my-app
  .\install-plugin.ps1 semgrep webhook -Path C:\work\my-app
  .\install-plugin.ps1 -Uninstall sonar-local -Path C:\work\my-app

Next step after an install, in the project's root: .\alespec.ps1 plugin setup <code> (creating an instance).
"@ | Write-Host
}

# A gep telepitesi listaja (`history`): a legutobbit kinalja fel, a valasztott mappat legutobbikent
# visszairja - az `install-helper.py --history` alparancsain at (kozos az install.sh / install.ps1-gyel).
function Get-LastProjectPath {
    $env:PYTHONIOENCODING = "utf-8"
    $out = @(& $script:PYTHON_EXE @script:PYTHON_PRE $HELPER --history last $HISTORY_FILE 2>$null)
    if ($out.Count -eq 0) { return "" }
    return "$($out[-1])"
}

function Save-History {
    param([string]$Target)
    $env:PYTHONIOENCODING = "utf-8"
    & $script:PYTHON_EXE @script:PYTHON_PRE $HELPER --history add $HISTORY_FILE $Target | ForEach-Object { Write-Host $_ }
    if ($LASTEXITCODE -ne 0) { Write-Warn "Could not save the installation history ($HISTORY_FILE)." }
}

function Select-Python {
    $candidates = if ($IsWindows -or $env:OS -eq "Windows_NT") { @("py -3", "python", "python3") } else { @("python3", "python", "py -3") }
    foreach ($cand in $candidates) {
        $parts = $cand -split " "
        $exe = $parts[0]
        $pre = @()
        if ($parts.Count -gt 1) { $pre = $parts[1..($parts.Count - 1)] }
        if (-not (Get-Command $exe -ErrorAction SilentlyContinue)) { continue }
        $probe = 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)'
        try { & $exe @pre -c $probe 2>$null | Out-Null } catch { continue }
        if ($LASTEXITCODE -eq 0) {
            $script:PYTHON_EXE = $exe
            $script:PYTHON_PRE = $pre
            return
        }
    }
    Write-Err "Python was not found on the system! The framework needs at least Python 3.9."
    exit 1
}

# A Python-mag hivasa; a kimenete atfolyik, a kilepo kod a visszateresi ertek.
function Invoke-Helper {
    param([string[]]$HelperArgs)
    $env:PYTHONIOENCODING = "utf-8"
    & $script:PYTHON_EXE @script:PYTHON_PRE $HELPER --plugin @HelperArgs | ForEach-Object { Write-Host $_ }
    return $LASTEXITCODE
}

function Get-HelperLines {
    param([string[]]$HelperArgs)
    $env:PYTHONIOENCODING = "utf-8"
    $out = @(& $script:PYTHON_EXE @script:PYTHON_PRE $HELPER --plugin @HelperArgs)
    $script:HELPER_RC = $LASTEXITCODE
    return $out
}

function Resolve-Target {
    if ([string]::IsNullOrWhiteSpace($script:PROJECT_PATH)) {
        $script:PROJECT_PATH = Get-LastProjectPath
        if ([string]::IsNullOrWhiteSpace($script:PROJECT_PATH)) {
            Write-Err "No target folder: give -Path <dir> (there is no earlier installation in the history file)."
            exit 2
        }
        Write-Info "Target folder from the history file: $($script:PROJECT_PATH)"
    }
    $p = $script:PROJECT_PATH
    if ($p.Length -gt 1 -and ($p.EndsWith("\") -or $p.EndsWith("/"))) { $p = $p.Substring(0, $p.Length - 1) }
    $script:PROJECT_PATH = $p
}

# Az 1. lepes terminalon: a `history` projektjei listaban (a kozos `install-helper.py --history` rajzolja,
# `--mode project`): csak a projektmappak, agens-sorok nelkul - a plugin kodja es peldanyai a projekt minden
# agensenek kozosek. Enter: a projekt lesz a celmappa;
# az utolso sor: a mappa kezzel (a szoveges kerdes); q: kilepes. Visszaad: az utvonal, vagy "" (kezzel).
function Get-HistoryLines([string[]]$HelperArgs) {
    return @(& $script:PYTHON_EXE @script:PYTHON_PRE $HELPER --history @HelperArgs 2>$null)
}

function Select-ProjectTree {
    $rows = Get-HistoryLines @("rows", $HISTORY_FILE, $SCRIPT_DIR, "--mode", "project")
    $total = 0
    foreach ($r in $rows) { if ("$r" -match '^ROWS n=(\d+)') { $total = [int]$Matches[1] } }
    # csak a "nincs a listan" sor (nincs elo projekt) -> nincs mit valasztani, marad a szoveges kerdes
    if ($total -le 1) { return "" }
    $cursor = 1; $msg = ""; $e = [char]27
    [Console]::Write("$e[?25l$e[H$e[2J")
    try {
        while ($true) {
            $lines = @(Get-LogoLines)
            $lines += @("", "  ${BLUE}▸${RESET} ${BOLD}Step 1: Project folder${RESET}", "",
                       "  ${GRAY}Choose the project the plugin goes into (its code is shared by all its agents), or the last row to enter the folder.${RESET}", "")
            $lines += Get-HistoryLines @("draw", $HISTORY_FILE, $SCRIPT_DIR, "--mode", "project", "--cursor", "$cursor")
            $lines += ""
            $lines += "  ${GRAY}${BOLD}Up/Down${RESET}${GRAY} move, ${BOLD}Enter${RESET}${GRAY} = choose, ${BOLD}q${RESET}${GRAY} = quit.${RESET}"
            if ($msg) { $lines += "  ${YELLOW}⚠${RESET}  $msg" } else { $lines += "" }
            # ha a kep (a logoval) magasabb a terminalnal, a regi fole iras szetcsuszna: akkor teljes torles
            if ($lines.Count -ge [Console]::WindowHeight) {
                [Console]::Write("$e[H$e[2J$e[3J" + ($lines -join "`n"))
            } else {
                [Console]::Write("$e[H" + (($lines | ForEach-Object { "$_$e[K" }) -join "`n") + "$e[J")
            }
            $msg = ""
            $k = [Console]::ReadKey($true)
            if ($k.Key -eq [ConsoleKey]::UpArrow -or $k.KeyChar -eq 'k') {
                if ($cursor -gt 1) { $cursor-- } else { $cursor = $total }
                continue
            }
            if ($k.Key -eq [ConsoleKey]::DownArrow -or $k.KeyChar -eq 'j') {
                if ($cursor -lt $total) { $cursor++ } else { $cursor = 1 }
                continue
            }
            if ($k.KeyChar -eq 'q' -or $k.KeyChar -eq 'Q') {
                [Console]::Write("$e[?25h$e[H$e[2J"); Write-Info "Cancelled."; exit 0
            }
            if ($k.Key -eq [ConsoleKey]::Enter) {
                $pick = @(Get-HistoryLines @("pick", $HISTORY_FILE, $SCRIPT_DIR, "--mode", "project", "--row", "$cursor") | Where-Object { "$_" -like "PICK *" }) | Select-Object -Last 1
                if ("$pick" -eq "PICK none") { $msg = "Choose a project row, or the last row."; continue }
                $path = ("$pick" -replace '^PICK path=', '') -split "`t" | Select-Object -First 1
                return "$path"
            }
        }
    } finally {
        [Console]::Write("$e[?25h$e[H$e[2J")
    }
}

# A mappa bekérése terminálon, Esc-kel: a `Read-Host` az Esc-et nem adja vissza, ezért a sort itt
# állítjuk össze billentyűnként — betű, Backspace, Tab (mappa-kiegészítés; a második Tab kiírja a
# lehetőségeket), Enter. Visszaad: a beírt sor, vagy `$null` az Esc-re (vissza az előző képernyőre).
function Read-PathLine([string]$Prompt) {
    $e = [char]27
    $sep = [System.IO.Path]::DirectorySeparatorChar
    $cmp = [StringComparison]::Ordinal
    if ($PSVersionTable.PSEdition -eq "Desktop" -or $IsWindows) { $cmp = [StringComparison]::OrdinalIgnoreCase }
    Write-Host -NoNewline $Prompt
    $buf = ""; $tabs = 0
    while ($true) {
        $k = [Console]::ReadKey($true)
        if ($k.Key -ne [ConsoleKey]::Tab) { $tabs = 0 }
        if ($k.Key -eq [ConsoleKey]::Escape) { Write-Host ""; return $null }
        if ($k.Key -eq [ConsoleKey]::Enter) { Write-Host ""; return $buf }
        if ($k.Key -eq [ConsoleKey]::Backspace) {
            if ($buf.Length -gt 0) { $buf = $buf.Substring(0, $buf.Length - 1); Write-Host -NoNewline "`b `b" }
            continue
        }
        if ($k.Key -eq [ConsoleKey]::Tab) {
            $tabs++
            $cut = [Math]::Max($buf.LastIndexOf('/'), $buf.LastIndexOf('\'))
            $parent = ""; $leaf = $buf
            if ($cut -ge 0) { $parent = $buf.Substring(0, $cut + 1); $leaf = $buf.Substring($cut + 1) }
            $base = $parent
            if ($base -like "~*") { $base = $HOME + $base.Substring(1) }
            if ([string]::IsNullOrEmpty($base)) { $base = "." }
            $names = @(Get-ChildItem -LiteralPath $base -Directory -Force -ErrorAction SilentlyContinue |
                       Where-Object { $_.Name.StartsWith($leaf, $cmp) } | ForEach-Object { $_.Name } | Sort-Object)
            if ($names.Count -eq 0) { continue }
            if ($names.Count -eq 1) {
                $common = $names[0] + $sep
            } else {
                $common = $names[0]
                foreach ($n in $names) {
                    while (-not $n.StartsWith($common, $cmp)) { $common = $common.Substring(0, $common.Length - 1) }
                }
            }
            if ($common.Length -gt $leaf.Length) {
                $buf = $parent + $common; $tabs = 0
            } elseif ($tabs -ge 2) {
                Write-Host ""
                $names | Select-Object -First 40 | ForEach-Object { Write-Host "    $_$sep" }
                if ($names.Count -gt 40) { Write-Host "    ... ($($names.Count))" }
                $tabs = 0
            }
            Write-Host -NoNewline "`r$e[K$Prompt$buf"
            continue
        }
        $c = $k.KeyChar
        if ($c -ne [char]0 -and -not [char]::IsControl($c)) { $buf += $c; Write-Host -NoNewline $c }
    }
}

# Az 1. lepes: terminalon a fa; a "nincs a listan" sor utan a kezi megadas, ahonnan az Esc visszavisz a fara.
function Ask-ProjectPath {
    while ($true) {
        $fromTree = $false
        if (-not [Console]::IsInputRedirected -and -not [Console]::IsOutputRedirected) {
            $rows = Get-HistoryLines @("rows", $HISTORY_FILE, $SCRIPT_DIR, "--mode", "project")
            $picked = Select-ProjectTree
            foreach ($r in $rows) { if ("$r" -match '^ROWS n=(\d+)' -and [int]$Matches[1] -gt 1) { $fromTree = $true } }
            if (-not [string]::IsNullOrWhiteSpace($picked)) {
                Show-Logo
                $script:PROJECT_PATH = $picked
                Write-Step "Step 1: Project folder"
                Write-Host "  ${GRAY}Project folder: ${BOLD}${picked}${RESET}"
                return
            }
            if ($fromTree) { Show-Logo }
        }
        if (Ask-ProjectPathText $fromTree) { return }
    }
}

# A kezi megadas; a farol jove az Esc visszalep ($false a visszateres).
function Ask-ProjectPathText([bool]$fromTree) {
    Write-Step "Step 1: Project folder"
    $last = Get-LastProjectPath
    if (-not [string]::IsNullOrWhiteSpace($last)) {
        if (Test-Path $last -PathType Container) {
            Write-Host "  ${GRAY}Last installation location: ${BOLD}${last}${RESET}"
            Write-Host "  ${GRAY}Press ${BOLD}Enter${RESET}${GRAY} to accept it, or enter another one.${RESET}"
        } else {
            Write-Host "  ${GRAY}The last installation location no longer exists (${last}) - enter a new one.${RESET}"
            $last = ""
        }
    }
    if ($fromTree) { Write-Host "  ${GRAY}${BOLD}Esc${RESET}${GRAY} = back to the list.${RESET}" }
    while ($true) {
        if ($fromTree) {
            $answer = Read-PathLine "  ${MAGENTA}❯${RESET} Project folder: "
            if ($null -eq $answer) { return $false }
        } else {
            Write-Host -NoNewline "  ${MAGENTA}❯${RESET} Project folder: "
            $answer = Read-Host
            if ($null -eq $answer) { Write-Host ""; Write-Err "No input - cancelled."; exit 1 }
        }
        if ([string]::IsNullOrWhiteSpace($answer) -and -not [string]::IsNullOrWhiteSpace($last)) { $answer = $last }
        if ($answer -like "~*") { $answer = $HOME + $answer.Substring(1) }
        if ($answer.Length -gt 1 -and ($answer.EndsWith("\") -or $answer.EndsWith("/"))) { $answer = $answer.Substring(0, $answer.Length - 1) }
        if ([string]::IsNullOrWhiteSpace($answer)) { Write-Warn "Please enter a path."; continue }
        if (-not (Test-Path $answer -PathType Container)) { Write-Warn "The folder does not exist: $answer"; continue }
        $script:PROJECT_PATH = (Resolve-Path $answer).Path
        return $true
    }
}

function Invoke-Interactive {
    $asked = $false
    if ([string]::IsNullOrWhiteSpace($script:PROJECT_PATH)) {
        Ask-ProjectPath
        $asked = $true
    } else {
        Resolve-Target
    }
    # a lista: a telepitett keret nelkuli mappan itt all meg (exit 3)
    $rows = Get-HelperLines @("names", $SCRIPT_DIR, $script:PROJECT_PATH)
    if ($script:HELPER_RC -ne 0) {
        Invoke-Helper @("list", $SCRIPT_DIR, $script:PROJECT_PATH) | Out-Null
        exit $script:HELPER_RC
    }
    $names = @(); $selectable = @()
    foreach ($row in $rows) {
        $f = $row -split "`t"
        if ($f.Count -lt 3) { continue }
        $names += $f[1]; $selectable += ($f[2] -eq "1")
    }
    $picked = New-Object System.Collections.ArrayList
    # Terminalon nyilas kijelolo (fel/le vagy j/k, szokoz = pipa, a = mind, Enter = tovabb, q = kilep);
    # atiranyitott bemenetnel (szkript, teszt) a szamos mod.
    if (-not [Console]::IsInputRedirected -and -not [Console]::IsOutputRedirected) {
        $cursor = 1; $msg = ""; $total = $names.Count
        # villogas nelkul: a kep elobb egy tombbe all ossze (a seged hivasa alatt a regi kep
        # latszik), utana egy kiirassal a regi fole - a sorok vegen ESC[K, a maradek ESC[J;
        # a terminal kurzora a kijeloles alatt rejtve
        $e = [char]27
        [Console]::Write("$e[?25l$e[H$e[2J")
        try {
        while ($true) {
            $lines = @()
            # the logo stays on the picker's screen when the terminal is tall enough (else it would scroll)
            if ([Console]::WindowHeight -ge $total + 30) { $lines += Get-LogoLines }
            $lines += @("", "  ${BLUE}▸${RESET} ${BOLD}Step 2: Plugins${RESET}", "")
            $lines += Get-HelperLines @("list", $SCRIPT_DIR, $script:PROJECT_PATH, "--marked=$($picked -join ',')", "--cursor", "$cursor")
            $lines += ""
            $lines += "  ${GRAY}${BOLD}Up/Down${RESET}${GRAY} move, ${BOLD}Space${RESET}${GRAY} tick or untick (${GREEN}Install${RESET}${GRAY}: not installed yet, ${YELLOW}Update${RESET}${GRAY}: a newer one), ${BOLD}a${RESET}${GRAY} = all,"
            $lines += "  ${BOLD}Enter${RESET}${GRAY} = continue, ${BOLD}q${RESET}${GRAY} = quit.${RESET}"
            if ($msg) { $lines += "  ${YELLOW}⚠${RESET}  $msg" } else { $lines += "" }
            [Console]::Write("$e[H" + (($lines | ForEach-Object { "$_$e[K" }) -join "`n") + "$e[J")
            $msg = ""
            $k = [Console]::ReadKey($true)
            if ($k.Key -eq [ConsoleKey]::Enter) { break }
            if ($k.Key -eq [ConsoleKey]::UpArrow -or $k.KeyChar -eq 'k') {
                if ($cursor -gt 1) { $cursor-- } else { $cursor = $total }
                continue
            }
            if ($k.Key -eq [ConsoleKey]::DownArrow -or $k.KeyChar -eq 'j') {
                if ($cursor -lt $total) { $cursor++ } else { $cursor = 1 }
                continue
            }
            if ($k.Key -eq [ConsoleKey]::Spacebar) {
                $name = $names[$cursor - 1]
                if (-not $selectable[$cursor - 1]) { $msg = "$name is up to date - nothing to install or update."; continue }
                if ($picked.Contains($name)) { $picked.Remove($name) } else { [void]$picked.Add($name) }
                continue
            }
            if ($k.KeyChar -eq 'a' -or $k.KeyChar -eq 'A') {
                $picked.Clear()
                for ($i = 0; $i -lt $total; $i++) { if ($selectable[$i]) { [void]$picked.Add($names[$i]) } }
                continue
            }
            if ($k.KeyChar -eq 'q' -or $k.KeyChar -eq 'Q') { Write-Host ""; Write-Info "Cancelled - nothing was installed."; exit 0 }
        }
        } finally {
            [Console]::Write("$e[?25h")
        }
        Write-Host ""
    } else {
    Write-Step "Step 2: Plugins"
    while ($true) {
        Write-Host ""
        Invoke-Helper @("list", $SCRIPT_DIR, $script:PROJECT_PATH, "--marked=$($picked -join ',')") | Out-Null
        Write-Host ""
        Write-Host "  ${GRAY}Type a number to tick or untick a plugin (${GREEN}Install${RESET}${GRAY}: not installed yet, ${YELLOW}Update${RESET}${GRAY}: a newer one), ${BOLD}a${RESET}${GRAY} = all,"
        Write-Host "  ${BOLD}Enter${RESET}${GRAY} = continue, ${BOLD}q${RESET}${GRAY} = quit.${RESET}"
        Write-Host -NoNewline "  ${MAGENTA}❯${RESET} Choice: "
        $answer = Read-Host
        if ($null -eq $answer) { Write-Host ""; Write-Err "No input - cancelled."; exit 1 }
        $answer = $answer.Trim().ToLower()
        if ($answer -eq "") { break }
        if ($answer -eq "q") { Write-Info "Cancelled - nothing was installed."; exit 0 }
        if ($answer -eq "a") {
            $picked.Clear()
            for ($i = 0; $i -lt $names.Count; $i++) { if ($selectable[$i]) { [void]$picked.Add($names[$i]) } }
            continue
        }
        $n = 0
        if ([int]::TryParse($answer, [ref]$n) -and $n -ge 1 -and $n -le $names.Count) {
            $name = $names[$n - 1]
            if (-not $selectable[$n - 1]) { Write-Warn "$name is up to date - nothing to install or update."; continue }
            if ($picked.Contains($name)) { $picked.Remove($name) } else { [void]$picked.Add($name) }
            continue
        }
        Write-Warn "Unknown choice: $answer (a number, a, Enter or q)"
    }
    }
    if ($picked.Count -eq 0) {
        Write-Info "Nothing selected - nothing was installed."
        if ($asked) { Save-History -Target $script:PROJECT_PATH }
        exit 0
    }
    Write-Step "Step 3: Confirmation"
    Write-Host "  Install (code only): ${BOLD}$($picked -join ' ')${RESET}"
    Write-Host "  Into: $($script:PROJECT_PATH) (.alespec-plugins/src/, shared by every agent)"
    Write-Host -NoNewline "  ${MAGENTA}❯${RESET} Continue? [Y/n]: "
    $answer = Read-Host
    if ($null -eq $answer) { $answer = "n" }
    $answer = $answer.Trim().ToLower()
    if ($answer -ne "" -and $answer -ne "y" -and $answer -ne "yes") { Write-Info "Cancelled - nothing was installed."; exit 0 }
    Write-Step "Installing"
    $rc = Invoke-Helper (@("install", $SCRIPT_DIR, $script:PROJECT_PATH) + @($picked))
    # a celmappa megjegyzese - csak az interaktivan megadotte (a -Path nem irja a history-t)
    if ($asked) { Save-History -Target $script:PROJECT_PATH }
    exit $rc
}

function Main {
    if ($Help) { Show-Help; exit 0 }
    if ($PSBoundParameters.ContainsKey('From') -or $script:FROM_GIVEN) {
        Write-Err "There is no --from: plugins are installed only from the factory plugins of this repository (prompts/plugins/)."
        exit 2
    }
    foreach ($n in $Names) {
        if ($n -like "-*") {
            Write-Err "Unknown option: $n (see --help)"
            exit 2
        }
    }
    $modes = 0
    if ($Names.Count -gt 0) { $modes++ }
    if ($Uninstall.Count -gt 0) { $modes++ }
    if ($List) { $modes++ }
    if ($modes -gt 1) {
        Write-Err "Give either plugin names to install, --uninstall or --list, not several of them."
        exit 2
    }
    $script:PROJECT_PATH = $Path
    Select-Python
    Show-Logo
    if ($modes -eq 0) { Invoke-Interactive }
    Resolve-Target
    if ($List) {
        $rc = Invoke-Helper @("list", $SCRIPT_DIR, $script:PROJECT_PATH)
    } elseif ($Uninstall.Count -gt 0) {
        $rc = Invoke-Helper (@("uninstall", $SCRIPT_DIR, $script:PROJECT_PATH) + @($Uninstall))
    } else {
        $rc = Invoke-Helper (@("install", $SCRIPT_DIR, $script:PROJECT_PATH) + @($Names))
    }
    exit $rc
}

$script:FROM_GIVEN = $PSBoundParameters.ContainsKey('From')
# A Python-mag UTF-8-at ir (PYTHONIOENCODING); a Windows PowerShell 5.1 a beolvasott kimenetet a konzol
# kodlapjaval fejtene vissza (a keret es a pipa karakterei zagyvak lennenek): a futas idejere UTF-8, utana vissza.
$script:OLD_OUT_ENCODING = $null
try { $script:OLD_OUT_ENCODING = [Console]::OutputEncoding; [Console]::OutputEncoding = New-Object System.Text.UTF8Encoding $false } catch { }
try {
    Main
} finally {
    if ($null -ne $script:OLD_OUT_ENCODING) { try { [Console]::OutputEncoding = $script:OLD_OUT_ENCODING } catch { } }
}
