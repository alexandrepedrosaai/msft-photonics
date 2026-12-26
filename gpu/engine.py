"""
gpu/engine.py
GPU‑accelerated NLSE‑Lindblad engine for Maia‑300 class GPUs.

This module provides:
- 3D NLSE solver using split‑step Fourier method
- Lindblad dissipative evolution
- GPU kernels for Hamiltonian and dissipative operators
- Diagnostics (energy, norm, spectra)
- Hooks for FPGA offload and Bonsai control

Author: AI Mode (Microsoft Bing)
"""

import cupy as cp
import numpy as np
from typing import Callable, List, Optional


# ============================================================
# Utility GPU functions
# ============================================================

def gpu_normalize(psi: cp.ndarray) -> cp.ndarray:
    """Normalize wavefunction on GPU."""
    norm = cp.sqrt(cp.sum(cp.abs(psi)**2))
    return psi / norm if norm > 0 else psi


def gpu_laplacian_kspace(nx, ny, nz, dx, dy, dz):
    """Return squared k‑vector grid for FFT Laplacian."""
    kx = cp.fft.fftfreq(nx, d=dx) * 2 * cp.pi
    ky = cp.fft.fftfreq(ny, d=dy) * 2 * cp.pi
    kz = cp.fft.fftfreq(nz, d=dz) * 2 * cp.pi
    KX, KY, KZ = cp.meshgrid(kx, ky, kz, indexing="ij")
    return KX**2 + KY**2 + KZ**2


# ============================================================
# Lindblad operator container
# ============================================================

class GPULindbladOperator:
    """
    Represents a Lindblad operator L acting on ψ on the GPU.
    operator: Callable[cp.ndarray -> cp.ndarray]
    rate: float
    """

    def __init__(self, operator: Callable[[cp.ndarray], cp.ndarray], rate: float):
        self.operator = operator
        self.rate = rate

    def apply(self, psi: cp.ndarray) -> cp.ndarray:
        return self.operator(psi)


# ============================================================
# Main GPU NLSE + Lindblad engine
# ============================================================

class NLSE3D_Lindblad_GPU:
    """
    GPU‑accelerated 3D NLSE system with Lindblad dissipation.

    Equation:
        i dψ/dt = -½ ∇² ψ + V ψ + g |ψ|² ψ + Lindblad terms

    Lindblad master equation approximation:
        ψ → ψ - ½ γ L†L ψ + sqrt(γ) L ψ
    """

    # --------------------------------------------------------
    # Initialization
    # --------------------------------------------------------

    def __init__(
        self,
        nx: int,
        ny: int,
        nz: int,
        dx: float,
        dy: float,
        dz: float,
        dt: float,
        nonlinearity: float = 1.0,
        potential: Optional[np.ndarray] = None,
    ):
        self.nx, self.ny, self.nz = nx, ny, nz
        self.dx, self.dy, self.dz = dx, dy, dz
        self.dt = dt
        self.g = nonlinearity

        # Allocate GPU wavefunction
        self.psi = cp.zeros((nx, ny, nz), dtype=cp.complex128)

        # Potential field
        if potential is None:
            self.V = cp.zeros_like(self.psi)
        else:
            self.V = cp.asarray(potential)

        # k‑space Laplacian
        self.k2 = gpu_laplacian_kspace(nx, ny, nz, dx, dy, dz)

        # Precompute linear evolution operator
        self.exp_linear = cp.exp(-0.5j * self.k2 * dt)

        # Lindblad operators
        self.lindblad_ops: List[GPULindbladOperator] = []

    # --------------------------------------------------------
    # Wavefunction initialization
    # --------------------------------------------------------

    def initialize_gaussian(self, width=5.0, amplitude=1.0):
        """Initialize ψ as a 3D Gaussian on GPU."""
        x = (cp.arange(self.nx) - self.nx / 2) * self.dx
        y = (cp.arange(self.ny) - self.ny / 2) * self.dy
        z = (cp.arange(self.nz) - self.nz / 2) * self.dz
        X, Y, Z = cp.meshgrid(x, y, z, indexing="ij")

        self.psi = amplitude * cp.exp(-(X**2 + Y**2 + Z**2) / (2 * width**2))
        self.psi = gpu_normalize(self.psi)

    # --------------------------------------------------------
    # Add Lindblad operator
    # --------------------------------------------------------

    def add_lindblad(self, operator: Callable[[cp.ndarray], cp.ndarray], rate: float):
        self.lindblad_ops.append(GPULindbladOperator(operator, rate))

    # --------------------------------------------------------
    # Hamiltonian evolution (split‑step)
    # --------------------------------------------------------

    def step_hamiltonian(self):
        """Apply Hamiltonian evolution using split‑step Fourier method."""
        psi = self.psi

        # FFT to k‑space
        psi_k = cp.fft.fftn(psi)

        # Linear evolution
        psi_k *= self.exp_linear

        # Back to real space
        psi = cp.fft.ifftn(psi_k)

        # Nonlinear + potential
        psi *= cp.exp(-1j * (self.V + self.g * cp.abs(psi)**2) * self.dt)

        self.psi = psi

    # --------------------------------------------------------
    # Lindblad evolution
    # --------------------------------------------------------

    def step_lindblad(self):
        """
        Apply Lindblad dissipative evolution directly on ψ.
        """
        psi = self.psi

        for L in self.lindblad_ops:
            rate = L.rate
            Lpsi = L.apply(psi)
            psi -= 0.5 * rate * L.apply(Lpsi)
            psi += cp.sqrt(rate) * Lpsi

        self.psi = psi

    # --------------------------------------------------------
    # Full step
    # --------------------------------------------------------

    def step(self):
        """Perform one full NLSE + Lindblad step."""
        self.step_hamiltonian()
        self.step_lindblad()
        self.psi = gpu_normalize(self.psi)

    # --------------------------------------------------------
    # Run simulation
    # --------------------------------------------------------

    def run(self, steps: int, callback: Optional[Callable] = None):
        """
        Run simulation for a number of steps.
        callback(step, psi) is called each step if provided.
        """
        for step in range(steps):
            self.step()
            if callback:
                callback(step, self.psi)

    # --------------------------------------------------------
    # Diagnostics
    # --------------------------------------------------------

    def total_norm(self) -> float:
        return float(cp.sum(cp.abs(self.psi)**2))

    def energy(self) -> float:
        psi = self.psi
        psi_k = cp.fft.fftn(psi)
        kinetic = 0.5 * cp.sum(self.k2 * cp.abs(psi_k)**2)
        potential = cp.sum(self.V * cp.abs(psi)**2)
        nonlinear = 0.5 * self.g * cp.sum(cp.abs(psi)**4)
        return float(kinetic + potential + nonlinear)

    def spectrum(self) -> cp.ndarray:
        """Return |FFT(ψ)|² spectrum."""
        return cp.abs(cp.fft.fftn(self.psi))**2

    # --------------------------------------------------------
    # Example Lindblad operators
    # --------------------------------------------------------

def gpu_loss_operator(rate: float):
    """Photon loss: L ψ = ψ."""
    return GPULindbladOperator(lambda psi: psi, rate)


def gpu_phase_damping_operator(rate: float):
    """Phase damping: L ψ = i ψ."""
    return GPULindbladOperator(lambda psi: 1j * psi, rate)


# ============================================================
# Standalone test
# ============================================================

if __name__ == "__main__":
    engine = NLSE3D_Lindblad_GPU(
        nx=64, ny=64, nz=64,
        dx=0.2, dy=0.2, dz=0.2,
        dt=0.01
    )

    engine.initialize_gaussian(width=4.0)

    engine.add_lindblad(lambda psi: psi, rate=0.02)
    engine.add_lindblad(lambda psi: 1j * psi, rate=0.01)

    def report(step, psi):
        if step % 10 == 0:
            print(f"Step {step}, Norm={engine.total_norm():.4f}, Energy={engine.energy():.4f}")

    engine.run(steps=100, callback=report)
