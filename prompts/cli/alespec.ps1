# ./alespec.ps1 - the project's ale-spec command line (Windows PowerShell 5.1 and PowerShell 7).
# Written by the ale-spec installer into the project root; reinstalling overwrites it - do not edit.
# A thin wrapper: it finds an installed platform's scripts folder and runs `alespec_cli.py` there
# with Python 3.9 or newer. Every command and message lives in `alespec_cli.py`.

$here = Split-Path -Parent $MyInvocation.MyCommand.Path

# The platforms in a fixed order (claude, antigravity, codex, copilot, cursor): the first installed one.
$scripts = $null
foreach ($d in @('.claude', '.agents', '.codex', '.github', '.cursor')) {
    $reg = Join-Path (Join-Path $here $d) 'alespec-install.json'
    $cli = Join-Path (Join-Path (Join-Path $here $d) 'scripts') 'alespec_cli.py'
    if ((Test-Path -LiteralPath $reg -PathType Leaf) -and (Test-Path -LiteralPath $cli -PathType Leaf)) {
        $scripts = Join-Path (Join-Path $here $d) 'scripts'
        break
    }
}

$lang = 'en'
if ($scripts) {
    $keys = Join-Path $scripts 'lang-keys.json'
    if ((Test-Path -LiteralPath $keys) -and (Select-String -LiteralPath $keys -Pattern '"lang": "hu"' -SimpleMatch -Quiet)) {
        $lang = 'hu'
    }
}

if (-not $scripts) {
    [Console]::Error.WriteLine('alespec: no installed ale-spec platform in this project (.claude, .agents, .codex, .github, .cursor) - install it from the framework repository: .\install.ps1 -Platform <name> -Path <project>')
    [Console]::Error.WriteLine('alespec: ebben a projektben nincs telepített ale-spec platform — telepítsd a keret repójából: .\install.ps1 -Platform <név> -Path <projekt>')
    exit 2
}

$py = $null
foreach ($c in @(@('python3'), @('python'), @('py', '-3'))) {
    $exe = $c[0]
    if (-not (Get-Command $exe -ErrorAction SilentlyContinue)) { continue }
    $pre = @()
    if ($c.Count -gt 1) { $pre = $c[1..($c.Count - 1)] }
    & $exe @pre -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' 2>$null | Out-Null
    if ($LASTEXITCODE -eq 0) { $py = $c; break }
}

if (-not $py) {
    if ($lang -eq 'hu') {
        [Console]::Error.WriteLine('alespec: Python 3.9 vagy újabb kell — telepítsd (https://www.python.org/downloads/), és futtasd újra: .\alespec.ps1 help')
    } else {
        [Console]::Error.WriteLine('alespec: Python 3.9 or newer is needed - install it (https://www.python.org/downloads/) and run again: .\alespec.ps1 help')
    }
    exit 2
}

$exe = $py[0]
$pre = @()
if ($py.Count -gt 1) { $pre = $py[1..($py.Count - 1)] }
$env:PYTHONIOENCODING = 'utf-8'
& $exe @pre (Join-Path $scripts 'alespec_cli.py') @args
exit $LASTEXITCODE
