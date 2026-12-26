[CmdletBinding()]
param([string]$Python = 'python')
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$output = Join-Path ([System.IO.Path]::GetTempPath()) ('photonic-' + [guid]::NewGuid().ToString() + '.json')
try {
    & $Python (Join-Path $root 'pmm.py') (Join-Path $root 'scenario.json') --output $output
    if ($LASTEXITCODE -ne 0) { throw "Python failed with exit code $LASTEXITCODE" }
    $rows = @(& (Join-Path $PSScriptRoot 'Get-PhotonicReport.ps1') -Path $output)
    if ($rows.Count -lt 2) { throw 'Expected two transport cases.' }
    foreach ($row in $rows) {
        if ($row.CompletionMilliseconds -lt $row.PropagationMilliseconds) { throw 'Completion precedes propagation.' }
        if ($row.PropagationMilliseconds -lt $row.VacuumMilliseconds) { throw 'Propagation below vacuum reference.' }
    }
    Write-Output 'Local Windows wrapper smoke test passed.'
} finally {
    if (Test-Path -LiteralPath $output) { Remove-Item -LiteralPath $output }
}
