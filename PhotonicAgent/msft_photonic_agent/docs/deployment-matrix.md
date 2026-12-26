# File-by-file matrix

| File | Responsibility |
|---|---|
| `pmm.py` | Scenario coordinator and JSON CLI |
| `models.py` | Link validation and SI parameters |
| `optics.py` | Group delay and power attenuation |
| `antiresonance.py` | Thin-wall resonance wavelengths |
| `transport.py` | Parallel serialization and propagation |
| `relativity.py` | Vacuum latency, Lorentz factor and longitudinal Doppler |
| `matrix.py` | Symmetric INT8 quantization and integer accumulation |
| `quantum.py` | Dark-state probabilities and single-photon pure loss |
| `majorana.py` | Open Kitaev-chain Bogoliubov–de Gennes eigenvalues |
| `quantum/dark_state.qs` | Balanced dark-state preparation example |
| `native/latency.cpp` | Native propagation reference |
| `windows/Run-PhotonicAgent.ps1` | Local Windows launcher |
| `scripts/run.sh` | Local Bash launcher |
| `tests/test_agent.py` | Analytical and integrated Python tests |
| `tests/check_native.py` | Native/Python comparison |
| `.github/workflows/ci.yml` | Automated Python and native tests |
| `scenario.json` | Synthetic experiment inputs |
| `requirements.txt` | Python dependency constraint |
| `README.md` | Execution and scope |

## Equations

- Group delay: `L n_g / c`; vacuum reference: `L / c`.
- Linear power transmission: `10^(-alpha_dB_per_km L_km / 10)`.
- Thin-wall resonance: `lambda_m = 2 t sqrt(n_glass^2 - n_core^2) / m`.
- Longitudinal receding-source Doppler: `f_observed / f_source = sqrt((1-beta)/(1+beta))`.
- Symmetric INT8 scale: `max(abs(x))/127` for nonzero tensors; dequantize the integer product using both operand scales.
- Dark state: `(g_R |100> - g_L |001>) / sqrt(g_L^2+g_R^2)` for real couplings.
- Pure loss with single-photon input: vacuum probability `1-eta`, photon probability `eta`.
- Open-chain BdG blocks: `[[h,D],[-D,-h]]` for real symmetric `h` and real antisymmetric `D`.

## Additional modules and validation files

| File | Responsibility |
|---|---|
| `interferometer.py` | Directional coupler and two-arm optical transfer matrices |
| `relativistic_frame.py` | Coordinate boost, invariant interval and velocity addition |
| `native/link_budget_vectors.csv` | Algebraic path-budget expectations consumed by the C++ runner |
| `quantum/single_rail_vectors.csv` | Analytical pure-loss expectations for populations and complex coherence |
| `scripts/build_archive.py` | Reproducible archive construction and direct-folder verification |
| `scripts/compare_reports.py` | Structured comparison of selected transport metrics |
| `windows/Compare-PhotonicReports.ps1` | PowerShell wrapper for equivalent-run comparison |
| `windows/Test-ArchiveContract.ps1` | PowerShell presentation of the archive size audit |
| `tests/test_reference_vectors.py` | Reference channel and ideal-model analytical checks |
| `tests/test_archive_contract.py` | Nested folder, empty folder and archive path checks |
