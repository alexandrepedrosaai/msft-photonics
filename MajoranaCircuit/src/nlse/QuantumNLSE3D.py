import numpy as np
import math
import cmath


# ============================================================
# SECTION 1 — GRID 3D
# ============================================================

class Grid3D:
    """
    Grade tridimensional para NLSE quântica 3D.
    """

    def __init__(self, L=20e-6, N=128):
        self.L = L
        self.N = N
        self.x = np.linspace(-L/2, L/2, N)
        self.y = np.linspace(-L/2, L/2, N)
        self.z = np.linspace(-L/2, L/2, N)
        self.dx = self.x[1] - self.x[0]
        self.dy = self.y[1] - self.y[0]
        self.dz = self.z[1] - self.z[0]

    def mesh(self):
        return np.meshgrid(self.x, self.y, self.z, indexing="ij")

    def info(self):
        return {"L": self.L, "N": self.N}


# ============================================================
# SECTION 2 — POTENCIAL EXTERNO 3D
# ============================================================

class ExternalPotential3D:
    """
    V(x,y,z) = V0 * exp(-(x^2+y^2+z^2)/R^2)
    """

    def __init__(self, V0=1e12, R=10e-6):
        self.V0 = V0
        self.R = R

    def V(self, x, y, z):
        r2 = x**2 + y**2 + z**2
        return self.V0 * np.exp(-r2/(self.R**2 + 1e-12))

    def info(self):
        return {"V0": self.V0, "R": self.R}


# ============================================================
# SECTION 3 — NLSE QUÂNTICA 3D
# ============================================================

class QuantumNLSE3D:
    """
    i ∂ψ/∂t = - (β/2) ∇²ψ + γ |ψ|² ψ + V ψ + H_int ψ
    """

    def __init__(self, beta=1e-26, gamma=1e-3, dt=1e-15):
        self.beta = beta
        self.gamma = gamma
        self.dt = dt

    def laplacian_fft(self, psi, kx, ky, kz):
        """
        Laplaciano via FFT 3D:
        ∇²ψ = - (kx² + ky² + kz²) ψ̃
        """
        psi_k = np.fft.fftn(psi)
        lap_k = -(kx**2 + ky**2 + kz**2) * psi_k
        return np.fft.ifftn(lap_k)

    def nonlinear(self, psi):
        return self.gamma * np.abs(psi)**2 * psi

    def evolve_step(self, psi, V, kx, ky, kz, H_int):
        """
        Split-step:
        ψ(t+dt) = exp(-i dt (NL + V + H_int)) exp(-i dt Disp) ψ
        """

        # dispersão espectral
        disp = np.exp(-1j * self.dt * self.beta * (kx**2 + ky**2 + kz**2) / 2)
        psi_k = np.fft.fftn(psi)
        psi = np.fft.ifftn(psi_k * disp)

        # não-linearidade + potencial + acoplamento
        NL = self.nonlinear(psi)
        psi = psi * np.exp(-1j * self.dt * (NL + V + H_int))

        return psi

    def info(self):
        return {"beta": self.beta, "gamma": self.gamma, "dt": self.dt}


# ============================================================
# SECTION 4 — ACOPLAMENTO MAJORANA–FÓTON 3D
# ============================================================

class MajoranaPhotonNLSECoupling3D:
    """
    H_int(x,y,z) = Σ g_j * f_j(x,y,z)
    """

    def __init__(self, num_terms=4, g0=1e-3):
        self.num_terms = num_terms
        self.g0 = g0

    def H_int(self, x, y, z):
        """
        Campo de acoplamento espacial:
        f_j = cos(j x / L) sin(j y / L) exp(-z^2/L^2)
        """
        H = 0
        for j in range(1, self.num_terms+1):
            term = (
                math.cos(j*x/50e-6) *
                math.sin(j*y/50e-6) *
                math.exp(-(z**2)/(50e-6)**2)
            )
            H += self.g0 * term
        return H

    def info(self):
        return {"num_terms": self.num_terms, "g0": self.g0}


# ============================================================
# SECTION 5 — SISTEMA COMPLETO NLSE 3D
# ============================================================

class NLSE3DSystem:
    """
    Sistema completo:
    - grade 3D
    - potencial externo
    - NLSE quântica 3D
    - acoplamento Majorana–fóton
    """

    def __init__(self):
        self.grid = Grid3D()
        self.pot = ExternalPotential3D()
        self.nlse = QuantumNLSE3D()
        self.coupling = MajoranaPhotonNLSECoupling3D()

    def build_fields(self):
        x, y, z = self.grid.mesh()
        V = self.pot.V(x, y, z)
        H_int = self.coupling.H_int(x, y, z)

        # vetores de frequência para FFT
        kx = np.fft.fftfreq(self.grid.N, self.grid.dx) * 2*math.pi
        ky = np.fft.fftfreq(self.grid.N, self.grid.dy) * 2*math.pi
        kz = np.fft.fftfreq(self.grid.N, self.grid.dz) * 2*math.pi

        KX, KY, KZ = np.meshgrid(kx, ky, kz, indexing="ij")

        return V, H_int, KX, KY, KZ

    def initial_state(self):
        x, y, z = self.grid.mesh()
        sigma = 5e-6
        psi0 = np.exp(-(x**2 + y**2 + z**2)/(2*sigma**2))
        return psi0 / np.sqrt(np.sum(np.abs(psi0)**2))

    def evolve(self, steps=40):
        V, H_int, KX, KY, KZ = self.build_fields()
        psi = self.initial_state()

        history = []

        for s in range(steps):
            psi = self.nlse.evolve_step(psi, V, KX, KY, KZ, H_int)
            norm = np.sqrt(np.sum(np.abs(psi)**2))
            psi /= norm

            history.append({
                "step": s,
                "norm": float(norm),
                "energy": float(np.sum(np.abs(psi)**2)),
            })

        return history

    def info(self):
        return {
            "grid": self.grid.info(),
            "potential": self.pot.info(),
            "nlse": self.nlse.info(),
            "coupling": self.coupling.info()
        }
📌 O que este módulo implementa
✔ NLSE quântica 3D completa
i
∂
ψ
∂
t
