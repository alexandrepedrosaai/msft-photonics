import argparse
import json
from pathlib import Path
import numpy as np
from antiresonance import wall_resonance_m
from majorana import kitaev_spectrum
from matrix import inference
from models import Link
from quantum import dark_populations, pure_loss_single_photon
from transport import link_report

def run(cfg):
    x, w = (np.asarray(cfg[k], dtype=float) for k in ("inputs", "weights"))
    if x.ndim != 2 or w.ndim != 2 or not x.size or not w.size or x.shape[1] != w.shape[0]:
        raise ValueError("Expected compatible nonempty matrices")
    if not np.isfinite(x).all() or not np.isfinite(w).all():
        raise ValueError("Expected finite matrix entries")
    output, reference = inference(x, w), x @ w
    scale = np.linalg.norm(reference)
    return {"transport": {k: link_report(Link(**v), cfg["payload_bits"]) for k,v in cfg["links"].items()},
            "modeled_node_output": output.tolist(), "absolute_l2_error": float(np.linalg.norm(output-reference)),
            "relative_l2_error": float(np.linalg.norm(output-reference)/scale) if scale else None,
            "wall_resonance_m": wall_resonance_m(**cfg["wall"]),
            "dark_populations": dark_populations(*cfg["dark_couplings"]),
            "transduction_populations": pure_loss_single_photon(cfg["efficiency"]),
            "kitaev_eigenvalues": kitaev_spectrum(**cfg["kitaev"]).tolist()}

def main():
    parser = argparse.ArgumentParser(description="Run the hybrid photonics simulator")
    parser.add_argument("scenario", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = json.dumps(run(json.loads(args.scenario.read_text(encoding="utf-8"))), indent=2, allow_nan=False)
    if args.output:
        args.output.write_text(report + "\n", encoding="utf-8")
    else:
        print(report)

if __name__ == "__main__":
    main()
