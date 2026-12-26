# Use an existing authenticated session and a trusted remote checkout.
[CmdletBinding()]
param(
    [Parameter(Mandatory)] [System.Management.Automation.Runspaces.PSSession] $Session,
    [Parameter(Mandatory)] [string] $RemoteProjectRoot,
    [ValidateRange(1,32)] [int] $Workers = 4
)
$ErrorActionPreference = 'Stop'
Invoke-Command -Session $Session -ArgumentList $RemoteProjectRoot,$Workers -ScriptBlock {
    param([string] $Root, [int] $Threads)
    if ($Root -notmatch '^[A-Za-z]:[\\/]') { throw 'Supply an absolute Windows project path.' }
    Push-Location -LiteralPath $Root
    try {
        $python = Get-Command python.exe -CommandType Application -ErrorAction Stop
        $report = & $python.Source -m photonic_agent 'scenarios/hyperscale-15000km.json' --workers $Threads
        if ($LASTEXITCODE -ne 0) { throw "Experiment exited with code $LASTEXITCODE" }
        $report -join "`n"
    } finally {
        Pop-Location
    }
}
