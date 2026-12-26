# Conventions, derivations and model validation

This project treats the optical transport, matrix operation and quantum examples as separate models. The orchestration report groups their results; it does not imply that a traveling software payload executes in the fiber. The longer route is a synthetic case shared by the timing models, not a cable inventory. The linear dispersion and density-matrix functions are independent numerical examples, imported as modules and exercised by tests rather than folded into the legacy report schema.

## Optical group delay and dispersion

At fixed group index, delay is `L n_g / c`, with L in metres and c in metres per second. The synthetic cable models constrain `n_g` to at least one. More general dispersive media require care in interpreting group velocity: a pulse peak is not necessarily a causal signal front. This project does not model superluminal signalling or treat the relativistic Doppler example as a mechanism for making traffic propagate faster.

For a sampled complex envelope, the second-order factor is `exp(i beta2 L omega^2 / 2)` for the implemented convention. Here beta2 is expressed in second squared per metre and omega in radians per second. The FFT grid is periodic and uses unshifted frequencies. A Gaussian input `exp(-t^2/(2 T0^2))` has intensity `exp(-t^2/T0^2)` and analytical broadened width `sqrt(T0^2 +(beta2 L/T0)^2)`. Its RMS intensity width is this width divided by `sqrt(2)`. Test window-boundary effects separately by increasing samples without increasing dt; repeat with smaller dt to check the representation of the initial pulse. No nonlinear phase, longitudinally varying material, polarization effects or higher-order dispersion are included.

Loss multiplies the optical field by `10^(-alpha L_km/20)` and the power by its square. With zero beta2 and 10 dB total loss, integrated power drops to one tenth. Loss in a real connector or repeater may not scale linearly with route length and should not be hidden inside this material coefficient without documenting the approximation.

## Quantum attenuation and numerical checks

Represent the vacuum and one-photon states in that order. The pure-loss Kraus operators are a diagonal no-loss operator `[1,sqrt(eta)]` and a jump with only entry row 0, column 1 equal to `sqrt(1-eta)`. Their completeness restores total probability after summing the unobserved environment outcomes. For an initially pure superposition, losing amplitude to vacuum generally makes the reduced state mixed. The density-matrix implementation rejects shape errors, non-Hermitian matrices, non-unit trace and negative eigenvalues beyond tolerance. It makes no claim about added thermal photons or a nonlinear transducer response.

The Kitaev calculation uses a model Hamiltonian with an imposed quadratic pairing term. Particle-hole symmetry gives paired eigenvalues; near-zero numerical eigenvalues at a simple test point are an algebraic check, not experimental Majorana detection. The small-system diagonalization also does not address thermal stability, fabrication, topological protection in a device, or transmission into an optical fiber. Absolute experimental energy units and a calibrated mapping would need separate inputs.

## Comparing outputs

Compare analytic limits before comparing languages. Keep the input fixture for each run and record version, compiler flags and units. A native result that matches Python can still share a modeling mistake; pair numerical parity with independently derived invariants. For INT8, record both scale factors and whether activation and weight quantization are per tensor or per channel. Relative error against a zero reference is undefined, so use the absolute norm in that case. For the long route, derive communication timing and receive-power closure as separate conclusions.
