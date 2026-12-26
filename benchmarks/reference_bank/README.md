# Deterministic optical field reference bank

This is a synthetic multicarrier regression corpus: 3 illustrative dispersion/loss profiles, 4 span lengths (10, 20, 40, 80 km) and 8 input frames per profile/length. The same 8 input frames are propagated through different configurations so model changes can be compared without changing payload. No profile is fitted to a manufacturer's fiber. The third-order terms are illustrative.

Each NPY is a 32 x 32768 array of `complex64` retarded-time field samples, normalized to unit mean input power. CSV columns include the row, frame ID, SI parameters and power loss ratio. The power ratio was evaluated before conversion to `complex64`; recalculate from the saved fields with a relative tolerance of `2e-7`. Use the corpus for numerical regression, not for empirical claims.

```bash
python -m photonic_agent.experiments.reference_bank benchmarks/regenerated
```

```python
import numpy as np
field = np.load('benchmarks/reference_bank/low_dispersion_proxy.npy', allow_pickle=False)
print(field.shape, np.mean(abs(field[0]) ** 2))
```

`SHA256SUMS` verifies the bundled data bytes. Reproduction across numerical library versions should use tolerances rather than compare hashes.
