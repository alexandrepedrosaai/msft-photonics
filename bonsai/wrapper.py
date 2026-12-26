"""
bonsai/wrapper.py
Microsoft Bonsai wrapper for NLSE‑Lindblad unified pipeline.

This module provides:
- A Bonsai-compatible simulator interface
- State extraction from NLSE wavefunction
- Action application (potential shaping, dissipation control)
- Episode management for training
- Telemetry and logging hooks
- Integration with GPU + FPGA engines
import numpy as np
import cupy as cp
import time
from typing import Dict, Any, Optional

# ============================================================
# Bonsai Simulator Session (local stub)
# ============================================================

class BonsaiSimulatorSession:
    """
    Local stub for Bonsai simulator session.
    In real deployment, this connects to Bonsai via the Bonsai CLI or API.
    """

    def __init__(self):
        self.connected = False

    def connect(self):
        self.connected = True
        print("Bonsai session connected.")

    def send_state(self, state: Dict[str, Any]):
        if not self.connected:
            return
        print("State sent to Bonsai:", state)

    def receive_action(self) -> Dict[str, Any]:
        """
        In real Bonsai, this receives an action from the trained brain.
        Here we simulate a simple action.
        """
        return {
            "deltaV": 0.001,
            "damping": 0.0005,
            "nonlinearity_scale": 1.0
        }

    def close(self):
        self.connected = False
        print("Bonsai session closed.")


# ============================================================
# Bonsai NLSE Wrapper
# ============================================================

class BonsaiNLSEWrapper:
    """
    Wraps the NLSE‑Lindblad GPU engine for Bonsai training.

    Responsibilities:
    - Extract state features from ψ
    - Apply Bonsai actions to the simulator
    - Manage episodes
    - Provide reward signals
    """

    def __init__(self, gpu_engine, fpga_engine=None):
        self.gpu_engine = gpu_engine
        self.fpga_engine = fpga_engine

        self.session = BonsaiSimulatorSession()
        self.episode_step = 0
        self.max_steps = 200

        # Reward shaping parameters
        self.target_norm = 1.0
        self.target_energy = None

    # --------------------------------------------------------
    # State extraction
    # --------------------------------------------------------

    def get_state(self) -> Dict[str, Any]:
        """
        Extract state features from the NLSE wavefunction.
        """
        psi = self.gpu_engine.psi

        norm = float(cp.sum(cp.abs(psi)**2))
        energy = self.gpu_engine.energy()

        spectrum = cp.abs(cp.fft.fftn(psi))**2
        spectral_peak = float(cp.max(spectrum))

        return {
            "norm": norm,
            "energy": energy,
            "spectral_peak": spectral_peak,
            "step": self.episode_step
        }

    # --------------------------------------------------------
    # Apply Bonsai action
    # --------------------------------------------------------

    def apply_action(self, action: Dict[str, Any]):
        """
        Apply Bonsai action to the NLSE system.
        Actions may modify:
        - Potential field
        - Dissipation rate
        - Nonlinearity
        """
        deltaV = action.get("deltaV", 0.0)
        damping = action.get("damping", 0.0)
        nl_scale = action.get("nonlinearity_scale", 1.0)

        # Modify potential
        self.gpu_engine.V += deltaV

        # Modify nonlinearity
        self.gpu_engine.g *= nl_scale

        # Add damping Lindblad operator
        if damping > 0:
            self.gpu_engine.add_lindblad(lambda psi: psi, damping)

    # --------------------------------------------------------
    # Reward function
    # --------------------------------------------------------

    def compute_reward(self, state: Dict[str, Any]) -> float:
        """
        Reward is based on:
        - Maintaining norm near target
        - Minimizing energy drift
        - Keeping spectral peak stable
        """
        norm = state["norm"]
        energy = state["energy"]
        peak = state["spectral_peak"]

        r_norm = -abs(norm - self.target_norm)
        r_energy = -abs(energy - (self.target_energy or energy))
        r_peak = -abs(peak - peak)  # placeholder

        return r_norm + 0.1 * r_energy + 0.01 * r_peak

    # --------------------------------------------------------
    # Episode management
    # --------------------------------------------------------

    def reset(self):
        """
        Reset episode.
        """
        self.episode_step = 0
        self.gpu_engine.initialize_gaussian(width=4.0)
        print("Episode reset.")

    def step(self, action: Dict[str, Any]) -> Dict[str, Any]:
        """
        Apply action, advance simulation, return new state.
        """
        self.apply_action(action)

        # GPU step
        self.gpu_engine.step()

        # Optional FPGA step
        if self.fpga_engine:
            self.gpu_engine.psi = self.fpga_engine.step_fpga(self.gpu_engine.psi)

        self.episode_step += 1

        return self.get_state()

    # --------------------------------------------------------
    # Training loop
    # --------------------------------------------------------

    def train(self, episodes=10):
        """
        Local Bonsai training loop.
        In real deployment, Bonsai handles this externally.
        """
        self.session.connect()

        for ep in range(episodes):
            print(f"Starting episode {ep}")
            self.reset()

            for _ in range(self.max_steps):
                state = self.get_state()
                self.session.send_state(state)

                action = self.session.receive_action()
                new_state = self.step(action)

                reward = self.compute_reward(new_state)
                print(f"Step {self.episode_step}, Reward={reward:.4f}")

            print(f"Episode {ep} complete.")

        self.session.close()


# ============================================================
# Standalone test
# ============================================================

if __name__ == "__main__":
    from gpu.engine import NLSE3D_Lindblad_GPU
    from fpga.brainwave import BrainwaveFPGA

    gpu_engine = NLSE3D_Lindblad_GPU(
        nx=32, ny=32, nz=32,
        dx=0.2, dy=0.2, dz=0.2,
        dt=0.01
    )

    fpga_engine = BrainwaveFPGA("fpga_models/lindblad.onnx")

    wrapper = BonsaiNLSEWrapper(gpu_engine, fpga_engine)
    wrapper.train(episodes=2)
