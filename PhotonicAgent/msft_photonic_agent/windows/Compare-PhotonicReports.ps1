[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)][string]$Baseline,
    [Parameter(Mandatory = $true)][string]$Candidate,
    [ValidateRange(0.0, 1.0)][double]$RelativeTolerance = 1e-10,
    [ValidateRange(0.0, 1.0)][double]$AbsoluteTolerance = 1e-15,
    [string]$Python = 'python'
)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$tool = Join-Path $root 'scripts/compare_reports.py'
$culture = [System.Globalization.CultureInfo]::InvariantCulture
$relativeArg = $RelativeTolerance.ToString('R', $culture)
$absoluteArg = $AbsoluteTolerance.ToString('R', $culture)
$ErrorActionPreference = 'Stop'
if (Test-Path Variable:PSNativeCommandUseErrorActionPreference) {
    $PSNativeCommandUseErrorActionPreference = $false
}
& $Python $tool $Baseline $Candidate --relative $relativeArg --absolute $absoluteArg
$status = $LASTEXITCODE
if ($status -eq 1) { throw 'Transport metric differences exceed the selected tolerance.' }
if ($status -ne 0) { throw "Report comparison failed with exit code $status." }
