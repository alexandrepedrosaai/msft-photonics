# Shell and archive utilities

Run `bash scripts/run.sh new-report.json` for the standard JSON report. Its output is relative to the caller's working directory. Use `bash scripts/verify.sh` for a disposable run of Python discovery, native builds, numeric parity checks and report parsing. The verification script requires Bash, a C++17 compiler, Python and NumPy. It does not install dependencies or modify the working tree except for Python caches. The `PYTHON` and `CXX` environment variables can each provide a single executable name or path; put compiler options in the script rather than embedding arguments in the executable variable.

Use archive inspection after creating the final ZIP, not before compression:

```sh
python scripts/inspect_archive.py ../MSFT-Photonic-Agent-expanded.zip --minimum 12288
```

Inspection uses member lengths before compression and assigns each file only to its immediate parent. Thus a nested workflow cannot inflate the count of both `.github` and `.github/workflows`. The result shows failing folders explicitly and returns exit status 1 if any falls short. A ZIP CRC detects accidental corruption, not authenticity; a separately trusted SHA-256 is needed to identify an exact archive. This utility is intended for locally produced release archives, not untrusted archives with enormous decompressed payloads. It does not extract members to disk.

Package the project from its parent with a single top-level folder, and exclude caches, local virtual environments, compiled executables and generated reports unless the release calls for a specific output. A compressed archive's size will normally be smaller than the sum of all member sizes. Neither count is a substitute for checking that the included models and tests actually run. To verify reproducibility across operating systems, restore the ZIP in a fresh directory and repeat the verification, rather than relying on imported files from a development checkout.

The test harness uses `mktemp` and deletes its named temporary outputs. If compilation fails, the first diagnostic usually identifies the feature or include that is unavailable. Preserve compiler version and failing command in a report. If the parity script alone fails, invoke the C++ executable with the same case and compare numeric units, rounding, and loss convention before changing tolerances. For automation, archive stdout and stderr independently so an error message cannot be mistaken for a numerical result. A JSON report's existence does not necessarily mean both native comparisons ran; check the exit status of `verify.sh` and the individual parity messages.

When the CLI is called from another folder, relative result paths still resolve at the caller. This is intentional: you can write a report to a separate experiment directory without copying the source tree. Keep case inputs and outputs together, but store bulky trace data outside source control unless it is a small, stable fixture needed by a test. Use the same Python interpreter for installation, verification and production of reports to avoid accidentally comparing different dependency environments.

## Build and comparison commands

The builder audits a temporary archive before copying it to a new path outside the project tree. It normalizes timestamps and file modes; byte-identical output additionally depends on the same file bytes and compression implementation. `--tracked` is useful when running from a Git checkout. A delivered ZIP is not itself a Git repository, so use ordinary mode after clean extraction. The build fails rather than overwriting an existing destination. The destination is created exclusively and an interrupted write is removed by the builder when possible.

```sh
python scripts/build_archive.py . ../candidate.zip --minimum 12288
python scripts/inspect_archive.py ../candidate.zip --minimum 12288
python scripts/compare_reports.py first.json second.json
```

The report comparison checks matching case names and supported transport metrics only. It does not compare inference or quantum results; those are tested by the numerical suite. Its scalar absolute tolerance is in the respective metric's unit, and relatively small values can be treated as equivalent. Choose the tolerance after identifying the relevant metric and avoid weakening it to excuse unlike scenarios. A metric mismatch exits with code 1; invalid input or different case names exits with code 2. Retain originals when debugging.
