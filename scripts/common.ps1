$script:EntrefioRoot = Split-Path -Parent $PSScriptRoot
$script:EntrefioPython = Join-Path $script:EntrefioRoot '.venv/Scripts/python.exe'

function Use-EntrefioNode {
    $bundled = Join-Path $script:EntrefioRoot '.tools/node-v22.22.0-win-x64'
    if (-not (Get-Command npm.cmd -ErrorAction SilentlyContinue) -and (Test-Path "$bundled/npm.cmd")) {
        $env:Path = "$bundled;$env:Path"
    }
    if (-not (Get-Command npm.cmd -ErrorAction SilentlyContinue)) {
        throw 'Instale Node.js 22.12+ com npm e abra um novo terminal.'
    }
}

function Invoke-Entrefio {
    param([string]$Program, [string[]]$Arguments)
    & $Program @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw "Falha em $Program (código $LASTEXITCODE)."
    }
}
