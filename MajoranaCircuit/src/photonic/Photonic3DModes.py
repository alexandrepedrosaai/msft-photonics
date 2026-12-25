import numpy as np
import math
import cmath


# ============================================================
# SECTION 1 — 3D COORDINATES AND BASIS
# ============================================================

class Coord3D:
    """
    Coordenadas 3D esféricas:
    r ∈ [0,R]
    θ ∈ [0,π]
    φ ∈ [0,2π]
    """

    def __init__(self, R=50e-6, samples=128):
        self.R = R
        self.samples = samples
        self.r = np.linspace(0, R, samples)
        self.theta = np.linspace(0, math.pi, samples)
        self.phi = np.linspace(0, 2*math.pi, samples)

    def mesh(self):
        return np.meshgrid(self.r, self.theta, self.phi, indexing="ij")

    def info(self):
        return {
            "R": self.R,
            "samples": self.samples
        }


# ============================================================
# SECTION 2 — 3D PHOTONIC MODES (SPHERICAL)
# ============================================================

class PhotonicModes3D:
    """
    Modos fotônicos 3D:
    u_lm(r,θ,φ) = R_l(r) Y_lm(θ,φ)
    """

    def __init__(self, Lmax=4):
        self.Lmax = Lmax

    def radial(self, l, r):
        return np.sin((l+1)*math.pi*r) / (r + 1e-12)

    def spherical_harmonic(self, l, m, theta, phi):
        return np.real(cmath.exp(1j*m*phi) * (np.cos(theta)**abs(m)))

    def mode(self, l, m, r, theta, phi):
        return self.radial(l, r) * self.spherical_harmonic(l, m, theta, phi)

    def superposition(self, r, theta, phi):
        total = 0
        for l in range(self.Lmax):
            for m in range(-l, l+1):
                total += self.mode(l, m, r, theta, phi)
        return total

    def info(self):
        return {
            "Lmax": self.Lmax
        }


# ============================================================
# SECTION 3 — 3D PHOTON OPERATORS
# ============================================================

class PhotonOperators3D:
    """
    Operadores de criação/aniquilação para modos 3D.
    """

    def __init__(self, dim=16):
        self.dim = dim

    def creation(self):
        M = np.zeros((self.dim, self.dim), dtype=complex)
        for i in range(self.dim-1):
            M[i+1, i] = math.sqrt(i+1)
        return M

    def annihilation(self):
        M = np.zeros((self.dim, self.dim), dtype=complex)
        for i in range(self.dim-1):
            M[i, i+1] = math.sqrt(i+1)
        return M

    def number(self):
        a = self.annihilation()
        adag = self.creation()
        return adag @ a

    def info(self):
        return {
            "dim": self.dim
        }


# ============================================================
# SECTION 4 — 3D PHOTONIC HAMILTONIAN
# ============================================================

class PhotonicHamiltonian3D:
    """
    H_ph = Σ ħω_lm a†_lm a_lm
    """

    def __init__(self, Lmax=4, dim=16):
        self.Lmax = Lmax
        self.dim = dim
        self.ops = PhotonOperators3D(dim)
        self.omega = self._frequencies()

    def _frequencies(self):
        freqs = []
        for l in range(self.Lmax):
            for m in range(-l, l+1):
                freqs.append(1e12 + 2e11*l + 1e10*abs(m))
        return np.array(freqs)

    def build(self):
        H = np.zeros((self.dim, self.dim), dtype=complex)
        a = self.ops.annihilation()
        adag = self.ops.creation()
        n = adag @ a

        for w in self.omega:
            H += w * n

        return H

    def info(self):
        return {
            "omega": self.omega
        }


# ============================================================
# SECTION 5 — MAJORANA OPERATORS (REAL)
# ============================================================

class Majorana3D:
    """
    Operadores γ_j reais para acoplamento 3D.
    """

    def __init__(self, num=4, dim=16):
        self.num = num
        self.dim = dim
        self.gamma = [self._make_gamma(j) for j in range(num)]

    def _make_gamma(self, j):
        M = np.zeros((self.dim, self.dim))
        for i in range(self.dim):
            k = (i + j + 1) % self.dim
            M[i, k] = 1
            M[k, i] = -1
        return M

    def info(self):
        return {
            "num": self.num,
            "dim": self.dim
        }


# ============================================================
# SECTION 6 — MAJORANA–PHOTON 3D COUPLING
# ============================================================

class MajoranaPhotonCoupling3D:
    """
    H_int = Σ g_lmj γ_j (a_lm + a†_lm)
    """

    def __init__(self, Lmax=4, num_majoranas=4, dim=16):
        self.Lmax = Lmax
        self.num_majoranas = num_majoranas
        self.dim = dim
        self.g = np.random.rand(Lmax**2, num_majoranas)

    def build(self, gamma_list, ops):
        H = np.zeros((self.dim, self.dim), dtype=complex)
        a = ops.annihilation()
        adag = ops.creation()

        for idx in range(self.Lmax**2):
            for j in range(self.num_majoranas):
                H += self.g[idx, j] * (gamma_list[j] @ (a + adag))

        return H

    def info(self):
        return {
            "g_matrix": self.g
        }


# ============================================================
# SECTION 7 — FULL 3D SYSTEM
# ============================================================

class PhotonicMajorana3DSystem:
    """
    Sistema completo 3D:
    H_total = H_ph + H_int
    """

    def __init__(self):
        self.modes = PhotonicModes3D()
        self.ops = PhotonOperators3D()
        self.majorana = Majorana3D()
        self.h_ph = PhotonicHamiltonian3D()
        self.coupling = MajoranaPhotonCoupling3D()

    def build(self):
        H_ph = self.h_ph.build()
        H_int = self.coupling.build(self.majorana.gamma, self.ops)
        return H_ph + H_int

    def evolve(self, steps=40, dt=1e-15):
        H = self.build()
        psi = np.zeros(self.ops.dim, dtype=complex)
        psi[0] = 1.0

        U = np.linalg.expm(-1j * H * dt)
        history = []

        for s in range(steps):
            psi = U @ psi
            history.append({
                "step": s,
                "norm": float(np.linalg.norm(psi)),
                "state": psi.copy()
            })

        return history

    def info(self):
        return {
            "modes": self.modes.info(),
            "ops": self.ops.info(),
            "majorana": self.majorana.info(),
            "hamiltonian": self.h_ph.info(),
            "coupling": self.coupling.info()
        }
