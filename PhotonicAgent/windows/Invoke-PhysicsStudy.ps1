[CmdletBinding()]
param([Parameter(Mandatory)] [string] $OutputPath,
      [ValidateRange(1,32)] [int] $Workers = 2)
$ErrorActionPreference = 'Stop'
$destination = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($OutputPath)
Push-Location -LiteralPath (Split-Path -Parent $PSScriptRoot)
try {
    & python -m photonic_agent.experiments.study --workers $Workers --output $destination
    if ($LASTEXITCODE -ne 0) { throw "Study failed with exit code $LASTEXITCODE" }
} finally {
    Pop-Location
}
