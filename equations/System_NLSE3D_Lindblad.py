import numpy as np
import scipy.fft as fft
from typing import List, Callable, Optional


# ============================================================
# Utility functions
# ============================================================

def laplacian_kspace(nx, ny, nz, dx, dy, dz):
    """Return squared k‑vector grid for FFT Laplacian."""
    kx = fft.fftfreq(nx, d=dx) * 2 * np.pi
    ky = fft.fftfreq(ny, d=dy) * 2 * np.pi
    kz = fft.fftfreq(nz, d=dz) * 2 * np.pi
    KX, KY, KZ = np.meshgrid(kx, ky, kz, indexing="ij")
    return KX**2 + KY**2 + KZ**2


def normalize(psi):
    """Normalize wavefunction."""
    norm = np.sqrt(np.sum(np.abs(psi)**2))
    return psi / norm if norm > 0 else psi


# ============================================================
# Lindblad operator container
# ============================================================

class LindbladOperator:
    """
    Represents a single Lindblad operator L acting on the wavefunction.
    """

    def __init__(self, operator: Callable[[np.ndarray], np.ndarray], rate: float):
        self.operator = operator
        self.rate = rate

    def apply(self, psi):
        """Apply L psi."""
        return self.operator(psi)


# ============================================================
# Main NLSE + Lindblad system
# ============================================================

class System_NLSE3D_Lindblad:
    """
    3D NLSE system with Lindblad dissipation.

    Equation:
        i dψ/dt = -½ ∇² ψ + V ψ + g |ψ|² ψ  + Lindblad terms

    Lindblad master equation (density matrix):
        dρ/dt = -i[H,ρ] + Σ_k (L_k ρ L_k† - ½{L_k† L_k, ρ})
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
        lindblad_ops: Optional[List[LindbladOperator]] = None,
    ):
        self.nx, self.ny, self.nz = nx, ny, nz
        self.dx, self.dy, self.dz = dx, dy, dz
        self.dt = dt
        self.g = nonlinearity

        self.psi = np.zeros((nx, ny, nz), dtype=np.complex128)

        self.V = potential if potential is not None else np.zeros_like(self.psi)

        self.lindblad_ops = lindblad_ops if lindblad_ops else []

        self.k2 = laplacian_kspace(nx, ny, nz, dx, dy, dz)

        self.exp_linear = np.exp(-0.5j * self.k2 * dt)

    # --------------------------------------------------------
    # Wavefunction initialization
    # --------------------------------------------------------

    def initialize_gaussian(self, width=5.0, amplitude=1.0):
        """Initialize ψ as a 3D Gaussian."""
        x = (np.arange(self.nx) - self.nx / 2) * self.dx
        y = (np.arange(self.ny) - self.ny / 2) * self.dy
        z = (np.arange(self.nz) - self.nz / 2) * self.dz
        X, Y, Z = np.meshgrid(x, y, z, indexing="ij")
        self.psi = amplitude * np.exp(-(X**2 + Y**2 + Z**2) / (2 * width**2))
        self.psi = normalize(self.psi)

    # --------------------------------------------------------
    # Hamiltonian evolution (split‑step)
    # --------------------------------------------------------

    def step_hamiltonian(self):
        """Apply Hamiltonian evolution using split‑step Fourier."""
        psi = self.psi

        psi_k = fft.fftn(psi)
        psi_k *= self.exp_linear
        psi = fft.ifftn(psi_k)

        psi *= np.exp(-1j * (self.V + self.g * np.abs(psi)**2) * self.dt)

        self.psi = psi

    # --------------------------------------------------------
    # Lindblad evolution (density matrix approximation)
    # --------------------------------------------------------

    def step_lindblad(self):
        """
        Apply Lindblad dissipative evolution.

        We approximate density matrix evolution by acting directly on ψ:
            ψ → ψ - ½ Σ_k γ_k L†L ψ + Σ_k sqrt(γ_k) L ψ
        """
        psi = self.psi.copy()

        for L in self.lindblad_ops:
            rate = L.rate
            Lpsi = L.apply(psi)
            psi -= 0.5 * rate * L.apply(Lpsi)
            psi += np.sqrt(rate) * Lpsi

        self.psi = psi

    # --------------------------------------------------------
    # Full time step
    # --------------------------------------------------------

    def step(self):
        """Perform one full NLSE + Lindblad step."""
        self.step_hamiltonian()
        self.step_lindblad()
        self.psi = normalize(self.psi)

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

    def total_norm(self):
        return np.sum(np.abs(self.psi)**2)

    def energy(self):
        psi = self.psi
        psi_k = fft.fftn(psi)
        kinetic = 0.5 * np.sum(self.k2 * np.abs(psi_k)**2)
        potential = np.sum(self.V * np.abs(psi)**2)
        nonlinear = 0.5 * self.g * np.sum(np.abs(psi)**4)
        return kinetic + potential + nonlinear

    # --------------------------------------------------------
    # Example Lindblad operators
    # --------------------------------------------------------

def make_loss_operator(rate):
    """Photon loss: L ψ = ψ."""
    return LindbladOperator(lambda psi: psi, rate)


def make_phase_damping_operator(rate):
    """Phase damping: L ψ = i ψ."""
    return LindbladOperator(lambda psi: 1j * psi, rate)


# ============================================================
# Example usage
# ============================================================

if __name__ == "__main__":
    nx = ny = nz = 64
    dx = dy = dz = 0.2
    dt = 0.01

    system = System_NLSE3D_Lindblad(
        nx, ny, nz, dx, dy, dz, dt,
        nonlinearity=1.0,
        lindblad_ops=[
            make_loss_operator(0.02),
            make_phase_damping_operator(0.01),
        ]
    )

    system.initialize_gaussian(width=4.0)

    def report(step, psi):
        if step % 10 == 0:
            print(f"Step {step}, Norm={system.total_norm():.4f}, Energy={system.energy():.4f}")

    system.run(steps=200, callback=report)
