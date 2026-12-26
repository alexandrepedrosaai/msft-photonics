# Source tree matrix

Nonblank physical lines in source and tests, including comments; excludes data, docs and configuration. This release does not meet the earlier 2 million source lines target.

- Bash: 8
- C++: 62
- PowerShell: 33
- Python: 805
- Q#: 24
- Total: 932

| Path | Language | Nonblank lines | Bytes |
|---|---|---:|---:|
| `.github/workflows/ci.yml` | Support / data | n/a | 1,027 |
| `README.md` | Support / data | n/a | 5,670 |
| `benchmarks/reference_bank/README.md` | Support / data | n/a | 1,226 |
| `benchmarks/reference_bank/SHA256SUMS` | Support / data | n/a | 554 |
| `benchmarks/reference_bank/conventional_proxy.csv` | Support / data | n/a | 2,655 |
| `benchmarks/reference_bank/conventional_proxy.npy` | Support / data | n/a | 8,388,736 |
| `benchmarks/reference_bank/low_dispersion_proxy.csv` | Support / data | n/a | 2,489 |
| `benchmarks/reference_bank/low_dispersion_proxy.npy` | Support / data | n/a | 8,388,736 |
| `benchmarks/reference_bank/near_zero_dispersion_proxy.csv` | Support / data | n/a | 2,448 |
| `benchmarks/reference_bank/near_zero_dispersion_proxy.npy` | Support / data | n/a | 8,388,736 |
| `docs/equations-and-scope.md` | Support / data | n/a | 5,047 |
| `docs/model-notes.md` | Support / data | n/a | 5,537 |
| `examples/benchmark.json` | Support / data | n/a | 8,089 |
| `examples/physics-report.json` | Support / data | n/a | 8,954 |
| `integration/azure/README.md` | Support / data | n/a | 473 |
| `native/fiber_phase.cpp` | C++ | 36 | 1,556 |
| `native/latency.cpp` | C++ | 26 | 898 |
| `photonic_agent/__init__.py` | Python | 2 | 84 |
| `photonic_agent/__main__.py` | Python | 21 | 939 |
| `photonic_agent/agent.py` | Python | 70 | 4,129 |
| `photonic_agent/compute.py` | Python | 54 | 2,832 |
| `photonic_agent/experiments/__init__.py` | Python | 1 | 36 |
| `photonic_agent/experiments/reference_bank.py` | Python | 47 | 2,069 |
| `photonic_agent/experiments/study.py` | Python | 54 | 2,860 |
| `photonic_agent/open_systems/__init__.py` | Python | 1 | 37 |
| `photonic_agent/open_systems/lindblad.py` | Python | 26 | 1,395 |
| `photonic_agent/open_systems/topology.py` | Python | 29 | 1,314 |
| `photonic_agent/open_systems/transduction.py` | Python | 28 | 1,570 |
| `photonic_agent/optical/__init__.py` | Python | 1 | 32 |
| `photonic_agent/optical/circuits.py` | Python | 33 | 2,035 |
| `photonic_agent/optical/fiber.py` | Python | 34 | 2,155 |
| `photonic_agent/optical/nlse.py` | Python | 25 | 1,409 |
| `photonic_agent/quantum.py` | Python | 42 | 2,538 |
| `photonic_agent/relativity/__init__.py` | Python | 1 | 35 |
| `photonic_agent/relativity/kinematics.py` | Python | 36 | 1,428 |
| `photonic_agent/transport.py` | Python | 103 | 5,081 |
| `pyproject.toml` | Support / data | n/a | 362 |
| `quantum/ModeTransfer.qs` | Q# | 13 | 448 |
| `quantum/ParityCircuit.qs` | Q# | 11 | 291 |
| `scenarios/hyperscale-15000km.json` | Support / data | n/a | 1,380 |
| `scenarios/physics-extension.json` | Support / data | n/a | 545 |
| `scripts/run-physics.sh` | Bash | 4 | 150 |
| `scripts/run.sh` | Bash | 4 | 166 |
| `tests/__init__.py` | Python | 1 | 52 |
| `tests/check_fiber_native.py` | Python | 16 | 675 |
| `tests/check_native.py` | Python | 21 | 999 |
| `tests/test_extended_physics.py` | Python | 79 | 4,369 |
| `tests/test_models.py` | Python | 80 | 4,645 |
| `windows/Invoke-PhotonicExperiment.ps1` | PowerShell | 21 | 945 |
| `windows/Invoke-PhysicsStudy.ps1` | PowerShell | 12 | 521 |
