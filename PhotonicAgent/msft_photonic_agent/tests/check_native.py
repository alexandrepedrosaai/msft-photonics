import math
from pathlib import Path
import subprocess
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from optics import propagation_s

exe = str(Path(sys.argv[1]).resolve())
for length, index in [(0, 1), (1000, 1.25), (15_000_000, 1.0003), (15_000_000, 1.468)]:
    actual = float(subprocess.check_output([exe, str(length), str(index)], text=True))
    if not math.isclose(actual, propagation_s(length,index), rel_tol=1e-13):
        raise SystemExit(f"Native parity failed for {length}, {index}")
if subprocess.run([exe, 'nan', '1'], check=False).returncode != 2:
    raise SystemExit("Native validation failed")
print("Native parity passed for four cases; invalid input rejected")
