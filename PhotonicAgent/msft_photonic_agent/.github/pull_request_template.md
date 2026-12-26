## Scope of change

Describe the model, interface, test or workflow affected. List the original and new input assumptions, including units, basis ordering and calibrated versus illustrative parameters. If the change is only organizational, state which public commands and data schemas are preserved. Avoid reporting a simulation as a physical observation.

## Reproduction

Provide a minimal command from the repository root, input fixture path, expected result and tolerance. List the Python version and NumPy version, or compiler and flags for native work. If the test is stochastic, provide sample size, the selection rule for random seeds and a justified acceptance interval. Do not attach private routes, access tokens or confidential device measurements.

## Review checks

- [ ] A physical quantity has an explicit unit at the input boundary and in the output schema.
- [ ] Classical propagation, optical computation and quantum state changes remain distinct.
- [ ] At least one useful limiting case was checked against an independently derived result.
- [ ] Cross-language parity was checked where a second implementation exists.
- [ ] Invalid values fail with a clear diagnostic rather than a plausible but misleading result.
- [ ] Documentation states unsupported regimes and operating assumptions.
- [ ] The normal command still runs with the example scenario from a clean environment.
- [ ] Successful CI jobs, proposed tests and manually verified runs are distinguished.

## Compatibility and release

List changed arguments or report fields. Explain how an existing caller should migrate, or state why no migration is necessary. If a distribution constraint is required, give exact units and say whether it is measured per directory, per archive member, or on the compressed archive. Include a reproducible inspection command rather than manually counting files.
