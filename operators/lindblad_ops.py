operators/lindblad_ops.py
Lindblad operator library for NLSE‑Lindblad unified pipeline.

This module provides:
- GPU‑accelerated Lindblad operators (CuPy)
- Loss, dephasing, scattering, diffusion, custom operators
- Operator composition utilities
- Diagnostics and operator metadata
import cupy as cp
import numpy as np
from typing import Callable, Dict, Any, List


# ============================================================
# Base Lindblad Operator Class
# ============================================================

class LindbladOp:
    """
    Represents a Lindblad operator L acting on ψ on the GPU.

    Attributes:
        name: operator name
        rate: dissipation rate γ
        kernel: function ψ -> Lψ
    """

    def __init__(self, name: str, rate: float, kernel: Callable[[cp.ndarray], cp.ndarray]):
        self.name = name
        self.rate = rate
        self.kernel = kernel

    def apply(self, psi: cp.ndarray) -> cp.ndarray:
        return self.kernel(psi)

    def info(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "rate": self.rate,
            "kernel": self.kernel.__name__ if hasattr(self.kernel, "__name__") else "lambda"
        }


# ============================================================
# Basic Lindblad Operators
# ============================================================

def loss_operator(rate: float) -> LindbladOp:
    """
    Photon loss: L ψ = ψ
    """
    return LindbladOp(
        name="loss",
        rate=rate,
        kernel=lambda psi: psi
    )


def phase_damping_operator(rate: float) -> LindbladOp:
    """
    Phase damping: L ψ = i ψ
    """
    return LindbladOp(
        name="phase_damping",
        rate=rate,
        kernel=lambda psi: 1j * psi
    )


def amplitude_damping_operator(rate: float) -> LindbladOp:
    """
    Amplitude damping: L ψ = (1 - |ψ|²) ψ
    """
    def kernel(psi):
        return (1 - cp.abs(psi)**2) * psi

    return LindbladOp("amplitude_damping", rate, kernel)


# ============================================================
# Spatially‑Dependent Operators
# ============================================================

def spatial_loss_operator(rate: float, mask: np.ndarray) -> LindbladOp:
    """
    Spatial loss: L ψ = mask * ψ
    mask is a real-valued spatial profile.
    """
    mask_gpu = cp.asarray(mask)

    def kernel(psi):
        return mask_gpu * psi

    return LindbladOp("spatial_loss", rate, kernel)


def gaussian_scatter_operator(rate: float, width: float) -> LindbladOp:
    """
    Gaussian scattering: L ψ = exp(-r² / width²) ψ
    """
    def kernel(psi):
        nx, ny, nz = psi.shape
        x = (cp.arange(nx) - nx/2)
        y = (cp.arange(ny) - ny/2)
        z = (cp.arange(nz) - nz/2)
        X, Y, Z = cp.meshgrid(x, y, z, indexing="ij")
        G = cp.exp(-(X**2 + Y**2 + Z**2) / width**2)
        return G * psi

    return LindbladOp("gaussian_scatter", rate, kernel)


def diffusion_operator(rate: float) -> LindbladOp:
    """
    Diffusion: L ψ = Laplacian(ψ)
    """
    def kernel(psi):
        lap = (
            -6 * psi
            + cp.roll(psi, 1, axis=0)
            + cp.roll(psi, -1, axis=0)
            + cp.roll(psi, 1, axis=1)
            + cp.roll(psi, -1, axis=1)
            + cp.roll(psi, 1, axis=2)
            + cp.roll(psi, -1, axis=2)
        )
        return lap

    return LindbladOp("diffusion", rate, kernel)


# ============================================================
# Custom Operator Factory
# ============================================================

def custom_operator(name: str, rate: float, kernel: Callable[[cp.ndarray], cp.ndarray]) -> LindbladOp:
    """
    Create a custom Lindblad operator.
    """
    return LindbladOp(name, rate, kernel)


# ============================================================
# Operator Composition
# ============================================================

class CompositeLindblad:
    """
    Compose multiple Lindblad operators into one.
    """

    def __init__(self, operators: List[LindbladOp]):
        self.operators = operators

    def apply(self, psi: cp.ndarray) -> cp.ndarray:
        out = cp.zeros_like(psi)
        for op in self.operators:
            out += op.apply(psi)
        return out

    def total_rate(self) -> float:
        return sum(op.rate for op in self.operators)

    def info(self) -> Dict[str, Any]:
        return {
            "operators": [op.info() for op in self.operators],
            "total_rate": self.total_rate()
        }


# ============================================================
# Operator Library
# ============================================================

def operator_library() -> Dict[str, Callable[..., LindbladOp]]:
    """
    Return dictionary of available operators.
    """
    return {
        "loss": loss_operator,
        "phase_damping": phase_damping_operator,
        "amplitude_damping": amplitude_damping_operator,
        "spatial_loss": spatial_loss_operator,
        "gaussian_scatter": gaussian_scatter_operator,
        "diffusion": diffusion_operator,
        "custom": custom_operator
    }


# ============================================================
# Standalone Test
# ============================================================

if __name__ == "__main__":
    print("Testing Lindblad operator library...")

    psi = cp.ones((16, 16, 16), dtype=cp.complex128)

    ops = [
        loss_operator(0.1),
        phase_damping_operator(0.05),
        amplitude_damping_operator(0.02),
        diffusion_operator(0.01)
    ]

    composite = CompositeLindblad(ops)

    out = composite.apply(psi)

    print("Composite operator output norm:", float(cp.sum(cp.abs(out)**2)))
    print("Operator info:", composite.info())
