[CmdletBinding()]
param([Parameter(Mandatory = $true)][string]$Path, [switch]$AsJson)
$ErrorActionPreference = 'Stop'
$report = Get-Content -LiteralPath $Path -Raw | ConvertFrom-Json
if ($null -eq $report.transport) { throw 'The report has no transport results.' }
$rows = foreach ($entry in $report.transport.PSObject.Properties) {
    $link = $entry.Value
    foreach ($metric in @('propagation_s','vacuum_floor_s','link_completion_s','unrepeatered_loss_db')) {
        if ($null -eq $link.PSObject.Properties[$metric]) { throw "Missing metric $metric in $($entry.Name)" }
    }
    [pscustomobject]@{
        Link = $entry.Name
        PropagationMilliseconds = 1000 * [double]$link.propagation_s
        VacuumMilliseconds = 1000 * [double]$link.vacuum_floor_s
        CompletionMilliseconds = 1000 * [double]$link.link_completion_s
        UnrepeateredLossDb = [double]$link.unrepeatered_loss_db
    }
}
if ($AsJson) { ConvertTo-Json -InputObject @($rows) -Depth 3 } else { $rows }
