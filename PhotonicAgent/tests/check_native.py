"""Compare the standalone C++ reference executable to the Python route model."""
import json
from math import isclose
from pathlib import Path
import subprocess
import sys
from photonic_agent.transport import Route

def check(binary):
    exe = str(Path(binary).resolve())
    scenario = json.loads(Path('scenarios/hyperscale-15000km.json').read_text())
    for item in scenario['routes']:
        model = Route(**item)
        actual = float(subprocess.check_output([exe, str(model.length_km), str(model.group_index)], text=True))
        if not isclose(model.propagation_ms, actual, rel_tol=1e-13):
            raise AssertionError((model.name, model.propagation_ms, actual))
    invalid = subprocess.run([exe, '15000', 'nan'], capture_output=True)
    if invalid.returncode != 2:
        raise AssertionError('C++ reference accepted non-finite group index')
    print('C++/Python parity passed for both route profiles; invalid input rejected.')

if __name__ == '__main__':
    check(sys.argv[1])
