param([ValidateRange(1, 65535)][int]$Port = 8000)
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot/common.ps1"

Push-Location $script:EntrefioRoot
try {
    if (-not (Test-Path $script:EntrefioPython) -or -not (Test-Path 'frontend/dist/index.html')) {
        throw 'Execute .\scripts\setup.ps1 para instalar e compilar o console.'
    }
    Write-Host "Entrefio disponível em http://127.0.0.1:$Port"
    Write-Host 'A chave local do operador está em ENTREFIO_OPERATOR_KEY no arquivo .env.'
    Invoke-Entrefio $script:EntrefioPython @('-m', 'uvicorn', 'backend.api:app', '--host', '127.0.0.1', '--port', "$Port")
} finally {
    Pop-Location
}
