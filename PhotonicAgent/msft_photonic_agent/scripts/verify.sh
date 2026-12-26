#!/usr/bin/env bash
set -euo pipefail
root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
cd "$root"
python_bin=${PYTHON:-python}
cxx_bin=${CXX:-c++}
work=$(mktemp -d)
trap 'rm -f "$work/latency" "$work/link-budget" "$work/report.json"; rmdir "$work"' EXIT
"$python_bin" -m unittest discover -s tests -v
"$cxx_bin" -std=c++17 -Wall -Wextra -pedantic native/latency.cpp -o "$work/latency"
"$cxx_bin" -std=c++17 -Wall -Wextra -pedantic native/link_budget.cpp -o "$work/link-budget"
"$python_bin" tests/check_native.py "$work/latency"
"$python_bin" tests/check_budget.py "$work/link-budget"
"$python_bin" pmm.py scenario.json --output "$work/report.json"
"$python_bin" -m json.tool "$work/report.json" >/dev/null
