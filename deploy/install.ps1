# Nous Femto - one-shot installer (Windows / PowerShell)
# Usage:  iwr https://raw.githubusercontent.com/SkorpioX22/nous-femto/main/deploy/install.ps1 -usebasicparsing -out install.ps1; .\install.ps1
$ErrorActionPreference = "Stop"

$ggufUrl  = "https://github.com/SkorpioX22/nous-femto/releases/download/v1.0/nous-femto-q4_k_m.gguf"
$modUrl   = "https://raw.githubusercontent.com/SkorpioX22/nous-femto/main/deploy/Modelfile"
$dir      = Join-Path (Get-Location) "nous-femto"
$gguf     = Join-Path $dir "nous-femto-q4_k_m.gguf"
$modelfile = Join-Path $dir "Modelfile"

if (-not (Get-Command ollama -ErrorAction SilentlyContinue)) {
    Write-Error "Ollama not found. Install it first: https://ollama.com/download"
    exit 1
}

New-Item -ItemType Directory -Force $dir | Out-Null

if (-not (Test-Path $gguf)) {
    Write-Host "Downloading nous-femto-q4_k_m.gguf (941 MB)..."
    curl.exe -L --retry 3 -o $gguf $ggufUrl
}
if (-not (Test-Path $modelfile)) {
    Write-Host "Downloading Modelfile..."
    curl.exe -L -o $modelfile $modUrl
}

Write-Host "Importing into Ollama..."
Push-Location $dir
ollama create nous-femto -f Modelfile
Pop-Location

Write-Host ""
Write-Host "Done. Verify:  ollama show nous-femto   (System section must be present)"
Write-Host "Run:           ollama run nous-femto"