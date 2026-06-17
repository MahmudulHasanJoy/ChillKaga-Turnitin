# Windows setup for Python 3.14+
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

if (-not (Test-Path "venv")) {
    python -m venv venv
}

& .\venv\Scripts\python.exe -m pip install --upgrade pip
& .\venv\Scripts\python.exe -m pip install -r requirements-py314.txt

& .\venv\Scripts\python.exe -c @"
import nltk
for pkg in ('punkt', 'punkt_tab', 'averaged_perceptron_tagger', 'averaged_perceptron_tagger_eng', 'wordnet'):
    nltk.download(pkg, quiet=True)
print('NLTK resources ready.')
"@

Write-Host ""
Write-Host "Setup complete. Run the app with:" -ForegroundColor Green
Write-Host "  .\venv\Scripts\streamlit.exe run main.py" -ForegroundColor Cyan
