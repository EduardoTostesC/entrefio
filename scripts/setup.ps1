$ErrorActionPreference = 'Stop'
. "$PSScriptRoot/common.ps1"
Use-EntrefioNode

Push-Location $script:EntrefioRoot
try {
    if (-not (Test-Path $script:EntrefioPython)) {
        Invoke-Entrefio py @('-3.12', '-m', 'venv', '.venv')
    }
    Invoke-Entrefio $script:EntrefioPython @('-m', 'pip', 'install', '-r', 'requirements.txt')
    Invoke-Entrefio $script:EntrefioPython @('scripts/configure.py')
    Push-Location frontend
    try {
        Invoke-Entrefio npm.cmd @('ci')
        Invoke-Entrefio npm.cmd @('run', 'build')
    } finally {
        Pop-Location
    }
    Write-Host 'Instalação concluída. Inicie com .\scripts\start.ps1.'
} finally {
    Pop-Location
}
