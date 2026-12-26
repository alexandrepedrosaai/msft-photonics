# Contributing to the photon transport research simulator

Keep proposed interfaces smaller than their implementation. Add a separate numerical function or test when integrating another equation, rather than putting substantial physics logic inside the CLI. The coordinator's role is to validate inputs, call domain modules and produce the documented output. For each numerical change, identify the assumptions that permit it to be tested with simple examples as well as what would make the method invalid.

## Model review

An optical proposal should name the independent variable, reference frame, phase convention and units. For a frequency-domain solver, specify FFT windowing, the grid ordering and what periodic boundaries imply. For an attenuation model, state whether the factor represents field amplitude or power. For a quantum example, give the state encoding, normalization and constraints of any truncation. Name an invariant or limiting case that reviewers can verify without trusting the new implementation. Avoid mixing relative and absolute tolerances without explaining what happens near zero.

A link-timing change should identify where serialization time begins and when a batch is considered complete. Treat the first bit's propagation and the last bit's completion as different quantities. If an effect occurs at an endpoint or at a dedicated compute node, say so instead of attributing the effect to the fiber. If configuring an experimental channel with data from outside the repository, note which parameters were fit, which were held out, and what performance is a prediction rather than a design target.

## Submitting a defect

Report one reproducible case with the exact command, platform, relevant dependency versions and input values. Include actual results and expected results, noting whether the expectation is analytical, from a previously released build or based on measured data. For a startup crash, capture the first exception and stack location. For unexpected numeric results, attach a small fixture and list units for every scalar. Avoid attaching full production logs when a minimal public example reproduces the problem.

## Release boundaries

Do not publish private device specifications, service tokens, host addresses or production deployment topology in either workflows or artifacts. Use repository-scoped read permissions unless a workflow demonstrably needs more. Do not make cloud submission part of a routine pull request check. An optional local Q# file, a Python model and a hardware experiment count as three different evidence levels. CI runners build local software and do not establish that a quantum platform was contacted.

Use temporary output paths for parity testing. Avoid widening tolerances because the answer is inconvenient; investigate representation, library behavior, fixture width and units first. When changing an output field, consider adding rather than renaming so existing report readers do not break. If the archive includes a new directory, keep scripts and documents scoped to that directory and ensure the inspection test sees it. The README should provide a starting command, while module-specific material belongs near the relevant code.

To prepare a release review, list the model changes, the languages actually built, and the run environments that were unavailable. Include a checksum so recipients can establish archive identity. Before signing off, unpack the release into a fresh workspace and verify there are no hidden dependencies on development caches or generated binaries. Keep notes about gaps concise enough to be useful to someone who did not participate in the implementation.
