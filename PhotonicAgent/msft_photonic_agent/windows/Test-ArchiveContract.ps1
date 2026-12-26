[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)][string]$Archive,
    [ValidateRange(0, 2147483647)][int]$Minimum = 12288,
    [string]$Python = 'python'
)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$resolved = (Resolve-Path -LiteralPath $Archive).Path
$audit = Join-Path $root 'scripts/inspect_archive.py'
if (Test-Path Variable:PSNativeCommandUseErrorActionPreference) {
    $PSNativeCommandUseErrorActionPreference = $false
}
$report = & $Python $audit $resolved --minimum $Minimum
$status = $LASTEXITCODE
if ($status -gt 1) { throw "Archive inspector exited with code $status." }
$result = ($report -join [Environment]::NewLine) | ConvertFrom-Json
if ($status -eq 1) {
    throw ('The following folders are below the direct-content minimum: ' + ($result.below_minimum -join ', '))
}
foreach ($item in $result.direct_bytes.PSObject.Properties) {
    [pscustomobject]@{ Directory = $item.Name; DirectBytes = [long]$item.Value; Minimum = $Minimum }
}
