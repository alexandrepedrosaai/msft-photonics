# MSFT Photonic Agent | compact reconstruction

A local classical–quantum research simulator, reconstructed from a file listing rather than the original source. See `docs/deployment-matrix.md` for the role of each file.

Run with Python 3.10 or newer:

```sh
python -m pip install -r requirements.txt
python pmm.py scenario.json --output report.json
python -m unittest discover -s tests -v
```

The 15,000 km scenario is a synthetic timing comparison, not an operational Microsoft route or an end-to-end feasible link budget. It omits repeaters, connectors, receiver thresholds and provisioning. Wall resonance is a thin-wall screening approximation, not a DNANF loss solver. The INT8 matrix multiply is an electronic reference for a modeled compute node, not optical hardware or processing in flight. The Kitaev spectrum illustrates a toy Hamiltonian, not Majorana hardware. The Q# sample assumes two qubits initialized to zero and prepares a balanced single-excitation dark state; no Azure Quantum submission is included.

## Extended verification

Run `bash scripts/verify.sh` for Python analytical tests and both C++ parity checks. See `docs/physics-validation.md` for the extended dispersion and channel conventions. The numerical modules can be imported independently; they do not alter the legacy agent report.
