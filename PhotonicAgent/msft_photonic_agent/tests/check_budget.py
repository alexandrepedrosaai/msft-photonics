import csv
import json
import math
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from models import Link
from transport import link_report


def compare(executable):
    cases = [(1000, 1.25, 10, 4, 1e9, 13), (0, 1, 0, 2, 10, 0),
             (15_000_000, 1.0003, 0.1, 16, 1e10, 100_000_000),
             (50, 1.468, 0.1, 128, 1e9, 1)]
    for length, index, loss, lanes, rate, bits in cases:
        cmd = [executable, *map(str, (length,index,loss,lanes,rate,bits))]
        actual = json.loads(subprocess.check_output(cmd))
        expected = link_report(Link(length,index,loss,lanes,rate), bits)
        for key, value in expected.items():
            if not math.isclose(actual[key], value, rel_tol=1e-12, abs_tol=1e-16):
                raise AssertionError((key, actual[key], value))
        if not math.isclose(actual["serialization_s"], ((bits + lanes - 1) // lanes) / rate, rel_tol=1e-12):
            raise AssertionError("serialization does not match the busiest lane")
    for invalid in [(1,1,0,0,10,3), (1,1,0,2,10,2.5), ("2km",1,0,2,10,3)]:
        result = subprocess.run([executable,*map(str,invalid)], capture_output=True)
        if result.returncode != 2 or result.stdout:
            raise AssertionError("invalid input returned a report")
    vector_fields = ("length_m", "group_index", "attenuation_db_km", "lanes", "lane_bps", "payload_bits")
    vector_path = Path(__file__).resolve().parents[1] / "native/link_budget_vectors.csv"
    with vector_path.open(newline="", encoding="utf-8") as stream:
        vectors = list(csv.DictReader(stream))
    for row in vectors:
        actual = json.loads(subprocess.check_output([executable, *(row[field] for field in vector_fields)]))
        for key, value in actual.items():
            if not math.isclose(value, float(row[key]), rel_tol=2e-14, abs_tol=1e-30):
                raise AssertionError((row["case_id"], key, value, row[key]))
    print(f"Validated {len(vectors)} analytical native vectors")
    print(f"Native link-budget parity: {len(cases)} valid and 3 invalid cases passed")


if __name__ == "__main__":
    compare(str(Path(sys.argv[1]).resolve()))


