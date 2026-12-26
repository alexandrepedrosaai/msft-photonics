# MSFT Photonic Agent v0.2

A local classical–quantum photonics research simulator. This edition extends the v0.1 project and is packaged as a standalone workspace, not a clone or a patch applied to the upstream repository. All performance, noise and optical field results are simulated. No actual datacenter, Azure Quantum device, or photonic hardware was operated.

## Run

Use Python 3.10 or newer. From this directory:

```bash
python -m pip install .
python -m photonic_agent.experiments.study --output physics-report.json
python -m unittest discover -s tests -v
```

`examples/physics-report.json` is an example output from the supplied scenarios. `docs/equations-and-scope.md` explains the equations and model boundaries. `docs/source-tree-matrix.md` inventories the release. The large part of this archive is a reproducible reference bank of optical fields; it is neither source code nor measurement data.

| Directory | Responsibility |
|---|---|
| `photonic_agent/optical` | Fiber envelopes, slab screening, photonic circuits, packaging and scalar NLSE |
| `photonic_agent/open_systems` | Markovian master equations, thermal transduction, dark modes and Majorana spectral diagnostics |
| `photonic_agent/relativity` | Lorentz transforms, Doppler shift, vacuum bound, free Dirac Hamiltonian |
| `photonic_agent/experiments` | Integrated simulation and deterministic waveform generator |
| `benchmarks/reference_bank` | Sampled complex fields and matching experiment metadata |
| `native`, `quantum` | C++ reference kernels and Q# circuit examples |
| `scripts`, `windows`, `.github` | Bash, PowerShell, and CI entry points |

## Original prototype documentation

# MSFT Photonic Agent | Hybrid Photonics Research Simulator

An independent, English-language research prototype coordinating classical transport, optical matrix inference, and quantum diagnostics. It is not an official Microsoft project or a measurement of Azure infrastructure.

## Run the 15,000 km synthetic experiment

Requires Python 3.10+ and NumPy. From the extracted project directory:

```bash
python -m pip install .
python -m photonic_agent scenarios/hyperscale-15000km.json --output report.json
python -m unittest discover -s tests -v
```

Use `python3` where `python` is unavailable. The local simulator does not connect to any service after dependency installation. `--output` must name a new file. Omit it for standard output. `bash scripts/run.sh --workers 2` runs the same scenario on Linux, WSL, or macOS. The project ships with a sample actual simulator result in `examples/benchmark.json`; all inputs to that experiment are synthetic, not measurements. The scenario includes seed, units and assumptions, and the report carries a scenario SHA-256. Exact floating-point values can vary by BLAS/platform.

## What happens between the data centers

1. The source creates a deterministic synthetic inference workload and shards its rows. Activations and weights are symmetrically quantized to int8; each modeled frame carries a tensor and its float64 scale. Shape, packet headers, framing and FEC overhead are not counted.
2. The transport model reserves parallel lanes over 150 100-km spans. Latency includes propagation, store-and-forward serialization, regen delay and contention. Each regenerator is assumed to reset the power budget. The route is not an unrepeated 15,000 km optical channel.
3. At span 75, modeled optical compute engines apply a passive SVD transfer. A detector and digital readout undo the normalization, add bias, apply ReLU, and re-quantize. Shorter output frames finish the route. The CPU runs this arithmetic to simulate photonics; there is no demonstrated on-chip speedup. The operating system never executes any data payload as code.
4. The agent compares outputs with floating-point inference and reports a single-lane/single-engine sensitivity case. Separate quantum tasks report Majorana-like edge localization in an ideal Kitaev chain, dark-state transfer, and pure-loss conversion fidelity. Quantum states are not sent on the modeled classical route.

## Optional components

- **C++17:** `c++ -std=c++17 -O2 native/latency.cpp -o latency`; then `python -m tests.check_native ./latency`. The reference models propagation only and is a cross-language check, not an acceleration claim.
- **Windows PowerShell:** `windows/Invoke-PhotonicExperiment.ps1` runs the fixed experiment on a trusted, preinstalled remote checkout via an existing authenticated `PSSession`. It does not deploy code, enable remoting, expose a listener, accept command text, or cloud-submit results. Example: `./windows/Invoke-PhotonicExperiment.ps1 -Session $session -RemoteProjectRoot 'C:\Lab\msft-photonic-agent'`.
- **Q# and Azure Quantum:** `quantum/ParityCircuit.qs` is a Bell-pair parity readout example, separate from the Kitaev solver. Use the Microsoft QDK extension in VS Code to run locally first; any cloud submission is a separate operator action requiring a workspace and a compatible target. See [Microsoft Learn](https://learn.microsoft.com/en-us/azure/quantum/how-to-submit-jobs). No job was submitted, and no Majorana hardware availability is implied.
- **CI:** `.github/workflows/ci.yml` defines a Python/OS matrix and native checks on Linux and macOS. The exercise was run on Linux. Remote Windows execution, Q# compilation, and the hosted CI matrix were not exercised here.

Read [model assumptions and next validation steps](docs/model-notes.md) before treating any output as a hardware prediction. This ZIP is a new standalone implementation from the supplied description, not a reconstruction of the earlier archive or a commit to the GitHub project.
