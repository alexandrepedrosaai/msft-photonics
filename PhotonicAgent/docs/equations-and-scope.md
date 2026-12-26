# Equations, assumptions and source coverage

Architecture source: the public description of Zenodo record 10.5281/zenodo.25640377 (https://zenodo.org/records/25640377). The full PDF could not be accessed. The models below are independent implementations of concepts, not a transcription or a claim of coverage of all fourteen numbered equations. Repository context: `alexandrepedrosaai/msft-photonics` tree, `src/photonic_mermaid_mesh/optics.py`, and `equations/NLSE3D.py`, viewed at commit 286c6b185dcc422415750c1d9daa2590dd254c61. The repository's GPU, FPGA, Azure, and visualization directories were not ported or audited end to end.

## Classical photonics

- **Propagation and throughput.** The earlier transport model separates group delay, serialization, queueing, and compute service. For a span, delay is `L n_g / c`, and a loss of `D` dB gives power ratio `10^(-D/10)`. Parallel-lane goodput sums active line rates and multiplies by coding and duty factors. A lane count changes throughput, not `c`.
- **HCF/DNANF approximation.** A grazing planar dielectric wall has approximate resonance `lambda_m = 2 t sqrt(n_wall^2 - n_core^2) / m`. The angle-dependent symmetric TE slab model uses the Airy expression. It resolves a wall resonance, not the vector modes of nested capillaries, bend loss, modal coupling or polarization mixing. No confinement loss may be derived from slab transmission alone.
- **Envelope.** In retarded time the transfer is `exp(i L (beta2 Omega^2/2 + beta3 Omega^3/6)) 10^(-alpha L_km/20)`. Beta coefficients are SI derivatives of propagation constant with respect to angular frequency. The periodic array is not an impulse-front causality calculation. Retarded-time waveforms do not encode absolute arrival time.
- **Circuits and packaging.** A lossless coupler has through magnitude `sqrt(1-k)` and cross magnitude `sqrt(k)` in quadrature. The two-arm circuit applies a diagonal complex transfer between matched couplers. Ring through response is `(r-a exp(-i phi))/(1-r a exp(-i phi))`. For aligned circular Gaussian modes with lateral offset `d`, power overlap is `(2 w1 w2/(w1^2+w2^2))^2 exp(-2 d^2/(w1^2+w2^2))`. This overlap is a packaging proxy, not a wire-bond process model.
- **Scalar NLSE.** In normalized units, the Hamiltonian is `-Laplacian/(2m) + V + g |psi|^2`. The periodic Strang integrator uses `exp(-i dt k^2/(4m))` on each side of a full local phase. It supports one to three dimensions. Open-system dynamics are separate; applying the scalar solver independently to four fields is not a relativistic spinor model.

## Quantum models

- **Lindblad.** `d rho/dt = -i[H,rho] + sum(L rho L^dagger - {L^dagger L,rho}/2)`. The matrix exponential acts on column-stacked density matrices; configure `H` in rad/s. The solver is dense, finite, and time independent. It does not model non-Markovian dynamics.
- **Conversion.** Thermal occupation is `1/expm1(h f/(k_B T))`. The converter's on-resonance efficiency is `4 C eta_m eta_o/(1+C)^2` for cooperativity `C` and microwave and optical escape fractions. For a single effective thermal bath with output coupling `b`, the input-referred added occupation is `b n_th/eta`; this convention excludes the vacuum half-quantum.
- **Dark mode.** Couplings `g_L` and `g_R` in a zero-detuning three-mode chain define normalized dark amplitudes proportional to `(g_R,0,-g_L)`. The central mode is unoccupied in this instantaneous state. That alone does not guarantee a lossless time-dependent transfer.
- **Majoranas.** The finite chain uses `H=(i/4) gamma^T A gamma`, with `A` real and antisymmetric. An open chain at `t=Delta` and `mu=0` has two decoupled boundary modes in this model. Small finite-chain eigenvalues are numerical estimates, not hardware error rates. Jordan–Wigner operators verify `{gamma_i,gamma_j}=2 delta_ij I` on small systems.
- **Composite score.** The implemented illustrative score multiplies conversion, two packaging factors, fiber survival, and one minus an assumed device error. It is not fidelity, capacity or a fit to the paper's example. The example is a single-span score, not a 15,000 km quantum link claim.

## Relativity and compute

The one-way vacuum propagation lower bound along a specified 15,000 km path is about 50.035 ms. The local Lorentz calculation preserves `ct^2-x^2-y^2-z^2`. The free continuum Dirac Hamiltonian has `E^2=p^2 c^2+m^2 c^4`, with no connection to deployment-time transport or a physical Majorana qubit. The matrix operation in the hybrid transport scenario sits at an explicit compute node. Fiber does not execute transmitted software. Amdahl analysis, calibrated hardware, full-vector DNANF solvers and live cloud integration are outside this release.

## Validation

Local release check: 27 Python tests, both C++/Python parity scripts, the Bash launcher and the integrated scenario ran successfully. Q# and PowerShell files are included but were not executed locally. The analytic and parity tests establish selected mathematical properties of these models, not experimental validation.
