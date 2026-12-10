# T1′ — the branches of `install-plugin.ps1` (Pester 5, in the `tests/Containerfile` image). Above every
# case a `# @case` line says what it covers (`T0/completeness` counts from it for the
# parameters and error messages of `install-plugin.ps1`): switches= the parameters · errors= the
# fixed start of the error message (several separated by `|`). The case ID is that of its T1 (`tests/bats/install-plugin.bats`)
# pair. The installer output is English (the guard is in `Invoke-Tool`).

BeforeAll {
    $script:REPO = if ($env:ALESPEC_REPO) { $env:ALESPEC_REPO } else { '/repo' }

    function New-TempDir {
        $d = Join-Path ([IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString())
        New-Item -ItemType Directory -Path $d | Out-Null
        return $d
    }

    # A copy of the source: the installers write the `history` file into their own folder.
    function New-Source {
        $s = New-TempDir
        foreach ($x in 'prompts', 'docs', 'install.ps1', 'install.sh', 'install-plugin.ps1', 'install-plugin.sh', 'VERSION', '.gitattributes') {
            Copy-Item -Recurse -Path (Join-Path $script:REPO $x) -Destination $s
        }
        Get-ChildItem -Recurse -Directory -Force -Filter '__pycache__' $s | Remove-Item -Recurse -Force
        return $s
    }

    function Strip([string]$t) { return ($t -replace "`e\[[0-9;]*m", '') }

    # Running an installer in a separate `pwsh` process; the exit code and the output.
    function Invoke-Tool {
        param([string]$Script, [string[]]$ArgList = @(), [string[]]$Stdin = $null, [hashtable]$Env = @{})
        $saved = @{}
        foreach ($k in $Env.Keys) { $saved[$k] = [Environment]::GetEnvironmentVariable($k); [Environment]::SetEnvironmentVariable($k, $Env[$k]) }
        try {
            $in = if ($null -ne $Stdin) { ($Stdin -join "`n") + "`n" } else { "" }
            $pwsh = Join-Path $PSHOME 'pwsh'
            $out = $in | & /usr/bin/timeout 60 $pwsh -NoProfile -File $Script @ArgList 2>&1 | Out-String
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

    function Invoke-Plugin {
        param([string[]]$ArgList = @(), [string[]]$Stdin = $null, [hashtable]$Env = @{})
        return Invoke-Tool -Script $script:PLUGIN -ArgList $ArgList -Stdin $Stdin -Env $Env
    }

    # Install the framework into the target project (a prerequisite of the plugin installer).
    function Install-Framework([string[]]$Platforms) {
        foreach ($p in $Platforms) {
            $r = Invoke-Tool -Script $script:INSTALL -ArgList @('-Platform', $p, '-PromptLang', 'en', '-ProjectLang', 'en', '-Path', $script:PROJ)
            if ($r.Code -ne 0) { throw "the framework install failed (rc=$($r.Code)):`n$($r.Out)" }
        }
    }

    # The number of a factory plugin in the list (the ordinal name order of `prompts/plugins/`).
    function Get-PNum([string]$Name) {
        $names = @(Get-ChildItem -Directory (Join-Path $script:SRC 'prompts/plugins') | ForEach-Object { $_.Name })
        [Array]::Sort($names, [StringComparer]::Ordinal)
        return ([Array]::IndexOf($names, $Name) + 1).ToString()
    }

    function New-Fake([string]$Name, [string]$Mode) {
        & python3 (Join-Path $script:REPO 'tests/bats/fake_plugin.py') $script:SRC $Name $Mode
    }

    # The version of a factory plugin from the `plugin.json` of the source copy.
    function Get-PVer([string]$Name) {
        return (Get-Content (Join-Path $script:SRC "prompts/plugins/$Name/plugin.json") -Raw | ConvertFrom-Json).version
    }

    function Get-RegPlugins([string]$Rel) {
        $d = Get-Content (Join-Path $script:PROJ $Rel) -Raw | ConvertFrom-Json
        return (@($d.plugins.PSObject.Properties.Name) -join ',')
    }
}

Describe 'install-plugin.ps1' {

    BeforeEach {
        $script:SRC = New-Source
        $script:PROJ = New-TempDir
        $script:INSTALL = Join-Path $script:SRC 'install.ps1'
        $script:PLUGIN = Join-Path $script:SRC 'install-plugin.ps1'
        $env:NO_COLOR = '1'
        # the list of installations on the machine is off by default; the cases measuring the list turn it on
        $env:ALESPEC_NO_HISTORY = '1'
    }

    # @case T1-201 switches=Help
    It 'T1-201 -Help / -h: English help (modes, parameters, examples, .\alespec.ps1 plugin setup)' {
        $r = Invoke-Plugin -ArgList @('-Help')
        $r.Code | Should -Be 0
        foreach ($t in 'Usage:', '-List', '-Uninstall <name>', '-Path <dir>', 'interactive', 'Examples:', '.\alespec.ps1 plugin setup <code>', 'no -From') {
            $r.Out | Should -Match ([regex]::Escape($t))
        }
        $r = Invoke-Plugin -ArgList @('-h')
        $r.Code | Should -Be 0
        $r.Out | Should -Match 'Usage:'
    }

    # @case T1-202 switches=List,Path
    It 'T1-202 -List: every factory plugin, the base three installed, the rest empty' {
        Install-Framework @('claude')
        $r = Invoke-Plugin -ArgList @('-List', '-Path', $PROJ)
        $r.Code | Should -Be 0
        foreach ($d in Get-ChildItem -Directory (Join-Path $SRC 'prompts/plugins')) { $r.Out | Should -Match ([regex]::Escape($d.Name)) }
        foreach ($p in 'sonar-local', 'mcp', 'agent') {
            $r.Out | Should -Match ("(?m)^ +[0-9]+ +" + [regex]::Escape($p) + " +[a-z]+ +([0-9.]+) +installed \(\1, up to date\)\r?$")
        }
        $r.Out | Should -Match '(?m)^ +[0-9]+ +semgrep +command +[0-9.]+\r?$'
        $r.Out | Should -Not -Match '\[ \]'
        Join-Path $SRC 'history' | Should -Not -Exist
        (Get-ChildItem -Force (Join-Path $PROJ '.alespec-plugins')).Name -join ',' | Should -Be 'README.md'

    }

    # @case T1-203 switches=List
    It 'T1-203 -List: marks per platform; a newer source version is "available"' {
        Install-Framework @('claude', 'codex')
        $r = Invoke-Plugin -ArgList @('-List', '-Path', $PROJ)
        $r.Code | Should -Be 0
        $r.Out | Should -Match ([regex]::Escape('Installed platforms: claude, codex'))
        $mj = Join-Path $SRC 'prompts/plugins/mcp/plugin.json'
        $v = (Get-Content $mj -Raw | ConvertFrom-Json).version
        $va = Get-PVer 'agent'
        $r.Out | Should -Match ([regex]::Escape("installed: claude, codex ($v, up to date)"))
        Set-Content -Path $mj -NoNewline -Value ((Get-Content $mj -Raw) -replace ('"version": "' + [regex]::Escape($v) + '"'), '"version": "9.9.9"')
        Remove-Item -Recurse -Force (Join-Path $PROJ '.codex/scripts/plugins/agent')
        $r = Invoke-Plugin -ArgList @('-List', '-Path', $PROJ)
        $r.Code | Should -Be 0
        $r.Out | Should -Match ([regex]::Escape("installed: claude, codex ($v, 9.9.9 available)"))
        $r.Out | Should -Match ([regex]::Escape("installed: claude ($va, up to date); not on: codex"))
    }

    # @case T1-204 switches=Names,Path errors="The target folder does not exist"
    It 'T1-204 <name>… -Path: onto every platform, code only, in the registry; ./alespec plugin setup at the end' {
        Install-Framework @('claude', 'codex')
        $r = Invoke-Plugin -ArgList @('semgrep', 'webhook', '-Path', $PROJ)
        $r.Code | Should -Be 0
        $r.Out | Should -Match ([regex]::Escape("semgrep $(Get-PVer 'semgrep') installed (code only) into: claude, codex"))
        $r.Out | Should -Match ([regex]::Escape("webhook $(Get-PVer 'webhook') installed (code only) into: claude, codex"))
        $r.Out | Should -Match ([regex]::Escape('./alespec plugin setup <code>'))
        $r.Out | Should -Match 'No agent restart needed'
        foreach ($d in '.claude/scripts', '.codex/scripts') {
            Join-Path $PROJ "$d/plugins/semgrep/run.py" | Should -Exist
            Join-Path $PROJ "$d/plugins/webhook/plugin.json" | Should -Exist
        }
        Get-RegPlugins '.claude/alespec-install.json' | Should -Be 'agent,mcp,semgrep,sonar-local,webhook'
        Get-RegPlugins '.codex/alespec-install.json' | Should -Be 'agent,mcp,semgrep,sonar-local,webhook'
        (Get-ChildItem -Force (Join-Path $PROJ '.alespec-plugins')).Name -join ',' | Should -Be 'README.md'
        $r = Invoke-Plugin -ArgList @('-List', '-Path', (Join-Path $PROJ 'nincs'))
        $r.Code | Should -Be 1
        $r.Out | Should -Match 'The target folder does not exist'
    }

    # @case T1-205 switches=Uninstall errors="Not installed in"
    It 'T1-205 -Uninstall: the code is removed, the instances stay and are listed' {
        Install-Framework @('claude', 'codex')
        New-Item -ItemType Directory -Force (Join-Path $PROJ '.alespec-plugins/01-sonar-local') | Out-Null
        Set-Content (Join-Path $PROJ '.alespec-plugins/01-sonar-local/config.json') '{"plugin": "sonar-local", "enabled": true}'
        $r = Invoke-Plugin -ArgList @('-Uninstall', 'sonar-local', '-Path', $PROJ)
        $r.Code | Should -Be 0
        $r.Out | Should -Match ([regex]::Escape('sonar-local removed (code) from: claude, codex'))
        $r.Out | Should -Match ([regex]::Escape('Kept instances of sonar-local (they belong to the project): 01-sonar-local'))
        Join-Path $PROJ '.claude/scripts/plugins/sonar-local' | Should -Not -Exist
        Join-Path $PROJ '.codex/scripts/plugins/sonar-local' | Should -Not -Exist
        Join-Path $PROJ '.alespec-plugins/01-sonar-local/config.json' | Should -Exist
        Get-RegPlugins '.claude/alespec-install.json' | Should -Be 'agent,mcp'
        $r = Invoke-Plugin -ArgList @('-Uninstall', 'sonar-local', '-Path', $PROJ)
        $r.Code | Should -Be 1
        $r.Out | Should -Match 'Not installed in'
    }

    # @case T1-206 switches=From errors="There is no --from"
    It 'T1-206 -From: no other source → error, without writing' {
        Install-Framework @('claude')
        $r = Invoke-Plugin -ArgList @('-From', '/tmp/x', 'semgrep', '-Path', $PROJ)
        $r.Code | Should -Be 2
        $r.Out | Should -Match 'There is no --from'
        Join-Path $PROJ '.claude/scripts/plugins/semgrep' | Should -Not -Exist
    }

    # @case T1-207 errors="Unknown plugin|Unknown option:|Give either plugin names to install, --uninstall or --list, not several of them."
    It 'T1-207 unknown plugin, unknown switch, mixed mode → error' {
        Install-Framework @('claude')
        $r = Invoke-Plugin -ArgList @('nope', '-Path', $PROJ)
        $r.Code | Should -Be 1
        $r.Out | Should -Match 'Unknown plugin: nope'
        $r = Invoke-Plugin -ArgList @('--bogus')
        $r.Code | Should -Be 2
        $r.Out | Should -Match 'Unknown option: --bogus'
        $r = Invoke-Plugin -ArgList @('semgrep', '-Uninstall', 'mcp', '-Path', $PROJ)
        $r.Code | Should -Be 2
        $r.Out | Should -Match 'Give either plugin names to install'
    }

    # @case T1-208 errors="No ale-spec installation in|No target folder: give -Path"
    It 'T1-208 without an installed framework: run install.sh first; without a target folder: -Path' {
        $r = Invoke-Plugin -ArgList @('-List', '-Path', $PROJ)
        $r.Code | Should -Be 3
        $r.Out | Should -Match 'No ale-spec installation in'
        $r.Out | Should -Match 'run install.sh first'
        $r = Invoke-Plugin -ArgList @('semgrep', '-Path', $PROJ)
        $r.Code | Should -Be 3
        $r = Invoke-Plugin -ArgList @('-List')
        $r.Code | Should -Be 2
        $r.Out | Should -Match 'No target folder: give -Path'
        $r = Invoke-Plugin -Stdin @($PROJ)
        $r.Code | Should -Be 3
        $r.Out | Should -Match 'run install.sh first'
    }

    # @case T1-209 errors="The plugin"
    It 'T1-209 check and self-test: internal import, old contract, bad answer rejected; an environmental FAIL_FATAL installs with a warning' {
        Install-Framework @('claude')
        New-Fake 'fk-import' 'internal-import'
        New-Fake 'fk-old' 'old-contract'
        New-Fake 'fk-bad' 'bad-answer'
        New-Fake 'fk-env' 'env-fatal'
        $r = Invoke-Plugin -ArgList @('fk-import', '-Path', $PROJ)
        $r.Code | Should -Be 2
        $r.Out | Should -Match 'The plugin fk-import was rejected'
        $r.Out | Should -Match 'internal framework module: `lang_keys`'
        $r.Out | Should -Match 'Nothing was installed.'
        $r = Invoke-Plugin -ArgList @('fk-old', '-Path', $PROJ)
        $r.Code | Should -Be 2
        $r.Out | Should -Match 'built for contract `0`'
        $r = Invoke-Plugin -ArgList @('fk-bad', '-Path', $PROJ)
        $r.Code | Should -Be 2
        $r.Out | Should -Match 'invalid answer'
        $r = Invoke-Plugin -ArgList @('semgrep', 'fk-bad', '-Path', $PROJ)
        $r.Code | Should -Be 2
        Join-Path $PROJ '.claude/scripts/plugins/semgrep' | Should -Not -Exist
        $r = Invoke-Plugin -ArgList @('fk-env', '-Path', $PROJ)
        $r.Code | Should -Be 0
        $r.Out | Should -Match ([regex]::Escape('fk-env 1.0.0 installed (code only)'))
        $r.Out | Should -Match 'install podman or use sonar-remote'
        Join-Path $PROJ '.claude/scripts/plugins/fk-env/run.py' | Should -Exist
    }

    # @case T1-210 errors="is up to date - nothing to install or update."
    It 'T1-210 interactive: the history folder, two marker columns (Install, Update), an up-to-date one cannot be ticked, onto every platform; history back' {
        Install-Framework @('claude', 'codex')
        Set-Content (Join-Path $SRC 'history') @('# h', "LAST_PROJECT_PATH=$PROJ", 'LAST_PLATFORM=claude')
        $r = Invoke-Plugin -Stdin @('', (Get-PNum 'mcp'), (Get-PNum 'semgrep'), (Get-PNum 'webhook'), (Get-PNum 'webhook'), '', 'y') -Env @{ ALESPEC_NO_HISTORY = '' }
        $r.Code | Should -Be 0
        $r.Out | Should -Match ([regex]::Escape("Last installation location: $PROJ"))
        $r.Out | Should -Match 'Install Update'
        $r.Out | Should -Match 'up to date'
        $r.Out | Should -Match ([regex]::Escape('mcp is up to date - nothing to install or update.'))
        $r.Out | Should -Match '\[x\]'
        $r.Out | Should -Match ([regex]::Escape('Install (code only): semgrep'))
        $r.Out | Should -Match ([regex]::Escape("semgrep $(Get-PVer 'semgrep') installed (code only) into: claude, codex"))
        Join-Path $PROJ '.codex/scripts/plugins/semgrep/plugin.json' | Should -Exist
        Join-Path $PROJ '.claude/scripts/plugins/webhook' | Should -Not -Exist
        $h = Get-Content (Join-Path $SRC 'history')
        $h | Should -Contain "PROJECT=$PROJ"
        $h | Should -Contain "LAST=$PROJ"
    }

    # @case T1-211 errors="No input - cancelled.|Unknown choice:"
    It 'T1-211 interactive: a = all, q = quit without writing; unknown answer; end of input' {
        Install-Framework @('claude')
        Remove-Item -Force -ErrorAction SilentlyContinue (Join-Path $SRC 'history')
        $r = Invoke-Plugin -Stdin @($PROJ, 'a', 'x', 'q') -Env @{ ALESPEC_NO_HISTORY = '' }
        $r.Code | Should -Be 0
        $r.Out | Should -Match 'Unknown choice: x'
        $r.Out | Should -Match 'Cancelled'
        Join-Path $PROJ '.claude/scripts/plugins/semgrep' | Should -Not -Exist
        $r = Invoke-Plugin -Stdin @($PROJ, 'a', '', 'y') -Env @{ ALESPEC_NO_HISTORY = '' }
        $r.Code | Should -Be 0
        foreach ($d in Get-ChildItem -Directory (Join-Path $SRC 'prompts/plugins')) {
            Join-Path $PROJ ".claude/scripts/plugins/$($d.Name)/plugin.json" | Should -Exist
        }
        Get-Content (Join-Path $SRC 'history') | Should -Contain "LAST=$PROJ"
        # the end of input (without `history`: an empty line does not accept a folder)
        Remove-Item -Force (Join-Path $SRC 'history')
        $r = Invoke-Plugin
        $r.Code | Should -Be 1
        $r.Out | Should -Match 'No input - cancelled.'
    }

    # @case T1-212
    It 'T1-212 reinstalling the framework: the installed plugins stay and are updated, the removed one does not come back' {
        Install-Framework @('claude')
        (Invoke-Plugin -ArgList @('semgrep', '-Path', $PROJ)).Code | Should -Be 0
        (Invoke-Plugin -ArgList @('-Uninstall', 'sonar-local', '-Path', $PROJ)).Code | Should -Be 0
        $sj = Join-Path $SRC 'prompts/plugins/semgrep/plugin.json'
        Set-Content -Path $sj -NoNewline -Value ((Get-Content $sj -Raw) -replace ('"version": "' + [regex]::Escape((Get-PVer 'semgrep')) + '"'), '"version": "9.9.9"')
        $r = Invoke-Tool -Script $INSTALL -ArgList @('-Platform', 'claude', '-PromptLang', 'en', '-ProjectLang', 'en', '-Force', '-Path', $PROJ)
        $r.Code | Should -Be 0
        Get-RegPlugins '.claude/alespec-install.json' | Should -Be 'agent,mcp,semgrep'
        (Get-Content (Join-Path $PROJ '.claude/alespec-install.json') -Raw | ConvertFrom-Json).plugins.semgrep | Should -Be '9.9.9'
        Join-Path $PROJ '.claude/scripts/plugins/sonar-local' | Should -Not -Exist
    }

    # @case T1-213 errors="Python was not found on the system! The framework needs at least Python 3.9."
    It 'T1-213 without Python → stops' {
        $r = Invoke-Plugin -ArgList @('-List', '-Path', $PROJ) -Env @{ PATH = '/nonexistent' }
        $r.Code | Should -Be 1
        $r.Out | Should -Match 'Python was not found on the system!'
    }
}
