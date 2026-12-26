#!/usr/bin/env bash
set -eu
root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
output=${1:-report.json}
exec python "$root/pmm.py" "$root/scenario.json" --output "$output"
