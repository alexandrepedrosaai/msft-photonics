# Local Windows operator guide

Use the launcher to run a scenario and the report reader to convert seconds into milliseconds without modifying the original output. Python and its NumPy dependency must be available in the same shell. The commands do not require Administrator access, change execution policy, or open remote management ports. Start with a disposable report path to avoid replacing an existing report with the CLI's output.

```powershell
python -m pip install -r .\requirements.txt
.\windows\Run-PhotonicAgent.ps1 -Scenario .\scenario.json -Output .\trial.json
.\windows\Get-PhotonicReport.ps1 -Path .\trial.json | Format-Table
.\windows\Get-PhotonicReport.ps1 -Path .\trial.json -AsJson
.\windows\Test-LocalRun.ps1
```

The launcher resolves `pmm.py` relative to its own location. Relative user-supplied scenario and output paths still resolve in the caller's current directory; use absolute paths when a scheduler may set a different one. Quote paths containing spaces. The report reader uses `-LiteralPath`, so brackets in filenames are not treated as wildcards. The JSON view produces structured records. Keep numeric objects intact until display or export; do not send formatted table data to a JSON parser or a CSV exporter.

If Python is not visible, first run `Get-Command python` and compare `python --version` with the intended environment. When using a virtual environment without activating its script, run its Python executable directly. `Test-LocalRun.ps1` can take an explicit interpreter path with `-Python`. A dependency import failure can be diagnosed with that same interpreter using `python -c "import numpy; print(numpy.__version__)"`. Do not install packages into a different interpreter just because it is the first one found on the machine.

The smoke test creates one uniquely named file in the system temporary folder and cleans it in a `finally` block. Its checks cover the report path and ordering of model times rather than platform performance. A CI failure on Windows can reflect interpreter resolution, blocked script execution, or unexpected output schema; inspect the first error before rerunning. Retain the machine's usual script policy and follow your administrator's process for trusted scripts if policy blocks them. The wrapper does not adjust firewall or registry configuration.

For multiple scenarios, supply a distinct report path for each run and label each report with its originating input file or SHA-256 in your experiment notes. Do not compare completion time across different payload sizes or lane counts without normalizing the comparison. The latency columns are model outputs, not Windows wall-clock timings. For wall-clock benchmarking, run the same command again with `Measure-Command` and record the complete environment. Do not use formatted decimal values as input to a parity test; parse the source JSON and use explicit tolerances in seconds.

For managed machines, deploy the repository and Python environment through an existing authorized process if you need remote execution. This folder does not enable WinRM, establish a PowerShell session to another host, or transmit data to Azure. The machine's own script execution and network policies remain in force. Keep scenario examples free of private hostnames, credentials, and production link inventory when sharing the ZIP.

To check that a report corresponds to your local scenario, retain the original input rather than trying to reconstruct it from inferred loss and delay. `Get-FileHash -Algorithm SHA256 -LiteralPath .\scenario.json` records the input identity without transmitting the file. Serialize any locale-dependent output only at the presentation step; the Python JSON report uses decimal points and SI fields regardless of the shell culture.
