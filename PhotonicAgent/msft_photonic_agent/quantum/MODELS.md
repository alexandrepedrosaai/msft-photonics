# Logical quantum experiments

These Q# snippets are examples for a local simulator. No workspace, hardware target, access token, or submission path is configured. `dark_state.qs` contains a preparation primitive; `interferometry.qs` adds a phase-sensitive return measurement and a population-only loss check. The reference Python channel is `../channel.py`. Select a local Q# environment supporting the imported namespaces before attempting compilation. These examples are not results from physical quantum hardware.

## Logical encoding

Write `|q0 q1>` in indexed register order, independently of a simulator's integer state-label conventions. With both qubits initially zero, X on q0 prepares `|10>`, H on q1 creates the two terms `|10>` and `|11>`, and Z on q1 negates only `|11>`. Controlled X with q1 as control and q0 as target converts the second term to `|01>`. Thus the final state is `(|10>-|01>)/sqrt(2)`. Both terms have one excitation. The negative sign is visible through interference but not through a bare population measurement. The two logical rails stand for the outer components of the balanced three-mode dark state; the middle component is absent, rather than represented by another independently populated qubit.

## Return measurement

`MeasureDarkReturn` applies a phase gate to the second rail and reverses the entangling and phase preparation steps. Measuring Zero on q1 projects onto the prepared dark state within the single-excitation subspace. The overlap is `(1+exp(i phi))/2` and the probability is `cos(phi/2)^2`.

| Phase | Exact return probability | Reason |
|---|---:|---|
| 0 | 1 | Preparation and inverse cancel |
| pi/2 | 0.5 | Finite-shot statistical sanity check |
| pi | 0 | The relative sign yields the orthogonal bright state |
| 2 pi | 1 | Phase periodicity |

For N independent shots and true probability p, the standard error of the sample fraction is `sqrt(p(1-p)/N)`. At the middle point the error is largest. At 4096 shots the standard error is approximately 0.0078 at p=0.5. Do not test sample outcomes for exact equality at intermediate phases. Record raw counts and shot count so confidence bounds can be reproduced; use different names for the exact answer and the estimate. At endpoints probability rounding and float representations of pi can be handled separately from sampling error.

## Survival experiment

`MeasureSurvival` starts with one logical photon and a clean ancilla. The angle `2 acos(sqrt(eta))` splits the environment amplitudes into `sqrt(eta)` and `sqrt(1-eta)`. An X on the system conditioned by the environment transfers the losing branch to logical vacuum. A measurement of One is a survival event with probability eta. The `eta=0` and `eta=1` cases supply exact tests on an ideal simulator. For intermediate eta use a binomial comparison. This specific circuit does not implement the complete loss channel for an arbitrary input superposition.

For coherent inputs use the Python channel: `K0=diag(1,sqrt(eta))` and `K1=[[0,sqrt(1-eta)],[0,0]]`. Its update is `K0 rho K0^dagger + K1 rho K1^dagger`; the sum of `Kj^dagger Kj` is the identity, preserving trace. An off-diagonal coherence shrinks by `sqrt(eta)`, while a single-photon population shrinks by eta. Two independent serial loss steps with vacuum environments have an equivalent efficiency equal to the product of their efficiencies. This rule does not cover correlated environmental modes, thermal added noise, or quantum error correction.

## Interpretation and reporting

Record environment and simulator versions, rail order, phase in radians and repetitions. The reference operations reset allocated qubits before release, so a batch driver may run another independent experiment afterward. If the phase sweep is flat, first verify controlled-gate argument order and inverse order, then test the deterministic phase endpoints. A phase scan does not establish photon transmission efficiency or coherence over the long timing scenario. The Kitaev eigenvalues are computed in a separate Hamiltonian model; they are not observables from these circuits, identifiers of real particles, or evidence of a working quantum interface. Hardware transport would require independently measured loss, transduction efficiencies, and memory lifetimes, together with a specified encoding and recovery protocol.

The population-only transduction parameter eta is a user-supplied effective model, not a prediction of a device. An experiment report should distinguish a parameter chosen for a sensitivity sweep from one inferred from measurement. Include the basis definition and whether postselection was used for any comparison; postselection can hide vacuum losses if the denominator is not the number of prepared trials.

## Density-matrix verification vectors

`single_rail_vectors.csv` enumerates initial photon population p, coherence magnitude as a fraction of `sqrt(p(1-p))`, four coherence phases, and five transmission settings. Entries are algebraic expectations, not measurements or Q# shot outcomes. Endpoints can have identical physical states even when generated from distinct phase parameters; they check consistent behavior at a degenerate input state. `tests/test_reference_vectors.py` checks all fields with the Python channel.
