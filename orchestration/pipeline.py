orchestration/pipeline.py
Unified orchestration layer for NLSE‑Lindblad system.

This module coordinates:
- GPU engine
- FPGA engine
- Bonsai wrapper
- Lindblad operator library
- Logging and telemetry
- PowerShell automation hooks
- Unified step scheduler
import time
import subprocess
import numpy as np
import cupy as cp
from typing import Optional, Dict, Any

# ============================================================
# Imports from other modules
# ============================================================

from gpu.engine import NLSE3D_Lindblad_GPU
from fpga.brainwave import BrainwaveFPGA
from bonsai.wrapper import BonsaiNLSEWrapper
from operators.lindblad_ops import (
    loss_operator,
    phase_damping_operator,
    amplitude_damping_operator,
    gaussian_scatter_operator,
    diffusion_operator,
)


# ============================================================
# PowerShell Utilities
# ============================================================

def run_powershell(script_path: str):
    """
    Run a PowerShell script.
    """
    try:
        subprocess.run(
            ["powershell.exe", "-ExecutionPolicy", "Bypass", "-File", script_path],
            check=True
        )
        print(f"PowerShell script executed: {script_path}")
    except Exception as e:
        print(f"PowerShell execution failed: {e}")


# ============================================================
# Telemetry Logger
# ============================================================

class TelemetryLogger:
    """
    Logs simulation metrics for monitoring and debugging.
    """

    def __init__(self):
        self.records = []

    def log(self, step: int, state: Dict[str, Any]):
        entry = {
            "step": step,
            "norm": state.get("norm"),
            "energy": state.get("energy"),
            "spectral_peak": state.get("spectral_peak"),
            "timestamp": time.time()
        }
        self.records.append(entry)
        print(f"[Telemetry] Step {step}: Norm={entry['norm']:.4f}, Energy={entry['energy']:.4f}")

    def export(self) -> Dict[str, Any]:
        return {"records": self.records}


# ============================================================
# Unified Pipeline Orchestrator
# ============================================================

class UnifiedPipeline:
    """
    Orchestrates GPU, FPGA, Bonsai, and operator modules.
    """

    def __init__(
        self,
        nx=64, ny=64, nz=64,
        dx=0.2, dy=0.2, dz=0.2,
        dt=0.01,
        fpga_model="fpga_models/lindblad.onnx"
    ):
        print("Initializing Unified NLSE‑Lindblad Pipeline...")

        # GPU engine
        self.gpu = NLSE3D_Lindblad_GPU(nx, ny, nz, dx, dy, dz, dt)
        self.gpu.initialize_gaussian(width=4.0)

        # FPGA engine
        self.fpga = BrainwaveFPGA(fpga_model)

        # Bonsai wrapper
        self.bonsai = BonsaiNLSEWrapper(self.gpu, self.fpga)

        # Telemetry
        self.telemetry = TelemetryLogger()

        # Operator presets
        self._install_default_operators()

        # Step counter
        self.step_count = 0

    # --------------------------------------------------------
    # Install default Lindblad operators
    # --------------------------------------------------------

    def _install_default_operators(self):
        """
        Add a set of default dissipative operators.
        """
        self.gpu.add_lindblad(lambda psi: psi, 0.01)  # simple loss
        self.gpu.add_lindblad(lambda psi: 1j * psi, 0.005)  # phase damping

        # More advanced operators
        self.gpu.add_lindblad(
            gaussian_scatter_operator(rate=0.002, width=10.0).apply,
            0.002
        )
        self.gpu.add_lindblad(
            diffusion_operator(rate=0.001).apply,
            0.001
        )

        print("Default Lindblad operators installed.")

    # --------------------------------------------------------
    # Unified step
    # --------------------------------------------------------

    def step(self):
        """
        Perform one unified step:
        - GPU Hamiltonian + Lindblad
        - FPGA acceleration
        - Bonsai action
        - Telemetry logging
        """
        # Get Bonsai action
        action = self.bonsai.session.receive_action()

        # Apply action
        self.bonsai.apply_action(action)

        # GPU step
        self.gpu.step()

        # FPGA step
        self.gpu.psi = self.fpga.step_fpga(self.gpu.psi)

        # Extract state
        state = self.bonsai.get_state()

        # Log telemetry
        self.telemetry.log(self.step_count, state)

        self.step_count += 1

        return state

    # --------------------------------------------------------
    # Run pipeline
    # --------------------------------------------------------

    def run(self, steps=200, powershell_script=None):
        """
        Run unified pipeline for a number of steps.
        Optionally execute a PowerShell script after completion.
        """
        print(f"Running unified pipeline for {steps} steps...")

        for _ in range(steps):
            self.step()

        print("Pipeline run complete.")

        if powershell_script:
            run_powershell(powershell_script)

    # --------------------------------------------------------
    # Export telemetry
    # --------------------------------------------------------

    def export_telemetry(self) -> Dict[str, Any]:
        return self.telemetry.export()


# ============================================================
# CLI Runner
# ============================================================

def main():
    pipeline = UnifiedPipeline()

    pipeline.run(
        steps=150,
        powershell_script="scripts/windows/run_pipeline.ps1"
    )

    telemetry = pipeline.export_telemetry()
    print("Telemetry exported. Total records:", len(telemetry["records"]))


# ============================================================
# Standalone execution
# ============================================================

if __name__ == "__main__":
    main()
