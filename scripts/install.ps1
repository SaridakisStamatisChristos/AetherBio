param([string]$Python = 'python', [string]$Wheelhouse = '', [string]$Lockfile = '')
$ErrorActionPreference = 'Stop'
$Root = Split-Path -Parent $PSScriptRoot
& $Python -c 'import sys; assert sys.version_info[:2] in ((3,11),(3,12)), "Python 3.11/3.12 required"'
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
if (!(Test-Path "$Root/.venv")) { & $Python -m venv "$Root/.venv"; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE } }
$V = "$Root/.venv/Scripts/python.exe"
& $V -c 'import sys; assert sys.version_info[:2] in ((3,11),(3,12)), "Incompatible existing venv; recover explicitly"'
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
if ($Wheelhouse) {
  if (!$Lockfile) { throw 'Set -Lockfile to the reviewed native requirements lock' }
  & $V -m pip install --no-index --find-links $Wheelhouse --require-hashes -r $Lockfile
  if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
  & $V -m pip install --no-index --find-links $Wheelhouse --no-deps aetherbio
} else { & $V -m pip install -c "$Root/requirements/runtime.in" $Root }
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $V -m pip check
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& "$Root/.venv/Scripts/aetherbio.exe" doctor --json
exit $LASTEXITCODE
