# Comparing reports and validating a received ZIP on Windows

The PowerShell wrappers use the Python references so the archived byte counts and numeric thresholds are consistent across platforms. They do not install Python, add executables to PATH, or adjust machine configuration. If specifying a virtual environment, pass the full path of its Python executable to `-Python`. These examples are local and do not require a quantum workspace or remote machine session.

## Compare two reports

Start from physically equivalent scenario inputs. The ordinary simulation command produces transport, inference and quantum fields. The comparison helper only examines the transport case names and timing, loss, and power ratios. It does not certify an entire scenario. If a change alters payload or material coefficients, differences are expected and should be interpreted rather than suppressed. Retain the JSON results as inputs and use the display wrapper separately for human-readable milliseconds.

```powershell
.\windows\Run-PhotonicAgent.ps1 -Scenario .\scenario.json -Output .\candidate.json
.\windows\Compare-PhotonicReports.ps1 -Baseline .\baseline.json -Candidate .\candidate.json
```

Case names must be identical; renaming a material label requires deliberate mapping outside the comparison helper. An out-of-tolerance run writes structured differences and then raises a PowerShell error. An incompatible report raises a different error. Run the underlying tool directly if integrating with a caller that depends on exact native exit codes. The wrapper formats floating-point tolerance arguments in invariant culture so a system locale that uses a decimal comma does not change how Python parses them. Specify both the unit and interpretation before altering thresholds.

The default absolute tolerance applies independently to metrics in their native units. A tolerance meaningful in seconds does not necessarily have a useful physical meaning for optical power. A relative tolerance can also make near-zero figures sensitive to rounding. Do not treat report parity as physical acceptance when both runs use the same illustrative assumptions. Read the underlying input, compare units and calibration, and document benchmark boundaries separately.

## Inspect archive contents without extracting them

```powershell
.\windows\Test-ArchiveContract.ps1 -Archive ..\MSFT-Photonic-Agent-12KiB.zip
Get-FileHash -Algorithm SHA256 -LiteralPath ..\MSFT-Photonic-Agent-12KiB.zip
```

The first command reports the sum of uncompressed members immediately inside each folder. A subdirectory is measured independently. The second command produces an identity digest for the whole compressed file and does not assert a scientific model or verify its source unless compared with a separately trusted digest. These checks answer different questions from a directory size displayed by Explorer. File allocation units and compression make physical disk use a poor proxy for the archive's logical contents.

A package failure can occur after downloading only part of a file or after selecting a previous version. Compare the digest and versioned name first. The inspector rejects a corrupt CRC or malformed member path. It does not decompress into the destination tree and therefore does not show whether a hypothetical extracting tool would handle file names identically. Follow your normal organizational process for untrusted files, and do not use release automation to bypass that process.

## Capture reproducible evidence

Record PowerShell version, Python version, the two scenario identifiers and the archive hash. Report whether the scripts actually ran on Windows or are merely included in the package. When recording failed comparisons, include the original metric values and note whether they were converted to milliseconds only for display. Do not preserve private machine names or user-specific temporary paths in a public report. Use the smallest reproducer that shows the difference. For a new environment, run the main smoke script before comparing archives from multiple releases.

For automation, keep static checks and live execution evidence separate. A script can look valid while still encountering a path, dependency or script-policy issue in a particular environment. If the interpreter cannot execute a helper, document the missing prerequisite and try the current known-good local setup before changing code. Not being able to run PowerShell in a Linux-only environment should be reported as an untested platform, not as a runtime failure in the script.
