# T1′ — az `install.ps1` ágai (Pester 5, a `tests/Containerfile` képében). Minden eset
# fölött egy `# @case` sor mondja meg, mit fed le (a `T0/completeness` ebből számol):
# switches= paraméterek · errors= a hibaüzenet állandó eleje (`|`-vel több) · platforms= ·
# ci=. Az eset-azonosító a T1 (`bats`) párjáé.

BeforeAll {
    function Get-Cs([string]$Key) {
        $d = Get-Content (Join-Path $script:PROJ '.github/copilot/settings.json') -Raw | ConvertFrom-Json
        return $d.$Key
    }
    function Get-CsMark([string]$Key) {
        $d = Get-Reg '.github/alespec-install.json'
        if (-not $d.copilot_settings) { return $null }
        return $d.copilot_settings.$Key.state
    }
    function Set-Cs([string]$Json) {
        New-Item -ItemType Directory -Force -Path (Join-Path $script:PROJ '.github/copilot') | Out-Null
        Set-Content (Join-Path $script:PROJ '.github/copilot/settings.json') $Json
    }
    $script:REPO = if ($env:ALESPEC_REPO) { $env:ALESPEC_REPO } else { '/repo' }

    function New-TempDir {
        $d = Join-Path ([IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString())
        New-Item -ItemType Directory -Path $d | Out-Null
        return $d
    }

    # A forrás másolata: a telepítő a saját mappájába írja a `history` fájlt.
    function New-Source {
        $s = New-TempDir
        foreach ($x in 'prompts', 'docs', 'install.ps1', 'install.sh', 'VERSION', '.gitattributes') {
            Copy-Item -Recurse -Path (Join-Path $script:REPO $x) -Destination $s
        }
        return $s
    }

    function Strip([string]$t) { return ($t -replace "`e\[[0-9;]*m", '') }

    # A telepítő futtatása külön `pwsh` folyamatban; a kilépési kód és a kimenet.
    function Invoke-Install {
        param([string[]]$ArgList = @(), [string[]]$Stdin = $null, [hashtable]$Env = @{})
        $saved = @{}
        foreach ($k in $Env.Keys) { $saved[$k] = [Environment]::GetEnvironmentVariable($k); [Environment]::SetEnvironmentVariable($k, $Env[$k]) }
        try {
            # Minden futás kap standard bemenetet (üresen is), és időkorlátot: egy interaktív
            # kérdés a bemenet vége után sem akaszthatja meg a tesztet.
            $in = if ($null -ne $Stdin) { ($Stdin -join "`n") + "`n" } else { "" }
            $pwsh = Join-Path $PSHOME 'pwsh'
            $out = $in | & /usr/bin/timeout 60 $pwsh -NoProfile -File $script:INSTALL @ArgList 2>&1 | Out-String
            $code = $LASTEXITCODE
        } finally {
            foreach ($k in $saved.Keys) { [Environment]::SetEnvironmentVariable($k, $saved[$k]) }
        }
        # Az őr: a telepítő felülete angol — a kimenetben nem állhat magyar ékezetes betű.
        $plain = Strip $out
        $hu = @($plain -split "`n" | Where-Object { $_ -cmatch '[áéíóöőúüűÁÉÍÓÖŐÚÜŰ]' })
        if ($hu.Count -gt 0) { throw "magyar szöveg a telepítő kimenetében: $($hu[0..([Math]::Min(4, $hu.Count - 1))] -join ' | ')" }
        return [pscustomobject]@{ Code = $code; Out = $plain }
    }

    # A narrow `PATH` for the prerequisite check (the `prereq_path` of the `.sh`): Python and the basic tools,
    # in place of `git` (if asked) a fake old one.
    function New-PrereqPath([switch]$OldGit) {
        $bin = New-TempDir
        foreach ($t in 'python3', 'bash', 'env', 'chmod', 'timeout', 'uname') {
            $src = (Get-Command $t -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1).Source
            if ($src) { & ln -sf $src (Join-Path $bin $t) }
        }
        if ($OldGit) {
            Set-Content -Path (Join-Path $bin 'git') -Value "#!/bin/sh`necho `"git version 2.20.1`""
            & chmod +x (Join-Path $bin 'git')
        }
        return $bin
    }

    # A célprojekt egy nyilvántartása (`alespec-install.json`), objektumként.
    function Get-Reg([string]$Rel) { return Get-Content (Join-Path $script:PROJ $Rel) -Raw | ConvertFrom-Json }

    # A fa összes fájljának hash-e, egy szövegben (az „érintetlen” próbához).
    function Get-TreeHash([string]$Dir) {
        return (Get-ChildItem -Recurse -File -Force $Dir | Sort-Object FullName |
                ForEach-Object { "$($_.FullName) $((Get-FileHash -Algorithm SHA256 $_.FullName).Hash)" }) -join "`n"
    }

    # A nyilvántartás `git_provider` mezője (`nincs`, ha a kulcs hiányzik).
    function Get-Provider([string]$Rel) {
        $d = Get-Reg $Rel
        if ($d.PSObject.Properties.Name -contains 'git_provider') { return $d.git_provider }
        return 'nincs'
    }

    # Hány `.ci/` belépőben áll pontosan ez a `CI_PROVIDER` sor.
    function Get-CiProviderCount([string]$Value) {
        return @(Get-ChildItem (Join-Path $script:PROJ '.ci') -Filter '*.sh' |
                 Where-Object { (Get-Content $_.FullName) -contains "CI_PROVIDER=`"$Value`"" }).Count
    }

    # Egy szöveg cseréje egy fájlban (a kézi szerkesztés próbáihoz).
    function Edit-File([string]$Rel, [string]$Pattern, [string]$Replacement) {
        $p = Join-Path $script:PROJ $Rel
        Set-Content -Path $p -NoNewline -Value ((Get-Content $p -Raw) -replace $Pattern, $Replacement)
    }

    # A helper csak olvasó lekérdezése (`PROVIDER inherited=… ci=… ci_agent=…`).
    function Get-ProviderLine([string]$Platform) {
        return ((& python3 (Join-Path $script:SRC 'prompts/scripts/install-helper.py') --print-git-provider $script:PROJ $Platform) | Out-String).Trim()
    }

    # A projekt fájljainak hash-e a nyilvántartások nélkül (az `installed_at` minden telepítéskor változik).
    function Get-ProjHash([string]$Dir) {
        return (Get-ChildItem -Recurse -File -Force $Dir | Where-Object { $_.Name -ne 'alespec-install.json' } |
                Sort-Object FullName |
                ForEach-Object { "$($_.FullName) $((Get-FileHash -Algorithm SHA256 $_.FullName).Hash)" }) -join "`n"
    }

    # A lista be (`HIST_ON`), és a menü átirányított bemenettel (`KEYS_ON`).
    $script:HIST_ON = @{ ALESPEC_NO_HISTORY = '' }
    $script:KEYS_ON = @{ ALESPEC_NO_HISTORY = ''; ALESPEC_KEYS_FROM_STDIN = '1' }

    # Két telepített projekt a listán (a `PROJ` claude, gyakorló módban; a `PROJ2` cursor, hu/hu).
    function Set-TwoProjects {
        $script:PROJ2 = New-TempDir
        $r = Invoke-Install -ArgList @('-Platform', 'claude', '-Path', $script:PROJ, '-TrainingMode') -Env $script:HIST_ON
        if ($r.Code -ne 0) { throw "a telepítés bukott: $($r.Out)" }
        $r = Invoke-Install -ArgList @('-Platform', 'cursor', '-Path', $script:PROJ2, '-PromptLang', 'hu', '-ProjectLang', 'hu') -Env $script:HIST_ON
        if ($r.Code -ne 0) { throw "a telepítés bukott: $($r.Out)" }
    }

    function Install-Ok([string[]]$ArgList) {
        $r = Invoke-Install -ArgList ($ArgList + @('-Path', $script:PROJ))
        if ($r.Code -ne 0) { throw "a telepítés bukott (rc=$($r.Code)):`n$($r.Out)" }
        return $r
    }
}

Describe 'install.ps1' {

    BeforeEach {
        $script:SRC = New-Source
        $script:PROJ = New-TempDir
        $script:INSTALL = Join-Path $script:SRC 'install.ps1'
        # a gépen lévő telepítések listája alapból ki; a listát mérő esetek kapcsolják be
        $env:ALESPEC_NO_HISTORY = '1'
    }

    # ── -Platform ────────────────────────────────────────────────────────────

    # @case T1-001 switches=Platform,Path,PromptLang,ProjectLang platforms=claude
    It 'T1-001 -Platform claude: telepít, a fa a helyén' {
        Install-Ok @('-Platform', 'claude', '-PromptLang', 'en', '-ProjectLang', 'hu') | Out-Null
        Join-Path $PROJ '.claude/skills/as-07-validate/SKILL.md' | Should -Exist
        Join-Path $PROJ '.claude/agents/as-reviewer.md' | Should -Exist
        Join-Path $PROJ '.ci' | Should -Not -Exist
    }

    # @case T1-002 switches=Platform
    It 'T1-002 -Platform érték nélkül → hiba' {
        $r = Invoke-Install -ArgList @('-Platform')
        $r.Code | Should -Not -Be 0
        $r.Out | Should -Match "Missing an argument for parameter 'Platform'"
    }

    # @case T1-003 switches=Platform
    It 'T1-003 -Platform ismeretlen → hiba' {
        $r = Invoke-Install -ArgList @('-Platform', 'nope', '-Path', $PROJ)
        $r.Code | Should -Not -Be 0
        $r.Out | Should -Match 'does not belong to the set'
    }

    # @case T1-004 switches=Platform platforms=codex
    It 'T1-004 -Platform codex' {
        Install-Ok @('-Platform', 'codex') | Out-Null
        Join-Path $PROJ '.codex/agents/as-reviewer.toml' | Should -Exist
    }

    # @case T1-005 switches=Platform platforms=antigravity
    It 'T1-005 -Platform antigravity' {
        Install-Ok @('-Platform', 'antigravity') | Out-Null
        Join-Path $PROJ '.agents/agents/as-reviewer/agent.md' | Should -Exist
    }

    # @case T1-006 switches=Platform platforms=cursor
    It 'T1-006 -Platform cursor' {
        Install-Ok @('-Platform', 'cursor') | Out-Null
        Join-Path $PROJ '.cursor/agents/as-reviewer.md' | Should -Exist
    }

    # @case T1-007 switches=Platform platforms=copilot
    It 'T1-007 -Platform copilot' {
        Install-Ok @('-Platform', 'copilot') | Out-Null
        Join-Path $PROJ '.github/agents/as-reviewer.agent.md' | Should -Exist
    }

    # @case T1-008 switches=Platform platforms=antigravity-legacy
    It 'T1-008 -Platform antigravity-legacy -Force nélkül → exit 2' {
        $r = Invoke-Install -ArgList @('-Platform', 'antigravity-legacy', '-Path', $PROJ)
        $r.Code | Should -Be 2
        $r.Out | Should -Match 'can only be installed with -Force'
    }

    # @case T1-009 switches=Platform,Force platforms=antigravity-legacy
    It 'T1-009 -Platform antigravity-legacy -Force → agent.json' {
        Install-Ok @('-Platform', 'antigravity-legacy', '-Force') | Out-Null
        Join-Path $PROJ '.agents/agents/as-reviewer/agent.json' | Should -Exist
    }

    # ── a nyelvek ────────────────────────────────────────────────────────────

    # @case T1-010 switches=PromptLang,ProjectLang
    It 'T1-010 -PromptLang hu -ProjectLang en' {
        Install-Ok @('-Platform', 'claude', '-PromptLang', 'hu', '-ProjectLang', 'en') | Out-Null
        Get-Content (Join-Path $PROJ '.claude/scripts/lang-keys.json') -Raw | Should -Match '"lang": "en"'
        Get-Content (Join-Path $PROJ '.claude/skills/as-cycle-status/SKILL.md') -Raw | Should -Match 'Ciklus'
    }

    # @case T1-011 switches=PromptLang
    It 'T1-011 -PromptLang érték nélkül → hiba' {
        $r = Invoke-Install -ArgList @('-PromptLang')
        $r.Code | Should -Not -Be 0
        $r.Out | Should -Match "Missing an argument for parameter 'PromptLang'"
    }

    # @case T1-012 switches=PromptLang
    It 'T1-012 -PromptLang de → hiba' {
        $r = Invoke-Install -ArgList @('-PromptLang', 'de', '-Platform', 'claude', '-Path', $PROJ)
        $r.Code | Should -Not -Be 0
        $r.Out | Should -Match 'does not belong to the set'
    }

    # @case T1-013 switches=ProjectLang
    It 'T1-013 -ProjectLang érték nélkül → hiba' {
        $r = Invoke-Install -ArgList @('-ProjectLang')
        $r.Code | Should -Not -Be 0
        $r.Out | Should -Match "Missing an argument for parameter 'ProjectLang'"
    }

    # @case T1-014 switches=ProjectLang
    It 'T1-014 -ProjectLang fr → hiba' {
        $r = Invoke-Install -ArgList @('-ProjectLang', 'fr', '-Platform', 'claude', '-Path', $PROJ)
        $r.Code | Should -Not -Be 0
        $r.Out | Should -Match 'does not belong to the set'
    }

    # @case T1-015 switches=Platform,Path
    It 'T1-015 nem interaktív alapértelmezés: projekt en, izolált' {
        $r = Install-Ok @('-Platform', 'claude')
        # a záró üzenet: minden ágenst újra kell indítani a célprojektben
        $r.Out | Should -Match 'RESTART EVERY AGENT in the target project\.'
        Get-Content (Join-Path $PROJ '.claude/scripts/lang-keys.json') -Raw | Should -Match '"lang": "en"'
        Join-Path $PROJ '.ci' | Should -Not -Exist
    }

    # ── -Path és -Force ──────────────────────────────────────────────────────

    # @case T1-016 switches=Path
    It 'T1-016 -Path érték nélkül → hiba' {
        $r = Invoke-Install -ArgList @('-Platform', 'claude', '-Path')
        $r.Code | Should -Not -Be 0
        $r.Out | Should -Match "Missing an argument for parameter 'Path'"
    }

    # @case T1-017 switches=Path errors="The given target project does not exist:"
    It 'T1-017 -Path nem létező mappa → exit 2' {
        $r = Invoke-Install -ArgList @('-Platform', 'claude', '-Path', (Join-Path $PROJ 'nincs'))
        $r.Code | Should -Be 2
        $r.Out | Should -Match 'The given target project does not exist:'
    }

    # @case T1-018 switches=Force errors="Locally modified framework files: not overwritten in non-interactive mode." platforms=copilot
    It 'T1-018 helyben módosított keretfájl: -Force nélkül megáll, a fájl nevével, érintetlen' {
        Install-Ok @('-Platform', 'claude') | Out-Null
        Install-Ok @('-Platform', 'claude') | Out-Null
        Set-Content (Join-Path $PROJ '.claude/skills/as-version/SKILL.md') 'saját'
        $r = Invoke-Install -ArgList @('-Platform', 'claude', '-Path', $PROJ)
        $r.Code | Should -Be 1
        $r.Out | Should -Match 'Locally modified framework files: not overwritten in non-interactive mode.'
        $r.Out | Should -Match ([regex]::Escape('.claude/skills/as-version/SKILL.md'))
        (Get-Content (Join-Path $PROJ '.claude/skills/as-version/SKILL.md') -Raw).Trim() | Should -Be 'saját'
        Set-Content (Join-Path $PROJ '.alespec-secrets/README.md') 'saját'
        $r = Invoke-Install -ArgList @('-Platform', 'copilot', '-Path', $PROJ)
        $r.Code | Should -Be 1
        $r.Out | Should -Match ([regex]::Escape('.alespec-secrets/README.md'))
        Join-Path $PROJ '.github/alespec-install.json' | Should -Not -Exist
    }

    # @case T1-019 switches=Force
    It 'T1-019 helyben módosított keretfájl -Force-szal: felülírja, a napló kiírja' {
        Install-Ok @('-Platform', 'claude') | Out-Null
        Set-Content (Join-Path $PROJ '.claude/skills/as-version/SKILL.md') 'saját'
        $r = Install-Ok @('-Platform', 'claude', '-Force')
        $r.Out | Should -Match ([regex]::Escape('Overwritten (locally modified framework file): .claude/skills/as-version/SKILL.md'))
        (Get-Content (Join-Path $PROJ '.claude/skills/as-version/SKILL.md') -Raw).Trim() | Should -Not -Be 'saját'
    }

    # ── a ciklusvég üzemmódja és a CI-ágens ──────────────────────────────────

    # @case T1-020 switches=SddMode,CiAgent ci=claude-code
    It 'T1-020 -SddMode centralized -CiAgent claude-code → .ci/ bedrótozva' {
        Install-Ok @('-Platform', 'claude', '-SddMode', 'centralized', '-CiAgent', 'claude-code') | Out-Null
        Get-Content (Join-Path $PROJ '.ci/ci-run-skill.sh') -Raw | Should -Match '(?m)^CI_AGENT="claude-code"'
    }

    # @case T1-021 switches=SddMode
    It 'T1-021 -SddMode érték nélkül → hiba' {
        $r = Invoke-Install -ArgList @('-SddMode')
        $r.Code | Should -Not -Be 0
        $r.Out | Should -Match "Missing an argument for parameter 'SddMode'"
    }

    # @case T1-022 switches=SddMode
    It 'T1-022 -SddMode ismeretlen → hiba' {
        $r = Invoke-Install -ArgList @('-SddMode', 'hybrid', '-Platform', 'claude', '-Path', $PROJ)
        $r.Code | Should -Not -Be 0
        $r.Out | Should -Match 'does not belong to the set'
    }

    # @case T1-023 switches=SddMode errors="With -SddMode centralized, -CiAgent is required"
    It 'T1-023 centralized -CiAgent nélkül → exit 2' {
        $r = Invoke-Install -ArgList @('-Platform', 'claude', '-Path', $PROJ, '-SddMode', 'centralized')
        $r.Code | Should -Be 2
        $r.Out | Should -Match 'With -SddMode centralized, -CiAgent is required'
    }

    # @case T1-024 switches=CiAgent
    It 'T1-024 -CiAgent érték nélkül → hiba' {
        $r = Invoke-Install -ArgList @('-CiAgent')
        $r.Code | Should -Not -Be 0
        $r.Out | Should -Match "Missing an argument for parameter 'CiAgent'"
    }

    # @case T1-025 switches=CiAgent
    It 'T1-025 -CiAgent ismeretlen → hiba' {
        $r = Invoke-Install -ArgList @('-Platform', 'claude', '-Path', $PROJ, '-SddMode', 'centralized', '-CiAgent', 'gemini')
        $r.Code | Should -Not -Be 0
        $r.Out | Should -Match 'does not belong to the set'
    }

    # @case T1-026 switches=CiAgent errors="-CiAgent only makes sense with -SddMode centralized."
    It 'T1-026 -CiAgent izolált módban → exit 2' {
        $r = Invoke-Install -ArgList @('-Platform', 'claude', '-Path', $PROJ, '-CiAgent', 'cursor')
        $r.Code | Should -Be 2
        $r.Out | Should -Match '-CiAgent only makes sense with -SddMode centralized.'
    }

    # @case T1-027 switches=CiAgent ci=cursor
    It 'T1-027 -CiAgent cursor' {
        Install-Ok @('-Platform', 'cursor', '-SddMode', 'centralized', '-CiAgent', 'cursor') | Out-Null
        Get-Content (Join-Path $PROJ '.ci/ci-run-skill.sh') -Raw | Should -Match '(?m)^CI_AGENT="cursor"'
    }

    # @case T1-028 switches=CiAgent ci=copilot
    It 'T1-028 -CiAgent copilot' {
        Install-Ok @('-Platform', 'copilot', '-SddMode', 'centralized', '-CiAgent', 'copilot') | Out-Null
        Get-Content (Join-Path $PROJ '.ci/ci-run-skill.sh') -Raw | Should -Match '(?m)^CI_AGENT="copilot"'
    }

    # @case T1-029 switches=CiAgent,CiAgentPermissions ci=antigravity
    It 'T1-029 -CiAgent antigravity: az engedély-mód alapból rules' {
        Install-Ok @('-Platform', 'antigravity', '-SddMode', 'centralized', '-CiAgent', 'antigravity') | Out-Null
        $body = Get-Content (Join-Path $PROJ '.ci/ci-run-skill.sh') -Raw
        $body | Should -Match '(?m)^CI_AGENT="antigravity"'
        $body | Should -Match '(?m)^CI_AGENT_PERMISSIONS="rules"'
    }

    # @case T1-030 switches=CiAgent,CiAgentCommand ci=command
    It 'T1-030 -CiAgent command sablonnal' {
        Install-Ok @('-Platform', 'claude', '-SddMode', 'centralized', '-CiAgent', 'command', '-CiAgentCommand', 'mytool run {prompt}') | Out-Null
        Get-Content (Join-Path $PROJ '.ci/ci-run-skill.sh') -Raw | Should -Match 'mytool run \{prompt\}'
    }

    # @case T1-031 switches=CiAgentCommand
    It 'T1-031 -CiAgentCommand érték nélkül → hiba' {
        $r = Invoke-Install -ArgList @('-CiAgentCommand')
        $r.Code | Should -Not -Be 0
        $r.Out | Should -Match "Missing an argument for parameter 'CiAgentCommand'"
    }

    # @case T1-032 switches=CiAgentCommand errors="With -CiAgent command, -CiAgentCommand is required"
    It 'T1-032 -CiAgent command sablon nélkül → exit 2' {
        $r = Invoke-Install -ArgList @('-Platform', 'claude', '-Path', $PROJ, '-SddMode', 'centralized', '-CiAgent', 'command')
        $r.Code | Should -Be 2
        $r.Out | Should -Match 'With -CiAgent command, -CiAgentCommand is required'
    }

    # @case T1-033 switches=CiAgentCommand errors="An error occurred while copying the files!"
    It 'T1-033 -CiAgentCommand {prompt} nélkül → a telepítő megáll' {
        $r = Invoke-Install -ArgList @('-Platform', 'claude', '-Path', $PROJ, '-SddMode', 'centralized', '-CiAgent', 'command', '-CiAgentCommand', 'mytool run')
        $r.Code | Should -Be 1
        $r.Out | Should -Match 'An error occurred while copying the files!'
    }

    # @case T1-034 switches=CiAgentPermissions ci=antigravity
    It 'T1-034 -CiAgentPermissions skip' {
        Install-Ok @('-Platform', 'antigravity', '-SddMode', 'centralized', '-CiAgent', 'antigravity', '-CiAgentPermissions', 'skip') | Out-Null
        Get-Content (Join-Path $PROJ '.ci/ci-run-skill.sh') -Raw | Should -Match '(?m)^CI_AGENT_PERMISSIONS="skip"'
    }

    # @case T1-035 switches=CiAgentPermissions
    It 'T1-035 -CiAgentPermissions érték nélkül → hiba' {
        $r = Invoke-Install -ArgList @('-CiAgentPermissions')
        $r.Code | Should -Not -Be 0
        $r.Out | Should -Match "Missing an argument for parameter 'CiAgentPermissions'"
    }

    # @case T1-036 switches=CiAgentPermissions
    It 'T1-036 -CiAgentPermissions ismeretlen → hiba' {
        $r = Invoke-Install -ArgList @('-CiAgentPermissions', 'all')
        $r.Code | Should -Not -Be 0
        $r.Out | Should -Match 'does not belong to the set'
    }

    # @case T1-037 switches=CiAgentPermissions errors="-CiAgentPermissions only makes sense with -CiAgent antigravity."
    It 'T1-037 -CiAgentPermissions nem antigravity ágon → exit 2' {
        $r = Invoke-Install -ArgList @('-Platform', 'claude', '-Path', $PROJ, '-SddMode', 'centralized', '-CiAgent', 'claude-code', '-CiAgentPermissions', 'skip')
        $r.Code | Should -Be 2
        $r.Out | Should -Match '-CiAgentPermissions only makes sense with -CiAgent antigravity.'
    }

    # @case T1-038 switches=CiAgentPermissions errors="-CiAgentPermissions only makes sense with -SddMode centralized -CiAgent antigravity."
    It 'T1-038 -CiAgentPermissions izolált módban → exit 2' {
        $r = Invoke-Install -ArgList @('-Platform', 'claude', '-Path', $PROJ, '-CiAgentPermissions', 'rules')
        $r.Code | Should -Be 2
        $r.Out | Should -Match '-CiAgentPermissions only makes sense with -SddMode centralized -CiAgent antigravity.'
    }

    # ── a dokumentáció-linkek ────────────────────────────────────────────────

    # @case T1-039 switches=DocsBaseUrl
    It 'T1-039 -DocsBaseUrl: a linkek az új alapra mutatnak' {
        Install-Ok @('-Platform', 'claude', '-DocsBaseUrl', 'https://git.example.org/team') | Out-Null
        (Get-ChildItem -Recurse (Join-Path $PROJ '.claude/skills') -Filter SKILL.md | Select-String 'https://git.example.org/team/ale-spec/').Count | Should -BeGreaterThan 0
    }

    # @case T1-040 switches=DocsBaseUrl
    It 'T1-040 -DocsBaseUrl érték nélkül → hiba' {
        $r = Invoke-Install -ArgList @('-DocsBaseUrl')
        $r.Code | Should -Not -Be 0
        $r.Out | Should -Match "Missing an argument for parameter 'DocsBaseUrl'"
    }

    # @case T1-041 switches=DocsUrlTemplate
    It 'T1-041 -DocsUrlTemplate: a teljes link-sablon' {
        Install-Ok @('-Platform', 'claude', '-DocsUrlTemplate', 'https://gitlab.example/x/ale-spec/-/blob/{ref}/docs/{lang}/{page}.md#{anchor}') | Out-Null
        (Get-ChildItem -Recurse (Join-Path $PROJ '.claude/skills') -Filter SKILL.md | Select-String 'https://gitlab.example/x/ale-spec/-/blob/').Count | Should -BeGreaterThan 0
    }

    # @case T1-042 switches=DocsUrlTemplate
    It 'T1-042 -DocsUrlTemplate érték nélkül → hiba' {
        $r = Invoke-Install -ArgList @('-DocsUrlTemplate')
        $r.Code | Should -Not -Be 0
        $r.Out | Should -Match "Missing an argument for parameter 'DocsUrlTemplate'"
    }

    # @case T1-043 switches=DocsUrlTemplate errors="An error occurred while copying the files!"
    It 'T1-043 -DocsUrlTemplate ismeretlen helyőrzővel → a telepítő megáll' {
        $r = Invoke-Install -ArgList @('-Platform', 'claude', '-Path', $PROJ, '-DocsUrlTemplate', 'https://x/{nope}/{page}')
        $r.Code | Should -Be 1
        $r.Out | Should -Match 'contains an unknown placeholder: \{nope\}'
    }

    # ── súgó és ismeretlen paraméter ─────────────────────────────────────────

    # @case T1-044 switches=Help
    It 'T1-044 -Help → a súgó, exit 0' {
        $r = Invoke-Install -ArgList @('-Help')
        $r.Code | Should -Be 0
        $r.Out | Should -Match '-CiAgentPermissions'
    }

    # @case T1-045
    It 'T1-045 ismeretlen paraméter → hiba' {
        $r = Invoke-Install -ArgList @('-NincsIlyen', 'x')
        $r.Code | Should -Not -Be 0
        $r.Out | Should -Match 'A parameter cannot be found'
    }

    # ── interaktív menük (a válaszok a standard bemenetről) ──────────────────

    # @case T1-050 platforms=claude
    It 'T1-050 interaktív út; history' {
        $r = Invoke-Install -Stdin @($PROJ, '4', '', '', '', '') -Env $script:HIST_ON
        $r.Code | Should -Be 0
        Join-Path $PROJ '.claude/skills/as-07-validate/SKILL.md' | Should -Exist
        $h = Get-Content (Join-Path $SRC 'history')
        $h | Should -Contain "PROJECT=$PROJ"
        $h | Should -Contain "LAST=$PROJ"
    }

    # @case T1-118 platforms=claude
    It 'T1-118 interaktív: a célmappa git-tárolójából felismert szolgáltató: DETECTED, és az Enter ezt választja' {
        & git -C $PROJ init -q
        & git -C $PROJ remote add origin 'git@github.com:acme/shop.git'
        $r = Invoke-Install -Stdin @($PROJ, '4', '', '', '', '')
        $r.Code | Should -Be 0
        $r.Out | Should -Match 'GitHub DETECTED'
        $r.Out | Should -Not -Match 'GitLab DETECTED'
        $r.Out | Should -Match 'Enter: \[default: GitHub — detected\]'
        $r.Out | Should -Match 'Git provider: GitHub'
        & git -C $PROJ remote remove origin
        $r = Invoke-Install -Stdin @($PROJ, '4', '', '', '', '')
        $r.Out | Should -Match 'Local \(no PR\) DETECTED'
        $r.Out | Should -Match 'Git provider: Local \(no PR\)'
    }

    # @case T1-120 switches=CiAgent errors="-CiAgentCommand only makes sense with -CiAgent command"
    It 'T1-120 -CiAgent none mellett -CiAgentCommand → exit 2' {
        $r = Invoke-Install -ArgList @('-Platform', 'claude', '-Path', $PROJ, '-SddMode', 'centralized', '-CiAgent', 'none', '-CiAgentCommand', 'x {prompt}')
        $r.Code | Should -Be 2
        $r.Out | Should -Match '-CiAgentCommand only makes sense with -CiAgent command'
    }

    # @case T1-122 switches=TrainingMode platforms=claude
    It 'T1-122 -TrainingMode interaktívan: központosított → a CI-ágens nem választható, szabály alapú' {
        $r = Invoke-Install -ArgList @('-TrainingMode') -Stdin @($PROJ, '4', '', '', '1', '2', '1', '2')
        $r.Code | Should -Be 0
        $r.Out | Should -Match 'not in training mode'
        $r.Out | Should -Match ([regex]::Escape('In training mode ale-spec does not run on CI - choose 2 (rule-based).'))
        $r.Out | Should -Match 'rule-based'
        (Get-Content (Join-Path $PROJ '.ci/README.md')) -contains 'CI_AGENT="none"' | Should -BeTrue
        (Get-Content (Join-Path $PROJ '.claude/alespec-install.json') -Raw) | Should -Match '"training_mode": true'
    }

    # @case T1-123 switches=DefaultAgent platforms=claude,copilot errors="is not installed in this project"
    It 'T1-123 -DefaultAgent: a választás az agent.local.env-be (nem követett); nem telepített → exit 1; interaktívan csak második platformnál kérdez' {
        $envFile = Join-Path $PROJ '.alespec-env/agent.local.env'
        $r = Invoke-Install -ArgList @('-Platform', 'claude', '-Path', $PROJ, '-DefaultAgent', 'copilot')
        $r.Code | Should -Be 1
        $r.Out | Should -Match '--default-agent copilot is not installed in this project'
        Test-Path $envFile | Should -BeFalse
        # egy platform: nincs kérdés, és nincs fájl
        $r = Invoke-Install -Stdin @($PROJ, '4', '', '', '', '')
        $r.Code | Should -Be 0
        $r.Out | Should -Not -Match 'The default agent of'
        Test-Path $envFile | Should -BeFalse
        (Get-Reg '.claude/alespec-install.json').ci_agent.model | Should -Not -BeNullOrEmpty
        # második platform nem interaktívan: a választás a fájlba, a .gitignore-ba a sor
        $r = Invoke-Install -ArgList @('-Platform', 'copilot', '-Path', $PROJ, '-DefaultAgent', 'copilot')
        $r.Code | Should -Be 0
        $r.Out | Should -Match 'Default agent of \./alespec: copilot'
        (Get-Content $envFile) | Should -Contain 'ALESPEC_DEFAULT_AGENT=copilot'
        (Get-Content (Join-Path $PROJ '.gitignore')) | Should -Contain '.alespec-env/agent.local.env'
        # interaktívan, két platformmal: kérdez; az 1 a telepítendő (claude)
        $r = Invoke-Install -Stdin @($PROJ, '4', '', '', '', '', '1')
        $r.Code | Should -Be 0
        $r.Out | Should -Match 'The default agent of'
        (Get-Content $envFile) | Should -Contain 'ALESPEC_DEFAULT_AGENT=claude'
        @((Get-Content $envFile) | Where-Object { $_ -like 'ALESPEC_DEFAULT_AGENT=*' }).Count | Should -Be 1
    }

    # @case T1-121 platforms=claude
    It 'T1-121 interaktív: központosított → szabály alapú (L35-D14): a .ci/-ben csak a README, CI_AGENT="none"' {
        $r = Invoke-Install -Stdin @($PROJ, '4', '', '', '1', '2', '2')
        $r.Code | Should -Be 0
        $r.Out | Should -Match 'Will ale-spec run on CI\?'
        $r.Out | Should -Match 'rule-based'
        Test-Path (Join-Path $PROJ '.ci/README.md') | Should -BeTrue
        Test-Path (Join-Path $PROJ '.ci/ci-run-skill.sh') | Should -BeFalse
        (Get-Content (Join-Path $PROJ '.ci/README.md')) -contains 'CI_AGENT="none"' | Should -BeTrue
    }

    # @case T1-119 platforms=claude
    It 'T1-119 interaktív: a célmappában már telepített platform sora: Already installed (<verzió>)' {
        Install-Ok @('-Platform', 'claude') | Out-Null
        $r = Invoke-Install -Stdin @($PROJ, '4', '', '', '', '')
        $r.Code | Should -Be 0
        $r.Out | Should -Match 'Claude Code Already installed \('
        $r.Out | Should -Not -Match 'Cursor Already installed'
        $r.Out | Should -Not -Match 'Codex CLI Already installed'
    }

    # @case T1-051 errors="The folder does not exist:"
    It 'T1-051 interaktív: nem létező, majd létező mappa' {
        $r = Invoke-Install -Stdin @((Join-Path $PROJ 'nincs'), $PROJ, '4', '', '', '', '')
        $r.Code | Should -Be 0
        $r.Out | Should -Match 'The folder does not exist:'
    }

    # @case T1-052 errors="You cannot install AleSpec into itself!"
    It 'T1-052 interaktív: a keret saját mappája célként' {
        $r = Invoke-Install -Stdin @($SRC, $PROJ, '4', '', '', '', '')
        $r.Code | Should -Be 0
        $r.Out | Should -Match 'You cannot install AleSpec into itself!'
    }

    # @case T1-053
    It 'T1-053 history: Enter = a legutóbbi hely; a megszűnt hely jelezve' {
        Set-Content (Join-Path $SRC 'history') "LAST_PROJECT_PATH=$PROJ"
        $r = Invoke-Install -Stdin @('', '4', '', '', '', '') -Env $script:HIST_ON
        $r.Code | Should -Be 0
        $r.Out | Should -Match 'Last installation location'
        Join-Path $PROJ '.claude/skills' | Should -Exist
        Set-Content (Join-Path $SRC 'history') "LAST_PROJECT_PATH=$(Join-Path $PROJ 'torolve')"
        Remove-Item -Recurse -Force (Join-Path $PROJ '.claude')
        $r = Invoke-Install -Stdin @($PROJ, '4', '', '', '', '') -Env $script:HIST_ON
        $r.Code | Should -Be 0
        $r.Out | Should -Match 'The last installation location no longer exists'
    }

    # @case T1-054
    It 'T1-054 interaktív: a Gemini CLI még nincs kész → exit 0' {
        $r = Invoke-Install -Stdin @($PROJ, '3')
        $r.Code | Should -Be 0
        $r.Out | Should -Match 'Not implemented yet.'
    }

    # @case T1-055 platforms=antigravity-legacy
    It 'T1-055 interaktív: a régi Antigravity-sor megerősítéssel' {
        $r = Invoke-Install -Stdin @($PROJ, '2', 'n', '9', '2', 'y', '', '', '', '')
        $r.Code | Should -Be 0
        $r.Out | Should -Match 'Please choose a number from 1 to 7.'
        Join-Path $PROJ '.agents/agents/as-reviewer/agent.json' | Should -Exist
    }

    # @case T1-056
    It 'T1-056 interaktív: magyar prompt, angol projekt' {
        $r = Invoke-Install -Stdin @($PROJ, '4', 'x', '2', '1', '', '')
        $r.Code | Should -Be 0
        $r.Out | Should -Match 'Please choose 1 or 2.'
        Get-Content (Join-Path $PROJ '.claude/scripts/lang-keys.json') -Raw | Should -Match '"lang": "en"'
    }

    # @case T1-057 ci=antigravity
    It 'T1-057 interaktív: központosított, antigravity, skip engedély' {
        $r = Invoke-Install -Stdin @($PROJ, '1', '', '', '', '2', '1', '4', '2')
        $r.Code | Should -Be 0
        $body = Get-Content (Join-Path $PROJ '.ci/ci-run-skill.sh') -Raw
        $body | Should -Match '(?m)^CI_AGENT="antigravity"'
        $body | Should -Match '(?m)^CI_AGENT_PERMISSIONS="skip"'
    }

    # @case T1-058 ci=command
    It 'T1-058 interaktív: command ág, a sablon {prompt} nélkül nem fogadható el' {
        $r = Invoke-Install -Stdin @($PROJ, '4', '', '', '', '2', '1', '7', '5', 'tool run', 'tool run {prompt}')
        $r.Code | Should -Be 0
        $r.Out | Should -Match 'The template must contain the \{prompt\} placeholder.'
        Get-Content (Join-Path $PROJ '.ci/ci-run-skill.sh') -Raw | Should -Match 'tool run \{prompt\}'
    }

    # @case T1-059 errors="Installation aborted."
    It 'T1-059 interaktív, helyben módosított keretfájl: megtartás, megszakítás, felülírás' {
        Install-Ok @('-Platform', 'claude') | Out-Null
        Set-Content (Join-Path $PROJ '.claude/skills/as-version/SKILL.md') 'saját'
        $r = Invoke-Install -Stdin @($PROJ, '4', '', '', '', '', 'k')
        $r.Code | Should -Be 0
        $r.Out | Should -Match ([regex]::Escape('Kept (locally modified framework file): .claude/skills/as-version/SKILL.md'))
        (Get-Content (Join-Path $PROJ '.claude/skills/as-version/SKILL.md') -Raw).Trim() | Should -Be 'saját'
        $r = Invoke-Install -Stdin @($PROJ, '4', '', '', '', '', 'a')
        $r.Code | Should -Be 1
        $r.Out | Should -Match 'Installation aborted.'
        $r = Invoke-Install -Stdin @($PROJ, '4', '', '', '', '', 'o')
        $r.Code | Should -Be 0
        (Get-Content (Join-Path $PROJ '.claude/skills/as-version/SKILL.md') -Raw).Trim() | Should -Not -Be 'saját'
    }

    # @case T1-060 errors="Stopping in non-interactive mode. Pass -Force if you overwrite on purpose.|Installation aborted." platforms=codex,antigravity
    It 'T1-060 Codex ↔ Antigravity kizárás' {
        Install-Ok @('-Platform', 'antigravity') | Out-Null
        $r = Invoke-Install -ArgList @('-Platform', 'codex', '-Path', $PROJ)
        $r.Code | Should -Be 1
        $r.Out | Should -Match 'Stopping in non-interactive mode.'
        $r = Invoke-Install -Stdin @($PROJ, '7', '', '', '', '', '', 'n')
        $r.Code | Should -Be 1
        $r.Out | Should -Match 'Installation aborted.'
        Install-Ok @('-Platform', 'codex', '-Force') | Out-Null
        Join-Path $PROJ '.codex/agents/as-reviewer.toml' | Should -Exist
    }

    # @case T1-061 errors="Installation aborted. Delete or rename the .codex file, then run again." platforms=codex
    It 'T1-061 .codex fájl (nem mappa)' {
        New-Item -ItemType File -Path (Join-Path $PROJ '.codex') | Out-Null
        $r = Invoke-Install -Stdin @($PROJ, '7', '', '', '', '', 'n')
        $r.Code | Should -Be 1
        $r.Out | Should -Match 'Delete or rename the .codex file'
        $r = Invoke-Install -Stdin @($PROJ, '7', '', '', '', '', 'y')
        $r.Code | Should -Be 0
        Join-Path $PROJ '.codex/agents' | Should -Exist
    }

    # @case T1-062 errors="Python was not found on the system!"
    It 'T1-062 Python nélkül → a telepítő megáll' {
        $empty = New-TempDir
        $r = Invoke-Install -ArgList @('-Platform', 'claude', '-Path', $PROJ) -Env @{ PATH = $empty }
        $r.Code | Should -Be 1
        $r.Out | Should -Match 'Python was not found on the system!'
    }

    # @case T1-063 errors="Python is too old"
    It 'T1-063 a 3.8-as Python elutasítva, a minimum megnevezve' {
        $bin = New-TempDir
        Set-Content -Path (Join-Path $bin 'python3') -Value "#!/bin/sh`necho 3.8`nexit 1"
        & chmod +x (Join-Path $bin 'python3')
        $r = Invoke-Install -ArgList @('-Platform', 'claude', '-Path', $PROJ) -Env @{ PATH = "$($bin):/usr/bin:/bin" }
        $r.Code | Should -Be 1
        $r.Out | Should -Match 'Python is too old'
        $r.Out | Should -Match '3\.9'
    }

    # @case T1-129 errors="Prerequisite too old|Prerequisite missing|Optional tool missing" platforms=copilot
    It 'T1-129 prerequisites: old git, missing agent, provider, container and export commands → warnings, the install runs' {
        $bin = New-PrereqPath -OldGit
        $r = Invoke-Install -ArgList @('-Platform', 'copilot', '-GitProvider', 'github', '-Path', $PROJ) -Env @{ PATH = $bin }
        $r.Code | Should -Be 0
        $r.Out | Should -Match ([regex]::Escape('Prerequisite too old — git 2.20.1 (minimum 2.23)'))
        $r.Out | Should -Match ([regex]::Escape('Prerequisite missing — podman or docker: not found'))
        $r.Out | Should -Match ([regex]::Escape('Optional tool missing — pandoc: not found'))
        $r.Out | Should -Match ([regex]::Escape('Prerequisite missing — copilot: not found'))
        $r.Out | Should -Match ([regex]::Escape('Install: npm install -g @github/copilot'))
        $r.Out | Should -Match ([regex]::Escape('Prerequisite missing — gh: not found'))
        $r.Out | Should -Match 'Installation complete!'
    }

    # @case T1-130 errors="Prerequisite missing" platforms=claude
    It 'T1-130 prerequisites: without git the install warns about the No-VCS mode, and runs' {
        $bin = New-PrereqPath
        $r = Invoke-Install -ArgList @('-Platform', 'claude', '-Path', $PROJ) -Env @{ PATH = $bin }
        $r.Code | Should -Be 0
        $r.Out | Should -Match ([regex]::Escape('Prerequisite missing — git: not found (minimum 2.23)'))
        $r.Out | Should -Match 'No-VCS mode'
        $r.Out | Should -Match ([regex]::Escape('Prerequisite missing — claude: not found'))
        $r.Out | Should -Match 'Installation complete!'
    }

    # @case T1-064 platforms=claude
    It 'T1-064 a működő Python választva (py -3), a telepített fában a hívás-előtagja' {
        $bin = New-TempDir
        $py = (Get-Command python3).Source
        Set-Content -Path (Join-Path $bin 'py') -Value ("#!/bin/sh`n[ `"`$1`" = `"-3`" ] && shift`nexec $py `"`$@`"")
        & chmod +x (Join-Path $bin 'py')
        foreach ($t in 'git', 'bash', 'env', 'chmod', 'timeout') {
            $src = (Get-Command $t -ErrorAction SilentlyContinue).Source
            if ($src) { & ln -sf $src (Join-Path $bin $t) }
        }
        $r = Invoke-Install -ArgList @('-Platform', 'claude', '-Path', $PROJ) -Env @{ PATH = $bin }
        $r.Code | Should -Be 0
        $skills = Join-Path $PROJ '.claude/skills'
        (Get-ChildItem -Recurse -File $skills | Select-String -SimpleMatch 'py -3 .claude/scripts/' | Measure-Object).Count | Should -BeGreaterThan 0
        (Get-ChildItem -Recurse -File $skills | Select-String -SimpleMatch 'python3 .claude/scripts/' | Measure-Object).Count | Should -Be 0
    }

    # ── a CI-belépők (tokenköltség nélkül) ───────────────────────────────────

    # @case T1-070 ci=claude-code
    It 'T1-070 ci-status.sh: szolgáltató nélkül → exit 2' {
        Install-Ok @('-Platform', 'claude', '-SddMode', 'centralized', '-CiAgent', 'claude-code') | Out-Null
        Push-Location $PROJ
        try { $out = & env -u GITHUB_ACTIONS -u TF_BUILD -u GH_TOKEN -u GITHUB_TOKEN PATH=/usr/bin:/bin bash .ci/ci-status.sh --query 2>&1 | Out-String; $code = $LASTEXITCODE }
        finally { Pop-Location }
        $code | Should -Be 2
        $out | Should -Match 'AS_PROVIDER=github\|gitlab\|azure'
    }

    # @case T1-071 ci=claude-code
    It 'T1-071 ci-status.sh: GitHub token nélkül → exit 2' {
        Install-Ok @('-Platform', 'claude', '-SddMode', 'centralized', '-CiAgent', 'claude-code') | Out-Null
        Push-Location $PROJ
        try { $out = & env -u GH_TOKEN -u GITHUB_TOKEN AS_PROVIDER=github bash .ci/ci-status.sh success --sha deadbeef 2>&1 | Out-String; $code = $LASTEXITCODE }
        finally { Pop-Location }
        $code | Should -Be 2
        # a futtatón `gh` sincs (a konténerben) vagy nincs token — mindkettő megnevezett exit 2
        $out | Should -Match 'GH_TOKEN|`gh`'
    }

    # @case T1-072 ci=claude-code
    It 'T1-072 ci-status.sh: ismeretlen argumentum → exit 2' {
        Install-Ok @('-Platform', 'claude', '-SddMode', 'centralized', '-CiAgent', 'claude-code') | Out-Null
        Push-Location $PROJ
        try { & bash .ci/ci-status.sh --nincs 2>&1 | Out-Null; $code = $LASTEXITCODE }
        finally { Pop-Location }
        $code | Should -Be 2
    }

    # @case T1-073 ci=command
    It 'T1-073 ci-run-skill.sh: a lezárt kérdés nem állít meg, a futás alatt írt igen' {
        Install-Ok @('-Platform', 'claude', '-SddMode', 'centralized', '-CiAgent', 'command', '-CiAgentCommand', 'true {prompt}') | Out-Null
        $bin = New-TempDir
        Set-Content -Path (Join-Path $bin 'gh') -Value "#!/bin/sh`necho OPEN"
        & chmod +x (Join-Path $bin 'gh')
        Push-Location $PROJ
        try {
            New-Item -ItemType Directory -Force -Path 'specs/cycle-01-x' | Out-Null
            Set-Content -Path 'specs/cycle-01-x/doc-sync-questions.md' -Value '- [x] Q01 — lezárva → (a)'
            & env "PATH=$($bin):$($env:PATH)" bash .ci/ci-run-skill.sh as-create-pr specs/cycle-01-x 2>&1 | Out-Null; $code1 = $LASTEXITCODE
            # a `conventions.md` `CI agent command` mezője felülbírálja a bedrótozott sablont
            Set-Content -Path 'conventions.md' -Value @('## Review and merge', '', '- **CI agent command:** printf "%s\n" "Kérdés: melyik?" >> specs/cycle-01-x/create-pr-questions.md; true {prompt}')
            $out = & env "PATH=$($bin):$($env:PATH)" bash .ci/ci-run-skill.sh as-create-pr specs/cycle-01-x 2>&1 | Out-String; $code2 = $LASTEXITCODE
        } finally { Pop-Location }
        $code1 | Should -Be 0
        $code2 | Should -Be 2
        $out | Should -Match 'create-pr-questions\.md'
    }

    # @case T1-074
    It 'T1-074 write-scope-check.py: a validálás verzió-bélyege nem írás a hatókörön kívül' {
        Install-Ok @('-Platform', 'claude') | Out-Null
        $snap = Join-Path (New-TempDir) 'snap.json'
        $wsc = '.claude/scripts/write-scope-check.py'
        $round = 'specs/cycle-01-x/test-report/pr-validate/round-01'
        Push-Location $PROJ
        try {
            New-Item -ItemType Directory -Force -Path $round | Out-Null
            Set-Content -Path 'specs/cycle-01-x/spec.md' -Value 'x'
            & git init -q -b main; & git add -A; & git -c user.name=t -c user.email=t@t commit -q -m init
            & python3 $wsc specs/cycle-01-x --snapshot $snap 2>&1 | Out-Null; $code0 = $LASTEXITCODE
            Set-Content -Path 'specs/cycle-01-x/ale-spec.version' -Value 'pr-validate: ale-spec v0 (snapshot)'
            Set-Content -Path "$round/code-review.md" -Value 'ok'
            & python3 $wsc specs/cycle-01-x --compare $snap --round-dir $round 2>&1 | Out-Null; $code1 = $LASTEXITCODE
            Set-Content -Path 'specs/cycle-01-x/other.md' -Value 'y'
            $out = & python3 $wsc specs/cycle-01-x --compare $snap --round-dir $round 2>&1 | Out-String; $code2 = $LASTEXITCODE
        } finally { Pop-Location }
        $code0 | Should -Be 0
        $code1 | Should -Be 0
        $code2 | Should -Be 1
        $out | Should -Match 'other\.md'
    }

    # @case T1-075 ci=command
    It 'T1-075 ci-run-skill.sh: a command-sablon {prompt}-ja egyetlen szóként jut az ágenshez' {
        Install-Ok @('-Platform', 'claude', '-SddMode', 'centralized', '-CiAgent', 'command', '-CiAgentCommand', "printf '%s\n' {prompt} > prompt.txt") | Out-Null
        $bin = New-TempDir
        Set-Content -Path (Join-Path $bin 'gh') -Value "#!/bin/sh`necho OPEN"
        & chmod +x (Join-Path $bin 'gh')
        Push-Location $PROJ
        try {
            New-Item -ItemType Directory -Force -Path 'specs/cycle-01-x' | Out-Null
            & env "PATH=$($bin):$($env:PATH)" bash .ci/ci-run-skill.sh as-create-pr specs/cycle-01-x 2>&1 | Out-Null; $code1 = $LASTEXITCODE
            $got1 = (Get-Content 'prompt.txt') -join '|'
            Set-Content -Path 'conventions.md' -Value @('## Review and merge', '', "- **CI agent command:** printf '%s\n' `"{prompt}`" > prompt.txt")
            & env "PATH=$($bin):$($env:PATH)" bash .ci/ci-run-skill.sh as-create-pr specs/cycle-01-x 2>&1 | Out-Null; $code2 = $LASTEXITCODE
            $got2 = (Get-Content 'prompt.txt') -join '|'
        } finally { Pop-Location }
        $code1 | Should -Be 0
        $got1 | Should -Be '/as-create-pr input: @specs/cycle-01-x'
        $code2 | Should -Be 0
        $got2 | Should -Be '/as-create-pr input: @specs/cycle-01-x'
    }

    # ── a git nélküli forrás verziója ───────────────────────────────────────

    # @case T1-080
    It 'T1-080 git nélküli forrás: a VERSION-ből, kitöltetlenül unknown' {
        Install-Ok @('-Platform', 'claude') | Out-Null
        (Get-Content (Join-Path $PROJ '.claude/alespec-install.json') -Raw | ConvertFrom-Json).version | Should -Be 'unknown'
        Push-Location $SRC
        try {
            & git init -q; & git add -A; & git -c user.name=t -c user.email=t@t commit -qm x
            & git -c user.name=t -c user.email=t@t tag -a v9.9.9 -m v9.9.9
            $arch = New-TempDir
            & sh -c "git archive HEAD | tar -C '$arch' -xf -"
        } finally { Pop-Location }
        (Get-Content (Join-Path $arch 'VERSION')).Trim() | Should -Be 'v9.9.9'
        $script:INSTALL = Join-Path $arch 'install.ps1'
        Install-Ok @('-Platform', 'claude', '-Force') | Out-Null
        (Get-Content (Join-Path $PROJ '.claude/alespec-install.json') -Raw | ConvertFrom-Json).version | Should -Be 'v9.9.9'
    }

    # ── a fájllista: módosítás, takarítás, eltávolítás, ütközés, több platform ──

    # @case T1-081 ci=claude-code
    It 'T1-081 a nyilvántartás fájllistája: minden keretfájl helyes sha256-tal; a projekt- és a közös fájl nincs benne' {
        Install-Ok @('-Platform', 'claude', '-SddMode', 'centralized', '-CiAgent', 'claude-code') | Out-Null
        $d = Get-Reg '.claude/alespec-install.json'
        $d.schema | Should -Be 2
        foreach ($p in $d.files.PSObject.Properties) {
            (Get-FileHash -Algorithm SHA256 (Join-Path $PROJ $p.Name)).Hash.ToLower() | Should -Be $p.Value
        }
        $names = @($d.files.PSObject.Properties.Name)
        $names | Should -Contain '.alespec-secrets/README.md'
        $names | Should -Contain '.ci/ci-run-skill.sh'
        $names | Should -Not -Contain '.alespec-hooks/sandbox.sh'
        $names | Should -Not -Contain '.claude/settings.json'
        $names | Should -Not -Contain '.gitignore'
    }

    # @case T1-082 ci=claude-code platforms=copilot
    It 'T1-082 a forrásból megszűnt keretfájl: törlődik; módosítva marad; a másik platformé nem törlődik' {
        Install-Ok @('-Platform', 'claude', '-SddMode', 'centralized', '-CiAgent', 'claude-code') | Out-Null
        Install-Ok @('-Platform', 'copilot', '-SddMode', 'centralized', '-CiAgent', 'claude-code') | Out-Null
        Add-Content (Join-Path $PROJ '.claude/scripts/round-log.py') '# saját'
        foreach ($f in 'prompts/scripts/round-log.py', 'prompts/scripts/dod-check.py', 'prompts/ci/ci-status.sh') { Remove-Item (Join-Path $SRC $f) }
        $r = Install-Ok @('-Platform', 'claude', '-SddMode', 'centralized', '-CiAgent', 'claude-code')
        $r.Out | Should -Match ([regex]::Escape('Removed (framework file no longer in the source): .claude/scripts/dod-check.py'))
        $r.Out | Should -Match 'Orphaned, locally modified framework file'
        Join-Path $PROJ '.claude/scripts/dod-check.py' | Should -Not -Exist
        Join-Path $PROJ '.claude/scripts/round-log.py' | Should -Exist
        Join-Path $PROJ '.ci/ci-status.sh' | Should -Exist
        @((Get-Reg '.claude/alespec-install.json').files.PSObject.Properties.Name) | Should -Not -Contain '.ci/ci-status.sh'
        @((Get-Reg '.github/alespec-install.json').files.PSObject.Properties.Name) | Should -Contain '.ci/ci-status.sh'
    }

    # @case T1-083 switches=Uninstall ci=claude-code platforms=copilot errors="Nothing to remove"
    It 'T1-083 -Uninstall: a változatlan keretfájl törlődik; a módosított, a megosztott és a projekt fájljai maradnak' {
        Install-Ok @('-Platform', 'claude', '-SddMode', 'centralized', '-CiAgent', 'claude-code') | Out-Null
        Install-Ok @('-Platform', 'copilot', '-SddMode', 'centralized', '-CiAgent', 'claude-code') | Out-Null
        Add-Content (Join-Path $PROJ '.claude/skills/as-version/SKILL.md') 'saját'
        Set-Content (Join-Path $PROJ '.alespec-secrets/token') 'titok'
        Join-Path $PROJ '.alespec-requests/README.md' | Should -Exist
        Get-Content (Join-Path $PROJ '.gitignore') | Should -Contain '.alespec-requests/*'
        Get-Content (Join-Path $PROJ '.gitignore') | Should -Contain '!.alespec-requests/README.md'
        Set-Content (Join-Path $PROJ '.alespec-requests/conventions-01.md') 'kérés'
        $r = Invoke-Install -ArgList @('-Uninstall', '-Platform', 'claude', '-Path', $PROJ)
        $r.Code | Should -Be 0
        $r.Out | Should -Match 'Kept — locally modified framework file'
        Join-Path $PROJ '.claude/alespec-install.json' | Should -Not -Exist
        Join-Path $PROJ '.claude/skills/as-07-validate' | Should -Not -Exist
        Join-Path $PROJ '.claude/skills/as-version/SKILL.md' | Should -Exist
        Join-Path $PROJ '.alespec-secrets/README.md' | Should -Exist
        Join-Path $PROJ '.ci/ci-run-skill.sh' | Should -Exist
        $r = Invoke-Install -ArgList @('-Uninstall', '-Platform', 'copilot', '-Path', $PROJ)
        $r.Code | Should -Be 0
        Join-Path $PROJ '.github' | Should -Not -Exist
        Join-Path $PROJ '.alespec-secrets/README.md' | Should -Not -Exist
        Join-Path $PROJ '.ci' | Should -Not -Exist
        Join-Path $PROJ '.alespec-secrets/token' | Should -Exist
        Join-Path $PROJ '.alespec-hooks/sandbox.sh' | Should -Exist
        Join-Path $PROJ '.alespec-requests/README.md' | Should -Not -Exist
        Join-Path $PROJ '.alespec-requests/conventions-01.md' | Should -Exist
        Get-Content (Join-Path $PROJ '.gitignore') | Should -Contain '.alespec-secrets/*'
        Get-Content (Join-Path $PROJ '.claude/settings.json') -Raw | Should -Match ([regex]::Escape('Read(./.alespec-secrets/**)'))
        $r = Invoke-Install -ArgList @('-Uninstall', '-Platform', 'copilot', '-Path', $PROJ)
        $r.Code | Should -Be 1
        $r.Out | Should -Match 'Nothing to remove'
    }

    # @case T1-084 errors="Conflicting files: the framework does not overwrite files of the project, not even with -Force."
    It 'T1-084 ütköző projektfájl a keret helyén: nem interaktívan megáll, -Force-szal is; interaktívan kihagyható' {
        New-Item -ItemType Directory -Force (Join-Path $PROJ '.claude/agents') | Out-Null
        Set-Content (Join-Path $PROJ '.claude/agents/reviewer.md') 'saját'
        Install-Ok @('-Platform', 'claude') | Out-Null
        (Get-Content (Join-Path $PROJ '.claude/agents/reviewer.md') -Raw).Trim() | Should -Be 'saját'
        Remove-Item -Recurse -Force (Join-Path $PROJ '.claude')
        New-Item -ItemType Directory -Force (Join-Path $PROJ '.claude/agents') | Out-Null
        Set-Content (Join-Path $PROJ '.claude/agents/as-reviewer.md') 'saját'
        $r = Invoke-Install -ArgList @('-Platform', 'claude', '-Path', $PROJ)
        $r.Code | Should -Be 1
        $r.Out | Should -Match 'Conflicting files: the framework does not overwrite files of the project, not even with -Force.'
        $r.Out | Should -Match ([regex]::Escape('.claude/agents/as-reviewer.md'))
        $r = Invoke-Install -ArgList @('-Platform', 'claude', '-Path', $PROJ, '-Force')
        $r.Code | Should -Be 1
        Join-Path $PROJ '.claude/alespec-install.json' | Should -Not -Exist
        $r = Invoke-Install -Stdin @($PROJ, '4', '', '', '', '', 'a')
        $r.Code | Should -Be 1
        $r.Out | Should -Match 'Installation aborted.'
        $r = Invoke-Install -Stdin @($PROJ, '4', '', '', '', '', 's')
        $r.Code | Should -Be 0
        $r.Out | Should -Match 'Skipped \(files of the project'
        (Get-Content (Join-Path $PROJ '.claude/agents/as-reviewer.md') -Raw).Trim() | Should -Be 'saját'
        @((Get-Reg '.claude/alespec-install.json').files.PSObject.Properties.Name) | Should -Not -Contain '.claude/agents/as-reviewer.md'
    }

    # @case T1-085 ci=claude-code errors="Old installation (no file list): delete the framework folders listed above, then install again."
    It 'T1-085 régi, fájllista nélküli telepítés: megáll a teendővel, semmit nem ír (centralizált -Force mellett is)' {
        Install-Ok @('-Platform', 'claude') | Out-Null
        $f = Join-Path $PROJ '.claude/alespec-install.json'
        $d = Get-Content $f -Raw | ConvertFrom-Json
        $d.PSObject.Properties.Remove('schema'); $d.PSObject.Properties.Remove('files')
        $d | ConvertTo-Json -Depth 5 | Set-Content $f
        $before = Get-TreeHash $PROJ
        $r = Invoke-Install -ArgList @('-Platform', 'claude', '-Path', $PROJ, '-Force', '-SddMode', 'centralized', '-CiAgent', 'claude-code')
        $r.Code | Should -Be 1
        $r.Out | Should -Match ([regex]::Escape('Old installation (no file list): delete the framework folders listed above, then install again.'))
        $r.Out | Should -Match ([regex]::Escape('.claude/skills'))
        $r.Out | Should -Match ([regex]::Escape('If these folders also hold skills or agents of the project, save them first.'))
        $r = Invoke-Install -Stdin @($PROJ, '4', '', '', '', '')
        $r.Code | Should -Be 1
        $r.Out | Should -Match 'Old installation'
        Get-TreeHash $PROJ | Should -Be $before
        Remove-Item -Recurse -Force (Join-Path $PROJ '.claude')
        New-Item -ItemType Directory -Force (Join-Path $PROJ '.claude/agents') | Out-Null
        Set-Content (Join-Path $PROJ '.claude/agents/as-reviewer.md') 'saját'
        $r = Invoke-Install -ArgList @('-Platform', 'claude', '-Path', $PROJ, '-Force', '-SddMode', 'centralized', '-CiAgent', 'claude-code')
        $r.Code | Should -Be 1
        $r.Out | Should -Match 'Conflicting files'
    }

    # @case T1-086 ci=claude-code,cursor platforms=claude,antigravity,copilot,codex
    It 'T1-086 több platform egy projektben: egymás után ütközés nélkül; a megosztott keretfájl hash-e mindenhol azonos' {
        New-Item -ItemType Directory -Force (Join-Path $PROJ '.alespec-secrets') | Out-Null
        Set-Content (Join-Path $PROJ '.alespec-secrets/README.md') 'régi README'
        foreach ($p in 'claude', 'antigravity', 'copilot') {
            $r = Invoke-Install -ArgList @('-Platform', $p, '-Path', $PROJ, '-SddMode', 'centralized', '-CiAgent', 'claude-code')
            $r.Code | Should -Be 0
        }
        foreach ($d in '.claude', '.agents', '.github') {
            & python3 (Join-Path $PROJ "$d/scripts/alespec-version.py") --verify | Out-Null
            $LASTEXITCODE | Should -Be 0
        }
        foreach ($f in '.alespec-secrets/README.md', '.ci/ci-run-skill.sh') {
            $a = (Get-Reg '.claude/alespec-install.json').files.$f
            (Get-Reg '.agents/alespec-install.json').files.$f | Should -Be $a
            (Get-Reg '.github/alespec-install.json').files.$f | Should -Be $a
        }
        $r = Invoke-Install -ArgList @('-Platform', 'claude', '-Path', $PROJ, '-SddMode', 'centralized', '-CiAgent', 'cursor')
        $r.Code | Should -Be 0
        $r.Out | Should -Match ([regex]::Escape('Shared framework file with new content (also updated in the registries of the other platforms): .ci/ci-run-skill.sh'))
        $new = (Get-FileHash -Algorithm SHA256 (Join-Path $PROJ '.ci/ci-run-skill.sh')).Hash.ToLower()
        (Get-Reg '.agents/alespec-install.json').files.'.ci/ci-run-skill.sh' | Should -Be $new
        (Get-Reg '.github/alespec-install.json').files.'.ci/ci-run-skill.sh' | Should -Be $new
        $r = Invoke-Install -ArgList @('-Platform', 'codex', '-Path', $PROJ, '-Force', '-SddMode', 'centralized', '-CiAgent', 'cursor')
        $r.Code | Should -Be 0
        @((Get-Reg '.agents/alespec-install.json').files.PSObject.Properties.Name) | Should -Not -Contain '.agents/skills/as-version/SKILL.md'
        @((Get-Reg '.agents/alespec-install.json').displaced) | Should -Contain '.agents/skills/as-version/SKILL.md'
        $v = & python3 (Join-Path $PROJ '.agents/scripts/alespec-version.py') --verify | Out-String
        $LASTEXITCODE | Should -Be 1
        $v | Should -Match ([regex]::Escape('missing (overwritten by the installation of another platform): .agents/skills/as-version/SKILL.md'))
        $r = Invoke-Install -ArgList @('-Platform', 'antigravity', '-Path', $PROJ, '-Force', '-SddMode', 'centralized', '-CiAgent', 'cursor')
        $r.Code | Should -Be 0
        @((Get-Reg '.codex/alespec-install.json').displaced) | Should -Contain '.agents/skills/as-version/SKILL.md'
        $r = Invoke-Install -ArgList @('-Uninstall', '-Platform', 'antigravity', '-Path', $PROJ)
        $r.Code | Should -Be 0
        Join-Path $PROJ '.agents/skills/as-version/SKILL.md' | Should -Not -Exist
        $r = Invoke-Install -ArgList @('-Platform', 'codex', '-Path', $PROJ, '-SddMode', 'centralized', '-CiAgent', 'cursor')
        $r.Code | Should -Be 0
        Join-Path $PROJ '.agents/skills/as-version/SKILL.md' | Should -Exist
        @((Get-Reg '.codex/alespec-install.json').files.PSObject.Properties.Name) | Should -Contain '.agents/skills/as-version/SKILL.md'
    }

    # @case T1-087 switches=Uninstall errors="Uninstall aborted.|Old installation (no file list): delete the framework folders listed above by hand.|An error occurred during the uninstall!"
    It 'T1-087 -Uninstall interaktívan: lista, kérdés; régi telepítésen és helper-hibánál megáll' {
        Install-Ok @('-Platform', 'claude') | Out-Null
        $r = Invoke-Install -ArgList @('-Uninstall') -Stdin @($PROJ, '4', 'n')
        $r.Code | Should -Be 1
        $r.Out | Should -Match 'To be deleted \(unchanged framework file\)'
        $r.Out | Should -Match 'Uninstall aborted.'
        Join-Path $PROJ '.claude/alespec-install.json' | Should -Exist
        $bin = New-TempDir
        $py = (Get-Command python3).Source
        Set-Content -Path (Join-Path $bin 'python3') -Value ("#!/bin/sh`ncase "" `$* "" in *"" --uninstall ""*) case "" `$* "" in *"" --plan ""*) ;; *) exit 1 ;; esac ;; esac`nexec $py ""`$@""")
        & chmod +x (Join-Path $bin 'python3')
        $r = Invoke-Install -ArgList @('-Uninstall', '-Platform', 'claude', '-Path', $PROJ) -Env @{ PATH = "$($bin):$($env:PATH)" }
        $r.Code | Should -Be 1
        $r.Out | Should -Match 'An error occurred during the uninstall!'
        $r = Invoke-Install -ArgList @('-Uninstall') -Stdin @($PROJ, '4', 'y')
        $r.Code | Should -Be 0
        $r.Out | Should -Match 'Uninstall complete.'
        Join-Path $PROJ '.claude/alespec-install.json' | Should -Not -Exist
        Install-Ok @('-Platform', 'claude') | Out-Null
        $f = Join-Path $PROJ '.claude/alespec-install.json'
        $d = Get-Content $f -Raw | ConvertFrom-Json
        $d.PSObject.Properties.Remove('schema')
        $d | ConvertTo-Json -Depth 5 | Set-Content $f
        $r = Invoke-Install -ArgList @('-Uninstall', '-Platform', 'claude', '-Path', $PROJ)
        $r.Code | Should -Be 1
        $r.Out | Should -Match ([regex]::Escape('Old installation (no file list): delete the framework folders listed above by hand.'))
        $r.Out | Should -Match ([regex]::Escape('If these folders also hold skills or agents of the project, save them first.'))
    }

    # @case T1-088
    It 'T1-088 a forrás címe (source_url) hitelesítő adat nélkül kerül a nyilvántartásba' {
        Push-Location $SRC
        try { & git init -q; & git remote add origin 'https://u:t0ken@example.invalid/x/ale-spec.git' } finally { Pop-Location }
        Install-Ok @('-Platform', 'claude') | Out-Null
        (Get-Reg '.claude/alespec-install.json').source_url | Should -Be 'https://example.invalid/x/ale-spec.git'
        Get-Content (Join-Path $PROJ '.claude/alespec-install.json') -Raw | Should -Not -Match 't0ken'
    }

    # ── a Copilot munkamenet-beállítása: .github/copilot/settings.json ───────────

    # @case T1-089 switches=Force platforms=copilot
    It 'T1-089 Copilot: a reasoning-effort, a settings.json két kulcsa, a phase-effort.json; nem interaktívan -Force nélkül megtart, jelöletlenül' {
        Set-Cs '{"theme":"dark"}'
        Install-Ok @('-Platform', 'copilot') | Out-Null
        $agent = Get-Content (Join-Path $PROJ '.github/agents/as-analyzer.agent.md')
        $agent | Should -Contain 'reasoning-effort: high'
        ($agent | Where-Object { $_ -like 'effort:*' }) | Should -BeNullOrEmpty
        Get-Cs 'model' | Should -Be 'claude-haiku-5.5'
        Get-Cs 'effortLevel' | Should -Be 'medium'
        Get-Cs 'theme' | Should -Be 'dark'
        Get-CsMark 'model' | Should -Be 'framework'
        Get-Content (Join-Path $PROJ '.github/scripts/phase-effort.json') -Raw | Should -Match 'claude-haiku-5.5'
        Set-Cs '{"model":"gpt-x","effortLevel":"medium","theme":"dark"}'
        $r = Invoke-Install -ArgList @('-Platform', 'copilot', '-Path', $PROJ)
        $r.Code | Should -Be 0
        $r.Out | Should -Match 'Different Copilot model: kept'
        Get-Cs 'model' | Should -Be 'gpt-x'
        $r = Invoke-Install -ArgList @('-Platform', 'copilot', '-Path', $PROJ, '-Force')
        $r.Code | Should -Be 0
        Get-Cs 'model' | Should -Be 'claude-haiku-5.5'
    }

    # @case T1-090 switches=OnCopilotSettings,Force platforms=copilot
    It 'T1-090 Copilot: -OnCopilotSettings keep → tartós, a -Force sem írja felül; overwrite felülírja' {
        Install-Ok @('-Platform', 'copilot') | Out-Null
        Set-Cs '{"model":"gpt-x","effortLevel":"medium"}'
        Install-Ok @('-Platform', 'copilot', '-OnCopilotSettings', 'keep') | Out-Null
        Get-CsMark 'model' | Should -Be 'project'
        Set-Cs '{"model":"gpt-x","effortLevel":"low"}'
        $r = Invoke-Install -ArgList @('-Platform', 'copilot', '-Path', $PROJ, '-Force')
        $r.Code | Should -Be 0
        $r.Out | Should -Match 'the project kept it earlier'
        Get-Cs 'model' | Should -Be 'gpt-x'
        Get-Cs 'effortLevel' | Should -Be 'medium'
        $r = Invoke-Install -ArgList @('-Platform', 'copilot', '-Path', $PROJ, '-Force', '-OnCopilotSettings', 'keep')
        $r.Code | Should -Be 0
        Get-Cs 'model' | Should -Be 'gpt-x'
        Install-Ok @('-Platform', 'copilot', '-OnCopilotSettings', 'overwrite') | Out-Null
        Get-Cs 'model' | Should -Be 'claude-haiku-5.5'
        Get-CsMark 'model' | Should -Be 'framework'
    }

    # @case T1-091 platforms=copilot
    It 'T1-091 Copilot: a keret régi értéke csendben frissül; az -Uninstall csak a keret értékét veszi ki, a kiürült fájlt törli' {
        Install-Ok @('-Platform', 'copilot') | Out-Null
        $regf = Join-Path $PROJ '.github/alespec-install.json'
        $d = Get-Content $regf -Raw | ConvertFrom-Json
        $d.copilot_settings.model.value = 'claude-old'
        $d | ConvertTo-Json -Depth 6 | Set-Content $regf
        Set-Cs '{"model":"claude-old","effortLevel":"medium"}'
        $r = Invoke-Install -ArgList @('-Platform', 'copilot', '-Path', $PROJ)
        $r.Code | Should -Be 0
        Get-Cs 'model' | Should -Be 'claude-haiku-5.5'
        $r = Invoke-Install -ArgList @('-Uninstall', '-Platform', 'copilot', '-Path', $PROJ)
        $r.Code | Should -Be 0
        Join-Path $PROJ '.github/copilot/settings.json' | Should -Not -Exist
        Install-Ok @('-Platform', 'copilot') | Out-Null
        Set-Cs '{"model":"gpt-x","effortLevel":"medium"}'
        Install-Ok @('-Platform', 'copilot', '-OnCopilotSettings', 'keep') | Out-Null
        $r = Invoke-Install -ArgList @('-Uninstall', '-Platform', 'copilot', '-Path', $PROJ)
        $r.Code | Should -Be 0
        Get-Cs 'model' | Should -Be 'gpt-x'
        Get-Cs 'effortLevel' | Should -BeNullOrEmpty
    }

    # @case T1-092 errors="Installation aborted." platforms=copilot
    It 'T1-092 Copilot interaktívan: eltérő modell → kérdés; k = megtartás, o = felülírás' {
        Install-Ok @('-Platform', 'copilot') | Out-Null
        Set-Cs '{"model":"gpt-x","effortLevel":"medium"}'
        $r = Invoke-Install -Stdin @($PROJ, '6', '', '', '', '', 'k')
        $r.Code | Should -Be 0
        Get-Cs 'model' | Should -Be 'gpt-x'
        Get-CsMark 'model' | Should -Be 'project'
        $r = Invoke-Install -Stdin @($PROJ, '6', '', '', '', '', 'o')
        $r.Code | Should -Be 0
        Get-Cs 'model' | Should -Be 'claude-haiku-5.5'
        Set-Cs '{"model":"gpt-x","effortLevel":"medium"}'
        $r = Invoke-Install -Stdin @($PROJ, '6', '', '', '', '', 'x')
        $r.Code | Should -Be 1
        $r.Out | Should -Match 'Installation aborted.'
    }

    # @case T1-093 switches=OnCopilotSettings
    It 'T1-093 -OnCopilotSettings: ismeretlen érték' {
        $r = Invoke-Install -ArgList @('-Platform', 'copilot', '-Path', $PROJ, '-OnCopilotSettings', 'maybe')
        $r.Code | Should -Not -Be 0
        $r.Out | Should -Match 'OnCopilotSettings'
    }

    # ── a nyilvántartás nélküli régi telepítés és az életút platformonként ───────

    # @case T1-094 switches=Uninstall errors="Old installation (no file list): delete the framework folders listed above, then install again.|Old installation (no file list): delete the framework folders listed above by hand.|Nothing to remove:" platforms=claude,codex,antigravity,copilot
    It 'T1-094 nyilvántartás nélküli régi telepítés: legalább 5 keretfájl → régi telepítés; küszöb alatt ütközés; közös mappa; Copilot fájlmintája' {
        $warnLine = 'If these folders also hold skills or agents of the project, save them first.'
        # (a) a mai telepítés, a nyilvántartás törölve
        Install-Ok @('-Platform', 'claude') | Out-Null
        Remove-Item (Join-Path $PROJ '.claude/alespec-install.json')
        $before = Get-ProjHash $PROJ
        $r = Invoke-Install -ArgList @('-Platform', 'claude', '-Path', $PROJ)
        $r.Code | Should -Be 1
        $r.Out | Should -Match 'the platform has no registry, but its framework folders hold'
        $r.Out | Should -Match ([regex]::Escape($warnLine))
        $r.Out | Should -Match ([regex]::Escape('Old installation (no file list): delete the framework folders listed above, then install again.'))
        # (b) az eltávolítás is régi telepítés, semmit nem töröl
        $r = Invoke-Install -ArgList @('-Uninstall', '-Platform', 'claude', '-Path', $PROJ)
        $r.Code | Should -Be 1
        $r.Out | Should -Match ([regex]::Escape($warnLine))
        $r.Out | Should -Match ([regex]::Escape('Old installation (no file list): delete the framework folders listed above by hand.'))
        Get-ProjHash $PROJ | Should -Be $before
        # (c) négy saját, keret-nevű fájl: a küszöb alatt ütköző fájlok
        foreach ($x in '.claude', '.ci', '.alespec-*') { Remove-Item -Recurse -Force (Join-Path $PROJ $x) -ErrorAction SilentlyContinue }
        New-Item -ItemType Directory -Force (Join-Path $PROJ '.claude/agents'), (Join-Path $PROJ '.claude/scripts') | Out-Null
        foreach ($f in 'agents/as-reviewer.md', 'agents/as-researcher.md', 'scripts/phase-commit.py', 'scripts/cycle-status.py') {
            Set-Content (Join-Path $PROJ ".claude/$f") 'saját'
        }
        $r = Invoke-Install -ArgList @('-Platform', 'claude', '-Path', $PROJ)
        $r.Code | Should -Be 1
        $r.Out | Should -Match 'Conflicting files'
        $r = Invoke-Install -ArgList @('-Uninstall', '-Platform', 'claude', '-Path', $PROJ)
        $r.Code | Should -Be 1
        $r.Out | Should -Match 'Nothing to remove:'
        # (d) régi codex egy mai antigravity mellett: a közös .agents/skills nem törlendő
        foreach ($x in '.claude', '.alespec-*') { Remove-Item -Recurse -Force (Join-Path $PROJ $x) -ErrorAction SilentlyContinue }
        $other = New-TempDir
        $r = Invoke-Install -ArgList @('-Platform', 'codex', '-Path', $other)
        $r.Code | Should -Be 0
        Install-Ok @('-Platform', 'antigravity') | Out-Null
        Copy-Item -Recurse (Join-Path $other '.codex') (Join-Path $PROJ '.codex')
        Remove-Item (Join-Path $PROJ '.codex/alespec-install.json')
        $r = Invoke-Install -ArgList @('-Platform', 'codex', '-Path', $PROJ, '-Force')
        $r.Code | Should -Be 1
        $r.Out | Should -Match ([regex]::Escape("$PROJ/.agents/skills also belongs to another installed platform (antigravity) — do not delete it."))
        $r.Out | Should -Match ([regex]::Escape("- $PROJ/.codex/agents"))
        $r.Out | Should -Not -Match ([regex]::Escape("- $PROJ/.agents/skills") + '\r?\n')
        # (e) Copilot nyilvántartás nélkül: a keret instruction-fájljai fájlmintaként, a saját nem
        foreach ($x in '.codex', '.agents', '.alespec-*') { Remove-Item -Recurse -Force (Join-Path $PROJ $x) -ErrorAction SilentlyContinue }
        $other = New-TempDir
        $r = Invoke-Install -ArgList @('-Platform', 'copilot', '-Path', $other)
        $r.Code | Should -Be 0
        New-Item -ItemType Directory -Force (Join-Path $PROJ '.github/scripts'), (Join-Path $PROJ '.github/instructions') | Out-Null
        foreach ($f in 'phase-commit.py', 'cycle-status.py', 'lang_keys.py', 'doc_parsers.py', 'alespec-version.py') {
            Copy-Item (Join-Path $other ".github/scripts/$f") (Join-Path $PROJ ".github/scripts/$f")
        }
        foreach ($n in 'x', 'y') {
            Set-Content (Join-Path $PROJ ".github/instructions/as-$n.instructions.md") "---`ndescription: ""alespec — régi skill""`n---"
        }
        Set-Content (Join-Path $PROJ '.github/instructions/sajat.instructions.md') 'a projekt saját szabálya'
        $r = Invoke-Install -ArgList @('-Platform', 'copilot', '-Path', $PROJ)
        $r.Code | Should -Be 1
        $r.Out | Should -Match ([regex]::Escape("- $PROJ/.github/instructions/as-*.instructions.md"))
        $r.Out | Should -Match ([regex]::Escape("- $PROJ/.github/scripts"))
        $r.Out | Should -Not -Match 'sajat\.instructions\.md'
    }

    # @case T1-095 switches=Uninstall,Force platforms=claude,codex,antigravity,antigravity-legacy,cursor,copilot
    It 'T1-095 az életút minden platformon: üres telepítés, változatlan újratelepítés, eltávolítás meglévő és nem létező telepítésről, nyilvántartás nélküli régi telepítés' {
        $dirs = @{ claude = '.claude'; codex = '.codex'; antigravity = '.agents'; 'antigravity-legacy' = '.agents'; cursor = '.cursor'; copilot = '.github' }
        foreach ($p in 'claude', 'codex', 'antigravity', 'antigravity-legacy', 'cursor', 'copilot') {
            $proj = New-TempDir
            New-Item -ItemType Directory -Force (Join-Path $proj 'specs') | Out-Null
            Set-Content (Join-Path $proj 'specs/notes.md') 'saját'
            $force = if ($p -eq 'antigravity-legacy') { @('-Force') } else { @() }
            $d = $dirs[$p]
            $reg = Join-Path $proj "$d/alespec-install.json"
            # 1. üres projektbe
            $r = Invoke-Install -ArgList (@('-Platform', $p, '-Path', $proj) + $force)
            $r.Code | Should -Be 0 -Because "$p 1."
            (Get-Content $reg -Raw | ConvertFrom-Json).schema | Should -Be 2
            & python3 (Join-Path $proj "$d/scripts/alespec-version.py") --verify | Out-Null
            $LASTEXITCODE | Should -Be 0 -Because "$p --verify"
            # 2. változatlan újratelepítés
            $before = Get-ProjHash $proj
            $files = (Get-Content $reg -Raw | ConvertFrom-Json).files | ConvertTo-Json -Depth 3
            $r = Invoke-Install -ArgList (@('-Platform', $p, '-Path', $proj) + $force)
            $r.Code | Should -Be 0 -Because "$p 2."
            $r.Out | Should -Not -Match 'Locally modified|Conflicting files|Overwritten'
            Get-ProjHash $proj | Should -Be $before -Because "$p 2. fa"
            ((Get-Content $reg -Raw | ConvertFrom-Json).files | ConvertTo-Json -Depth 3) | Should -Be $files
            # 3. eltávolítás meglévő telepítésről
            $listed = @((Get-Content $reg -Raw | ConvertFrom-Json).files.PSObject.Properties.Name)
            $r = Invoke-Install -ArgList (@('-Uninstall', '-Platform', $p, '-Path', $proj) + $force)
            $r.Code | Should -Be 0 -Because "$p 3."
            $reg | Should -Not -Exist
            @($listed | Where-Object { Test-Path -LiteralPath (Join-Path $proj $_) }) | Should -BeNullOrEmpty -Because "$p 3. maradt"
            (Get-Content (Join-Path $proj 'specs/notes.md') -Raw).Trim() | Should -Be 'saját'
            # 4. eltávolítás, ahol nincs telepítés
            $before = Get-ProjHash $proj
            $r = Invoke-Install -ArgList (@('-Uninstall', '-Platform', $p, '-Path', $proj) + $force)
            $r.Code | Should -Be 1 -Because "$p 4."
            $r.Out | Should -Match 'Nothing to remove:'
            Get-ProjHash $proj | Should -Be $before
            $empty = New-TempDir
            $r = Invoke-Install -ArgList (@('-Uninstall', '-Platform', $p, '-Path', $empty) + $force)
            $r.Code | Should -Be 1 -Because "$p 4. üres"
            $r.Out | Should -Match 'Nothing to remove:'
            @(Get-ChildItem -Force $empty) | Should -BeNullOrEmpty
            # 5. nyilvántartás nélküli régi telepítés
            $r = Invoke-Install -ArgList (@('-Platform', $p, '-Path', $proj) + $force)
            $r.Code | Should -Be 0 -Because "$p 5. telepítés"
            Remove-Item $reg
            $before = Get-ProjHash $proj
            $r = Invoke-Install -ArgList (@('-Platform', $p, '-Path', $proj) + $force)
            $r.Code | Should -Be 1 -Because "$p 5."
            $r.Out | Should -Match ([regex]::Escape('Old installation (no file list): delete the framework folders listed above, then install again.'))
            $r.Out | Should -Match ([regex]::Escape('If these folders also hold skills or agents of the project'))
            $r = Invoke-Install -ArgList (@('-Uninstall', '-Platform', $p, '-Path', $proj) + $force)
            $r.Code | Should -Be 1 -Because "$p 5. eltávolítás"
            $r.Out | Should -Match ([regex]::Escape('Old installation (no file list): delete the framework folders listed above by hand.'))
            Get-ProjHash $proj | Should -Be $before
        }
    }

    # @case T1-097 switches=Force platforms=claude
    It 'T1-097 .gitignore: a .alespec-docs/ gitignore-olt, egyszer — újratelepítés után sem kétszer' {
        Install-Ok @('-Platform', 'claude') | Out-Null
        Join-Path $PROJ '.alespec-docs' | Should -Exist
        @(Get-Content (Join-Path $PROJ '.gitignore') | Where-Object { $_ -eq '.alespec-docs/*' }).Count | Should -Be 1
        $r = Invoke-Install -ArgList @('-Platform', 'claude', '-Path', $PROJ, '-Force')
        $r.Code | Should -Be 0
        @(Get-Content (Join-Path $PROJ '.gitignore') | Where-Object { $_ -eq '.alespec-docs/*' }).Count | Should -Be 1
    }

    # @case T1-098
    It 'T1-098 interaktív: a régi magyar válaszbetűk is elfogadva (t = megtartás, i = igen)' {
        Install-Ok @('-Platform', 'claude') | Out-Null
        Set-Content (Join-Path $PROJ '.claude/skills/as-version/SKILL.md') 'saját'
        $r = Invoke-Install -Stdin @($PROJ, '4', '', '', '', '', 't')
        $r.Code | Should -Be 0
        $r.Out | Should -Match ([regex]::Escape('Kept (locally modified framework file): .claude/skills/as-version/SKILL.md'))
        (Get-Content (Join-Path $PROJ '.claude/skills/as-version/SKILL.md') -Raw).Trim() | Should -Be 'saját'
        $r = Invoke-Install -ArgList @('-Uninstall') -Stdin @($PROJ, '4', 'i')
        $r.Code | Should -Be 0
        $r.Out | Should -Match 'Uninstall complete.'
        Join-Path $PROJ '.claude/alespec-install.json' | Should -Not -Exist
    }

    # @case T1-096 switches=Path,Uninstall platforms=claude,codex
    It 'T1-096 history: a -Path-os telepítés is a listára kerül; ALESPEC_NO_HISTORY=1 mellett nem; a -Uninstall az utolsó ágens után leveszi' {
        $hist = Join-Path $SRC 'history'
        Remove-Item -Force $hist -ErrorAction SilentlyContinue
        Install-Ok @('-Platform', 'claude') | Out-Null
        $hist | Should -Not -Exist
        Set-Content $hist "LAST_PROJECT_PATH=/valahol/mashol`nLAST_PLATFORM=codex"
        $r = Invoke-Install -ArgList @('-Platform', 'claude', '-Path', $PROJ, '-Force') -Env $script:HIST_ON
        $r.Code | Should -Be 0
        $h = Get-Content $hist
        $h | Should -Contain 'PROJECT=/valahol/mashol'
        $h | Should -Contain "PROJECT=$PROJ"
        $h | Should -Contain "LAST=$PROJ"
        ($h -match '^LAST_PROJECT_PATH=').Count | Should -Be 0
        (Invoke-Install -ArgList @('-Platform', 'codex', '-Path', $PROJ) -Env $script:HIST_ON).Code | Should -Be 0
        (Invoke-Install -ArgList @('-Uninstall', '-Platform', 'claude', '-Path', $PROJ) -Env $script:HIST_ON).Code | Should -Be 0
        Get-Content $hist | Should -Contain "PROJECT=$PROJ"
        (Invoke-Install -ArgList @('-Uninstall', '-Platform', 'codex', '-Path', $PROJ) -Env $script:HIST_ON).Code | Should -Be 0
        Get-Content $hist | Should -Not -Contain "PROJECT=$PROJ"
        Get-Content $hist | Should -Contain 'LAST=/valahol/mashol'
    }

    # ── a gépen lévő telepítések: a nyitó kérdés, a 2-es fa, a 3-as választás, -UpdateAll ──

    # @case T1-124 platforms=claude
    It 'T1-124 nyitó kérdés: üres listánál nincs; csak törölt útvonalnál egyszer kiírja, és nincs kérdés' {
        Remove-Item -Force (Join-Path $SRC 'history') -ErrorAction SilentlyContinue
        $r = Invoke-Install -Stdin @($PROJ, '4', '', '', '', '') -Env $script:KEYS_ON
        $r.Code | Should -Be 0
        $r.Out | Should -Not -Match 'Step 0'
        $gone = Join-Path $PROJ 'torolve'
        Set-Content (Join-Path $SRC 'history') "PROJECT=$gone`nLAST=$gone"
        $r = Invoke-Install -Stdin @('q') -Env $script:KEYS_ON
        $r.Out | Should -Match ([regex]::Escape("$($gone): -> deleted"))
        $r.Out | Should -Not -Match 'Step 0'
        Get-Content (Join-Path $SRC 'history') -Raw | Should -Not -Match 'torolve'
    }

    # @case T1-125 platforms=claude,cursor errors="No input - cancelled."
    It 'T1-125 a 2-es fa: fel/le, szóköz, Enter; Esc és b vissza; q kilép; üres pipával nem indul; csak a kipipált frissül' {
        Set-TwoProjects
        $r = Invoke-Install -Stdin @('2', "b2", "$([char]27)2", 'q') -Env $script:KEYS_ON
        $r.Code | Should -Be 0
        $r.Out | Should -Match 'Step 0: ale-spec is already installed on this machine'
        $r.Out | Should -Match ([regex]::Escape('Every agent in every folder keeps its ale-spec installation settings. To change them, choose option 3 in the previous menu.'))
        $r.Out | Should -Match ([regex]::Escape('Esc or b = back to the previous menu, q = quit.'))
        $r.Out | Should -Match ([regex]::Escape('[x] all'))
        $r.Out | Should -Match 'training mode'
        $r.Out | Should -Match 'project: hu'
        $r.Out | Should -Match 'Cancelled - nothing was installed.'
        ([regex]::Matches($r.Out, 'Step 0:')).Count | Should -Be 3
        $down = "$([char]27)[B"
        $r = Invoke-Install -Stdin @('2', ' ', "$down$down$down$down ", '') -Env $script:KEYS_ON
        $r.Code | Should -Be 0
        $r.Out | Should -Match 'Nothing is ticked.'
        $r.Out | Should -Match '1 updated, 0 skipped'
        $r.Out | Should -Match ([regex]::Escape("$($script:PROJ2) · cursor"))
        $r.Out | Should -Not -Match ([regex]::Escape("$($script:PROJ) · claude"))
        $r = Invoke-Install -Env $script:KEYS_ON
        $r.Code | Should -Be 1
        $r.Out | Should -Match 'No input - cancelled.'
    }

    # @case T1-126 platforms=cursor
    It 'T1-126 a 3-as pont: az ágens beállításai az alapértékek, útvonal-kérdés nélkül; a „megadom az útvonalat” sor üres kérdéssel' {
        Set-TwoProjects
        $down = "$([char]27)[B"
        $r = Invoke-Install -Stdin @('3', "$down$down$down", '', '', '', '') -Env $script:KEYS_ON
        $r.Code | Should -Be 0
        $r.Out | Should -Match ([regex]::Escape("Target project: $($script:PROJ2) · platform: cursor"))
        $r.Out | Should -Match ([regex]::Escape('Hungarian [default]'))
        $r.Out | Should -Not -Match 'Step 1: Project folder'
        $reg = Get-Content (Join-Path $script:PROJ2 '.cursor/alespec-install.json') -Raw | ConvertFrom-Json
        $reg.prompt_lang | Should -Be 'hu'
        $reg.project_lang | Should -Be 'hu'
        $r = Invoke-Install -Stdin @('3', "$([char]27)[A", $script:PROJ2, '5', '', '', '', '') -Env $script:KEYS_ON
        $r.Out | Should -Match ([regex]::Escape("not on the list — I'll enter the project path"))
        $r.Out | Should -Match 'Step 1: Project folder'
        $r.Out | Should -Not -Match 'Last installation location'
    }

    # @case T1-127 switches=UpdateAll,Path platforms=claude,cursor
    It 'T1-127 -UpdateAll: mindenki a saját beállításaival (a gyakorló mód marad); ütközés kimarad, összesít; -Path csak azt a projektet' {
        Set-TwoProjects
        $agent = Get-ChildItem (Join-Path $script:PROJ2 '.cursor/agents') | Select-Object -First 1
        Add-Content $agent.FullName '# helyben'
        $r = Invoke-Install -ArgList @('-UpdateAll') -Env $script:HIST_ON
        $r.Code | Should -Be 1
        $r.Out | Should -Match '1 updated, 1 skipped'
        $r.Out | Should -Match ([regex]::Escape("$($script:PROJ2) · cursor: conflict — run option 3"))
        (Get-Reg '.claude/alespec-install.json').training_mode | Should -Be $true
        $r = Invoke-Install -ArgList @('-UpdateAll', '-Path', $PROJ) -Env $script:HIST_ON
        $r.Code | Should -Be 0
        $r.Out | Should -Match '1 updated, 0 skipped'
        $r.Out | Should -Not -Match ([regex]::Escape($script:PROJ2))
    }

    # @case T1-128 switches=UpdateAll errors="-UpdateAll keeps the settings of every installation"
    It 'T1-128 -UpdateAll más telepítési paraméterrel: megáll' {
        $r = Invoke-Install -ArgList @('-UpdateAll', '-Platform', 'claude')
        $r.Code | Should -Be 2
        $r.Out | Should -Match ([regex]::Escape('-UpdateAll keeps the settings of every installation: it can only be combined with -Path.'))
        (Invoke-Install -ArgList @('-UpdateAll', '-TrainingMode')).Code | Should -Be 2
    }

    # ── a git-szolgáltató: paraméter, nyilvántartás, öröklés, a .ci/ bedrótozása ──

    # @case T1-099 switches=GitProvider errors="Azure DevOps is not implemented yet." platforms=claude
    It 'T1-099 -GitProvider: minden érték a nyilvántartásba; azure, ismeretlen és hiányzó érték → hiba' {
        foreach ($v in 'github', 'gitlab', 'bitbucket-cloud', 'bitbucket-server', 'local') {
            Install-Ok @('-Platform', 'claude', '-Force', '-GitProvider', $v) | Out-Null
            Get-Provider '.claude/alespec-install.json' | Should -Be $v
        }
        Remove-Item -Recurse -Force (Join-Path $PROJ '.claude')
        $r = Invoke-Install -ArgList @('-Platform', 'claude', '-Path', $PROJ, '-GitProvider', 'azure')
        $r.Code | Should -Be 2
        $r.Out | Should -Match 'Azure DevOps is not implemented yet.'
        $r = Invoke-Install -ArgList @('-Platform', 'claude', '-Path', $PROJ, '-GitProvider', 'gitea')
        $r.Code | Should -Not -Be 0
        $r.Out | Should -Match 'does not belong to the set'
        $r = Invoke-Install -ArgList @('-GitProvider')
        $r.Code | Should -Not -Be 0
        $r.Out | Should -Match "Missing an argument for parameter 'GitProvider'"
        Join-Path $PROJ '.claude' | Should -Not -Exist
    }

    # @case T1-100 switches=GitProvider,SddMode,CiAgent ci=claude-code platforms=claude
    It 'T1-100 paraméter nélkül nincs git_provider kulcs, üres CI_PROVIDER; gitlab-bal a három belépőben gitlab' {
        $r = Install-Ok @('-Platform', 'claude', '-SddMode', 'centralized', '-CiAgent', 'claude-code')
        Get-Provider '.claude/alespec-install.json' | Should -Be 'nincs'
        Get-CiProviderCount '' | Should -Be 3
        $r.Out | Should -Match 'Git provider: not decided'
        $r = Install-Ok @('-Platform', 'claude', '-Force', '-SddMode', 'centralized', '-CiAgent', 'claude-code', '-GitProvider', 'gitlab')
        Get-CiProviderCount 'gitlab' | Should -Be 3
        $r.Out | Should -Match 'Git provider: GitLab'
        $keys = @((Get-Reg '.claude/alespec-install.json').PSObject.Properties.Name)
        [array]::IndexOf($keys, 'git_provider') | Should -Be ([array]::IndexOf($keys, 'project_lang') + 1)
    }

    # @case T1-101 switches=GitProvider,SddMode,CiAgent errors="Centralized SDD needs GitHub or GitLab as the git provider" ci=claude-code platforms=claude
    It 'T1-101 központosított út csak GitHub/GitLab mellett: paraméterrel és örökölt értékkel is exit 2, írás nélkül' {
        foreach ($v in 'local', 'bitbucket-cloud', 'bitbucket-server') {
            $r = Invoke-Install -ArgList @('-Platform', 'claude', '-Path', $PROJ, '-SddMode', 'centralized', '-CiAgent', 'claude-code', '-GitProvider', $v)
            $r.Code | Should -Be 2
            $r.Out | Should -Match ([regex]::Escape("Centralized SDD needs GitHub or GitLab as the git provider (got: $v)."))
        }
        Join-Path $PROJ '.claude' | Should -Not -Exist
        Install-Ok @('-Platform', 'claude', '-GitProvider', 'local') | Out-Null
        $before = Get-TreeHash $PROJ
        $r = Invoke-Install -ArgList @('-Platform', 'claude', '-Path', $PROJ, '-Force', '-SddMode', 'centralized', '-CiAgent', 'claude-code')
        $r.Code | Should -Be 2
        $r.Out | Should -Match ([regex]::Escape('The value was kept from the previous installation. Give -GitProvider github|gitlab.'))
        Get-TreeHash $PROJ | Should -Be $before
    }

    # @case T1-102 switches=GitProvider,Force ci=claude-code platforms=claude
    It 'T1-102 öröklés: paraméter nélküli újratelepítés megtartja (a .ci/-ben is), a paraméter felülírja' {
        Install-Ok @('-Platform', 'claude', '-SddMode', 'centralized', '-CiAgent', 'claude-code', '-GitProvider', 'gitlab') | Out-Null
        $r = Install-Ok @('-Platform', 'claude', '-Force', '-SddMode', 'centralized', '-CiAgent', 'claude-code')
        Get-Provider '.claude/alespec-install.json' | Should -Be 'gitlab'
        Get-CiProviderCount 'gitlab' | Should -Be 3
        $r.Out | Should -Match ([regex]::Escape('Git provider: GitLab (kept from the previous installation)'))
        Install-Ok @('-Platform', 'claude', '-Force', '-SddMode', 'centralized', '-CiAgent', 'claude-code', '-GitProvider', 'github') | Out-Null
        Get-Provider '.claude/alespec-install.json' | Should -Be 'github'
        Get-CiProviderCount 'github' | Should -Be 3
    }

    # @case T1-103 switches=GitProvider ci=claude-code platforms=claude,cursor
    It 'T1-103 egy projekt, egy szolgáltató: a második platform örököl, a paraméter minden nyilvántartást átír' {
        Install-Ok @('-Platform', 'claude', '-SddMode', 'centralized', '-CiAgent', 'claude-code', '-GitProvider', 'gitlab') | Out-Null
        Install-Ok @('-Platform', 'cursor', '-SddMode', 'centralized', '-CiAgent', 'claude-code') | Out-Null
        Get-Provider '.cursor/alespec-install.json' | Should -Be 'gitlab'
        $r = Install-Ok @('-Platform', 'cursor', '-Force', '-SddMode', 'centralized', '-CiAgent', 'claude-code', '-GitProvider', 'github')
        $r.Out | Should -Match ([regex]::Escape('.claude/alespec-install.json: git_provider gitlab → github'))
        Get-Provider '.claude/alespec-install.json' | Should -Be 'github'
        Get-Provider '.cursor/alespec-install.json' | Should -Be 'github'
        Install-Ok @('-Platform', 'claude', '-Force', '-SddMode', 'centralized', '-CiAgent', 'claude-code') | Out-Null
        Get-CiProviderCount 'github' | Should -Be 3
        Get-Provider '.cursor/alespec-install.json' | Should -Be 'github'
        Edit-File '.cursor/alespec-install.json' '"git_provider": "github"' '"git_provider": "gitlab"'
        $r = Install-Ok @('-Platform', 'claude', '-Force', '-SddMode', 'centralized', '-CiAgent', 'claude-code')
        $r.Out | Should -Match ([regex]::Escape('.cursor/alespec-install.json: git_provider gitlab → github'))
        Get-Provider '.cursor/alespec-install.json' | Should -Be 'github'
    }

    # @case T1-104 switches=GitProvider platforms=claude,copilot,cursor
    It 'T1-104 szolgáltató nélküli futás a többi nyilvántartáshoz nem nyúl; ellentmondó értékeknél nincs öröklés' {
        Install-Ok @('-Platform', 'claude') | Out-Null
        $reg = Join-Path $PROJ '.claude/alespec-install.json'
        $before = (Get-FileHash $reg -Algorithm SHA256).Hash
        Install-Ok @('-Platform', 'copilot') | Out-Null
        (Get-FileHash $reg -Algorithm SHA256).Hash | Should -Be $before
        Install-Ok @('-Platform', 'claude', '-Force', '-GitProvider', 'gitlab') | Out-Null
        Edit-File '.github/alespec-install.json' '"git_provider": "gitlab"' '"git_provider": "github"'
        $r = Install-Ok @('-Platform', 'cursor')
        $r.Out | Should -Match ([regex]::Escape('the registries of the project name different git providers (github, gitlab)'))
        Get-Provider '.cursor/alespec-install.json' | Should -Be 'nincs'
    }

    # @case T1-105 switches=Uninstall,GitProvider platforms=claude,copilot
    It 'T1-105 eltávolítás után: egy platformnál nincs öröklés, két platformnál a megmaradtból örököl' {
        Install-Ok @('-Platform', 'claude', '-GitProvider', 'gitlab') | Out-Null
        (Invoke-Install -ArgList @('-Uninstall', '-Platform', 'claude', '-Path', $PROJ)).Code | Should -Be 0
        Install-Ok @('-Platform', 'claude') | Out-Null
        Get-Provider '.claude/alespec-install.json' | Should -Be 'nincs'
        Install-Ok @('-Platform', 'claude', '-Force', '-GitProvider', 'gitlab') | Out-Null
        Install-Ok @('-Platform', 'copilot') | Out-Null
        Get-Provider '.github/alespec-install.json' | Should -Be 'gitlab'
        (Invoke-Install -ArgList @('-Uninstall', '-Platform', 'claude', '-Path', $PROJ)).Code | Should -Be 0
        Install-Ok @('-Platform', 'claude') | Out-Null
        Get-Provider '.claude/alespec-install.json' | Should -Be 'gitlab'
    }

    # @case T1-106 switches=GitProvider,SddMode errors="The .ci/ folder of a centralized installation of another platform is wired to|The .ci/ folder of a centralized installation of another platform needs GitHub or GitLab:" ci=claude-code platforms=claude,copilot
    It 'T1-106 egy másik platform központosított .ci/-je mellett: izoláltan eltérő vagy local érték → exit 2, írás nélkül; paraméter nélkül átmegy' {
        Install-Ok @('-Platform', 'claude', '-SddMode', 'centralized', '-CiAgent', 'claude-code', '-GitProvider', 'gitlab') | Out-Null
        Install-Ok @('-Platform', 'copilot', '-SddMode', 'centralized', '-CiAgent', 'claude-code') | Out-Null
        $before = Get-TreeHash $PROJ
        $r = Invoke-Install -ArgList @('-Platform', 'copilot', '-Path', $PROJ, '-Force', '-GitProvider', 'github')
        $r.Code | Should -Be 2
        $r.Out | Should -Match ([regex]::Escape('The .ci/ folder of a centralized installation of another platform is wired to gitlab: an isolated installation cannot switch it to github.'))
        $r.Out | Should -Match ([regex]::Escape('Reinstall centralized: -SddMode centralized -CiAgent claude-code -GitProvider github'))
        Get-TreeHash $PROJ | Should -Be $before
        $r = Invoke-Install -ArgList @('-Platform', 'copilot', '-Path', $PROJ, '-Force', '-GitProvider', 'local')
        $r.Code | Should -Be 2
        $r.Out | Should -Match ([regex]::Escape('needs GitHub or GitLab: local cannot be chosen next to it.'))
        Get-TreeHash $PROJ | Should -Be $before
        $ci = Get-TreeHash (Join-Path $PROJ '.ci')
        Install-Ok @('-Platform', 'cursor') | Out-Null
        Get-Provider '.cursor/alespec-install.json' | Should -Be 'gitlab'
        Get-TreeHash (Join-Path $PROJ '.ci') | Should -Be $ci
    }

    # @case T1-107 switches=GitProvider,SddMode ci=claude-code platforms=claude,copilot
    It 'T1-107 sor nélküli és üres CI_PROVIDER mellett az eltérő github átmegy, a local nem; egyplatformos .ci/ izoláltan törlődik' {
        Install-Ok @('-Platform', 'claude', '-SddMode', 'centralized', '-CiAgent', 'claude-code') | Out-Null
        Install-Ok @('-Platform', 'copilot', '-GitProvider', 'github') | Out-Null
        Get-Provider '.github/alespec-install.json' | Should -Be 'github'
        (Invoke-Install -ArgList @('-Platform', 'copilot', '-Path', $PROJ, '-Force', '-GitProvider', 'local')).Code | Should -Be 2
        Edit-File '.ci/ci-run-review-merge.sh' '(?m)^CI_PROVIDER=.*\n' ''
        Install-Ok @('-Platform', 'copilot', '-Force', '-GitProvider', 'gitlab') | Out-Null
        (Invoke-Install -ArgList @('-Platform', 'copilot', '-Path', $PROJ, '-Force', '-GitProvider', 'bitbucket-server')).Code | Should -Be 2
        Remove-Item -Recurse -Force $PROJ; New-Item -ItemType Directory $PROJ | Out-Null
        Install-Ok @('-Platform', 'claude', '-SddMode', 'centralized', '-CiAgent', 'claude-code', '-GitProvider', 'gitlab') | Out-Null
        Install-Ok @('-Platform', 'claude', '-Force', '-GitProvider', 'bitbucket-cloud') | Out-Null
        Join-Path $PROJ '.ci' | Should -Not -Exist
        Get-Provider '.claude/alespec-install.json' | Should -Be 'bitbucket-cloud'
    }

    # @case T1-108 ci=claude-code platforms=claude,copilot
    It 'T1-108 --print-git-provider: az örökölt érték, és a .ci/ értékei csak egy másik platform .ci/-je mellett' {
        Get-ProviderLine 'claude' | Should -Be 'PROVIDER inherited= ci= ci_agent='
        Install-Ok @('-Platform', 'claude', '-SddMode', 'centralized', '-CiAgent', 'claude-code', '-GitProvider', 'gitlab') | Out-Null
        Get-ProviderLine 'claude' | Should -Be 'PROVIDER inherited=gitlab ci= ci_agent='
        Get-ProviderLine 'copilot' | Should -Be 'PROVIDER inherited=gitlab ci=gitlab ci_agent=claude-code'
        Edit-File '.ci/ci-run-review-merge.sh' '(?m)^CI_PROVIDER=.*\n' ''
        Get-ProviderLine 'copilot' | Should -Be 'PROVIDER inherited=gitlab ci= ci_agent=claude-code'
    }

    # @case T1-109 platforms=claude
    It 'T1-109 interaktív szolgáltató-menü: Enter = nincs döntés; a szürke Azure újrakérdez; Enter a korábbi értéket tartja' {
        $r = Invoke-Install -Stdin @($PROJ, '4', '', '', '', '')
        $r.Code | Should -Be 0
        $r.Out | Should -Match ([regex]::Escape('Enter: [default] not decided now'))
        Get-Provider '.claude/alespec-install.json' | Should -Be 'nincs'
        $r = Invoke-Install -Stdin @($PROJ, '4', '', '', '6', '9', '2', '')
        $r.Code | Should -Be 0
        $r.Out | Should -Match 'Not implemented yet.'
        $r.Out | Should -Match ([regex]::Escape('Please choose a number from 1 to 6, or press Enter.'))
        Get-Provider '.claude/alespec-install.json' | Should -Be 'gitlab'
        $r = Invoke-Install -Stdin @($PROJ, '4', '', '', '', '')
        $r.Code | Should -Be 0
        $r.Out | Should -Match ([regex]::Escape('Enter: [default: keep gitlab]'))
        $r.Out | Should -Match ([regex]::Escape('Git provider: GitLab (kept from the previous installation)'))
        Get-Provider '.claude/alespec-install.json' | Should -Be 'gitlab'
    }

    # @case T1-110 platforms=claude
    It 'T1-110 interaktív: local mellett a 2/d központosított sora szürke, nem választható' {
        $r = Invoke-Install -Stdin @($PROJ, '4', '', '', '5', '2', '')
        $r.Code | Should -Be 0
        $r.Out | Should -Match ([regex]::Escape('Centralized - needs GitHub or GitLab (the git provider: Local (no PR))'))
        $r.Out | Should -Match ([regex]::Escape('Centralized SDD needs GitHub or GitLab - choose 1'))
        Join-Path $PROJ '.ci' | Should -Not -Exist
        Get-Provider '.claude/alespec-install.json' | Should -Be 'local'
    }

    # @case T1-111 ci=claude-code platforms=claude,copilot
    It 'T1-111 interaktív, egy másik platform .ci/-je mellett: local azonnal exit 2; eltérő github izoláltan exit 2, központosítottan átmegy' {
        Install-Ok @('-Platform', 'claude', '-SddMode', 'centralized', '-CiAgent', 'claude-code', '-GitProvider', 'gitlab') | Out-Null
        $before = Get-TreeHash $PROJ
        $r = Invoke-Install -Stdin @($PROJ, '6', '', '', '5')
        $r.Code | Should -Be 2
        $r.Out | Should -Match ([regex]::Escape('needs GitHub or GitLab: local cannot be chosen next to it.'))
        $r = Invoke-Install -Stdin @($PROJ, '6', '', '', '1', '')
        $r.Code | Should -Be 2
        $r.Out | Should -Match ([regex]::Escape('is wired to gitlab: an isolated installation cannot switch it to github.'))
        Get-TreeHash $PROJ | Should -Be $before
        $r = Invoke-Install -Stdin @($PROJ, '6', '', '', '1', '2', '1', '1')
        $r.Code | Should -Be 0
        Get-CiProviderCount 'github' | Should -Be 3
        Get-Provider '.claude/alespec-install.json' | Should -Be 'github'
    }

    # @case T1-112 errors="An error occurred while reading the previous installation!" platforms=claude
    It 'T1-112 a korábbi telepítés lekérdezése hibával: exit 1, írás nélkül' {
        Set-Content -Path (Join-Path $SRC 'prompts/scripts/install-helper.py') -Value "import sys`nsys.exit(3)"
        $r = Invoke-Install -ArgList @('-Platform', 'claude', '-Path', $PROJ)
        $r.Code | Should -Be 1
        $r.Out | Should -Match 'An error occurred while reading the previous installation!'
        @(Get-ChildItem -Force $PROJ).Count | Should -Be 0
    }

    # ── -TrainingMode (gyakorló mód) ─────────────────────────────────────────

    # @case T1-113 switches=TrainingMode platforms=claude
    It 'T1-113 -TrainingMode: a nyolc skill a gyakorló változat, a nyilvántartás kulcsa, az ON sor' {
        $r = Install-Ok @('-Platform', 'claude', '-PromptLang', 'hu', '-ProjectLang', 'hu', '-TrainingMode')
        $r.Out | Should -Match 'TRAINING MODE — DO NOT USE IN PRODUCTION'
        # a sor a nyitóképernyőn (a „Welcome” blokk alatt) és az összefoglalóban is áll
        ([regex]::Matches($r.Out, 'TRAINING MODE — DO NOT USE IN PRODUCTION')).Count | Should -BeGreaterOrEqual 2
        $r.Out | Should -Match ([regex]::Escape('02–05, quick-flow, 07-validate and validate-quick-flow are the short training versions (the model decides instead of asking'))
        foreach ($s in @('as-02-write-spec', 'as-03a-write-code-plan', 'as-03b-write-test-plan', 'as-04-write-tasks', 'as-quick-flow',
                         'as-05-analyze', 'as-07-validate', 'as-validate-quick-flow')) {
            Join-Path $PROJ ".claude/skills/$s/SKILL.md" | Should -FileContentMatch 'alespec:training-version'
        }
        Join-Path $PROJ '.claude/skills/as-06-implement/SKILL.md' | Should -Not -FileContentMatch 'alespec:training-version'
        Join-Path $PROJ '.claude/alespec-install.json' | Should -FileContentMatch '"training_mode": true'
    }

    # @case T1-114 switches=TrainingMode,SddMode errors="-TrainingMode with -SddMode centralized only works with -CiAgent none" ci=claude-code
    It 'T1-114 -TrainingMode + centralized CI-ágenssel → exit 2, írás nélkül' {
        $r = Invoke-Install -ArgList @('-Platform', 'claude', '-Path', $PROJ, '-TrainingMode', '-SddMode', 'centralized', '-CiAgent', 'claude-code', '-GitProvider', 'github')
        $r.Code | Should -Be 2
        $r.Out | Should -Match ([regex]::Escape('-TrainingMode with -SddMode centralized only works with -CiAgent none (ale-spec does not run on CI).'))
        @(Get-ChildItem -Force $PROJ).Count | Should -Be 0
    }

    # @case T1-117 switches=TrainingMode platforms=claude
    It 'T1-117 -TrainingMode interaktívan: a nyelvekre és a ciklusvégre is kérdez (Enter = izolált)' {
        $r = Invoke-Install -ArgList @('-TrainingMode') -Stdin @($PROJ, '4', '2', '3', '', '', '')
        $r.Code | Should -Be 0
        $r.Out | Should -Match 'Which language should the PROMPTS be in\?'
        $r.Out | Should -Match 'Which language should the PROJECT be in\?'
        # a projekt-nyelv: 1) English [default] · 2) Hungarian; a tervezettek szürkén, nem választhatók
        $r.Out | Should -Match '1\) English \[default\]'
        $r.Out | Should -Match 'Polish   \(coming soon\)'
        $r.Out | Should -Match 'German   \(coming soon\)'
        $r.Out | Should -Match 'Spanish  \(coming soon\)'
        # a szürke sorok mindkét nyelvi menüben (prompt és projekt), a lengyel az utolsó
        ([regex]::Matches($r.Out, 'Polish   \(coming soon\)')).Count | Should -Be 2
        $r.Out | Should -Match '(?s)German   \(coming soon\).*Spanish  \(coming soon\).*Polish   \(coming soon\)'
        $r.Out | Should -Match 'Please choose 1 or 2\.'
        $r.Out | Should -Match 'How does a cycle close\?'
        $reg = Get-Content (Join-Path $PROJ '.claude/alespec-install.json') -Raw
        $reg | Should -Match '"prompt_lang": "hu"'
        $reg | Should -Match '"project_lang": "en"'
        $reg | Should -Match '"training_mode": true'
        Join-Path $PROJ '.ci' | Should -Not -Exist
    }

    # @case T1-115 switches=TrainingMode platforms=claude
    It 'T1-115 újratelepítés kapcsoló nélkül: a teljes változat vissza, az OFF sor, a kulcs nincs' {
        Install-Ok @('-Platform', 'claude', '-TrainingMode') | Out-Null
        $r = Install-Ok @('-Platform', 'claude', '-Force')
        $r.Out | Should -Match 'Training mode: OFF'
        Join-Path $PROJ '.claude/skills/as-05-analyze/SKILL.md' | Should -Not -FileContentMatch 'alespec:training-version'
        Join-Path $PROJ '.claude/skills/as-02-write-spec/SKILL.md' | Should -Not -FileContentMatch 'alespec:training-version'
        Join-Path $PROJ '.claude/alespec-install.json' | Should -Not -FileContentMatch 'training_mode'
    }

    # @case T1-116 switches=TrainingMode platforms=claude
    It 'T1-116 -TrainingMode -SddMode nélkül: nincs ciklusvég-menü, izolált' {
        $r = Install-Ok @('-Platform', 'claude', '-TrainingMode')
        $r.Out | Should -Not -Match 'How does a cycle close\?'
        Join-Path $PROJ '.ci' | Should -Not -Exist
        Join-Path $PROJ '.claude/alespec-install.json' | Should -FileContentMatch '"training_mode": true'
    }
}
