$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $projectRoot
if (-not (Test-Path -LiteralPath '.venv\Scripts\python.exe')) {
    $pythonCandidate = Get-Command py.exe -ErrorAction SilentlyContinue
    if ($pythonCandidate) { & $pythonCandidate.Source -3 -m venv .venv }
    else { & python -m venv .venv }
    if ($LASTEXITCODE -ne 0) { throw 'Install Python 3.10 through 3.13 and retry.' }
}
& '.\.venv\Scripts\python.exe' -m pip install -r requirements-lock.txt
if ($LASTEXITCODE -ne 0) { throw 'Dependency installation failed.' }
& '.\.venv\Scripts\python.exe' -m pip install --no-deps -e modules\sg2_face_quality
if ($LASTEXITCODE -ne 0) { throw 'Package installation failed.' }
& '.\.venv\Scripts\python.exe' -m sg2_face_quality download-model
if ($LASTEXITCODE -ne 0) { throw 'Model download failed.' }
Write-Host 'SG02 environment is ready. Run RUN_EVALUATION.cmd.'
