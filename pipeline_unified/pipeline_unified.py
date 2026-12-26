"""
Unified NLSE-Lindblad Pipeline
GPU + FPGA + Bonsai + PowerShell Orchestration
"""

import cupy as cp
import numpy as np
import subprocess
import time

# ------------------------------------------------------------
# GPU Engine (Maia-300)
# ------------------------------------------------------------

from gpu.engine import NLSE3D_Lindblad_GPU

# ------------------------------------------------------------
# FPGA Engine (Brainwave)
# ------------------------------------------------------------

from fpga.brainwave import BrainwaveFPGA

# ------------------------------------------------------------
# Bonsai Brain
# ------------------------------------------------------------

from bonsai.wrapper import BonsaiNLSEWrapper

# ------------------------------------------------------------
# Orchestration Utilities
# ------------------------------------------------------------

def run_powershell(script_path):
    subprocess.run(["powershell.exe", "-ExecutionPolicy", "Bypass", "-File", script_path])

# ------------------------------------------------------------
# Unified Pipeline Class
# ------------------------------------------------------------

class UnifiedPipeline:
    def __init__(self):
        print("Initializing Unified NLSE-Lindblad Pipeline...")

        # GPU engine
        self.gpu_engine = NLSE3D_Lindblad_GPU(
            nx=64, ny=64, nz=64,
            dx=0.2, dy=0.2, dz=0.2,
            dt=0.01
        )
        self.gpu_engine.initialize_gaussian()

        # FPGA engine
        self.fpga_engine = BrainwaveFPGA("fpga_models/lindblad.onnx")

        # Bonsai brain
        self.brain = BonsaiNLSEWrapper(self.gpu_engine)

    # --------------------------------------------------------
    # GPU Step
    # --------------------------------------------------------

    def step_gpu(self):
        self.gpu_engine.step()

    # --------------------------------------------------------
    # FPGA Step
    # --------------------------------------------------------

    def step_fpga(self):
        psi_np = cp.asnumpy(self.gpu_engine.psi)
        psi_fpga = self.fpga_engine.run_kernel(psi_np)
        self.gpu_engine.psi = cp.asarray(psi_fpga)

    # --------------------------------------------------------
    # Bonsai Step
    # --------------------------------------------------------

    def step_bonsai(self):
        action = self.brain.compute_action()
        self.brain.step(action)

    # --------------------------------------------------------
    # Full Step
    # --------------------------------------------------------

    def step(self):
        self.step_gpu()
        self.step_fpga()
        self.step_bonsai()

    # --------------------------------------------------------
    # Run Pipeline
    # --------------------------------------------------------

    def run(self, steps=100):
        for s in range(steps):
            self.step()
            if s % 10 == 0:
                print(f"Step {s} complete.")

# ------------------------------------------------------------
# Main
# ------------------------------------------------------------

if __name__ == "__main__":
    pipeline = UnifiedPipeline()
    pipeline.run(steps=200)

    # Run PowerShell orchestration
    run_powershell("scripts/windows/run_pipeline.ps1")
