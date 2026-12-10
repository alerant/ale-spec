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

    # Amit az ágens ÍR a projektbe és neked (default: en) — LG7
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
    # A `none` a szabály alapú zárás: a keret nem fut a CI-ben, a `.ci/`-ben csak README.
    [ValidateSet("claude-code", "cursor", "copilot", "antigravity", "command", "none")]
    [string]$CiAgent = "",

    # A `command` ág parancs-sablonja, `{prompt}` helyőrzővel.
    [string]$CiAgentCommand = "",

    # Az `antigravity` ág engedély-módja (csak `-CiAgent antigravity` mellett):
    # `rules` = a futtató settings.json-jába összefésült szabálylista (az alap),
    # `skip` = --dangerously-skip-permissions (csak eldobható, izolált futtatón).
    [ValidateSet("rules", "skip")]
    [string]$CiAgentPermissions = "",

    # A git-szolgáltató (a PR / MR, a pipa és a PR-komment helye). Az `azure` is a halmazban
    # áll, hogy a saját üzenetével (és `exit 2`-vel) álljon meg, ne a paraméter-kötés hibájával.
    [ValidateSet("github", "gitlab", "bitbucket-cloud", "bitbucket-server", "local", "azure")]
    [string]$GitProvider = "",

    # A záró üzenetek dokumentáció-linkjének alapja (üresen: az install-helper.py
    # alapértéke, vagy az ALESPEC_DOCS_BASE_URL környezeti változó).
    [string]$DocsBaseUrl = "",

    # A teljes link-sablon ({ref}, {lang}, {page}, {anchor}) — felülírja a GitHub-alakot.
    [string]$DocsUrlTemplate = "",

    # Gyakorló mód: a 02–05, a quick-flow, a 07-validate és a validate-quick-flow rövid változata
    # települ. Csak izolált módban; nem öröklődik.
    [switch]$TrainingMode,

    # A `.\alespec.ps1` nem interaktív hívásainak ágense (a plugin-beállítás modellhívásai),
    # fejlesztőnként: `.alespec-env/agent.local.env` (nem követett).
    [ValidateSet("claude", "antigravity", "codex", "copilot", "cursor")]
    [string]$DefaultAgent = "",

    # A gépen lévő minden ale-spec telepítés frissítése (a klón `history` listája), mindegyik a
    # saját beállításaival, kérdés nélkül; `-Path`-szal csak az a projekt. Csak `-Path` mehet mellé.
    [switch]$UpdateAll,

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

# ── A gépen lévő telepítések listája (`history` fájl) ─────────────────────────
# A repo gyökerében lévő `history` fájl a gépen telepített projektek útvonalait tartja (az utolsó
# jelölve); az ágenseket, a verziójukat és a beállításaikat a telepítő induláskor a projektek
# `alespec-install.json`-jaiból olvassa ki. A fájl GÉPFÜGGŐ — a `.gitignore` kizárja. Olvasása és
# írása az `install-helper.py --history` alparancsain át (közös az `install.sh`-val);
# `ALESPEC_NO_HISTORY=1` mellett a lista se nem olvasódik, se nem íródik (a tesztek).

function Get-LastProjectPath {
    $out = @(Invoke-History @("last"))
    if ($out.Count -eq 0) { return "" }
    return "$($out[-1])"
}

function Save-History {
    param([string]$Path)
    Invoke-History @("add", $Path) | ForEach-Object { Write-Host $_ }
    if ($script:HISTORY_RC -ne 0) { Write-Warn "Could not save the installation history ($HISTORY_FILE)." }
}

# A prompt-forrásmappákat NEM itt oldjuk fel: a nyelvenkénti fát
# (`prompts/skills-<lang>` stb.) az install-helper.py `_lang_subdir()`-je
# választja ki. Korábban itt három változó állt, de egyik sem volt használatban.
# Globális állapot változók
$PROJECT_PATH = ""
$PATH_NO_DEFAULT = $false  # $true: a célmappa-kérdés nem kínálja fel a legutóbbit (a 3-as pont utolsó sora)
$HISTORY_RC = 0
$TREE_RESULT = ""     # start · pick · back · quit
$TREE_MARKED = ""
# A 3-as pontban kiválasztott ágens beállításai: a kérdések alapértékei (üres = a megszokott alapérték).
$DEFAULT_PROMPT_LANG = ""
$DEFAULT_PROJECT_LANG = ""
$DEFAULT_SDD_MODE = ""
$DEFAULT_CI_AGENT = ""
$DEFAULT_CI_AGENT_COMMAND = ""
$KEEP_INHERITED_PROVIDER = $false  # $true: a git-szolgáltató kérdésében az Enter az ágens mostani értékét tartja meg
$PLATFORM_CHOICE = "" # "antigravity" · "antigravity-legacy" · "claude" · "cursor" · "copilot" · "codex"
$INSTALL_STATUS = ""  # "done", ha a telepítés lefutott
$PYTHON_CMD = ""
$PYTHON_EXE = ""
$PYTHON_PRE = @()

# ── Nyelvi választás (LG1/LG7) ──────────────────────────────────────────────
# KÉT FÜGGETLEN tengely, mindkettő `hu` | `en`:
#   PROMPT_LANG_CHOICE  — milyen nyelvű INSTRUKCIÓT kap az ágens (default: en)
#   PROJECT_LANG_CHOICE — milyen nyelven ÍR a projektbe és a felhasználónak (default: en)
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

# ── A git-szolgáltató ─────────────────────────────────────────────────────────
# BUILD-TIME dől el, mint az `SDD mode`: a nyilvántartásba (`git_provider`) és a `.ci/`
# belépőkbe (`CI_PROVIDER`) kerül, a `00-project-setup` onnan veszi át. Üres = még nincs
# eldöntve. A korábbi érték a helper lekérdezéséből jön (`--print-git-provider`, a menü előtt).
$GIT_PROVIDER_CHOICE = ""
$GIT_PROVIDER_KEPT = $false    # $true, ha az érték a korábbi telepítésből öröklődött
$PROVIDER_INHERITED = ""       # a korábbi nyilvántartás értéke
$PROVIDER_CI = ""              # egy másik platform által tartott `.ci/` `CI_PROVIDER` sora
$PROVIDER_CI_AGENT = ""        # … és a `CI_AGENT` sora — nem üres = egy másik platform tartja

$NON_INTERACTIVE = $false
$FORCE_OVERWRITE = $false
$TRAINING_MODE = $false
$DEFAULT_AGENT_CHOICE = ""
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
    Write-Host "  ${DIM}${GRAY}v1.2 · Installer${RESET}"
    Write-Host ""
    Write-Separator
}

# ── Üdvözlés ────────────────────────────────────────────────────────────────
function Show-Welcome {
    Write-Host ""
    Write-Host "  ${WHITE}${BOLD}Welcome to the AleSpec installer!${RESET}"
    Write-Host ""
    Write-Host "  ${GRAY}This script sets up the AleSpec agents and skills"
    Write-Host "  in your target project (it copies the files into the project).${RESET}"
    Write-Host ""
    Write-Host "  ${DIM}AleSpec source: ${CYAN}${SCRIPT_DIR}${RESET}"
    Write-Host ""
    if ($script:TRAINING_MODE) {
        Write-Host "  ${RED}${BOLD}TRAINING MODE — DO NOT USE IN PRODUCTION. 02–05, quick-flow, 07-validate and validate-quick-flow are the short training versions (the model decides instead of asking; at most two validation rounds; open items are accepted).${RESET}"
        Write-Host ""
    }
    Write-Separator
}

# ── 1. lépés: Projekt mappa bekérése ────────────────────────────────────────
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

# A `-Back`: a 0. lepes menujebol (vagy a 3-as pont fajarol) jottunk - terminalon az Esc oda visszalep
# (`$script:PATH_RESULT = "back"`); kulonben a kerdes csak ervenyes mappaval ter vissza ("ok").
$PATH_RESULT = ""
function Ask-ProjectPath([switch]$Back) {
    $script:PATH_RESULT = "ok"
    $esc = $Back -and -not [Console]::IsInputRedirected -and -not [Console]::IsOutputRedirected
    Write-Step "Step 1: Project folder"
    Write-Host ""
    Write-Host "  ${GRAY}Enter the root folder of the target project."
    Write-Host "  ${DIM}💡 Tip: while typing the path you can use the ${BOLD}Tab${RESET}${DIM} key"
    Write-Host "     for completion.${RESET}"
    Write-Host ""

    $last_path = ""
    if (-not $script:PATH_NO_DEFAULT) { $last_path = Get-LastProjectPath }
    if (-not [string]::IsNullOrWhiteSpace($last_path)) {
        if (Test-Path $last_path -PathType Container) {
            Write-Host "  ${GRAY}Last installation location: ${BOLD}${last_path}${RESET}"
            Write-Host "  ${GRAY}Press ${BOLD}Enter${RESET}${GRAY} to accept it, or enter another one.${RESET}"
            Write-Host ""
        } else {
            Write-Host "  ${GRAY}The last installation location no longer exists (${last_path}) — enter a new one.${RESET}"
            Write-Host ""
            $last_path = ""
        }
    }

    if ($esc) {
        Write-Host "  ${GRAY}${BOLD}Esc${RESET}${GRAY} = back to the previous screen.${RESET}"
        Write-Host ""
    }
    while ($true) {
        if ($esc) {
            $project_path = Read-PathLine "  ${MAGENTA}❯${RESET} Project folder: "
            if ($null -eq $project_path) { $script:PATH_RESULT = "back"; return }
        } else {
            Write-Host -NoNewline "  ${MAGENTA}❯${RESET} Project folder: "
            $project_path = Read-Host
            # a bemenet vége (átirányított bemenet): nem kérdez a végtelenségig
            if ($null -eq $project_path) { Write-Host ""; Write-Error "No input - cancelled."; exit 1 }
        }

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
            Write-Warn "Please enter a path."
            continue
        }

        if (-not (Test-Path $project_path -PathType Container)) {
            Write-Error "The folder does not exist: ${project_path}"
            Write-Host "  ${GRAY}Please enter an existing folder.${RESET}"
            continue
        }

        # Ellenőrzés: ne saját magát telepítse
        $real_project_path = [System.IO.Path]::GetFullPath($project_path)
        $real_script_dir = [System.IO.Path]::GetFullPath($SCRIPT_DIR)
        if ($real_project_path -eq $real_script_dir) {
            Write-Error "You cannot install AleSpec into itself!"
            continue
        }

        Write-Host ""
        Write-Success "Target project: ${BOLD}${project_path}${RESET}"
        break
    }

    $script:PROJECT_PATH = [System.IO.Path]::GetFullPath($project_path)
}

# ── 0. lépés: a gépen lévő korábbi telepítések ──────────────────────────────
# Ha a `history` listáján marad élő projekt, egy kérdés: 1. új projektbe · 2. a meglévők tömeges
# frissítése (a beállításaik maradnak) · 3. egy projekt újratelepítése új beállításokkal. Csak
# terminálon (paraméterek nélkül); a billentyűt a shell olvassa, a fát az `install-helper.py` rajzolja.
# Az `ALESPEC_KEYS_FROM_STDIN=1` a teszteknek: a menü átirányított bemenettel is él.
function Test-KeysAvailable {
    if ($env:ALESPEC_KEYS_FROM_STDIN -eq "1") { return $true }
    return (-not [Console]::IsInputRedirected -and -not [Console]::IsOutputRedirected)
}

# Egy billentyű: up · down · space · enter · back (Esc, b) · quit (q) · other · eof. Terminálon a
# `ReadKey`; átirányított bemenetnél karakterenként (a nyíl `ESC [ A` / `ESC [ B`).
function Read-TreeKey {
    if (-not [Console]::IsInputRedirected) {
        $k = [Console]::ReadKey($true)
        if ($k.Key -eq [ConsoleKey]::UpArrow) { return "up" }
        if ($k.Key -eq [ConsoleKey]::DownArrow) { return "down" }
        if ($k.Key -eq [ConsoleKey]::Enter) { return "enter" }
        if ($k.Key -eq [ConsoleKey]::Spacebar) { return "space" }
        if ($k.Key -eq [ConsoleKey]::Escape) { return "back" }
        $ch = [string]$k.KeyChar
    } else {
        $c = [Console]::In.Read()
        if ($c -lt 0) { return "eof" }
        if ($c -eq 13) { if ([Console]::In.Peek() -eq 10) { [void][Console]::In.Read() }; return "enter" }
        if ($c -eq 10) { return "enter" }
        if ($c -eq 27) {
            $n = [Console]::In.Peek()
            if ($n -eq 91 -or $n -eq 79) {
                [void][Console]::In.Read()
                $d = [Console]::In.Read()
                if ($d -eq 65) { return "up" }
                if ($d -eq 66) { return "down" }
                return "other"
            }
            return "back"
        }
        $ch = [string][char]$c
    }
    switch -CaseSensitive ($ch) {
        " " { return "space" }
        { $_ -eq "k" -or $_ -eq "K" } { return "up" }
        { $_ -eq "j" -or $_ -eq "J" } { return "down" }
        { $_ -eq "b" -or $_ -eq "B" } { return "back" }
        { $_ -eq "q" -or $_ -eq "Q" } { return "quit" }
    }
    return "other"
}

# A segéd `--history` alparancsa: a kimenet sorai (UTF-8-ként olvasva — a fa jelei miatt).
function Invoke-History {
    param([string[]]$HistArgs)
    $helper_script = Join-Path $SCRIPT_DIR "prompts/scripts/install-helper.py"
    $pre = $script:PYTHON_PRE
    $env:PYTHONIOENCODING = "utf-8"
    $old = $null
    try { $old = [Console]::OutputEncoding; [Console]::OutputEncoding = New-Object System.Text.UTF8Encoding $false } catch { }
    try {
        $out = @(& $script:PYTHON_EXE @pre $helper_script --history $HistArgs[0] $HISTORY_FILE @($HistArgs | Select-Object -Skip 1))
        $script:HISTORY_RC = $LASTEXITCODE
    } finally {
        if ($null -ne $old) { try { [Console]::OutputEncoding = $old } catch { } }
    }
    return $out
}

function Get-HistoryField([string[]]$Lines, [string]$Prefix, [string]$Key) {
    $line = @($Lines | Where-Object { $_ -like "$Prefix *" }) | Select-Object -Last 1
    foreach ($pair in ("$line" -split ' ')) {
        if ($pair -match "^$Key=(.*)$") { return $Matches[1] }
    }
    return ""
}

# A fa egy képe: terminálon a régi kép fölé (villogás nélkül), különben egyszerűen kiírva.
function Show-Frame([string[]]$Lines) {
    if (-not [Console]::IsOutputRedirected) {
        $e = [char]27
        [Console]::Write("$e[H" + (($Lines | ForEach-Object { "$_$e[K" }) -join "`n") + "$e[J")
    } else {
        $Lines | ForEach-Object { Write-Host $_ }
    }
}

# A fa elhagyása: a kurzor vissza; visszalépéskor (Esc / b) a fa képe letörölve, hogy az 1/2/3 kérdés
# tiszta képernyőn álljon, ne a fa alatt.
# Visszalepes egy kerdesrol: a kepernyo letorolve, felul a logo.
function Clear-Back {
    if (-not [Console]::IsOutputRedirected) { $e = [char]27; [Console]::Write("$e[H$e[2J$e[3J") }
    Show-Logo
}

function Exit-Tree {
    if ([Console]::IsOutputRedirected) { return }
    $e = [char]27
    if ($script:TREE_RESULT -eq "back") { [Console]::Write("$e[?25h$e[H$e[2J$e[3J") }
    else { [Console]::Write("$e[?25h`n") }
}

# A 2-es pont: a pipálós fa. Enter: indítás; Esc / b: vissza az 1/2/3 kérdésre; q: kilépés.
# A `$preset` (ha van) a kezdő jelölés: a gyakorló módos kérdésre adott „nem” után a pipák megmaradnak.
function Invoke-TreeUpdate([string]$preset = "") {
    $rows = Invoke-History @("rows", $SCRIPT_DIR, "--mode", "update")
    $total = [int](Get-HistoryField $rows "ROWS" "n")
    $marked = Get-HistoryField $rows "ROWS" "marked"
    if ($preset) { $marked = $preset }
    $cursor = 1; $msg = ""; $e = [char]27
    if (-not [Console]::IsOutputRedirected) { [Console]::Write("$e[?25l$e[H$e[2J") }
    try {
        while ($true) {
            $lines = @("", "  ${BLUE}▸${RESET} ${BOLD}Option 2: update the existing installations${RESET}", "")
            $lines += Invoke-History @("draw", $SCRIPT_DIR, "--mode", "update", "--marked=$marked", "--cursor", "$cursor")
            $lines += ""
            $lines += "  ${GRAY}${BOLD}Up/Down${RESET}${GRAY} move, ${BOLD}Space${RESET}${GRAY} tick or untick, ${BOLD}Enter${RESET}${GRAY} = start the update,${RESET}"
            $lines += "  ${BOLD}Esc${RESET}${GRAY} or ${BOLD}b${RESET}${GRAY} = back to the previous menu, ${BOLD}q${RESET}${GRAY} = quit.${RESET}"
            if ($msg) { $lines += "  ${YELLOW}⚠${RESET}  $msg" } else { $lines += "" }
            Show-Frame $lines
            $msg = ""
            switch (Read-TreeKey) {
                "up"    { if ($cursor -gt 1) { $cursor-- } else { $cursor = $total } }
                "down"  { if ($cursor -lt $total) { $cursor++ } else { $cursor = 1 } }
                "space" {
                    $out = Invoke-History @("toggle", $SCRIPT_DIR, "--mode", "update", "--marked=$marked", "--row", "$cursor")
                    $m = @($out | Where-Object { $_ -like "MARKED*" }) | Select-Object -Last 1
                    $marked = ("$m" -replace '^MARKED ?', '')
                    $t = @($out | Where-Object { $_ -like "MSG *" }) | Select-Object -Last 1
                    if ($t) { $msg = ("$t" -replace '^MSG ', '') }
                }
                "enter" {
                    if ([string]::IsNullOrWhiteSpace($marked)) { $msg = "Nothing is ticked." }
                    else { $script:TREE_RESULT = "start"; $script:TREE_MARKED = $marked; return }
                }
                "back"  { $script:TREE_RESULT = "back"; return }
                "quit"  { $script:TREE_RESULT = "quit"; return }
                "eof"   { $script:TREE_RESULT = "quit"; return }
            }
        }
    } finally {
        Exit-Tree
    }
}

# A 3-as pont fájának teteje gyakorló módban: ami itt újratelepül, gyakorló lesz.
function Get-TrainingTreeBanner {
    if (-not $script:TRAINING_MODE) { return @() }
    return @("  ${RED}${BOLD}TRAINING MODE (-TrainingMode) - whatever you reinstall here becomes a training installation.${RESET}",
             "  ${RED}Do not use it in production.${RESET}", "")
}

# A 2-es pont indítása előtt: ha a kipipáltak közt gyakorló módú ágens van, figyelmeztet, hogy az
# gyakorló marad (a tömeges frissítés a saját beállításait tartja), és rákérdez. $true: indulhat, $false: vissza a fára.
function Confirm-TrainingKept([string]$marked) {
    $list = @(Invoke-History @("training", $SCRIPT_DIR, "--marked=$marked") | Where-Object { $_ -like "TRAINING *" } |
              ForEach-Object { "$_" -replace '^TRAINING ', '' })
    if ($list.Count -eq 0) { return $true }
    Write-Host ""
    Write-Host "  ${RED}${BOLD}At least one ticked agent is in TRAINING MODE, and it stays in training mode after the update:${RESET}"
    foreach ($line in $list) { Write-Host "    ${RED}- $line${RESET}" }
    Write-Host "  ${GRAY}To install it normally, choose option 3 (without -TrainingMode).${RESET}"
    Write-Host ""
    Write-Host -NoNewline "    ${YELLOW}?${RESET} Start the update anyway? [${BOLD}y${RESET}/${BOLD}n${RESET}, n = back to the tree]: "
    if ([Console]::IsInputRedirected) { $answer = [Console]::In.ReadLine(); Write-Host "$answer" } else { $answer = Read-Host }
    if ($null -eq $answer) { Write-Host ""; Write-Error "No input - cancelled."; exit 1 }
    return ("$answer".Trim().ToLower() -in @("y", "yes", "i", "igen"))
}

# A 3-as pont: ugyanaz a fa pipák nélkül; egy ágens, vagy az utolsó sor („megadom az útvonalat”).
function Invoke-TreeSelect {
    $rows = Invoke-History @("rows", $SCRIPT_DIR, "--mode", "select")
    $total = [int](Get-HistoryField $rows "ROWS" "n")
    $cursor = 1; $msg = ""; $e = [char]27
    if (-not [Console]::IsOutputRedirected) { [Console]::Write("$e[?25l$e[H$e[2J") }
    try {
        while ($true) {
            $lines = @("", "  ${BLUE}▸${RESET} ${BOLD}Option 3: reinstall one project with new settings${RESET}", "")
            $lines += Get-TrainingTreeBanner
            $lines += "  ${GRAY}Choose an agent: every question of the installation offers its current setting.${RESET}"
            $lines += ""
            $lines += Invoke-History @("draw", $SCRIPT_DIR, "--mode", "select", "--cursor", "$cursor")
            $lines += ""
            $lines += "  ${GRAY}${BOLD}Up/Down${RESET}${GRAY} move, ${BOLD}Enter${RESET}${GRAY} = choose, ${BOLD}Esc${RESET}${GRAY} or ${BOLD}b${RESET}${GRAY} = back to the previous menu, ${BOLD}q${RESET}${GRAY} = quit.${RESET}"
            if ($msg) { $lines += "  ${YELLOW}⚠${RESET}  $msg" } else { $lines += "" }
            Show-Frame $lines
            $msg = ""
            switch (Read-TreeKey) {
                "up"    { if ($cursor -gt 1) { $cursor-- } else { $cursor = $total } }
                "down"  { if ($cursor -lt $total) { $cursor++ } else { $cursor = 1 } }
                "enter" {
                    $out = Invoke-History @("pick", $SCRIPT_DIR, "--row", "$cursor")
                    $p = @($out | Where-Object { $_ -like "PICK *" }) | Select-Object -Last 1
                    if ("$p" -eq "PICK none") { $msg = "Choose an agent row, or the last row." }
                    else { $script:TREE_RESULT = "pick"; $script:TREE_MARKED = ("$p" -replace '^PICK ', ''); return }
                }
                "back"  { $script:TREE_RESULT = "back"; return }
                "quit"  { $script:TREE_RESULT = "quit"; return }
                "eof"   { $script:TREE_RESULT = "quit"; return }
            }
        }
    } finally {
        Exit-Tree
    }
}

# A 3-as pontban választott ágens: a projekt, a platform, és a kérdések alapértékei a mostani
# beállításai (a gyakorló módot a `-TrainingMode` kapcsoló adja, mint az 1-es pontban).
function Set-PickedAgent([string]$Pick) {
    $parts = $Pick -split "`t"
    $p = ($parts[0] -replace '^path=', '')
    if ([string]::IsNullOrWhiteSpace($p)) { $script:PATH_NO_DEFAULT = $true; return }
    $platform = ""
    if ($parts.Count -gt 1) { $platform = ($parts[1] -replace '^platform=', '') }
    $script:PROJECT_PATH = $p
    $script:PLATFORM_CHOICE = $platform
    $out = Invoke-History @("settings", $SCRIPT_DIR, $p, $platform)
    foreach ($line in $out) {
        if ("$line" -notmatch '^([A-Z_]+)=(.*)$') { continue }
        $value = $Matches[2]
        switch ($Matches[1]) {
            "PROMPT_LANG"      { $script:DEFAULT_PROMPT_LANG = $value }
            "PROJECT_LANG"     { $script:DEFAULT_PROJECT_LANG = $value }
            "SDD_MODE"         { $script:DEFAULT_SDD_MODE = $value }
            "CI_AGENT"         { $script:DEFAULT_CI_AGENT = $value }
            "CI_AGENT_COMMAND" { $script:DEFAULT_CI_AGENT_COMMAND = $value }
            "GIT_PROVIDER"     { if ($value) { $script:KEEP_INHERITED_PROVIDER = $true } }
        }
    }
    Write-Host ""
    Write-Success "Target project: ${BOLD}$($script:PROJECT_PATH)${RESET} · platform: ${BOLD}$($script:PLATFORM_CHOICE)${RESET}"
}

function Invoke-OpeningMenu {
    if (-not (Test-KeysAvailable)) { return }
    $out = Invoke-History @("scan", $SCRIPT_DIR)
    if ($script:HISTORY_RC -ne 0) { return }
    $out | Where-Object { $_ -notlike "HISTORY *" } | ForEach-Object { Write-Host $_ }
    $live = Get-HistoryField $out "HISTORY" "live"
    if ([string]::IsNullOrWhiteSpace($live) -or [int]$live -le 0) { return }
    while ($true) {
        Write-Step "Step 0: ale-spec is already installed on this machine"
        Write-Host ""
        Write-Host "  ${CYAN}1)${RESET} install into a new project ${GRAY}[default]${RESET}"
        # Gyakorló módban a 2-es pont szürke és nem választható: a tömeges frissítés a saját beállításokat tartja.
        if ($script:TRAINING_MODE) {
            Write-Host "  ${GRAY}2) update the existing installations in bulk (not available in training mode)${RESET}"
        } else {
            Write-Host "  ${CYAN}2)${RESET} update the existing installations in bulk ${GRAY}(settings unchanged)${RESET}"
        }
        Write-Host "  ${CYAN}3)${RESET} reinstall one project with new settings"
        Write-Host ""
        $choices = if ($script:TRAINING_MODE) { "1 or 3" } else { "1-3" }
        Write-Host -NoNewline "  ${MAGENTA}>${RESET} Choice [$choices, Enter = 1, ${BOLD}q${RESET} = quit]: "
        # átirányított bemenetnél a sor a közös olvasóból: a bemenet végén `$null` (a `Read-Host` ott üres sort adna)
        if ([Console]::IsInputRedirected) { $choice = [Console]::In.ReadLine(); Write-Host "$choice" } else { $choice = Read-Host }
        if ($null -eq $choice) { Write-Host ""; Write-Error "No input - cancelled."; exit 1 }
        $choice = "$choice".Trim()
        if ($choice -eq "" -or $choice -eq "1") {
            # a mappa mar itt: az Esc a menure lep vissza (tiszta kepernyovel)
            if (-not [string]::IsNullOrWhiteSpace($script:PROJECT_PATH)) { return }
            Ask-ProjectPath -Back
            if ($script:PATH_RESULT -eq "ok") { return }
            Clear-Back
            continue
        }
        if ($choice -eq "q" -or $choice -eq "Q") { Write-Info "Cancelled - nothing was installed."; exit 0 }
        if ($choice -eq "2" -and $script:TRAINING_MODE) {
            Write-Warn "Option 2 is not available in training mode - choose 1 or 3."
            continue
        }
        if ($choice -eq "2") {
            $preset = ""
            while ($true) {
                Invoke-TreeUpdate $preset
                if ($script:TREE_RESULT -ne "start") { break }
                if (Confirm-TrainingKept $script:TREE_MARKED) { break }
                $preset = $script:TREE_MARKED
            }
            if ($script:TREE_RESULT -eq "back") { continue }
            if ($script:TREE_RESULT -eq "quit") { Write-Info "Cancelled - nothing was installed."; exit 0 }
            Write-Step "Updating the installations"
            Write-Host ""
            $res = Invoke-History @("update", $SCRIPT_DIR, "--marked=$($script:TREE_MARKED)", "--python-cmd", $script:PYTHON_CMD)
            $res | ForEach-Object { Write-Host $_ }
            exit $script:HISTORY_RC
        }
        if ($choice -eq "3") {
            $again = $true
            while ($again) {
                Invoke-TreeSelect
                if ($script:TREE_RESULT -eq "back") { break }
                if ($script:TREE_RESULT -eq "quit") { Write-Info "Cancelled - nothing was installed."; exit 0 }
                Set-PickedAgent $script:TREE_MARKED
                if (-not [string]::IsNullOrWhiteSpace($script:PROJECT_PATH)) { return }
                # a "nincs a listan" sor: a mappa kezzel; az Esc vissza a fara
                Ask-ProjectPath -Back
                if ($script:PATH_RESULT -eq "ok") { return }
                $script:PATH_NO_DEFAULT = $false
            }
            continue
        }
        Write-Warn "Please choose $choices, or q to quit."
    }
}

# `-UpdateAll`: a gépen lévő minden telepítés (`-Path`-szal: egy projekt minden ágense)
# újratelepítése a saját beállításaival, kérdés nélkül; a végén a nem frissítettek listája.
function Invoke-UpdateAll {
    Write-Step "Updating the installations (-UpdateAll)"
    Write-Host ""
    if (-not [string]::IsNullOrWhiteSpace($script:PROJECT_PATH)) {
        $res = Invoke-History @("update", $SCRIPT_DIR, "--path", $script:PROJECT_PATH, "--python-cmd", $script:PYTHON_CMD)
    } else {
        Invoke-History @("scan", $SCRIPT_DIR) | Where-Object { $_ -notlike "HISTORY *" } | ForEach-Object { Write-Host $_ }
        $res = Invoke-History @("update", $SCRIPT_DIR, "--python-cmd", $script:PYTHON_CMD)
    }
    $res | ForEach-Object { Write-Host $_ }
    exit $script:HISTORY_RC
}

# ── Az Antigravity két sora (agent.md / agent.json) ─────────────────────────
# Az `agy` 1.2.11-től tölti be megbízhatóan a projekt `.agents/agents/` Markdown-
# ágenseit (`agent.md`); a régi `agent.json`-t mérve NEM (2026-10-06, agy 1.3.0).
# Ezért két sor él: az új és a deprecated régi. A választást a felhasználó teszi;
# ha az `agy` a PATH-on van, a verziójához illő sort „(recommended)” jelöléssel látjuk el.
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
        "  ⚠  The legacy Antigravity format (agent.json) is not compatible from agy ${AGY_MD_MIN_VERSION}:",
        "    the CLI does not load it, the subagents will not be callable, and the agent rewrites",
        "    their prompts itself — shortened, with only part of the rules."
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
        [Console]::Error.WriteLine("  ✖  The legacy Antigravity option (deprecated) can only be installed with -Force.")
        exit 2
    }
    [Console]::Error.WriteLine("  ⚠  Continuing with the legacy option (-Force).")
}

# A célmappában már telepített platform verziója (a platform mappájának `alespec-install.json`-ja,
# a `platform` mező egyezésével) — a platform-menü „Already installed (<verzió>)” jelölése; üres, ha nincs.
function Get-InstalledVersion([string]$Platform) {
    $dirs = @{ "claude" = ".claude"; "cursor" = ".cursor"; "codex" = ".codex"; "copilot" = ".github";
               "antigravity" = ".agents"; "antigravity-legacy" = ".agents" }
    if ([string]::IsNullOrWhiteSpace($script:PROJECT_PATH) -or -not $dirs.ContainsKey($Platform)) { return "" }
    $file = Join-Path (Join-Path $script:PROJECT_PATH $dirs[$Platform]) "alespec-install.json"
    if (-not (Test-Path $file -PathType Leaf)) { return "" }
    try { $d = Get-Content $file -Raw -Encoding UTF8 | ConvertFrom-Json } catch { return "" }
    if ($d.platform -ne $Platform) { return "" }
    if ([string]::IsNullOrWhiteSpace($d.version)) { return "unknown" }
    return [string]$d.version
}

# A platform-menü sorának jelölése: narancssárga „Already installed (<verzió>)”, ha a célmappában van.
function Get-InstalledMark([string]$Platform) {
    $v = Get-InstalledVersion $Platform
    if ([string]::IsNullOrWhiteSpace($v)) { return "" }
    return " ${ORANGE}Already installed ($v)${RESET}"
}

# ── 2. lépés: Agent platform választó ───────────────────────────────────────
function Ask-AgentPlatform {
    Write-Step "Step 2: Choose the agent platform"
    Write-Host ""

    $mark_new = ""
    $mark_legacy = ""
    $agy_version = Get-AgyVersion
    if ($agy_version) {
        Write-Host "  ${GRAY}Installed Antigravity CLI: ${BOLD}agy $agy_version${RESET}"
        if ([version]$agy_version -ge [version]$AGY_MD_MIN_VERSION) {
            $mark_new = " ${GREEN}(recommended)${RESET}"
        } else {
            $mark_legacy = " ${GREEN}(recommended)${RESET}"
        }
        Write-Host ""
    }

    Write-Host "  ${GRAY}Which AI agent platform do you use?${RESET}"
    Write-Host ""
    Write-Host "  ${CYAN}1)${RESET} ${GREEN}●${RESET} Google Antigravity CLI (agy $AGY_MD_MIN_VERSION or newer)$mark_new$(Get-InstalledMark 'antigravity')"
    Write-Host "  ${CYAN}2)${RESET} ${GREEN}●${RESET} Google Antigravity CLI — legacy, before agy $AGY_MD_MIN_VERSION (deprecated)$mark_legacy$(Get-InstalledMark 'antigravity-legacy')"
    Write-Host "  ${CYAN}3)${RESET} ${GRAY}○${RESET} Google Gemini CLI"
    Write-Host "  ${CYAN}4)${RESET} ${GREEN}●${RESET} Claude Code$(Get-InstalledMark 'claude')"
    Write-Host "  ${CYAN}5)${RESET} ${GREEN}●${RESET} Cursor$(Get-InstalledMark 'cursor')"
    Write-Host "  ${CYAN}6)${RESET} ${GREEN}●${RESET} GitHub Copilot (CLI & IDE)$(Get-InstalledMark 'copilot')"
    Write-Host "  ${CYAN}7)${RESET} ${GREEN}●${RESET} Codex CLI$(Get-InstalledMark 'codex')"
    Write-Host ""

    $choice = ""
    while ($true) {
        Write-Host -NoNewline "  ${MAGENTA}❯${RESET} Choice [1-7]: "
        $choice = Read-Host

        switch ($choice) {
            "1" {
                $script:PLATFORM_CHOICE = "antigravity"
                break
            }
            "2" {
                Write-Host ""
                Write-LegacyAntigravityWarning
                Write-Host -NoNewline "  Do you really want the legacy version? [y/${BOLD}N${RESET}]: "
                $confirm = Read-Host
                if ("$confirm".ToLower() -in @("y", "yes", "i", "igen")) {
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
                Write-Host "  ${ORANGE}🚧  Not implemented yet.${RESET}"
                Write-Host ""
                Write-Host "  ${GRAY}Currently ${GREEN}Google Antigravity CLI${GRAY}, ${GREEN}Claude Code${GRAY}, ${GREEN}Cursor${GRAY}, ${GREEN}GitHub Copilot${GRAY} and ${GREEN}Codex CLI${GRAY} are supported."
                Write-Host "  The other platforms are coming soon!${RESET}"
                Write-Host ""
                Write-Separator
                Write-Host ""
                exit 0
            }
            default {
                Write-Warn "Please choose a number from 1 to 7."
            }
        }
        if ($script:PLATFORM_CHOICE) { break }
    }

    Write-Host ""
    if ($script:PLATFORM_CHOICE -eq "antigravity") {
        Write-Success "Platform: ${BOLD}Google Antigravity CLI${RESET}"
    } elseif ($script:PLATFORM_CHOICE -eq "antigravity-legacy") {
        Write-Success "Platform: ${BOLD}Google Antigravity CLI — legacy (deprecated)${RESET}"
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
        Write-Warn "${BOLD}Codex CLI${RESET} and ${BOLD}Google Antigravity CLI${RESET} use the shared ${BOLD}.agents/skills/${RESET} folder."
        Write-Host "  ${GRAY}So in practice only one of them can be installed into a project — if you install"
        Write-Host "  this one, you cannot install the other one into the same project later.${RESET}"
    }
}

# Nyelvi kód → ember-olvasható címke.
function Get-LangLabel {
    param([string]$code)
    switch ($code) {
        "en" { return "English" }
        "hu" { return "Hungarian" }
        default { return $code }
    }
}

# ── 2/b. lépés: Nyelvi választás (LG1/LG7) ──────────────────────────────────
# A két tengely FÜGGETLEN. A default az `EN` prompt + `HU` projekt: az angol
# instrukció olcsóbb tokenben és a gyenge modellek pontosabban követik,
# miközben a leadott dokumentáció magyar marad.
# A két választható nyelv; a `[default]` jelölés az alapértéken (a 3-as pontban az ágens mostani nyelvén).
function Get-DefaultLang([string]$Value) {
    if ($Value -eq "hu") { return "hu" }
    return "en"
}

function Write-LangMenu([string]$Default) {
    $mEn = ""; $mHu = ""
    if ((Get-DefaultLang $Default) -eq "hu") { $mHu = " ${GRAY}[default]${RESET}" } else { $mEn = " ${GRAY}[default]${RESET}" }
    Write-Host "  ${CYAN}1)${RESET} English$mEn"
    Write-Host "  ${CYAN}2)${RESET} Hungarian$mHu"
}

function Ask-Languages {
    # Paraméterrel megadott értéket nem kérdezünk újra.
    if (-not [string]::IsNullOrWhiteSpace($script:PROMPT_LANG_CHOICE) -and
        -not [string]::IsNullOrWhiteSpace($script:PROJECT_LANG_CHOICE)) {
        return
    }

    Write-Step "Step 2/b: Choose the languages"
    Write-Host ""
    Write-Host "  ${GRAY}Two separate settings — they are not the same, and they do not have to match.${RESET}"
    Write-Host ""

    if ([string]::IsNullOrWhiteSpace($script:PROMPT_LANG_CHOICE)) {
        Write-Host "  ${WHITE}Which language should the PROMPTS be in?${RESET}"
        Write-Host "  ${GRAY}(what the agent reads — it does not affect your documents)${RESET}"
        Write-Host ""
        Write-LangMenu $script:DEFAULT_PROMPT_LANG
        # A tervezett nyelvek: szürkén, sorszám nélkül — még nem választhatók.
        Write-Host "  ${DIM}${GRAY}   German   (coming soon)${RESET}"
        Write-Host "  ${DIM}${GRAY}   Spanish  (coming soon)${RESET}"
        Write-Host "  ${DIM}${GRAY}   Polish   (coming soon)${RESET}"
        Write-Host ""
        while ($true) {
            Write-Host -NoNewline "  ${MAGENTA}❯${RESET} Choice [1-2, Enter = default]: "
            $choice = Read-Host
            if ([string]::IsNullOrWhiteSpace($choice)) { $script:PROMPT_LANG_CHOICE = (Get-DefaultLang $script:DEFAULT_PROMPT_LANG); break }
            if ($choice -eq "1") { $script:PROMPT_LANG_CHOICE = "en"; break }
            if ($choice -eq "2") { $script:PROMPT_LANG_CHOICE = "hu"; break }
            Write-Warn "Please choose 1 or 2."
        }
        Write-Host ""
    }

    if ([string]::IsNullOrWhiteSpace($script:PROJECT_LANG_CHOICE)) {
        Write-Host "  ${WHITE}Which language should the PROJECT be in?${RESET}"
        Write-Host "  ${GRAY}(what the agent WRITES: spec.md, plan.md, reports, and its answers to you)${RESET}"
        Write-Host ""
        Write-LangMenu $script:DEFAULT_PROJECT_LANG
        # A tervezett projekt-nyelvek: szürkén, sorszám nélkül — még nem választhatók.
        Write-Host "  ${DIM}${GRAY}   German   (coming soon)${RESET}"
        Write-Host "  ${DIM}${GRAY}   Spanish  (coming soon)${RESET}"
        Write-Host "  ${DIM}${GRAY}   Polish   (coming soon)${RESET}"
        Write-Host ""
        while ($true) {
            Write-Host -NoNewline "  ${MAGENTA}❯${RESET} Choice [1-2, Enter = default]: "
            $choice = Read-Host
            if ([string]::IsNullOrWhiteSpace($choice)) { $script:PROJECT_LANG_CHOICE = (Get-DefaultLang $script:DEFAULT_PROJECT_LANG); break }
            if ($choice -eq "1") { $script:PROJECT_LANG_CHOICE = "en"; break }
            if ($choice -eq "2") { $script:PROJECT_LANG_CHOICE = "hu"; break }
            Write-Warn "Please choose 1 or 2."
        }
        Write-Host ""
    }

    $pl = Get-LangLabel $script:PROMPT_LANG_CHOICE
    $jl = Get-LangLabel $script:PROJECT_LANG_CHOICE
    Write-Success "Prompt language: ${BOLD}$pl${RESET} · Project language: ${BOLD}$jl${RESET}"
}

# ── 2/c. lépés: A ciklusvég üzemmódja és a CI-ágens ────────────────
# Két kérdés, a másodikat csak a központosított válasz nyitja meg. Izolált
# válasznál a `.ci/` mappa NEM jön létre — a hiánya is információ: a
# `00-project-setup` kereszt-ellenőrzése ezt veti össze az `SDD mode` mezővel.
# ── 2/c. lépés: A git-szolgáltató ───────────────────────────────────────────
# Szolgáltató-kód → ember-olvasható címke.
function Get-ProviderLabel {
    param([string]$code)
    switch ($code) {
        "github" { return "GitHub" }
        "gitlab" { return "GitLab" }
        "bitbucket-cloud" { return "Bitbucket Cloud" }
        "bitbucket-server" { return "Bitbucket Server" }
        "local" { return "Local (no PR)" }
        default { return $code }
    }
}

# A helper csak olvasó lekérdezése a menük előtt: a korábbi telepítés szolgáltatója és egy
# másik platform által tartott `.ci/` bedrótozott értékei (`PROVIDER inherited=… ci=… ci_agent=…`).
function Get-ProviderQuery {
    $helper_script = Join-Path $SCRIPT_DIR "prompts/scripts/install-helper.py"
    $pre = $script:PYTHON_PRE
    $out = & $script:PYTHON_EXE @pre $helper_script --print-git-provider $script:PROJECT_PATH $script:PLATFORM_CHOICE
    if ($LASTEXITCODE -ne 0) {
        $out | ForEach-Object { Write-Host $_ }
        Write-Error "An error occurred while reading the previous installation!"
        exit 1
    }
    $line = @($out | Where-Object { $_ -like "PROVIDER *" }) | Select-Object -Last 1
    $values = @{}
    foreach ($pair in ("$line" -split ' ')) {
        if ($pair -match '^([a-z_]+)=(\S*)$') { $values[$Matches[1]] = $Matches[2] }
    }
    $script:PROVIDER_INHERITED = "$($values['inherited'])"
    $script:PROVIDER_CI = "$($values['ci'])"
    $script:PROVIDER_CI_AGENT = "$($values['ci_agent'])"
}

# A korábbi érték átvétele (paraméter nélkül, illetve interaktívan Enterre).
function Use-InheritedProvider {
    if (-not [string]::IsNullOrWhiteSpace($script:PROVIDER_INHERITED)) {
        $script:GIT_PROVIDER_CHOICE = $script:PROVIDER_INHERITED
        $script:GIT_PROVIDER_KEPT = $true
    }
}

# A célmappa git-tárolójából felismert szolgáltató (a menü `DETECTED` jelölése): az `origin`
# (ennek hiányában az első) remote URL-jének hostja szerint; remote nélküli tároló → `local`;
# nincs git vagy ismeretlen host → üres.
function Get-DetectedProvider([string]$Dir) {
    if ([string]::IsNullOrWhiteSpace($Dir)) { return "" }
    if (-not (Get-Command git -ErrorAction SilentlyContinue)) { return "" }
    & git -C $Dir rev-parse --git-dir 2>$null | Out-Null
    if ($LASTEXITCODE -ne 0) { return "" }
    $url = (& git -C $Dir remote get-url origin 2>$null | Out-String).Trim()
    if ([string]::IsNullOrWhiteSpace($url)) {
        $remote = (& git -C $Dir remote 2>$null | Select-Object -First 1 | Out-String).Trim()
        if (-not [string]::IsNullOrWhiteSpace($remote)) {
            $url = (& git -C $Dir remote get-url $remote 2>$null | Out-String).Trim()
        }
    }
    if ([string]::IsNullOrWhiteSpace($url)) { return "local" }
    $url = $url.ToLower()
    if ($url -match 'github\.com[:/]') { return "github" }
    if ($url -match 'bitbucket\.org[:/]') { return "bitbucket-cloud" }
    if ($url -match 'dev\.azure\.com|visualstudio\.com') { return "azure" }
    if ($url -match 'gitlab') { return "gitlab" }
    if ($url -match 'bitbucket|/scm/') { return "bitbucket-server" }
    return ""
}

function Ask-GitProvider {
    # Paraméterrel megadott értéket nem kérdezünk újra; nem interaktívan a korábbi érték marad.
    if (-not [string]::IsNullOrWhiteSpace($script:GIT_PROVIDER_CHOICE)) { return }
    if ($script:NON_INTERACTIVE) { Use-InheritedProvider; return }

    Write-Step "Step 2/c: Where is the git repository hosted?"
    Write-Host ""
    Write-Host "  ${GRAY}The pull requests (merge requests), the CI status and the PR comments go here.${RESET}"
    Write-Host ""
    $detected = Get-DetectedProvider $script:PROJECT_PATH
    $tag = " ${ORANGE}${BOLD}DETECTED${RESET}"
    $mark = @{}
    foreach ($k in @("github", "gitlab", "bitbucket-cloud", "bitbucket-server", "local", "azure")) {
        if ($detected -eq $k) { $mark[$k] = $tag } else { $mark[$k] = "" }
    }
    Write-Host "  ${CYAN}1)${RESET} ${GREEN}●${RESET} GitHub$($mark['github'])"
    Write-Host "  ${CYAN}2)${RESET} ${GREEN}●${RESET} GitLab$($mark['gitlab'])"
    Write-Host "  ${CYAN}3)${RESET} ${GREEN}●${RESET} Bitbucket Cloud$($mark['bitbucket-cloud'])"
    Write-Host "  ${CYAN}4)${RESET} ${GREEN}●${RESET} Bitbucket Server$($mark['bitbucket-server'])"
    Write-Host "  ${CYAN}5)${RESET} ${GREEN}●${RESET} Local (no PR)$($mark['local'])"
    Write-Host "  ${CYAN}6)${RESET} ${GRAY}○${RESET} Azure DevOps$($mark['azure'])"
    # A felismert (és választható) szolgáltató az Enter alapértéke — a korábbi telepítés értéke elé.
    $enterDetected = ""
    if (-not [string]::IsNullOrWhiteSpace($detected) -and $detected -ne "azure" -and -not $script:KEEP_INHERITED_PROVIDER) { $enterDetected = $detected }
    if (-not [string]::IsNullOrWhiteSpace($enterDetected)) {
        Write-Host "  ${GRAY}Enter: [default: ${RESET}${ORANGE}$(Get-ProviderLabel $enterDetected)${RESET}${GRAY} — detected]${RESET}"
    } elseif (-not [string]::IsNullOrWhiteSpace($script:PROVIDER_INHERITED)) {
        Write-Host "  ${GRAY}Enter: [default: keep $($script:PROVIDER_INHERITED)] — the value of the previous installation${RESET}"
    } else {
        Write-Host "  ${GRAY}Enter: [default] not decided now — /as-project-setup asks${RESET}"
    }
    Write-Host ""

    $done = $false
    while (-not $done) {
        Write-Host -NoNewline "  ${MAGENTA}>${RESET} Choice [1-6, Enter = default]: "
        $choice = Read-Host
        $done = $true
        switch ($choice) {
            "" {
                if (-not [string]::IsNullOrWhiteSpace($enterDetected)) { $script:GIT_PROVIDER_CHOICE = $enterDetected }
                else { Use-InheritedProvider }
            }
            "1" { $script:GIT_PROVIDER_CHOICE = "github" }
            "2" { $script:GIT_PROVIDER_CHOICE = "gitlab" }
            "3" { $script:GIT_PROVIDER_CHOICE = "bitbucket-cloud" }
            "4" { $script:GIT_PROVIDER_CHOICE = "bitbucket-server" }
            "5" { $script:GIT_PROVIDER_CHOICE = "local" }
            "6" {
                # A szürke sor nem választható: a korábbi válaszok nem vesznek el, újra kérdezünk.
                Write-Host ""
                Write-Host "  ${ORANGE}🚧  Not implemented yet.${RESET}"
                Write-Host "  ${GRAY}Currently ${GREEN}GitHub${GRAY}, ${GREEN}GitLab${GRAY}, ${GREEN}Bitbucket Cloud${GRAY}, ${GREEN}Bitbucket Server${GRAY} and ${GREEN}Local${GRAY} are supported.${RESET}"
                Write-Host ""
                $done = $false
            }
            default { Write-Warn "Please choose a number from 1 to 6, or press Enter."; $done = $false }
        }
    }
    Write-Host ""
    if (-not [string]::IsNullOrWhiteSpace($script:GIT_PROVIDER_CHOICE)) {
        Write-Success "Git provider: ${BOLD}$(Get-ProviderLabel $script:GIT_PROVIDER_CHOICE)${RESET}"
    } else {
        Write-Success "Git provider: ${BOLD}not decided now${RESET} ${GRAY}(/as-project-setup asks)${RESET}"
    }
}

# A szolgáltató és a ciklusvég kereszt-ellenőrzése, mielőtt bármi íródna. Interaktívan kétszer
# fut: a 2/c után (ekkor csak a már biztos hiba áll meg) és a 2/d után.
function Test-GitProvider {
    $final = $script:GIT_PROVIDER_CHOICE
    if ([string]::IsNullOrWhiteSpace($final)) { return }
    $unsupported = ($final -like "bitbucket-*" -or $final -eq "local")
    if ($script:SDD_MODE_CHOICE -eq "centralized") {
        if ($unsupported) {
            Write-Error "Centralized SDD needs GitHub or GitLab as the git provider (got: $final)."
            if ($script:GIT_PROVIDER_KEPT) {
                Write-Host "  ${GRAY}The value was kept from the previous installation. Give ${BOLD}-GitProvider github|gitlab${RESET}${GRAY}.${RESET}"
            } else {
                Write-Host "  ${GRAY}Give ${BOLD}-GitProvider github|gitlab${RESET}${GRAY}, or choose the isolated cycle end.${RESET}"
            }
            exit 2
        }
        return
    }
    # Egy másik platform központosított `.ci/`-je mellett (a `.ci/` közös, izoláltan nem íródik).
    if ([string]::IsNullOrWhiteSpace($script:PROVIDER_CI_AGENT)) { return }
    if ($unsupported) {
        Write-Error "The .ci/ folder of a centralized installation of another platform needs GitHub or GitLab: $final cannot be chosen next to it."
        Write-Host "  ${GRAY}Give ${BOLD}-GitProvider github|gitlab${RESET}${GRAY}, or first reinstall the platform(s) holding .ci/ as isolated"
        Write-Host "  (or uninstall them) — that removes the .ci/ folder.${RESET}"
        exit 2
    }
    if ($script:SDD_MODE_CHOICE -eq "isolated" -and -not [string]::IsNullOrWhiteSpace($script:PROVIDER_CI) -and $script:PROVIDER_CI -ne $final) {
        $agent_args = "-CiAgent $($script:PROVIDER_CI_AGENT)"
        if ($script:PROVIDER_CI_AGENT -eq "command") { $agent_args += " -CiAgentCommand '<template>'" }
        Write-Error "The .ci/ folder of a centralized installation of another platform is wired to $($script:PROVIDER_CI): an isolated installation cannot switch it to $final."
        Write-Host "  ${GRAY}Reinstall centralized: ${BOLD}-SddMode centralized $agent_args -GitProvider $final${RESET}"
        exit 2
    }
}

# ── 2/d. lépés: A ciklusvég üzemmódja és a CI-ágens ────────────────
# Az alapértelmezett ágens (`.\alespec.ps1` — a plugin-beállítás modellhívásai): csak akkor kérdez,
# ha a célprojektben már van MÁSIK telepített platform; egy platformnál az az alapértelmezett.
function Ask-DefaultAgent {
    if (-not [string]::IsNullOrWhiteSpace($script:DEFAULT_AGENT_CHOICE) -or $script:NON_INTERACTIVE -or
        [string]::IsNullOrWhiteSpace($script:PROJECT_PATH)) { return }
    $current = $script:PLATFORM_CHOICE -replace '-legacy$', ''
    $others = @()
    foreach ($p in @("claude", "antigravity", "codex", "copilot", "cursor")) {
        if ($p -eq $current) { continue }
        if (-not [string]::IsNullOrWhiteSpace((Get-InstalledVersion $p))) { $others += $p }
    }
    if ($others.Count -eq 0) { return }
    $options = @($current) + $others
    $saved = ""
    $envFile = Join-Path (Join-Path $script:PROJECT_PATH ".alespec-env") "agent.local.env"
    if (Test-Path $envFile -PathType Leaf) {
        foreach ($line in (Get-Content $envFile -Encoding UTF8)) {
            if ($line -match '^ALESPEC_DEFAULT_AGENT=(.+)$') { $saved = $Matches[1].Trim() }
        }
    }
    $fallback = if ([string]::IsNullOrWhiteSpace($saved)) { $current } else { $saved }
    Write-Step "Step 2/e: The default agent of .\alespec.ps1"
    Write-Host ""
    Write-Host "  ${GRAY}The project has more than one agent platform. .\alespec.ps1 (the project's command line) calls one of them${RESET}"
    Write-Host "  ${GRAY}non-interactively when the plugin setup needs a model; the choice is yours only (not tracked).${RESET}"
    Write-Host ""
    for ($i = 0; $i -lt $options.Count; $i++) {
        $mark = if ($options[$i] -eq $fallback) { " ${GRAY}[default]${RESET}" } else { "" }
        Write-Host "  ${CYAN}$($i + 1))${RESET} $($options[$i])$mark"
    }
    Write-Host ""
    while ($true) {
        Write-Host -NoNewline "  ${MAGENTA}>${RESET} Choice [1-$($options.Count), Enter = default]: "
        $choice = Read-Host
        if ([string]::IsNullOrWhiteSpace($choice)) { $script:DEFAULT_AGENT_CHOICE = $fallback; break }
        $n = 0
        if ([int]::TryParse($choice, [ref]$n) -and $n -ge 1 -and $n -le $options.Count) {
            $script:DEFAULT_AGENT_CHOICE = $options[$n - 1]; break
        }
    }
}

function Ask-SddMode {
    if (-not [string]::IsNullOrWhiteSpace($script:SDD_MODE_CHOICE)) { return }

    # A központosított út csak PR-es, CI-támogatott szolgáltatóval él.
    $no_central = ($script:GIT_PROVIDER_CHOICE -like "bitbucket-*" -or $script:GIT_PROVIDER_CHOICE -eq "local")

    Write-Step "Step 2/d: How does a cycle close?"
    Write-Host ""
    Write-Host "  ${GRAY}This decides whether the code review and the merge run on your machine or on CI/CD.${RESET}"
    Write-Host ""
    $defSdd = "isolated"
    if ($script:DEFAULT_SDD_MODE -eq "centralized" -and -not $no_central) { $defSdd = "centralized" }
    $mIso = ""; $mCen = ""
    if ($defSdd -eq "centralized") { $mCen = " ${GRAY}[default]${RESET}" } else { $mIso = " ${GRAY}[default]${RESET}" }
    Write-Host "  ${CYAN}1)${RESET} Isolated ${GRAY}- everything runs on the developer machine${RESET}$mIso"
    if ($no_central) {
        Write-Host "  ${CYAN}2)${RESET} ${GRAY}○ Centralized - needs GitHub or GitLab (the git provider: $(Get-ProviderLabel $script:GIT_PROVIDER_CHOICE))${RESET}"
    } else {
        Write-Host "  ${CYAN}2)${RESET} Centralized ${GRAY}- after the PR is submitted, the review and the merge run on CI/CD${RESET}$mCen"
    }
    Write-Host ""
    while ($true) {
        Write-Host -NoNewline "  ${MAGENTA}>${RESET} Choice [1-2, Enter = default]: "
        $choice = Read-Host
        if ([string]::IsNullOrWhiteSpace($choice)) { if ($defSdd -eq "centralized") { $choice = "2" } else { $choice = "1" } }
        if ($choice -eq "1") { $script:SDD_MODE_CHOICE = "isolated"; break }
        if ($choice -eq "2") {
            if ($no_central) {
                Write-Warn "Centralized SDD needs GitHub or GitLab - choose 1, or reinstall with another git provider."
                continue
            }
            $script:SDD_MODE_CHOICE = "centralized"; break
        }
        Write-Warn "Please choose 1 or 2."
    }
    Write-Host ""

    if ($script:SDD_MODE_CHOICE -ne "centralized") {
        Write-Success "Cycle end: ${BOLD}isolated${RESET} ${GRAY}(the .ci/ folder is not created)${RESET}"
        return
    }

    if (-not [string]::IsNullOrWhiteSpace($script:CI_AGENT_CHOICE)) { return }

    # Fut-e a keret a CI-ben: szabály alapú zárásnál a PR körét a projekt saját
    # szabályai viszik (kötelező reviewer, saját pipeline) - nincs CI-ágens, nincs belépő.
    Write-Host "  ${WHITE}Will ale-spec run on CI?${RESET}"
    Write-Host ""
    if ($script:TRAINING_MODE) {
        Write-Host "  ${CYAN}1)${RESET} ${GRAY}o Yes, ale-spec - not in training mode: CI would accept a PR on the short training validation${RESET}"
    } else {
        Write-Host "  ${CYAN}1)${RESET} Yes, ale-spec ${GRAY}- an agent on CI runs the review and the validation of the PR, and sets the check${RESET}"
    }
    Write-Host "  ${CYAN}2)${RESET} No, rule-based ${GRAY}- the rules of your platform take the PR (required reviewers, your own pipeline);${RESET}"
    Write-Host "     ${GRAY}no CI agent and no .ci/ entry points; after the merge, /as-finish-pr closes the cycle${RESET}"
    Write-Host ""
    $defRun = ""
    if ($script:DEFAULT_CI_AGENT -eq "none") { $defRun = "2" } elseif ($script:DEFAULT_CI_AGENT) { $defRun = "1" }
    if ($defRun) { Write-Host "  ${GRAY}Enter: [default: $defRun] - the current setting${RESET}" }
    $alespecOnCi = $null
    while ($null -eq $alespecOnCi) {
        Write-Host -NoNewline "  ${MAGENTA}>${RESET} Choice [1-2]: "
        $choice = Read-Host
        if ([string]::IsNullOrWhiteSpace($choice)) { $choice = $defRun }
        switch ($choice) {
            "1" {
                if ($script:TRAINING_MODE) { Write-Warn "In training mode ale-spec does not run on CI - choose 2 (rule-based)." }
                else { $alespecOnCi = $true }
            }
            "2" { $alespecOnCi = $false }
            default { Write-Warn "Please choose 1 or 2." }
        }
    }
    Write-Host ""
    if (-not $alespecOnCi) {
        $script:CI_AGENT_CHOICE = "none"
        Write-Success "Cycle end: ${BOLD}centralized${RESET} · rule-based ${GRAY}(ale-spec does not run on CI)${RESET}"
        return
    }

    Write-Host "  ${WHITE}Which agent should run on CI?${RESET}"
    Write-Host "  ${GRAY}(its command is HARD-WIRED into the .ci/ entry points - to switch, reinstall)${RESET}"
    Write-Host ""
    Write-Host "  ${CYAN}1)${RESET} claude-code  ${GRAY}claude -p ... --permission-mode acceptEdits${RESET}"
    Write-Host "  ${CYAN}2)${RESET} cursor       ${GRAY}cursor-agent -p ... --force${RESET}"
    Write-Host "  ${CYAN}3)${RESET} copilot      ${GRAY}copilot -p ... --allow-all-tools${RESET}"
    Write-Host "  ${CYAN}4)${RESET} antigravity  ${GRAY}agy -p ... --output-format stream-json (rule list on the runner)${RESET}"
    Write-Host "  ${CYAN}5)${RESET} command      ${GRAY}your own command (an event-driven integration of the platform, etc.)${RESET}"
    Write-Host ""
    $knownAgents = @("claude-code", "cursor", "copilot", "antigravity", "command")
    if ($knownAgents -contains $script:DEFAULT_CI_AGENT) { Write-Host "  ${GRAY}Enter: [default: $($script:DEFAULT_CI_AGENT)] - the current setting${RESET}" }
    while ($true) {
        Write-Host -NoNewline "  ${MAGENTA}>${RESET} Choice [1-5]: "
        $choice = Read-Host
        if ([string]::IsNullOrWhiteSpace($choice) -and ($knownAgents -contains $script:DEFAULT_CI_AGENT)) { $script:CI_AGENT_CHOICE = $script:DEFAULT_CI_AGENT; break }
        switch ($choice) {
            "1" { $script:CI_AGENT_CHOICE = "claude-code" }
            "2" { $script:CI_AGENT_CHOICE = "cursor" }
            "3" { $script:CI_AGENT_CHOICE = "copilot" }
            "4" { $script:CI_AGENT_CHOICE = "antigravity" }
            "5" { $script:CI_AGENT_CHOICE = "command" }
            default { Write-Warn "Please choose from 1 to 5." }
        }
        if (-not [string]::IsNullOrWhiteSpace($script:CI_AGENT_CHOICE)) { break }
    }
    Write-Host ""

    if ($script:CI_AGENT_CHOICE -eq "antigravity" -and [string]::IsNullOrWhiteSpace($script:CI_AGENT_PERMISSIONS_CHOICE)) {
        Write-Host "  ${WHITE}The permission mode of agy?${RESET}"
        Write-Host "  ${CYAN}1)${RESET} rules  ${GRAY}rule list in the settings.json of the runner (recommended)${RESET}"
        Write-Host "  ${CYAN}2)${RESET} skip   ${GRAY}--dangerously-skip-permissions - only on a disposable, isolated runner${RESET}"
        Write-Host ""
        while ($true) {
            Write-Host -NoNewline "  ${MAGENTA}>${RESET} Choice [1-2]: "
            $choice = Read-Host
            switch ($choice) {
                "1" { $script:CI_AGENT_PERMISSIONS_CHOICE = "rules" }
                ""  { $script:CI_AGENT_PERMISSIONS_CHOICE = "rules" }
                "2" { $script:CI_AGENT_PERMISSIONS_CHOICE = "skip" }
                default { Write-Warn "Please choose 1 or 2." }
            }
            if (-not [string]::IsNullOrWhiteSpace($script:CI_AGENT_PERMISSIONS_CHOICE)) { break }
        }
        Write-Host ""
    }

    if ($script:CI_AGENT_CHOICE -eq "command") {
        Write-Host "  ${WHITE}What should the command template be?${RESET}"
        Write-Host "  ${GRAY}(the ${BOLD}{prompt}${RESET}${GRAY} placeholder resolves to the text of the skill call)${RESET}"
        Write-Host ""
        if ($script:DEFAULT_CI_AGENT_COMMAND) { Write-Host "  ${GRAY}Enter: [default: $($script:DEFAULT_CI_AGENT_COMMAND)] - the current template${RESET}" }
        while ($true) {
            Write-Host -NoNewline "  ${MAGENTA}>${RESET} Template: "
            $tmpl = Read-Host
            if ([string]::IsNullOrWhiteSpace($tmpl)) { $tmpl = $script:DEFAULT_CI_AGENT_COMMAND }
            if ($tmpl -like "*{prompt}*") { $script:CI_AGENT_COMMAND_CHOICE = $tmpl; break }
            Write-Warn "The template must contain the {prompt} placeholder."
        }
        Write-Host ""
    }

    Write-Success "Cycle end: ${BOLD}centralized${RESET} · CI agent: ${BOLD}$($script:CI_AGENT_CHOICE)${RESET}"
}

# A CI-flagek átadása az install-helper.py-nak. A tömb SOHA nem üres (az
# `--sdd-mode` mindig benne van).
# A gyakorló mód izolált vagy szabály alapú központosított ciklusvéggel él (`-CiAgent none`: az ale-spec
# nem fut a CI-ben). CI-ágenssel a CI a rövid validálással engedne be PR-t — ez itt áll meg, írás előtt.
function Test-TrainingMode {
    $mode = $script:SDD_MODE_CHOICE
    if ([string]::IsNullOrWhiteSpace($mode)) { $mode = "isolated" }
    if ($script:TRAINING_MODE -and $mode -eq "centralized" -and $script:CI_AGENT_CHOICE -ne "none") {
        Write-Error "-TrainingMode with -SddMode centralized only works with -CiAgent none (ale-spec does not run on CI)."
        exit 2
    }
}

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
    # a végső érték (a paraméteré vagy az örökölt) — a helper telepítő ága maga nem örököl
    if (-not [string]::IsNullOrWhiteSpace($script:GIT_PROVIDER_CHOICE)) {
        $args_list += @("--git-provider", $script:GIT_PROVIDER_CHOICE)
    }
    if (-not [string]::IsNullOrWhiteSpace($DocsBaseUrl)) {
        $args_list += @("--docs-base-url", $DocsBaseUrl)
    }
    if (-not [string]::IsNullOrWhiteSpace($DocsUrlTemplate)) {
        $args_list += @("--docs-url-template", $DocsUrlTemplate)
    }
    if ($script:TRAINING_MODE) {
        $args_list += @("--training-mode")
    }
    if (-not [string]::IsNullOrWhiteSpace($script:DEFAULT_AGENT_CHOICE)) {
        $args_list += @("--default-agent", $script:DEFAULT_AGENT_CHOICE)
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
        Write-Error "An error occurred while copying the files!"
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
        Write-Error "Old installation (no file list): delete the framework folders listed above, then install again."
        exit 1
    }

    if ($plan["conflicts"] -ne "0") {
        if ($script:NON_INTERACTIVE) {
            Write-Error "Conflicting files: the framework does not overwrite files of the project, not even with -Force."
            Write-Host "  ${GRAY}Rename the files above (the framework uses their names), or run the"
            Write-Host "  installer interactively and skip them.${RESET}"
            exit 1
        }
        Write-Host -NoNewline "    ${YELLOW}?${RESET} Skip them (the rest of the framework is installed), or abort? [${BOLD}s${RESET}/${BOLD}a${RESET}]: "
        $answer = Read-Host
        if ("$answer".ToLower() -in @("s", "skip", "k", "kihagyás", "kihagyas")) {
            $decision += @("--on-conflict", "skip")
        } else {
            Write-Error "Installation aborted."
            exit 1
        }
    }

    if ($plan["modified"] -ne "0") {
        if ($script:NON_INTERACTIVE) {
            if (-not $script:FORCE_OVERWRITE) {
                Write-Error "Locally modified framework files: not overwritten in non-interactive mode."
                Write-Host "  ${GRAY}Pass ${BOLD}-Force${RESET}${GRAY} if you overwrite them on purpose, or run the"
                Write-Host "  installer interactively and keep them.${RESET}"
                exit 1
            }
            Write-Warn "Overwriting (-Force): the locally modified framework files above."
            $decision += @("--on-modified", "overwrite")
        } else {
            Write-Host -NoNewline "    ${YELLOW}?${RESET} Overwrite all, keep all (the rest is updated), or abort? [${BOLD}o${RESET}/${BOLD}k${RESET}/${BOLD}a${RESET}]: "
            $answer = "$(Read-Host)".ToLower()
            if ($answer -in @("o", "overwrite", "f", "felülírás", "feluliras")) {
                $decision += @("--on-modified", "overwrite")
            } elseif ($answer -in @("k", "keep", "t", "megtartás", "megtartas")) {
                $decision += @("--on-modified", "keep")
            } else {
                Write-Error "Installation aborted."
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
                Write-Warn "Overwriting (-Force): the different Copilot model (the one kept earlier by the project stays; to overwrite: -OnCopilotSettings overwrite)."
                $decision += @("--on-copilot-settings", "overwrite")
            } else {
                Write-Warn "Different Copilot model: kept (non-interactive mode, without -Force). To overwrite: -OnCopilotSettings overwrite or -Force."
            }
        } else {
            Write-Host "    The framework runs the main Copilot session with a cheaper model; the key(s) above say otherwise."
            Write-Host -NoNewline "    ${YELLOW}?${RESET} Overwrite with the framework value (recommended), or keep the project value? [${BOLD}o${RESET}/${BOLD}k${RESET}]: "
            $answer = "$(Read-Host)".ToLower()
            if ($answer -in @("", "o", "overwrite", "f", "felülírás", "feluliras")) {
                $decision += @("--on-copilot-settings", "overwrite-project")
            } elseif ($answer -in @("k", "keep", "t", "megtartás", "megtartas")) {
                $decision += @("--on-copilot-settings", "keep")
            } else {
                Write-Error "Installation aborted."
                exit 1
            }
        }
    }

    Write-Info "Copying files and configuring models..."
    $helper_script = Join-Path $SCRIPT_DIR "prompts/scripts/install-helper.py"
    # A splatting egyertelmu alakja: elobb lokalis valtozoba, aztan @all_args.
    $all_args = $base + $decision
    $pre = $script:PYTHON_PRE
    & $script:PYTHON_EXE @pre $helper_script @all_args
    if ($LASTEXITCODE -eq 0) {
        Write-Success $SuccessMessage
        $script:INSTALL_STATUS = "done"
    } else {
        Write-Error "An error occurred while copying the files!"
        exit 1
    }
}

# ── Eltávolítás (`-Uninstall`) ──────────────────────────────────────────────
# A fájllista alapján: a változatlan keretfájl törlődik, a módosított és a projekt
# fájljai maradnak (listázva). Interaktívan egy kérdés a lista után; nem interaktívan
# megerősítés nélkül fut (csak újratelepítéssel visszahozható fájlt töröl).
function Invoke-Uninstall {
    $base = @($script:PLATFORM_CHOICE, $SCRIPT_DIR, $script:PROJECT_PATH, "--uninstall")
    Write-Step "Uninstall"
    Write-Host ""
    $plan = Invoke-HelperPlan -HelperArgs $base
    if ($plan["missing"] -ne "0") {
        Write-Error "Nothing to remove: there is no ale-spec installation for this platform in this project."
        exit 1
    }
    if ($plan["legacy"] -ne "0") {
        Write-Error "Old installation (no file list): delete the framework folders listed above by hand."
        exit 1
    }
    if (-not $script:NON_INTERACTIVE) {
        Write-Host -NoNewline "    ${YELLOW}?${RESET} Delete the framework files above? [${BOLD}y${RESET}/${BOLD}n${RESET}]: "
        $answer = Read-Host
        if (-not ("$answer".ToLower() -in @("y", "yes", "i", "igen"))) {
            Write-Error "Uninstall aborted."
            exit 1
        }
    }
    $helper_script = Join-Path $SCRIPT_DIR "prompts/scripts/install-helper.py"
    $pre = $script:PYTHON_PRE
    & $script:PYTHON_EXE @pre $helper_script @base
    if ($LASTEXITCODE -eq 0) {
        Invoke-History @("forget", $script:PROJECT_PATH) | ForEach-Object { Write-Host $_ }
        Write-Success "Uninstall complete."
    } else {
        Write-Error "An error occurred during the uninstall!"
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
        Write-Warn "It looks like ${BOLD}${other_name}${RESET} is already installed in this project."
        Write-Host "  ${GRAY}Codex and Antigravity use the shared ${BOLD}.agents/skills/${RESET}${GRAY} folder,"
        Write-Host "  so continuing may overwrite the skills of ${other_name}.${RESET}"
        if ($script:NON_INTERACTIVE) {
            if ($script:FORCE_OVERWRITE) {
                Write-Warn "Continuing (-Force)."
                return
            }
            Write-Error "Stopping in non-interactive mode. Pass -Force if you overwrite on purpose."
            exit 1
        }
        Write-Host -NoNewline "    ${YELLOW}?${RESET} Do you really want to continue? [${BOLD}y${RESET}/${BOLD}n${RESET}]: "
        $answer = Read-Host
        switch ($answer.ToLower()) {
            "y" { return }
            "yes" { return }
            "i" { return }
            "igen" { return }
            default {
                Write-Error "Installation aborted."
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
    Write-Host "  ${BLUE}📦 Installing Antigravity agents and skills${RESET}"
    Write-Separator

    Invoke-HelperInstall -SuccessMessage "Antigravity agents and skills configured and copied successfully!"
}

# ── Claude Code Telepítés ─────────────────────────────────────
function Install-Claude {


    # Agents & Skills
    Write-Host ""
    Write-Host "  ${BLUE}📦 Installing Claude agents and skills (.claude/)${RESET}"
    Write-Separator

    Invoke-HelperInstall -SuccessMessage "Claude agents and skills configured and copied successfully!"
}

# ── GitHub Copilot Telepítés ──────────────────────────────────
function Install-Copilot {


    # Agents & Skills
    Write-Host ""
    Write-Host "  ${BLUE}📦 Installing Copilot agents and skills (.github/)${RESET}"
    Write-Separator

    Invoke-HelperInstall -SuccessMessage "Copilot agents and skills configured and copied successfully!"
}

# ── Cursor Telepítés ──────────────────────────────────────────
function Install-Cursor {


    # Agents & Skills
    Write-Host ""
    Write-Host "  ${BLUE}📦 Installing Cursor subagents and skills (.cursor/)${RESET}"
    Write-Separator

    Invoke-HelperInstall -SuccessMessage "Cursor rules and commands configured and copied successfully!"
}

# ── Codex CLI Telepítés ───────────────────────────────────────
function Install-Codex {

    # Codex ↔ Antigravity kölcsönös kizárás
    Check-MutualExclusion (Join-Path $script:PROJECT_PATH ".agents/agents") "Google Antigravity CLI"

    $codex_folder = Join-Path $script:PROJECT_PATH ".codex"

    # .codex létezik, de nem mappa (stray fájl/hivatkozás)
    if ((Test-Path $codex_folder) -and -not (Test-Path $codex_folder -PathType Container)) {
        Write-Warn "${DIM}$codex_folder${RESET} exists, but it is not a folder (a file or a link)."
        Write-Host "  ${GRAY}For the Codex installation it must be a folder.${RESET}"
        Write-Host -NoNewline "    ${YELLOW}?${RESET} Remove it and create it as a folder? [${BOLD}y${RESET}/${BOLD}n${RESET}]: "
        $codex_rm = Read-Host
        switch ($codex_rm.ToLower()) {
            "y" { Remove-Item -Force $codex_folder }
            "yes" { Remove-Item -Force $codex_folder }
            "i" { Remove-Item -Force $codex_folder }
            "igen" { Remove-Item -Force $codex_folder }
            default {
                Write-Error "Installation aborted. Delete or rename the .codex file, then run again."
                exit 1
            }
        }
    }


    # Agents & Skills
    Write-Host ""
    Write-Host "  ${BLUE}📦 Installing Codex subagents (.codex/agents/) and skills (.agents/skills/)${RESET}"
    Write-Separator

    Invoke-HelperInstall -SuccessMessage "Codex subagents (TOML) and skills configured and copied successfully!"
}

# ── 3. lépés: Másolás és Konfigurálás (Orchestrator) ─────────────────────────
function Install-Platforms {
    Write-Step "Step 3: Installation"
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

    Write-Host "  ${GREEN}${BOLD}🎉 Installation complete!${RESET}"
    Write-Host ""
    Write-Host "  ${WHITE}Project:${RESET}  ${BOLD}$($script:PROJECT_PATH)${RESET}"

    # ── Nyelvi visszajelzés (12.3 / LG2) ──
    # Ez az EGYETLEN hely, ahol a felhasználó szembesül a nyelvi választásával:
    # a projektbe semmilyen nyelvi mező nem kerül (LG17).
    $pl = Get-LangLabel $script:PROMPT_LANG_CHOICE
    $jl = Get-LangLabel $script:PROJECT_LANG_CHOICE
    Write-Host "  ${WHITE}Prompt language:${RESET}  ${BOLD}$pl${RESET} ${GRAY}(what the agent reads)${RESET}"
    Write-Host "  ${WHITE}Project language:${RESET} ${BOLD}$jl${RESET} ${GRAY}(what the agent writes: spec.md, plan.md, reports, answers)${RESET}"
    Write-Host ""
    Write-Host "  ${YELLOW}⚠${RESET}  ${GRAY}Both languages are ${BOLD}hard-wired${RESET}${GRAY} into the installed prompts."
    Write-Host "     The project has no language setting, so switching is only possible by ${BOLD}reinstalling${RESET}${GRAY}.${RESET}"

    # ── A git-szolgáltató ──
    Write-Host ""
    if (-not [string]::IsNullOrWhiteSpace($script:GIT_PROVIDER_CHOICE)) {
        $kept = ""
        if ($script:GIT_PROVIDER_KEPT) { $kept = " ${GRAY}(kept from the previous installation)${RESET}" }
        Write-Host "  ${WHITE}Git provider:${RESET} ${BOLD}$(Get-ProviderLabel $script:GIT_PROVIDER_CHOICE)${RESET}$kept"
    } else {
        Write-Host "  ${WHITE}Git provider:${RESET} ${BOLD}not decided${RESET} ${GRAY}(/as-project-setup asks; to set it: -GitProvider)${RESET}"
    }

    # ── A ciklusvég üzemmódja ──
    # Ugyanaz a logika, mint a nyelveknél: a projektbe nem kerül `CI agent` mező,
    # tehát a felhasználó utólag sehol nem tudja megnézni, mit választott.
    if ($script:SDD_MODE_CHOICE -eq "centralized") {
        Write-Host ""
        if ($script:CI_AGENT_CHOICE -eq "none") {
            Write-Host "  ${WHITE}Cycle end:${RESET} ${BOLD}centralized${RESET} ${GRAY}(after the PR, the rules of the platform take it)${RESET}"
            Write-Host "  ${WHITE}CI agent:${RESET}  ${BOLD}none${RESET} ${GRAY}(rule-based: ale-spec does not run on CI, the rules of the platform take the PR)${RESET}"
        } else {
            Write-Host "  ${WHITE}Cycle end:${RESET} ${BOLD}centralized${RESET} ${GRAY}(the review and the merge run on CI/CD)${RESET}"
            Write-Host "  ${WHITE}CI agent:${RESET}  ${BOLD}$($script:CI_AGENT_CHOICE)${RESET} ${GRAY}(hard-wired into the ${BOLD}.ci/${RESET}${GRAY} entry points)${RESET}"
        }
        if ($script:CI_AGENT_CHOICE -eq "antigravity") {
            $perm = $script:CI_AGENT_PERMISSIONS_CHOICE
            if ([string]::IsNullOrWhiteSpace($perm)) { $perm = "rules" }
            Write-Host "  ${WHITE}Permissions:${RESET} ${BOLD}${perm}${RESET} ${GRAY}(the commands of the project: AS_CI_ALLOWED_COMMANDS)${RESET}"
        }
        Write-Host ""
        Write-Host "  ${GRAY}The ${DIM}$($script:PROJECT_PATH)/.ci/${RESET}${GRAY} folder is ${BOLD}owned by the framework${RESET}${GRAY} - it is overwritten on reinstall,"
        Write-Host "  so do not edit it. What is yours (secrets, runner pool, organization rules)"
        Write-Host "  lives in the pipeline file, which the installer ${BOLD}never overwrites${RESET}${GRAY}.${RESET}"
    }

    # ── Gyakorló mód ──
    if ($script:TRAINING_MODE) {
        Write-Host ""
        Write-Host "  ${RED}${BOLD}TRAINING MODE — DO NOT USE IN PRODUCTION. 02–05, quick-flow, 07-validate and validate-quick-flow are the short training versions (the model decides instead of asking; at most two validation rounds; open items are accepted).${RESET}"
    }

    if ($script:PLATFORM_CHOICE -like "antigravity*") {
        $agent_format = "agent.md"
        $agent_label = "Google Antigravity CLI"
        if ($script:PLATFORM_CHOICE -eq "antigravity-legacy") {
            $agent_format = "agent.json"
            $agent_label = "Google Antigravity CLI — legacy (deprecated)"
        }
        Write-Host "  ${WHITE}Platform:${RESET} ${BOLD}$agent_label${RESET}"
        Write-Host ""
        Write-Host "  ${GRAY}The installed structure:${RESET}"
        Write-Host "  ${DIM}$($script:PROJECT_PATH)/.agents/"
        Write-Host "  ├── agents/        ${CYAN}(<name>/$agent_format — agent definitions with model configuration)${RESET}${DIM}"
        Write-Host "  └── skills/        ${CYAN}(phase skills, SKILL.md)${RESET}"
        Write-Host ""
        Write-Separator
        Write-Host ""
        Write-Host "  ${GRAY}To start, launch the Antigravity CLI in your project,"
        Write-Host "  and ask it to run the ${CYAN}as-project-setup${GRAY} skill.${RESET}"
    } elseif ($script:PLATFORM_CHOICE -eq "claude") {
        Write-Host "  ${WHITE}Platform:${RESET} ${BOLD}Claude Code${RESET}"
        Write-Host ""
        Write-Host "  ${GRAY}The installed structure:${RESET}"
        Write-Host "  ${DIM}$($script:PROJECT_PATH)/.claude/"
        Write-Host "  ├── agents/        ${CYAN}(agent MD files with model configuration)${RESET}${DIM}"
        Write-Host "  └── skills/        ${CYAN}(phase skills, SKILL.md)${RESET}"
        Write-Host ""
        Write-Separator
        Write-Host ""
        Write-Host "  ${GRAY}To start, launch Claude Code in your project,"
        Write-Host "  and run the ${CYAN}as-project-setup${GRAY} skill.${RESET}"
    } elseif ($script:PLATFORM_CHOICE -eq "cursor") {
        Write-Host "  ${WHITE}Platform:${RESET} ${BOLD}Cursor${RESET}"
        Write-Host ""
        Write-Host "  ${GRAY}The installed structure:${RESET}"
        Write-Host "  ${DIM}$($script:PROJECT_PATH)/.cursor/"
        Write-Host "  ├── agents/        ${CYAN}(subagent MD files with model + effort + readonly configuration)${RESET}${DIM}"
        Write-Host "  └── skills/        ${CYAN}(phase skills, SKILL.md)${RESET}"
        Write-Host ""
        Write-Host "  ${DIM}${GRAY}Note: the ``model`` field of a subagent takes effect natively; ``effort`` is"
        Write-Host "  a visible recommendation (Cursor skips frontmatter keys it does not know).${RESET}"
        Write-Host ""
        Write-Separator
        Write-Host ""
        Write-Host "  ${GRAY}To start, launch the Cursor Agent CLI (${CYAN}agent${GRAY}) in your project,"
        Write-Host "  and ask it to run the ${CYAN}as-project-setup${GRAY} skill.${RESET}"
    } elseif ($script:PLATFORM_CHOICE -eq "codex") {
        Write-Host "  ${WHITE}Platform:${RESET} ${BOLD}Codex CLI${RESET}"
        Write-Host ""
        Write-Host "  ${GRAY}The installed structure:${RESET}"
        Write-Host "  ${DIM}$($script:PROJECT_PATH)/.codex/"
        Write-Host "  ├── agents/        ${CYAN}(subagent TOML files with model + reasoning-effort + sandbox configuration)${RESET}${DIM}"
        Write-Host "  └── scripts/       ${CYAN}(helper scripts)${RESET}${DIM}"
        Write-Host "  $($script:PROJECT_PATH)/.agents/"
        Write-Host "  └── skills/        ${CYAN}(skill SKILL.md files — Codex reads the project skills from here)${RESET}"
        Write-Host ""
        Write-Host "  ${DIM}${GRAY}Note: the ``model`` and ``model_reasoning_effort`` fields of a subagent"
        Write-Host "  take effect natively. The skills use the .agents/skills/ folder SHARED with"
        Write-Host "  Antigravity — only one of the two can be installed into the same project.${RESET}"
        Write-Host ""
        Write-Separator
        Write-Host ""
        Write-Host "  ${GRAY}To start, launch the Codex CLI in your project,"
        Write-Host "  and ask it to run the ${CYAN}as-project-setup${GRAY} skill.${RESET}"
    } else {
        Write-Host "  ${WHITE}Platform:${RESET} ${BOLD}GitHub Copilot (CLI & IDE)${RESET}"
        Write-Host ""
        Write-Host "  ${GRAY}The installed structure:${RESET}"
        Write-Host "  ${DIM}$($script:PROJECT_PATH)/.github/"
        Write-Host "  ├── agents/        ${CYAN}(*.agent.md files with model configuration)${RESET}${DIM}"
        Write-Host "  └── skills/        ${CYAN}(phase skills, as-<name>/SKILL.md)${RESET}"
        Write-Host ""
        Write-Separator
        Write-Host ""
        Write-Host "  ${GRAY}To start, in the Copilot Chat window or in the Copilot CLI"
        Write-Host "  call the ${CYAN}/as-project-setup${GRAY} skill!${RESET}"
    }
    # A futó ágens-munkamenetek a skilleket és az ágenseket csak induláskor töltik be.
    Write-Host ""
    Write-Host "  ${ORANGE}${BOLD}⚠  RESTART EVERY AGENT in the target project.${RESET}"
    Write-Host "  ${GRAY}Running agent sessions (CLI and IDE chat windows) load the skills and agents only when they"
    Write-Host "  start: close them and start them again in ${BOLD}$($script:PROJECT_PATH)${RESET}${GRAY}.${RESET}"
    Write-Host ""
}

# ── Főprogram ───────────────────────────────────────────────────────────────
# ── Használat (LG20) ────────────────────────────────────────────────────────
function Show-Usage {
    Write-Host @"
AleSpec installer

Usage:
  .\install.ps1                       interactive mode (unchanged, this is the default)
  .\install.ps1 [parameters]          non-interactive / partly pre-filled mode

Parameters:
  -Platform <name>       claude | codex | antigravity | cursor | copilot
                         | antigravity-legacy (deprecated: agent.json, for agy CLIs
                         before 1.2.11 - only with -Force)
  -PromptLang <lang>     hu | en    - the language of the agent INSTRUCTIONS (default: en)
  -ProjectLang <lang>    hu | en    - what the agent WRITES into the project  (default: en)
  -Path <path>           the folder of the target project
  -Force                 overwrites the locally modified framework files (without it,
                         non-interactive mode STOPS); it does not overwrite the
                         conflicting files of the project either; it overwrites a different
                         Copilot model, but not the one the project kept earlier
  -OnCopilotSettings <overwrite|keep>
                         a different model / effortLevel key in .github/copilot/settings.json:
                         overwrite - the framework value (the kept one too), keep -
                         the project value stays, permanently; stronger than -Force
  -Uninstall             removes the platform based on the file list (the modified
                         framework files and the files of the project stay); without
                         -Platform and -Path it asks interactively; when no agent is
                         left in the project, it is taken off the list of installations
  -UpdateAll             updates every ale-spec installation on this machine (the list in
                         the `history` file of this clone), each with its own settings, without
                         questions; with -Path only the agents of that project. At the end it
                         lists what was not updated and why (old installation, conflicting or
                         locally modified framework files, newer than the source). Only -Path
                         can go with it.
  -SddMode <mode>        isolated | centralized                      (default: isolated)
                         `centralized` creates the `.ci/` folder
  -CiAgent <name>        claude-code | cursor | copilot | antigravity | command | none
                         REQUIRED with `-SddMode centralized`.
                         'none' = rule-based: ale-spec does not run on CI, the rules of
                         the platform take the PR ('.ci/' holds only a README).
                         'antigravity' is the 'agy' CLI ('agy -p', 1.2.11+).
  -CiAgentCommand <s>    the command template of the `command` branch, with the `{prompt}` placeholder
  -CiAgentPermissions <m> rules | skip   (default: rules; only with '-CiAgent antigravity')
                         rules: a rule list merged into the settings.json of the runner
                         (the commands of the project: AS_CI_ALLOWED_COMMANDS env var);
                         skip: --dangerously-skip-permissions - only on a disposable,
                         isolated runner, with a narrow set of secrets
  -GitProvider <name>    github | gitlab | bitbucket-cloud | bitbucket-server | local
                         where the git repository is hosted (azure: not implemented yet).
                         Without it the value of the previous installation is kept; if
                         there is none, it is not decided, and /as-project-setup asks.
                         '-SddMode centralized' needs github or gitlab.
  -TrainingMode          training mode: 02–05, quick-flow, 07-validate and validate-quick-flow are
                         installed in a short version (a short fix loop, at most two rounds) that runs in
                         minutes; every cycle file gets a red warning. Isolated, or
                         centralized only with -CiAgent none; a reinstall without it brings back the full
                         versions. Not for real projects.
  -DefaultAgent <p>      claude | antigravity | codex | copilot | cursor — the agent .\alespec.ps1 calls
                         non-interactively (the plugin setup's model calls); stored per developer in
                         .alespec-env\agent.local.env (not tracked). Without it, with a second platform
                         in the project, the interactive installer asks; otherwise the first installed one.
  -DocsBaseUrl <URL>     the base of the documentation links in the closing messages
                         (default: https://github.com/alerant; also via the
                         environment variable ALESPEC_DOCS_BASE_URL)
  -DocsUrlTemplate <s>   the full link template, overrides the GitHub form:
                         with the {ref}, {lang}, {page}, {anchor} placeholders
  -Help                  this help

Notes:
  If you give NO parameter at all, the interactive path runs. If this clone has already installed
  ale-spec somewhere on this machine, it first asks: 1. install into a new project ·
  2. update the existing installations in bulk (settings unchanged) · 3. reinstall one
  project with new settings. Every installation (with -Path too) goes onto the list; the
  environment variable ALESPEC_NO_HISTORY=1 switches the list off.
  The two language settings are INDEPENDENT, and they are HARD-WIRED into the
  installed prompts - they can only be changed later by reinstalling. The same
  holds for the CI agent: its command is hard-wired into the `.ci/` entry points,
  it is not read from `conventions.md`.

Examples:
  .\install.ps1 -Platform claude -PromptLang en -ProjectLang hu -Path C:\project
  .\install.ps1 -Uninstall -Platform claude -Path C:\project
  .\install.ps1 -UpdateAll
  .\install.ps1 -UpdateAll -Path C:\project
  .\install.ps1 -Platform claude -Path C:\training-project -TrainingMode
  .\install.ps1 -Platform claude -Path . -Force -SddMode centralized -CiAgent claude-code -GitProvider gitlab
"@
}

# A param() blokk értékeinek átvétele a script-scope állapotba (LG20).
function Initialize-FromParams {
    if ($Help) { Show-Usage; exit 0 }

    if (-not [string]::IsNullOrWhiteSpace($Platform))    { $script:PLATFORM_CHOICE = $Platform;     $script:NON_INTERACTIVE = $true }
    if (-not [string]::IsNullOrWhiteSpace($PromptLang))  { $script:PROMPT_LANG_CHOICE = $PromptLang; $script:NON_INTERACTIVE = $true }
    if (-not [string]::IsNullOrWhiteSpace($ProjectLang)) { $script:PROJECT_LANG_CHOICE = $ProjectLang; $script:NON_INTERACTIVE = $true }
    if ($Force) { $script:FORCE_OVERWRITE = $true; $script:NON_INTERACTIVE = $true }
    if ($TrainingMode) { $script:TRAINING_MODE = $true }
    if (-not [string]::IsNullOrWhiteSpace($DefaultAgent)) { $script:DEFAULT_AGENT_CHOICE = $DefaultAgent; $script:NON_INTERACTIVE = $true }
    if ($OnCopilotSettings) { $script:COPILOT_SETTINGS_CHOICE = $OnCopilotSettings; $script:NON_INTERACTIVE = $true }
    # Az `-UpdateAll` minden telepítést a SAJÁT beállításaival frissít: más telepítési paraméter
    # mellette ellentmondás (a `-Path` egy projektre szűkít).
    if ($UpdateAll) {
        $other = "$Platform$PromptLang$ProjectLang$SddMode$CiAgent$CiAgentCommand$CiAgentPermissions$GitProvider$DefaultAgent$OnCopilotSettings"
        if ($other -or $Uninstall -or $TrainingMode -or $Force) {
            Write-Error "-UpdateAll keeps the settings of every installation: it can only be combined with -Path."
            exit 2
        }
        $script:NON_INTERACTIVE = $true
    }

    if (-not [string]::IsNullOrWhiteSpace($SddMode))        { $script:SDD_MODE_CHOICE = $SddMode;               $script:NON_INTERACTIVE = $true }
    if (-not [string]::IsNullOrWhiteSpace($CiAgent))        { $script:CI_AGENT_CHOICE = $CiAgent;               $script:NON_INTERACTIVE = $true }
    if (-not [string]::IsNullOrWhiteSpace($CiAgentCommand)) { $script:CI_AGENT_COMMAND_CHOICE = $CiAgentCommand; $script:NON_INTERACTIVE = $true }
    if (-not [string]::IsNullOrWhiteSpace($CiAgentPermissions)) { $script:CI_AGENT_PERMISSIONS_CHOICE = $CiAgentPermissions; $script:NON_INTERACTIVE = $true }
    if (-not [string]::IsNullOrWhiteSpace($GitProvider)) {
        if ($GitProvider -eq "azure") {
            Write-Error "Azure DevOps is not implemented yet."
            exit 2
        }
        $script:GIT_PROVIDER_CHOICE = $GitProvider
        $script:NON_INTERACTIVE = $true
    }

    if (-not [string]::IsNullOrWhiteSpace($Path)) {
        if (-not (Test-Path $Path -PathType Container)) {
            Write-Error "The given target project does not exist: $Path"
            exit 2
        }
        $script:PROJECT_PATH = (Resolve-Path $Path).Path
        $script:NON_INTERACTIVE = $true
    }

    # Nem interaktív módban a hiányzó nyelvi értékek a defaultra esnek (LG7).
    if ($script:NON_INTERACTIVE) {
        if ([string]::IsNullOrWhiteSpace($script:PROMPT_LANG_CHOICE))  { $script:PROMPT_LANG_CHOICE = "en" }
        if ([string]::IsNullOrWhiteSpace($script:PROJECT_LANG_CHOICE)) { $script:PROJECT_LANG_CHOICE = "en" }
        # A biztonságos irány az alapértelmezés: a hallgatás IZOLÁLT utat
        # jelent, tehát a `.ci/` nem jön létre magától.
        if ([string]::IsNullOrWhiteSpace($script:SDD_MODE_CHOICE))     { $script:SDD_MODE_CHOICE = "isolated" }
    }

    # A hibát ITT kapjuk el, nem éles PR-en.
    if ($script:SDD_MODE_CHOICE -eq "centralized" -and
        [string]::IsNullOrWhiteSpace($script:CI_AGENT_CHOICE) -and $script:NON_INTERACTIVE) {
        Write-Error "With -SddMode centralized, -CiAgent is required (claude-code | cursor | copilot | antigravity | command | none)."
        exit 2
    }
    if ($script:SDD_MODE_CHOICE -ne "centralized" -and
        -not [string]::IsNullOrWhiteSpace($script:CI_AGENT_CHOICE)) {
        Write-Error "-CiAgent only makes sense with -SddMode centralized."
        exit 2
    }
    if (-not [string]::IsNullOrWhiteSpace($script:CI_AGENT_PERMISSIONS_CHOICE) -and
        -not [string]::IsNullOrWhiteSpace($script:CI_AGENT_CHOICE) -and $script:CI_AGENT_CHOICE -ne "antigravity") {
        Write-Error "-CiAgentPermissions only makes sense with -CiAgent antigravity."
        exit 2
    }
    if (-not [string]::IsNullOrWhiteSpace($script:CI_AGENT_PERMISSIONS_CHOICE) -and $script:SDD_MODE_CHOICE -ne "centralized") {
        Write-Error "-CiAgentPermissions only makes sense with -SddMode centralized -CiAgent antigravity."
        exit 2
    }
    if (-not [string]::IsNullOrWhiteSpace($script:CI_AGENT_COMMAND_CHOICE) -and $script:CI_AGENT_CHOICE -eq "none") {
        Write-Error "-CiAgentCommand only makes sense with -CiAgent command (with none, ale-spec does not run on CI)."
        exit 2
    }
    if ($script:CI_AGENT_CHOICE -eq "command" -and
        [string]::IsNullOrWhiteSpace($script:CI_AGENT_COMMAND_CHOICE) -and $script:NON_INTERACTIVE) {
        Write-Error "With -CiAgent command, -CiAgentCommand is required (with the {prompt} placeholder)."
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
        # Nincs benne dupla idézőjel: a Windows PowerShell 5.1 kiveszi a natív parancs argumentumából.
        $probe = 'import sys; print(str(sys.version_info[0]) + chr(46) + str(sys.version_info[1])); sys.exit(0 if sys.version_info >= (3, 9) else 1)'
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
        Write-Error "Python is too old ($tooOld) — the framework needs at least Python 3.9."
    } else {
        Write-Error "Python was not found on the system!"
    }
    Write-Host "  ${GRAY}Please install Python (at least 3.9) to continue! The commands tried: $($candidates -join ', ')${RESET}"
    exit 1
}

# The other tools of the framework (after Python): from the table of the install helper
# (`--check-prereqs`, the `.sh` calls the same). It never stops: `warn` → a warning, `info` → information
# (only for the PDF export). Without arguments the general tools; after the choices the agent and the provider.
function Test-Prerequisites {
    param([string[]]$ChoiceArgs = @())
    $helper_script = Join-Path $SCRIPT_DIR "prompts/scripts/install-helper.py"
    $pre = $script:PYTHON_PRE
    $env:PYTHONIOENCODING = "utf-8"
    $old = $null
    try { $old = [Console]::OutputEncoding; [Console]::OutputEncoding = New-Object System.Text.UTF8Encoding $false } catch { }
    try {
        $lines = @(& $script:PYTHON_EXE @pre $helper_script --check-prereqs @ChoiceArgs 2>$null)
    } catch {
        $lines = @()
    } finally {
        if ($null -ne $old) { try { [Console]::OutputEncoding = $old } catch { } }
    }
    foreach ($line in $lines) {
        $parts = "$line" -split "`t", 2
        if ($parts.Count -lt 2) { continue }
        if ($parts[0] -eq "info") { Write-Info $parts[1] } else { Write-Warn $parts[1] }
    }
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

    if ($UpdateAll) {
        Show-Logo
        Invoke-UpdateAll
    }

    Show-Logo
    Show-Welcome
    Test-Prerequisites
    if (-not $script:NON_INTERACTIVE) { Invoke-OpeningMenu }
    if ([string]::IsNullOrWhiteSpace($script:PROJECT_PATH)) { Ask-ProjectPath }
    if ([string]::IsNullOrWhiteSpace($script:PLATFORM_CHOICE)) { Ask-AgentPlatform }
    Get-ProviderQuery
    Ask-Languages
    Ask-GitProvider
    Test-GitProvider
    Ask-SddMode
    Test-TrainingMode
    Test-GitProvider
    $choice = @($script:PLATFORM_CHOICE)
    if (-not [string]::IsNullOrWhiteSpace($script:GIT_PROVIDER_CHOICE)) { $choice += $script:GIT_PROVIDER_CHOICE }
    Test-Prerequisites -ChoiceArgs $choice
    Ask-DefaultAgent
    Build-HelperCiArgs
    Install-Platforms
    # Minden telepítés a gépen lévő telepítések listájára kerül, legutóbbiként (lásd `history`
    # fájl); a tesztek az `ALESPEC_NO_HISTORY=1`-gyel kapcsolják ki.
    if (-not [string]::IsNullOrWhiteSpace($script:PROJECT_PATH)) { Save-History -Path $script:PROJECT_PATH }
    Show-Summary
}

Main
