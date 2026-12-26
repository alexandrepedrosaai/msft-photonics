param([string]$Scenario = (Join-Path $PSScriptRoot '../scenario.json'), [string]$Output = 'report.json')
$ErrorActionPreference = 'Stop'
$Agent = Join-Path $PSScriptRoot '../pmm.py'
& python $Agent $Scenario --output $Output
if ($LASTEXITCODE -ne 0) { throw "Photonic agent exited with code $LASTEXITCODE" }
