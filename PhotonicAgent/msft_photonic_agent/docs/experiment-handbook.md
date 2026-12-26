# Experiment handbook

## 1. Design an experiment around a single claim

Use the existing scenario for a baseline rather than assuming its coefficients describe a real deployment. For an optical comparison, hold payload, lane count and lane rate constant while changing the material model. For a throughput sensitivity study, hold the path and group index constant while varying one traffic parameter at a time. For a computation experiment, keep transport settings fixed and compare the quantized numerical operation against the unquantized operation. These branches answer different questions; do not add an INT8 error percentage to a communication latency or use lower latency as evidence of accuracy.

The first result to save is the immutable input, including the units of every quantity. Record date, interpreter, NumPy, operating system and whether a C++ executable was used. If sharing an exact baseline, record the ZIP and scenario hashes separately. A hash only identifies a particular byte sequence; it says nothing about the accuracy of the scientific model. Retain intermediate results if changing numeric tolerances during development.

## 2. Read the path budget correctly

Let L be length in metres, n the assumed group index, B the payload bits, R the per-lane bit rate, K the lane count and alpha the power attenuation in dB/km. The first arrival is `L n/c`. The slowest lane sends `ceil(B/K)` bits in this equal-lane model, so completion is `L n/c + ceil(B/K)/R`. This does not include transceiver buffering, FEC, packet headers or access scheduling. One-way and round-trip latency are not interchangeable: the latter also depends on the return path and processing at both ends.

For a 250 m link at 0.2 dB/km, loss is 0.05 dB and the retained optical power is `10^(-0.05/10)`. At group index 1.468 the same link's group delay is `250*1.468/c`, independent of alpha in this simplified model. Always retain dB loss alongside the linear fraction because long paths can drive the latter below the floating-point representation. Optical power at the detector would require launch power, splice loss, receiver sensitivity and relevant margins. A ratio of zero from a floating-point calculation is not a measurement or a prediction of outage probability.

## 3. Separate frame transformations from transport physics

The relativity reference accepts x in metres, t in seconds and beta as velocity divided by c. In the positive time, negative space convention, `s^2=(ct)^2-x^2` is invariant under an inertial boost. Use the transform to check coordinate descriptions of one event, not to change a physical route or its delay under identical network conditions. In a moving frame, endpoints and clocks also move; boosting a single reported duration without describing the endpoint events can be meaningless. A null ray remains null, and disagreement close to `x=ct` may arise from roundoff. Distinguish invariant tests on moderate values from cancellation-sensitive tests on large nearly equal values.

## 4. Interferometer procedure

The directional coupler matrix uses real through amplitudes and positive imaginary cross amplitudes. With identical balanced couplers, the first port receives `sin(phi/2)^2` and the second receives `cos(phi/2)^2` for unit input in the first port. A sign convention that moves the phase or changes a port label can swap the two curves; document which matrix product is used before comparing plots. Equal arm attenuation scales the total output by the corresponding power ratio. Unequal arms reduce interference contrast and can change balance, while an ideal lossless network conserves norm at every phase.

To test a lossy device, start at phase zero, pi/2, and pi, and inspect both ports. Then sweep an entire period at equal radians. Compute visibility from intensity extrema, not field magnitudes. Repeating the sweep with a finer grid lets you check whether sample spacing misses a peak. Avoid dividing by a null fringe maximum when there is no signal. Unlike the link model, this matrix retains coherent phase but still omits propagation phase noise, detector shot noise and calibration errors.

## 5. Quantum fixture interpretation

The single-rail reference retains vacuum and one-photon states only. An efficiency parameter eta multiplies the excited-state population and its square root multiplies coherence. Output density matrices are per-prepared-trial results; if a downstream protocol conditions on a detected photon, document that event and denominator separately. Compare the population and coherence independently, including a purely imaginary coherence. An output trace deviation can indicate a dropped vacuum branch. A negative eigenvalue substantially below numeric tolerance indicates an invalid physical state, not just a noisy display.

The Q# phase and survival examples are distinct from the density-matrix fixtures. A shot estimate needs a statistical tolerance, whereas the analytical CSV vectors use rounding tolerances. No cloud submission is needed for the Python fixtures. If executing Q# separately, record compiler/runtime version, target simulator, rail order, phase values, shot count and any changed operation names. Do not infer route-level device performance from agreement with small ideal circuits.

## 6. Numerical acceptance and correction

Review in this order: units, input domain, exact limits, analytic values, parity across implementations, then performance. If a case fails, capture the smallest reproducible input, report expected and observed numbers with units, and attach the command that ran. A passing comparison of two implementations is not independent evidence when both share the same mistaken formula. Analytical rows specify the mathematical reference; a hardware comparison needs a separate dataset with measurement uncertainty and acquisition conditions. Do not replace reference rows with the code-under-test output to make a regression suite pass.

Preserve the normal scenario CLI and report schema for existing callers. New independent calculations can first be introduced as modules with clearly stated assumptions. Only add report fields when a consumer needs them and serialization semantics are unambiguous. Document optional experiments and their prerequisites separately from the default workflow. Finally, run the archive inspector on the artifact that will be delivered: size is computed before compression for each immediate folder and is unrelated to scientific validation.
