param([string]$Python = 'python', [string]$Wheelhouse = '')
$ErrorActionPreference = 'Stop'
$Root = Split-Path -Parent $PSScriptRoot
& $Python -m venv "$Root/.venv"
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
if ($Wheelhouse) { & "$Root/.venv/Scripts/python.exe" -m pip install --no-index --find-links $Wheelhouse aetherbio }
else { & "$Root/.venv/Scripts/python.exe" -m pip install $Root }
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& "$Root/.venv/Scripts/aetherbio.exe" doctor --json
exit $LASTEXITCODE
