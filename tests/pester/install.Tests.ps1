# T1′ — the branches of `install.ps1` (Pester 5, in the `tests/Containerfile` image). Above every
# case a `# @case` line says what it covers (`T0/completeness` counts from it):
# switches= the parameters · errors= the fixed start of the error message (several separated by `|`) · platforms= ·
# ci=. The case ID is that of its T1 (`bats`) pair.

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

    # A copy of the source: the installer writes the `history` file into its own folder.
    function New-Source {
        $s = New-TempDir
        foreach ($x in 'prompts', 'docs', 'install.ps1', 'install.sh', 'VERSION', '.gitattributes') {
            Copy-Item -Recurse -Path (Join-Path $script:REPO $x) -Destination $s
        }
        return $s
    }

    function Strip([string]$t) { return ($t -replace "`e\[[0-9;]*m", '') }

    # Running the installer in a separate `pwsh` process; the exit code and the output.
    function Invoke-Install {
        param([string[]]$ArgList = @(), [string[]]$Stdin = $null, [hashtable]$Env = @{})
        $saved = @{}
        foreach ($k in $Env.Keys) { $saved[$k] = [Environment]::GetEnvironmentVariable($k); [Environment]::SetEnvironmentVariable($k, $Env[$k]) }
        try {
            # Every run gets standard input (even if empty), and a time limit: an interactive
            # question may not hang the test even after the end of the input.
            $in = if ($null -ne $Stdin) { ($Stdin -join "`n") + "`n" } else { "" }
            $pwsh = Join-Path $PSHOME 'pwsh'
            $out = $in | & /usr/bin/timeout 60 $pwsh -NoProfile -File $script:INSTALL @ArgList 2>&1 | Out-String
            $code = $LASTEXITCODE
        } finally {
            foreach ($k in $saved.Keys) { [Environment]::SetEnvironmentVariable($k, $saved[$k]) }
        }
        # The guard: the installer interface is English — the output may not contain a Hungarian accented letter.
        $plain = Strip $out
        $hu = @($plain -split "`n" | Where-Object { $_ -cmatch '[áéíóöőúüűÁÉÍÓÖŐÚÜŰ]' })
        if ($hu.Count -gt 0) { throw "Hungarian text in the installer output: $($hu[0..([Math]::Min(4, $hu.Count - 1))] -join ' | ')" }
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

    # One registry of the target project (`alespec-install.json`), as an object.
    function Get-Reg([string]$Rel) { return Get-Content (Join-Path $script:PROJ $Rel) -Raw | ConvertFrom-Json }

    # The hash of every file of the tree, in one text (for the "untouched" check).
    function Get-TreeHash([string]$Dir) {
        return (Get-ChildItem -Recurse -File -Force $Dir | Sort-Object FullName |
                ForEach-Object { "$($_.FullName) $((Get-FileHash -Algorithm SHA256 $_.FullName).Hash)" }) -join "`n"
    }

    # The `git_provider` field of the registry (`absent` if the key is missing).
    function Get-Provider([string]$Rel) {
        $d = Get-Reg $Rel
        if ($d.PSObject.Properties.Name -contains 'git_provider') { return $d.git_provider }
        return 'absent'
    }

    # How many `.ci/` entry points hold exactly this `CI_PROVIDER` line.
    function Get-CiProviderCount([string]$Value) {
        return @(Get-ChildItem (Join-Path $script:PROJ '.ci') -Filter '*.sh' |
                 Where-Object { (Get-Content $_.FullName) -contains "CI_PROVIDER=`"$Value`"" }).Count
    }

    # Replacing a text in a file (for the manual-edit checks).
    function Edit-File([string]$Rel, [string]$Pattern, [string]$Replacement) {
        $p = Join-Path $script:PROJ $Rel
        Set-Content -Path $p -NoNewline -Value ((Get-Content $p -Raw) -replace $Pattern, $Replacement)
    }

    # The helper's read-only query (`PROVIDER inherited=… ci=… ci_agent=…`).
    function Get-ProviderLine([string]$Platform) {
        return ((& python3 (Join-Path $script:SRC 'prompts/scripts/install-helper.py') --print-git-provider $script:PROJ $Platform) | Out-String).Trim()
    }

    # The hash of the project's files without the registries (`installed_at` changes on every install).
    function Get-ProjHash([string]$Dir) {
        return (Get-ChildItem -Recurse -File -Force $Dir | Where-Object { $_.Name -ne 'alespec-install.json' } |
                Sort-Object FullName |
                ForEach-Object { "$($_.FullName) $((Get-FileHash -Algorithm SHA256 $_.FullName).Hash)" }) -join "`n"
    }

    # The list on (`HIST_ON`), and the menu with redirected input (`KEYS_ON`).
    $script:HIST_ON = @{ ALESPEC_NO_HISTORY = '' }
    $script:KEYS_ON = @{ ALESPEC_NO_HISTORY = ''; ALESPEC_KEYS_FROM_STDIN = '1' }

    # Two installed projects on the list (`PROJ` claude, in training mode; `PROJ2` cursor, hu/hu).
    function Set-TwoProjects {
        $script:PROJ2 = New-TempDir
        $r = Invoke-Install -ArgList @('-Platform', 'claude', '-Path', $script:PROJ, '-TrainingMode') -Env $script:HIST_ON
        if ($r.Code -ne 0) { throw "the install failed: $($r.Out)" }
        $r = Invoke-Install -ArgList @('-Platform', 'cursor', '-Path', $script:PROJ2, '-PromptLang', 'hu', '-ProjectLang', 'hu') -Env $script:HIST_ON
        if ($r.Code -ne 0) { throw "the install failed: $($r.Out)" }
    }

    function Install-Ok([string[]]$ArgList) {
        $r = Invoke-Install -ArgList ($ArgList + @('-Path', $script:PROJ))
        if ($r.Code -ne 0) { throw "the install failed (rc=$($r.Code)):`n$($r.Out)" }
        return $r
    }
}

Describe 'install.ps1' {

    BeforeEach {
        $script:SRC = New-Source
        $script:PROJ = New-TempDir
        $script:INSTALL = Join-Path $script:SRC 'install.ps1'
        # the list of installations on the machine is off by default; the cases measuring the list turn it on
        $env:ALESPEC_NO_HISTORY = '1'
    }

    # ── -Platform ────────────────────────────────────────────────────────────

    # @case T1-001 switches=Platform,Path,PromptLang,ProjectLang platforms=claude
    It 'T1-001 -Platform claude: installs, the tree is in place' {
        Install-Ok @('-Platform', 'claude', '-PromptLang', 'en', '-ProjectLang', 'hu') | Out-Null
        Join-Path $PROJ '.claude/skills/as-07-validate/SKILL.md' | Should -Exist
        Join-Path $PROJ '.claude/agents/as-reviewer.md' | Should -Exist
        Join-Path $PROJ '.ci' | Should -Not -Exist
    }

    # @case T1-002 switches=Platform
    It 'T1-002 -Platform without a value → error' {
        $r = Invoke-Install -ArgList @('-Platform')
        $r.Code | Should -Not -Be 0
        $r.Out | Should -Match "Missing an argument for parameter 'Platform'"
    }

    # @case T1-003 switches=Platform
    It 'T1-003 -Platform unknown → error' {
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
    It 'T1-008 -Platform antigravity-legacy without -Force → exit 2' {
        $r = Invoke-Install -ArgList @('-Platform', 'antigravity-legacy', '-Path', $PROJ)
        $r.Code | Should -Be 2
        $r.Out | Should -Match 'can only be installed with -Force'
    }

    # @case T1-009 switches=Platform,Force platforms=antigravity-legacy
    It 'T1-009 -Platform antigravity-legacy -Force → agent.json' {
        Install-Ok @('-Platform', 'antigravity-legacy', '-Force') | Out-Null
        Join-Path $PROJ '.agents/agents/as-reviewer/agent.json' | Should -Exist
    }

    # ── the languages ────────────────────────────────────────────────────────

    # @case T1-010 switches=PromptLang,ProjectLang
    It 'T1-010 -PromptLang hu -ProjectLang en' {
        Install-Ok @('-Platform', 'claude', '-PromptLang', 'hu', '-ProjectLang', 'en') | Out-Null
        Get-Content (Join-Path $PROJ '.claude/scripts/lang-keys.json') -Raw | Should -Match '"lang": "en"'
        Get-Content (Join-Path $PROJ '.claude/skills/as-cycle-status/SKILL.md') -Raw | Should -Match 'Ciklus'
    }

    # @case T1-011 switches=PromptLang
    It 'T1-011 -PromptLang without a value → error' {
        $r = Invoke-Install -ArgList @('-PromptLang')
        $r.Code | Should -Not -Be 0
        $r.Out | Should -Match "Missing an argument for parameter 'PromptLang'"
    }

    # @case T1-012 switches=PromptLang
    It 'T1-012 -PromptLang de → error' {
        $r = Invoke-Install -ArgList @('-PromptLang', 'de', '-Platform', 'claude', '-Path', $PROJ)
        $r.Code | Should -Not -Be 0
        $r.Out | Should -Match 'does not belong to the set'
    }

    # @case T1-013 switches=ProjectLang
    It 'T1-013 -ProjectLang without a value → error' {
        $r = Invoke-Install -ArgList @('-ProjectLang')
        $r.Code | Should -Not -Be 0
        $r.Out | Should -Match "Missing an argument for parameter 'ProjectLang'"
    }

    # @case T1-014 switches=ProjectLang
    It 'T1-014 -ProjectLang fr → error' {
        $r = Invoke-Install -ArgList @('-ProjectLang', 'fr', '-Platform', 'claude', '-Path', $PROJ)
        $r.Code | Should -Not -Be 0
        $r.Out | Should -Match 'does not belong to the set'
    }

    # @case T1-015 switches=Platform,Path
    It 'T1-015 non-interactive default: project en, isolated' {
        $r = Install-Ok @('-Platform', 'claude')
        # the closing message: every agent must be restarted in the target project
        $r.Out | Should -Match 'RESTART EVERY AGENT in the target project\.'
        Get-Content (Join-Path $PROJ '.claude/scripts/lang-keys.json') -Raw | Should -Match '"lang": "en"'
        Join-Path $PROJ '.ci' | Should -Not -Exist
    }

    # ── -Path and -Force ─────────────────────────────────────────────────────

    # @case T1-016 switches=Path
    It 'T1-016 -Path without a value → error' {
        $r = Invoke-Install -ArgList @('-Platform', 'claude', '-Path')
        $r.Code | Should -Not -Be 0
        $r.Out | Should -Match "Missing an argument for parameter 'Path'"
    }

    # @case T1-017 switches=Path errors="The given target project does not exist:"
    It 'T1-017 -Path to a missing folder → exit 2' {
        $r = Invoke-Install -ArgList @('-Platform', 'claude', '-Path', (Join-Path $PROJ 'nincs'))
        $r.Code | Should -Be 2
        $r.Out | Should -Match 'The given target project does not exist:'
    }

    # @case T1-018 switches=Force errors="Locally modified framework files: not overwritten in non-interactive mode." platforms=copilot
    It 'T1-018 locally modified framework file: stops without -Force, naming the file, untouched' {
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
    It 'T1-019 locally modified framework file with -Force: overwritten, the log lists it' {
        Install-Ok @('-Platform', 'claude') | Out-Null
        Set-Content (Join-Path $PROJ '.claude/skills/as-version/SKILL.md') 'saját'
        $r = Install-Ok @('-Platform', 'claude', '-Force')
        $r.Out | Should -Match ([regex]::Escape('Overwritten (locally modified framework file): .claude/skills/as-version/SKILL.md'))
        (Get-Content (Join-Path $PROJ '.claude/skills/as-version/SKILL.md') -Raw).Trim() | Should -Not -Be 'saját'
    }

    # ── the cycle-end mode and the CI agent ──────────────────────────────────

    # @case T1-020 switches=SddMode,CiAgent ci=claude-code
    It 'T1-020 -SddMode centralized -CiAgent claude-code → .ci/ wired in' {
        Install-Ok @('-Platform', 'claude', '-SddMode', 'centralized', '-CiAgent', 'claude-code') | Out-Null
        Get-Content (Join-Path $PROJ '.ci/ci-run-skill.sh') -Raw | Should -Match '(?m)^CI_AGENT="claude-code"'
    }

    # @case T1-021 switches=SddMode
    It 'T1-021 -SddMode without a value → error' {
        $r = Invoke-Install -ArgList @('-SddMode')
        $r.Code | Should -Not -Be 0
        $r.Out | Should -Match "Missing an argument for parameter 'SddMode'"
    }

    # @case T1-022 switches=SddMode
    It 'T1-022 -SddMode unknown → error' {
        $r = Invoke-Install -ArgList @('-SddMode', 'hybrid', '-Platform', 'claude', '-Path', $PROJ)
        $r.Code | Should -Not -Be 0
        $r.Out | Should -Match 'does not belong to the set'
    }

    # @case T1-023 switches=SddMode errors="With -SddMode centralized, -CiAgent is required"
    It 'T1-023 centralized without -CiAgent → exit 2' {
        $r = Invoke-Install -ArgList @('-Platform', 'claude', '-Path', $PROJ, '-SddMode', 'centralized')
        $r.Code | Should -Be 2
        $r.Out | Should -Match 'With -SddMode centralized, -CiAgent is required'
    }

    # @case T1-024 switches=CiAgent
    It 'T1-024 -CiAgent without a value → error' {
        $r = Invoke-Install -ArgList @('-CiAgent')
        $r.Code | Should -Not -Be 0
        $r.Out | Should -Match "Missing an argument for parameter 'CiAgent'"
    }

    # @case T1-025 switches=CiAgent
    It 'T1-025 -CiAgent unknown → error' {
        $r = Invoke-Install -ArgList @('-Platform', 'claude', '-Path', $PROJ, '-SddMode', 'centralized', '-CiAgent', 'gemini')
        $r.Code | Should -Not -Be 0
        $r.Out | Should -Match 'does not belong to the set'
    }

    # @case T1-026 switches=CiAgent errors="-CiAgent only makes sense with -SddMode centralized."
    It 'T1-026 -CiAgent in isolated mode → exit 2' {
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
    It 'T1-029 -CiAgent antigravity: the permission mode defaults to rules' {
        Install-Ok @('-Platform', 'antigravity', '-SddMode', 'centralized', '-CiAgent', 'antigravity') | Out-Null
        $body = Get-Content (Join-Path $PROJ '.ci/ci-run-skill.sh') -Raw
        $body | Should -Match '(?m)^CI_AGENT="antigravity"'
        $body | Should -Match '(?m)^CI_AGENT_PERMISSIONS="rules"'
    }

    # @case T1-030 switches=CiAgent,CiAgentCommand ci=command
    It 'T1-030 -CiAgent command with a template' {
        Install-Ok @('-Platform', 'claude', '-SddMode', 'centralized', '-CiAgent', 'command', '-CiAgentCommand', 'mytool run {prompt}') | Out-Null
        Get-Content (Join-Path $PROJ '.ci/ci-run-skill.sh') -Raw | Should -Match 'mytool run \{prompt\}'
    }

    # @case T1-031 switches=CiAgentCommand
    It 'T1-031 -CiAgentCommand without a value → error' {
        $r = Invoke-Install -ArgList @('-CiAgentCommand')
        $r.Code | Should -Not -Be 0
        $r.Out | Should -Match "Missing an argument for parameter 'CiAgentCommand'"
    }

    # @case T1-032 switches=CiAgentCommand errors="With -CiAgent command, -CiAgentCommand is required"
    It 'T1-032 -CiAgent command without a template → exit 2' {
        $r = Invoke-Install -ArgList @('-Platform', 'claude', '-Path', $PROJ, '-SddMode', 'centralized', '-CiAgent', 'command')
        $r.Code | Should -Be 2
        $r.Out | Should -Match 'With -CiAgent command, -CiAgentCommand is required'
    }

    # @case T1-033 switches=CiAgentCommand errors="An error occurred while copying the files!"
    It 'T1-033 -CiAgentCommand without {prompt} → the installer stops' {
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
    It 'T1-035 -CiAgentPermissions without a value → error' {
        $r = Invoke-Install -ArgList @('-CiAgentPermissions')
        $r.Code | Should -Not -Be 0
        $r.Out | Should -Match "Missing an argument for parameter 'CiAgentPermissions'"
    }

    # @case T1-036 switches=CiAgentPermissions
    It 'T1-036 -CiAgentPermissions unknown → error' {
        $r = Invoke-Install -ArgList @('-CiAgentPermissions', 'all')
        $r.Code | Should -Not -Be 0
        $r.Out | Should -Match 'does not belong to the set'
    }

    # @case T1-037 switches=CiAgentPermissions errors="-CiAgentPermissions only makes sense with -CiAgent antigravity."
    It 'T1-037 -CiAgentPermissions on a non-antigravity branch → exit 2' {
        $r = Invoke-Install -ArgList @('-Platform', 'claude', '-Path', $PROJ, '-SddMode', 'centralized', '-CiAgent', 'claude-code', '-CiAgentPermissions', 'skip')
        $r.Code | Should -Be 2
        $r.Out | Should -Match '-CiAgentPermissions only makes sense with -CiAgent antigravity.'
    }

    # @case T1-038 switches=CiAgentPermissions errors="-CiAgentPermissions only makes sense with -SddMode centralized -CiAgent antigravity."
    It 'T1-038 -CiAgentPermissions in isolated mode → exit 2' {
        $r = Invoke-Install -ArgList @('-Platform', 'claude', '-Path', $PROJ, '-CiAgentPermissions', 'rules')
        $r.Code | Should -Be 2
        $r.Out | Should -Match '-CiAgentPermissions only makes sense with -SddMode centralized -CiAgent antigravity.'
    }

    # ── the documentation links ──────────────────────────────────────────────

    # @case T1-039 switches=DocsBaseUrl
    It 'T1-039 -DocsBaseUrl: the links point to the new base' {
        Install-Ok @('-Platform', 'claude', '-DocsBaseUrl', 'https://git.example.org/team') | Out-Null
        (Get-ChildItem -Recurse (Join-Path $PROJ '.claude/skills') -Filter SKILL.md | Select-String 'https://git.example.org/team/ale-spec/').Count | Should -BeGreaterThan 0
    }

    # @case T1-040 switches=DocsBaseUrl
    It 'T1-040 -DocsBaseUrl without a value → error' {
        $r = Invoke-Install -ArgList @('-DocsBaseUrl')
        $r.Code | Should -Not -Be 0
        $r.Out | Should -Match "Missing an argument for parameter 'DocsBaseUrl'"
    }

    # @case T1-041 switches=DocsUrlTemplate
    It 'T1-041 -DocsUrlTemplate: the full link template' {
        Install-Ok @('-Platform', 'claude', '-DocsUrlTemplate', 'https://gitlab.example/x/ale-spec/-/blob/{ref}/docs/{lang}/{page}.md#{anchor}') | Out-Null
        (Get-ChildItem -Recurse (Join-Path $PROJ '.claude/skills') -Filter SKILL.md | Select-String 'https://gitlab.example/x/ale-spec/-/blob/').Count | Should -BeGreaterThan 0
    }

    # @case T1-042 switches=DocsUrlTemplate
    It 'T1-042 -DocsUrlTemplate without a value → error' {
        $r = Invoke-Install -ArgList @('-DocsUrlTemplate')
        $r.Code | Should -Not -Be 0
        $r.Out | Should -Match "Missing an argument for parameter 'DocsUrlTemplate'"
    }

    # @case T1-043 switches=DocsUrlTemplate errors="An error occurred while copying the files!"
    It 'T1-043 -DocsUrlTemplate with an unknown placeholder → the installer stops' {
        $r = Invoke-Install -ArgList @('-Platform', 'claude', '-Path', $PROJ, '-DocsUrlTemplate', 'https://x/{nope}/{page}')
        $r.Code | Should -Be 1
        $r.Out | Should -Match 'contains an unknown placeholder: \{nope\}'
    }

    # ── help and unknown parameter ───────────────────────────────────────────

    # @case T1-044 switches=Help
    It 'T1-044 -Help → the help, exit 0' {
        $r = Invoke-Install -ArgList @('-Help')
        $r.Code | Should -Be 0
        $r.Out | Should -Match '-CiAgentPermissions'
    }

    # @case T1-045
    It 'T1-045 unknown parameter → error' {
        $r = Invoke-Install -ArgList @('-NincsIlyen', 'x')
        $r.Code | Should -Not -Be 0
        $r.Out | Should -Match 'A parameter cannot be found'
    }

    # ── interactive menus (the answers from standard input) ──────────────────

    # @case T1-050 platforms=claude
    It 'T1-050 interactive path; history' {
        $r = Invoke-Install -Stdin @($PROJ, '4', '', '', '', '') -Env $script:HIST_ON
        $r.Code | Should -Be 0
        Join-Path $PROJ '.claude/skills/as-07-validate/SKILL.md' | Should -Exist
        $h = Get-Content (Join-Path $SRC 'history')
        $h | Should -Contain "PROJECT=$PROJ"
        $h | Should -Contain "LAST=$PROJ"
    }

    # @case T1-118 platforms=claude
    It 'T1-118 interactive: provider detected from the git repository of the target folder: DETECTED, and Enter picks it' {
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
    It 'T1-120 -CiAgentCommand next to -CiAgent none → exit 2' {
        $r = Invoke-Install -ArgList @('-Platform', 'claude', '-Path', $PROJ, '-SddMode', 'centralized', '-CiAgent', 'none', '-CiAgentCommand', 'x {prompt}')
        $r.Code | Should -Be 2
        $r.Out | Should -Match '-CiAgentCommand only makes sense with -CiAgent command'
    }

    # @case T1-122 switches=TrainingMode platforms=claude
    It 'T1-122 -TrainingMode interactively: centralized → the CI agent cannot be chosen, rule-based' {
        $r = Invoke-Install -ArgList @('-TrainingMode') -Stdin @($PROJ, '4', '', '', '1', '2', '1', '2')
        $r.Code | Should -Be 0
        $r.Out | Should -Match 'not in training mode'
        $r.Out | Should -Match ([regex]::Escape('In training mode ale-spec does not run on CI - choose 2 (rule-based).'))
        $r.Out | Should -Match 'rule-based'
        (Get-Content (Join-Path $PROJ '.ci/README.md')) -contains 'CI_AGENT="none"' | Should -BeTrue
        (Get-Content (Join-Path $PROJ '.claude/alespec-install.json') -Raw) | Should -Match '"training_mode": true'
    }

    # @case T1-123 switches=DefaultAgent platforms=claude,copilot errors="is not installed in this project"
    It 'T1-123 -DefaultAgent: the choice goes into agent.local.env (untracked); not installed → exit 1; interactively it only asks with a second platform' {
        $envFile = Join-Path $PROJ '.alespec-env/agent.local.env'
        $r = Invoke-Install -ArgList @('-Platform', 'claude', '-Path', $PROJ, '-DefaultAgent', 'copilot')
        $r.Code | Should -Be 1
        $r.Out | Should -Match '--default-agent copilot is not installed in this project'
        Test-Path $envFile | Should -BeFalse
        # one platform: no question, and no file
        $r = Invoke-Install -Stdin @($PROJ, '4', '', '', '', '')
        $r.Code | Should -Be 0
        $r.Out | Should -Not -Match 'The default agent of'
        Test-Path $envFile | Should -BeFalse
        (Get-Reg '.claude/alespec-install.json').ci_agent.model | Should -Not -BeNullOrEmpty
        # second platform non-interactively: the choice into the file, the line into .gitignore
        $r = Invoke-Install -ArgList @('-Platform', 'copilot', '-Path', $PROJ, '-DefaultAgent', 'copilot')
        $r.Code | Should -Be 0
        $r.Out | Should -Match 'Default agent of \./alespec: copilot'
        (Get-Content $envFile) | Should -Contain 'ALESPEC_DEFAULT_AGENT=copilot'
        (Get-Content (Join-Path $PROJ '.gitignore')) | Should -Contain '.alespec-env/agent.local.env'
        # interactively, with two platforms: asks; 1 is the one being installed (claude)
        $r = Invoke-Install -Stdin @($PROJ, '4', '', '', '', '', '1')
        $r.Code | Should -Be 0
        $r.Out | Should -Match 'The default agent of'
        (Get-Content $envFile) | Should -Contain 'ALESPEC_DEFAULT_AGENT=claude'
        @((Get-Content $envFile) | Where-Object { $_ -like 'ALESPEC_DEFAULT_AGENT=*' }).Count | Should -Be 1
    }

    # @case T1-121 platforms=claude
    It 'T1-121 interactive: centralized → rule-based (L35-D14): only the README in .ci/, CI_AGENT="none"' {
        $r = Invoke-Install -Stdin @($PROJ, '4', '', '', '1', '2', '2')
        $r.Code | Should -Be 0
        $r.Out | Should -Match 'Will ale-spec run on CI\?'
        $r.Out | Should -Match 'rule-based'
        Test-Path (Join-Path $PROJ '.ci/README.md') | Should -BeTrue
        Test-Path (Join-Path $PROJ '.ci/ci-run-skill.sh') | Should -BeFalse
        (Get-Content (Join-Path $PROJ '.ci/README.md')) -contains 'CI_AGENT="none"' | Should -BeTrue
    }

    # @case T1-119 platforms=claude
    It 'T1-119 interactive: the row of a platform already installed in the target folder: Already installed (<version>)' {
        Install-Ok @('-Platform', 'claude') | Out-Null
        $r = Invoke-Install -Stdin @($PROJ, '4', '', '', '', '')
        $r.Code | Should -Be 0
        $r.Out | Should -Match 'Claude Code Already installed \('
        $r.Out | Should -Not -Match 'Cursor Already installed'
        $r.Out | Should -Not -Match 'Codex CLI Already installed'
    }

    # @case T1-051 errors="The folder does not exist:"
    It 'T1-051 interactive: a missing, then an existing folder' {
        $r = Invoke-Install -Stdin @((Join-Path $PROJ 'nincs'), $PROJ, '4', '', '', '', '')
        $r.Code | Should -Be 0
        $r.Out | Should -Match 'The folder does not exist:'
    }

    # @case T1-052 errors="You cannot install AleSpec into itself!"
    It 'T1-052 interactive: the own folder of the framework as the target' {
        $r = Invoke-Install -Stdin @($SRC, $PROJ, '4', '', '', '', '')
        $r.Code | Should -Be 0
        $r.Out | Should -Match 'You cannot install AleSpec into itself!'
    }

    # @case T1-053
    It 'T1-053 history: Enter = the last location; a location that no longer exists is flagged' {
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
    It 'T1-054 interactive: Gemini CLI is not ready yet → exit 0' {
        $r = Invoke-Install -Stdin @($PROJ, '3')
        $r.Code | Should -Be 0
        $r.Out | Should -Match 'Not implemented yet.'
    }

    # @case T1-055 platforms=antigravity-legacy
    It 'T1-055 interactive: the legacy Antigravity row with confirmation' {
        $r = Invoke-Install -Stdin @($PROJ, '2', 'n', '9', '2', 'y', '', '', '', '')
        $r.Code | Should -Be 0
        $r.Out | Should -Match 'Please choose a number from 1 to 7.'
        Join-Path $PROJ '.agents/agents/as-reviewer/agent.json' | Should -Exist
    }

    # @case T1-056
    It 'T1-056 interactive: Hungarian prompt, English project' {
        $r = Invoke-Install -Stdin @($PROJ, '4', 'x', '2', '1', '', '')
        $r.Code | Should -Be 0
        $r.Out | Should -Match 'Please choose 1 or 2.'
        Get-Content (Join-Path $PROJ '.claude/scripts/lang-keys.json') -Raw | Should -Match '"lang": "en"'
    }

    # @case T1-057 ci=antigravity
    It 'T1-057 interactive: centralized, antigravity, skip permission' {
        $r = Invoke-Install -Stdin @($PROJ, '1', '', '', '', '2', '1', '4', '2')
        $r.Code | Should -Be 0
        $body = Get-Content (Join-Path $PROJ '.ci/ci-run-skill.sh') -Raw
        $body | Should -Match '(?m)^CI_AGENT="antigravity"'
        $body | Should -Match '(?m)^CI_AGENT_PERMISSIONS="skip"'
    }

    # @case T1-058 ci=command
    It 'T1-058 interactive: command branch, a template without {prompt} is not accepted' {
        $r = Invoke-Install -Stdin @($PROJ, '4', '', '', '', '2', '1', '7', '5', 'tool run', 'tool run {prompt}')
        $r.Code | Should -Be 0
        $r.Out | Should -Match 'The template must contain the \{prompt\} placeholder.'
        Get-Content (Join-Path $PROJ '.ci/ci-run-skill.sh') -Raw | Should -Match 'tool run \{prompt\}'
    }

    # @case T1-059 errors="Installation aborted."
    It 'T1-059 interactive, locally modified framework file: keep, abort, overwrite' {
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
    It 'T1-060 Codex ↔ Antigravity exclusion' {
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
    It 'T1-061 .codex file (not a folder)' {
        New-Item -ItemType File -Path (Join-Path $PROJ '.codex') | Out-Null
        $r = Invoke-Install -Stdin @($PROJ, '7', '', '', '', '', 'n')
        $r.Code | Should -Be 1
        $r.Out | Should -Match 'Delete or rename the .codex file'
        $r = Invoke-Install -Stdin @($PROJ, '7', '', '', '', '', 'y')
        $r.Code | Should -Be 0
        Join-Path $PROJ '.codex/agents' | Should -Exist
    }

    # @case T1-062 errors="Python was not found on the system!"
    It 'T1-062 without Python → the installer stops' {
        $empty = New-TempDir
        $r = Invoke-Install -ArgList @('-Platform', 'claude', '-Path', $PROJ) -Env @{ PATH = $empty }
        $r.Code | Should -Be 1
        $r.Out | Should -Match 'Python was not found on the system!'
    }

    # @case T1-063 errors="Python is too old"
    It 'T1-063 Python 3.8 rejected, the minimum named' {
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
    It 'T1-064 the working Python chosen (py -3), its call prefix in the installed tree' {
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

    # ── the CI entry points (no token cost) ──────────────────────────────────

    # @case T1-070 ci=claude-code
    It 'T1-070 ci-status.sh: without a provider → exit 2' {
        Install-Ok @('-Platform', 'claude', '-SddMode', 'centralized', '-CiAgent', 'claude-code') | Out-Null
        Push-Location $PROJ
        try { $out = & env -u GITHUB_ACTIONS -u TF_BUILD -u GH_TOKEN -u GITHUB_TOKEN PATH=/usr/bin:/bin bash .ci/ci-status.sh --query 2>&1 | Out-String; $code = $LASTEXITCODE }
        finally { Pop-Location }
        $code | Should -Be 2
        $out | Should -Match 'AS_PROVIDER=github\|gitlab\|azure'
    }

    # @case T1-071 ci=claude-code
    It 'T1-071 ci-status.sh: without a GitHub token → exit 2' {
        Install-Ok @('-Platform', 'claude', '-SddMode', 'centralized', '-CiAgent', 'claude-code') | Out-Null
        Push-Location $PROJ
        try { $out = & env -u GH_TOKEN -u GITHUB_TOKEN AS_PROVIDER=github bash .ci/ci-status.sh success --sha deadbeef 2>&1 | Out-String; $code = $LASTEXITCODE }
        finally { Pop-Location }
        $code | Should -Be 2
        # the runner has no `gh` either (in the container) or no token — both a named exit 2
        $out | Should -Match 'GH_TOKEN|`gh`'
    }

    # @case T1-072 ci=claude-code
    It 'T1-072 ci-status.sh: unknown argument → exit 2' {
        Install-Ok @('-Platform', 'claude', '-SddMode', 'centralized', '-CiAgent', 'claude-code') | Out-Null
        Push-Location $PROJ
        try { & bash .ci/ci-status.sh --nincs 2>&1 | Out-Null; $code = $LASTEXITCODE }
        finally { Pop-Location }
        $code | Should -Be 2
    }

    # @case T1-073 ci=command
    It 'T1-073 ci-run-skill.sh: a closed question does not stop it, a yes written during the run does' {
        Install-Ok @('-Platform', 'claude', '-SddMode', 'centralized', '-CiAgent', 'command', '-CiAgentCommand', 'true {prompt}') | Out-Null
        $bin = New-TempDir
        Set-Content -Path (Join-Path $bin 'gh') -Value "#!/bin/sh`necho OPEN"
        & chmod +x (Join-Path $bin 'gh')
        Push-Location $PROJ
        try {
            New-Item -ItemType Directory -Force -Path 'specs/cycle-01-x' | Out-Null
            Set-Content -Path 'specs/cycle-01-x/doc-sync-questions.md' -Value '- [x] Q01 — lezárva → (a)'
            & env "PATH=$($bin):$($env:PATH)" bash .ci/ci-run-skill.sh as-create-pr specs/cycle-01-x 2>&1 | Out-Null; $code1 = $LASTEXITCODE
            # the `CI agent command` field of `conventions.md` overrides the wired-in template
            Set-Content -Path 'conventions.md' -Value @('## Review and merge', '', '- **CI agent command:** printf "%s\n" "Kérdés: melyik?" >> specs/cycle-01-x/create-pr-questions.md; true {prompt}')
            $out = & env "PATH=$($bin):$($env:PATH)" bash .ci/ci-run-skill.sh as-create-pr specs/cycle-01-x 2>&1 | Out-String; $code2 = $LASTEXITCODE
        } finally { Pop-Location }
        $code1 | Should -Be 0
        $code2 | Should -Be 2
        $out | Should -Match 'create-pr-questions\.md'
    }

    # @case T1-074
    It 'T1-074 write-scope-check.py: the version stamp of the validation is not a write outside the scope' {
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
    It 'T1-075 ci-run-skill.sh: the {prompt} of the command template reaches the agent as a single word' {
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

    # ── the version of a source without git ─────────────────────────────────

    # @case T1-080
    It 'T1-080 source without git: from VERSION, unknown when unfilled' {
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

    # ── the file list: modification, cleanup, removal, conflict, several platforms ──

    # @case T1-081 ci=claude-code
    It 'T1-081 the file list of the registry: every framework file with the correct sha256; the project and shared files are not in it' {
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
    It 'T1-082 a framework file gone from the source: deleted; kept when modified; that of the other platform is not deleted' {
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
    It 'T1-083 -Uninstall: the unchanged framework file is deleted; the modified, the shared and the project files stay' {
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
    It 'T1-084 conflicting project file in the place of the framework: stops non-interactively, with -Force too; can be skipped interactively' {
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
    It 'T1-085 old installation without a file list: stops with the action to take, writes nothing (with centralized -Force too)' {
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
    It 'T1-086 several platforms in one project: one after the other without conflict; the hash of the shared framework file is the same everywhere' {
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
    It 'T1-087 -Uninstall interactively: list, question; stops on an old installation and on a helper error' {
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
    It 'T1-088 the source address (source_url) goes into the registry without credentials' {
        Push-Location $SRC
        try { & git init -q; & git remote add origin 'https://u:t0ken@example.invalid/x/ale-spec.git' } finally { Pop-Location }
        Install-Ok @('-Platform', 'claude') | Out-Null
        (Get-Reg '.claude/alespec-install.json').source_url | Should -Be 'https://example.invalid/x/ale-spec.git'
        Get-Content (Join-Path $PROJ '.claude/alespec-install.json') -Raw | Should -Not -Match 't0ken'
    }

    # ── the Copilot session settings: .github/copilot/settings.json ─────────────

    # @case T1-089 switches=Force platforms=copilot
    It 'T1-089 Copilot: the reasoning-effort, the two keys of settings.json, the phase-effort.json; non-interactively without -Force it keeps, unflagged' {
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
    It 'T1-090 Copilot: -OnCopilotSettings keep → permanent, not even -Force overwrites it; overwrite overwrites' {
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
    It 'T1-091 Copilot: the old framework value is updated silently; -Uninstall only removes the framework value, deletes the emptied file' {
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
    It 'T1-092 Copilot interactively: a different model → question; k = keep, o = overwrite' {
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
    It 'T1-093 -OnCopilotSettings: unknown value' {
        $r = Invoke-Install -ArgList @('-Platform', 'copilot', '-Path', $PROJ, '-OnCopilotSettings', 'maybe')
        $r.Code | Should -Not -Be 0
        $r.Out | Should -Match 'OnCopilotSettings'
    }

    # ── the old installation without a registry, and the lifecycle per platform ───

    # @case T1-094 switches=Uninstall errors="Old installation (no file list): delete the framework folders listed above, then install again.|Old installation (no file list): delete the framework folders listed above by hand.|Nothing to remove:" platforms=claude,codex,antigravity,copilot
    It 'T1-094 old installation without a registry: at least 5 framework files → old installation; below the threshold a conflict; shared folder; Copilot file pattern' {
        $warnLine = 'If these folders also hold skills or agents of the project, save them first.'
        # (a) the install of today, the registry deleted
        Install-Ok @('-Platform', 'claude') | Out-Null
        Remove-Item (Join-Path $PROJ '.claude/alespec-install.json')
        $before = Get-ProjHash $PROJ
        $r = Invoke-Install -ArgList @('-Platform', 'claude', '-Path', $PROJ)
        $r.Code | Should -Be 1
        $r.Out | Should -Match 'the platform has no registry, but its framework folders hold'
        $r.Out | Should -Match ([regex]::Escape($warnLine))
        $r.Out | Should -Match ([regex]::Escape('Old installation (no file list): delete the framework folders listed above, then install again.'))
        # (b) the uninstall is an old installation too, deletes nothing
        $r = Invoke-Install -ArgList @('-Uninstall', '-Platform', 'claude', '-Path', $PROJ)
        $r.Code | Should -Be 1
        $r.Out | Should -Match ([regex]::Escape($warnLine))
        $r.Out | Should -Match ([regex]::Escape('Old installation (no file list): delete the framework folders listed above by hand.'))
        Get-ProjHash $PROJ | Should -Be $before
        # (c) four own, framework-named files: below the threshold, conflicting files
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
        # (d) an old codex next to an antigravity of today: the shared .agents/skills is not to be deleted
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
        # (e) Copilot without a registry: the instruction files of the framework as a file pattern, the own one not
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
    It 'T1-095 the lifecycle on every platform: empty install, unchanged reinstall, uninstall from an existing and a missing installation, old installation without a registry' {
        $dirs = @{ claude = '.claude'; codex = '.codex'; antigravity = '.agents'; 'antigravity-legacy' = '.agents'; cursor = '.cursor'; copilot = '.github' }
        foreach ($p in 'claude', 'codex', 'antigravity', 'antigravity-legacy', 'cursor', 'copilot') {
            $proj = New-TempDir
            New-Item -ItemType Directory -Force (Join-Path $proj 'specs') | Out-Null
            Set-Content (Join-Path $proj 'specs/notes.md') 'saját'
            $force = if ($p -eq 'antigravity-legacy') { @('-Force') } else { @() }
            $d = $dirs[$p]
            $reg = Join-Path $proj "$d/alespec-install.json"
            # 1. into an empty project
            $r = Invoke-Install -ArgList (@('-Platform', $p, '-Path', $proj) + $force)
            $r.Code | Should -Be 0 -Because "$p 1."
            (Get-Content $reg -Raw | ConvertFrom-Json).schema | Should -Be 2
            & python3 (Join-Path $proj "$d/scripts/alespec-version.py") --verify | Out-Null
            $LASTEXITCODE | Should -Be 0 -Because "$p --verify"
            # 2. unchanged reinstall
            $before = Get-ProjHash $proj
            $files = (Get-Content $reg -Raw | ConvertFrom-Json).files | ConvertTo-Json -Depth 3
            $r = Invoke-Install -ArgList (@('-Platform', $p, '-Path', $proj) + $force)
            $r.Code | Should -Be 0 -Because "$p 2."
            $r.Out | Should -Not -Match 'Locally modified|Conflicting files|Overwritten'
            Get-ProjHash $proj | Should -Be $before -Because "$p 2. tree"
            ((Get-Content $reg -Raw | ConvertFrom-Json).files | ConvertTo-Json -Depth 3) | Should -Be $files
            # 3. uninstall from an existing installation
            $listed = @((Get-Content $reg -Raw | ConvertFrom-Json).files.PSObject.Properties.Name)
            $r = Invoke-Install -ArgList (@('-Uninstall', '-Platform', $p, '-Path', $proj) + $force)
            $r.Code | Should -Be 0 -Because "$p 3."
            $reg | Should -Not -Exist
            @($listed | Where-Object { Test-Path -LiteralPath (Join-Path $proj $_) }) | Should -BeNullOrEmpty -Because "$p 3. left over"
            (Get-Content (Join-Path $proj 'specs/notes.md') -Raw).Trim() | Should -Be 'saját'
            # 4. uninstall where there is no installation
            $before = Get-ProjHash $proj
            $r = Invoke-Install -ArgList (@('-Uninstall', '-Platform', $p, '-Path', $proj) + $force)
            $r.Code | Should -Be 1 -Because "$p 4."
            $r.Out | Should -Match 'Nothing to remove:'
            Get-ProjHash $proj | Should -Be $before
            $empty = New-TempDir
            $r = Invoke-Install -ArgList (@('-Uninstall', '-Platform', $p, '-Path', $empty) + $force)
            $r.Code | Should -Be 1 -Because "$p 4. empty"
            $r.Out | Should -Match 'Nothing to remove:'
            @(Get-ChildItem -Force $empty) | Should -BeNullOrEmpty
            # 5. old installation without a registry
            $r = Invoke-Install -ArgList (@('-Platform', $p, '-Path', $proj) + $force)
            $r.Code | Should -Be 0 -Because "$p 5. install"
            Remove-Item $reg
            $before = Get-ProjHash $proj
            $r = Invoke-Install -ArgList (@('-Platform', $p, '-Path', $proj) + $force)
            $r.Code | Should -Be 1 -Because "$p 5."
            $r.Out | Should -Match ([regex]::Escape('Old installation (no file list): delete the framework folders listed above, then install again.'))
            $r.Out | Should -Match ([regex]::Escape('If these folders also hold skills or agents of the project'))
            $r = Invoke-Install -ArgList (@('-Uninstall', '-Platform', $p, '-Path', $proj) + $force)
            $r.Code | Should -Be 1 -Because "$p 5. uninstall"
            $r.Out | Should -Match ([regex]::Escape('Old installation (no file list): delete the framework folders listed above by hand.'))
            Get-ProjHash $proj | Should -Be $before
        }
    }

    # @case T1-097 switches=Force platforms=claude
    It 'T1-097 .gitignore: .alespec-docs/ is gitignored, once — not twice after a reinstall either' {
        Install-Ok @('-Platform', 'claude') | Out-Null
        Join-Path $PROJ '.alespec-docs' | Should -Exist
        @(Get-Content (Join-Path $PROJ '.gitignore') | Where-Object { $_ -eq '.alespec-docs/*' }).Count | Should -Be 1
        $r = Invoke-Install -ArgList @('-Platform', 'claude', '-Path', $PROJ, '-Force')
        $r.Code | Should -Be 0
        @(Get-Content (Join-Path $PROJ '.gitignore') | Where-Object { $_ -eq '.alespec-docs/*' }).Count | Should -Be 1
    }

    # @case T1-098
    It 'T1-098 interactive: the old Hungarian answer letters are accepted too (t = keep, i = yes)' {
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
    It 'T1-096 history: an install with -Path goes on the list too; not with ALESPEC_NO_HISTORY=1; -Uninstall takes it off after the last agent' {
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

    # ── the installations on the machine: the opening question, the tree of option 2, option 3, -UpdateAll ──

    # @case T1-124 platforms=claude
    It 'T1-124 opening question: none with an empty list; with only deleted paths it prints once, and asks nothing' {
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
    It 'T1-125 the tree of option 2: up/down, space, Enter; Esc and b go back; q quits; does not start with nothing ticked; only the ticked one is updated' {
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
    It 'T1-126 option 3: the settings of the agent are the defaults, without a path question; the row for entering the path by hand with an empty question' {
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
    It 'T1-127 -UpdateAll: everyone with their own settings (training mode stays); a conflict is skipped, summarized; -Path only that project' {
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
    It 'T1-128 -UpdateAll with another install parameter: stops' {
        $r = Invoke-Install -ArgList @('-UpdateAll', '-Platform', 'claude')
        $r.Code | Should -Be 2
        $r.Out | Should -Match ([regex]::Escape('-UpdateAll keeps the settings of every installation: it can only be combined with -Path.'))
        (Invoke-Install -ArgList @('-UpdateAll', '-TrainingMode')).Code | Should -Be 2
    }

    # ── the git provider: parameter, registry, inheritance, wiring into .ci/ ──

    # @case T1-099 switches=GitProvider errors="Azure DevOps is not implemented yet." platforms=claude
    It 'T1-099 -GitProvider: every value into the registry; azure, unknown and missing value → error' {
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
    It 'T1-100 without the parameter no git_provider key, empty CI_PROVIDER; with gitlab, gitlab in the three entry points' {
        $r = Install-Ok @('-Platform', 'claude', '-SddMode', 'centralized', '-CiAgent', 'claude-code')
        Get-Provider '.claude/alespec-install.json' | Should -Be 'absent'
        Get-CiProviderCount '' | Should -Be 3
        $r.Out | Should -Match 'Git provider: not decided'
        $r = Install-Ok @('-Platform', 'claude', '-Force', '-SddMode', 'centralized', '-CiAgent', 'claude-code', '-GitProvider', 'gitlab')
        Get-CiProviderCount 'gitlab' | Should -Be 3
        $r.Out | Should -Match 'Git provider: GitLab'
        $keys = @((Get-Reg '.claude/alespec-install.json').PSObject.Properties.Name)
        [array]::IndexOf($keys, 'git_provider') | Should -Be ([array]::IndexOf($keys, 'project_lang') + 1)
    }

    # @case T1-101 switches=GitProvider,SddMode,CiAgent errors="Centralized SDD needs GitHub or GitLab as the git provider" ci=claude-code platforms=claude
    It 'T1-101 the centralized path only with GitHub/GitLab: exit 2 with the parameter and with an inherited value too, without writing' {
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
    It 'T1-102 inheritance: a reinstall without the parameter keeps it (in .ci/ too), the parameter overwrites it' {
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
    It 'T1-103 one project, one provider: the second platform inherits, the parameter rewrites every registry' {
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
    It 'T1-104 a run without a provider does not touch the other registries; no inheritance with contradicting values' {
        Install-Ok @('-Platform', 'claude') | Out-Null
        $reg = Join-Path $PROJ '.claude/alespec-install.json'
        $before = (Get-FileHash $reg -Algorithm SHA256).Hash
        Install-Ok @('-Platform', 'copilot') | Out-Null
        (Get-FileHash $reg -Algorithm SHA256).Hash | Should -Be $before
        Install-Ok @('-Platform', 'claude', '-Force', '-GitProvider', 'gitlab') | Out-Null
        Edit-File '.github/alespec-install.json' '"git_provider": "gitlab"' '"git_provider": "github"'
        $r = Install-Ok @('-Platform', 'cursor')
        $r.Out | Should -Match ([regex]::Escape('the registries of the project name different git providers (github, gitlab)'))
        Get-Provider '.cursor/alespec-install.json' | Should -Be 'absent'
    }

    # @case T1-105 switches=Uninstall,GitProvider platforms=claude,copilot
    It 'T1-105 after uninstall: no inheritance with one platform, with two platforms it inherits from the remaining one' {
        Install-Ok @('-Platform', 'claude', '-GitProvider', 'gitlab') | Out-Null
        (Invoke-Install -ArgList @('-Uninstall', '-Platform', 'claude', '-Path', $PROJ)).Code | Should -Be 0
        Install-Ok @('-Platform', 'claude') | Out-Null
        Get-Provider '.claude/alespec-install.json' | Should -Be 'absent'
        Install-Ok @('-Platform', 'claude', '-Force', '-GitProvider', 'gitlab') | Out-Null
        Install-Ok @('-Platform', 'copilot') | Out-Null
        Get-Provider '.github/alespec-install.json' | Should -Be 'gitlab'
        (Invoke-Install -ArgList @('-Uninstall', '-Platform', 'claude', '-Path', $PROJ)).Code | Should -Be 0
        Install-Ok @('-Platform', 'claude') | Out-Null
        Get-Provider '.claude/alespec-install.json' | Should -Be 'gitlab'
    }

    # @case T1-106 switches=GitProvider,SddMode errors="The .ci/ folder of a centralized installation of another platform is wired to|The .ci/ folder of a centralized installation of another platform needs GitHub or GitLab:" ci=claude-code platforms=claude,copilot
    It 'T1-106 next to the centralized .ci/ of another platform: an isolated different or local value → exit 2, without writing; passes without the parameter' {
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
    It 'T1-107 next to a missing or empty CI_PROVIDER line a different github passes, local does not; a single-platform .ci/ is deleted when isolated' {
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
    It 'T1-108 --print-git-provider: the inherited value, and the values of .ci/ only next to the .ci/ of another platform' {
        Get-ProviderLine 'claude' | Should -Be 'PROVIDER inherited= ci= ci_agent='
        Install-Ok @('-Platform', 'claude', '-SddMode', 'centralized', '-CiAgent', 'claude-code', '-GitProvider', 'gitlab') | Out-Null
        Get-ProviderLine 'claude' | Should -Be 'PROVIDER inherited=gitlab ci= ci_agent='
        Get-ProviderLine 'copilot' | Should -Be 'PROVIDER inherited=gitlab ci=gitlab ci_agent=claude-code'
        Edit-File '.ci/ci-run-review-merge.sh' '(?m)^CI_PROVIDER=.*\n' ''
        Get-ProviderLine 'copilot' | Should -Be 'PROVIDER inherited=gitlab ci= ci_agent=claude-code'
    }

    # @case T1-109 platforms=claude
    It 'T1-109 interactive provider menu: Enter = no decision; the greyed-out Azure asks again; Enter keeps the previous value' {
        $r = Invoke-Install -Stdin @($PROJ, '4', '', '', '', '')
        $r.Code | Should -Be 0
        $r.Out | Should -Match ([regex]::Escape('Enter: [default] not decided now'))
        Get-Provider '.claude/alespec-install.json' | Should -Be 'absent'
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
    It 'T1-110 interactive: with local the centralized row of 2/d is greyed out, cannot be chosen' {
        $r = Invoke-Install -Stdin @($PROJ, '4', '', '', '5', '2', '')
        $r.Code | Should -Be 0
        $r.Out | Should -Match ([regex]::Escape('Centralized - needs GitHub or GitLab (the git provider: Local (no PR))'))
        $r.Out | Should -Match ([regex]::Escape('Centralized SDD needs GitHub or GitLab - choose 1'))
        Join-Path $PROJ '.ci' | Should -Not -Exist
        Get-Provider '.claude/alespec-install.json' | Should -Be 'local'
    }

    # @case T1-111 ci=claude-code platforms=claude,copilot
    It 'T1-111 interactive, next to the .ci/ of another platform: local exit 2 at once; a different github exit 2 when isolated, passes when centralized' {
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
    It 'T1-112 querying the previous installation fails: exit 1, without writing' {
        Set-Content -Path (Join-Path $SRC 'prompts/scripts/install-helper.py') -Value "import sys`nsys.exit(3)"
        $r = Invoke-Install -ArgList @('-Platform', 'claude', '-Path', $PROJ)
        $r.Code | Should -Be 1
        $r.Out | Should -Match 'An error occurred while reading the previous installation!'
        @(Get-ChildItem -Force $PROJ).Count | Should -Be 0
    }

    # ── -TrainingMode (training mode) ────────────────────────────────────────

    # @case T1-113 switches=TrainingMode platforms=claude
    It 'T1-113 -TrainingMode: the eight skills are the training version, the registry key, the ON line' {
        $r = Install-Ok @('-Platform', 'claude', '-PromptLang', 'hu', '-ProjectLang', 'hu', '-TrainingMode')
        $r.Out | Should -Match 'TRAINING MODE — DO NOT USE IN PRODUCTION'
        # the line is on the opening screen (below the "Welcome" block) and in the summary too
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
    It 'T1-114 -TrainingMode + centralized with a CI agent → exit 2, without writing' {
        $r = Invoke-Install -ArgList @('-Platform', 'claude', '-Path', $PROJ, '-TrainingMode', '-SddMode', 'centralized', '-CiAgent', 'claude-code', '-GitProvider', 'github')
        $r.Code | Should -Be 2
        $r.Out | Should -Match ([regex]::Escape('-TrainingMode with -SddMode centralized only works with -CiAgent none (ale-spec does not run on CI).'))
        @(Get-ChildItem -Force $PROJ).Count | Should -Be 0
    }

    # @case T1-117 switches=TrainingMode platforms=claude
    It 'T1-117 -TrainingMode interactively: asks about the languages and the cycle end too (Enter = isolated)' {
        $r = Invoke-Install -ArgList @('-TrainingMode') -Stdin @($PROJ, '4', '2', '3', '', '', '')
        $r.Code | Should -Be 0
        $r.Out | Should -Match 'Which language should the PROMPTS be in\?'
        $r.Out | Should -Match 'Which language should the PROJECT be in\?'
        # the project language: 1) English [default] · 2) Hungarian; the planned ones greyed out, cannot be chosen
        $r.Out | Should -Match '1\) English \[default\]'
        $r.Out | Should -Match 'Polish   \(coming soon\)'
        $r.Out | Should -Match 'German   \(coming soon\)'
        $r.Out | Should -Match 'Spanish  \(coming soon\)'
        # the greyed-out rows in both language menus (prompt and project), Polish is the last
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
    It 'T1-115 reinstall without the switch: the full version back, the OFF line, no key' {
        Install-Ok @('-Platform', 'claude', '-TrainingMode') | Out-Null
        $r = Install-Ok @('-Platform', 'claude', '-Force')
        $r.Out | Should -Match 'Training mode: OFF'
        Join-Path $PROJ '.claude/skills/as-05-analyze/SKILL.md' | Should -Not -FileContentMatch 'alespec:training-version'
        Join-Path $PROJ '.claude/skills/as-02-write-spec/SKILL.md' | Should -Not -FileContentMatch 'alespec:training-version'
        Join-Path $PROJ '.claude/alespec-install.json' | Should -Not -FileContentMatch 'training_mode'
    }

    # @case T1-116 switches=TrainingMode platforms=claude
    It 'T1-116 -TrainingMode without -SddMode: no cycle-end menu, isolated' {
        $r = Install-Ok @('-Platform', 'claude', '-TrainingMode')
        $r.Out | Should -Not -Match 'How does a cycle close\?'
        Join-Path $PROJ '.ci' | Should -Not -Exist
        Join-Path $PROJ '.claude/alespec-install.json' | Should -FileContentMatch '"training_mode": true'
    }
}
