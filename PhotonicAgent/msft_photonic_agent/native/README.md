# Native link-budget reference

Build the two C++17 translation units separately because each defines an entry point. Run from the package root. The second program retains the timing model used by `transport.py` and adds an explicit serialization field.

```sh
c++ -std=c++17 -O2 -Wall -Wextra -pedantic native/latency.cpp -o latency
c++ -std=c++17 -O2 -Wall -Wextra -pedantic native/link_budget.cpp -o link-budget
./link-budget 1000 1.25 10 4 1000000000 13
python tests/check_native.py ./latency
python tests/check_budget.py ./link-budget
```

The last lane carries four bits in the example. Integer division plus a remainder indicator gives the exact ceiling without overflow from summing the numerator and denominator. Counts are capped at the largest safe integer for a binary64 input, whereas length, group index and attenuation are allowed to be fractional. A zero payload adds no serialization time, though the mathematical one-way delay of the path remains nonzero. The reference treats the parallel lanes as identical and synchronized. It omits coding overhead, protocol framing, skew, queuing and network contention.

The output transmission is optical power, not field amplitude or probability of successfully delivering a packet. The one-kilometre example returns `0.1` at 10 dB/km. At extreme lengths the linear value may round to zero; retain the logarithmic loss when comparing very long runs. The unrepeatered model has no receiver sensitivity, regeneration or amplifier noise. A low theoretical propagation time does not establish that a route would operate. Do not infer commercially achievable bit rate from the arbitrary lane rate provided as input.

Exit status 2 indicates invalid input or non-finite output. Diagnostics are sent to stderr, and successful output is exactly one JSON object terminated by a newline. Capture stdout separately from stderr when integrating the executable. Compare numeric values after parsing JSON, not decimal formatting. For performance work, record compiler, flags and architecture, and do not mistake subprocess launch overhead for a bottleneck in the calculation itself. Neither executable is required for the normal Python simulator.

To extend the comparison, use a short route with measurable linear transmission and independently calculate its expected loss first. Then add a long route to exercise underflow without requiring the relative error of a zero value to be meaningful. If adding non-identical lanes, define whether completion is the maximum over lane times or a coordinated transmission schedule and remove the equal-lane ceiling assumption. A network reliability model also needs independently justified outage and error-rate inputs.

## Analytical reference vectors

`link_budget_vectors.csv` contains exact-formula expectations rounded to printed binary64 precision for a full factorial set of lengths, material assumptions and payload configurations. The labels are not material specifications. `tests/check_budget.py` checks the original parity cases and then evaluates every file-backed vector through the native executable. No fixture values were fit to that executable.
