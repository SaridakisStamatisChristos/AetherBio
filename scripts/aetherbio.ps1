$Root = Split-Path -Parent $PSScriptRoot
& "$Root/.venv/Scripts/aetherbio.exe" @args
exit $LASTEXITCODE
