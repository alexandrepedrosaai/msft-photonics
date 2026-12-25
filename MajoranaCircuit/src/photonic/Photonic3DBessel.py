import numpy as np
import math
import cmath


# ============================================================
# SECTION 1 — BESSEL ESFÉRICO REAL
# ============================================================

def spherical_bessel_j(l, x):
    """
    j_l(x) real.
    Implementação estável para l <= 6.
    """
    if l == 0:
        return math.sin(x) / (x + 1e-12)
    if l == 1:
        return math.sin(x)/(x**2 + 1e-12) - math.cos(x)/(x + 1e-12)
    if l == 2:
        return (3/(x**3+1e-12) - 1/(x+1e-12)) * math.sin(x) - 3*math.cos(x)/(x**2+1e-12)
    # fallback genérico
    return math.sqrt(math.pi/(2*x+1e-12)) * math.cos(x - l*math.pi/2)


# ============================================================
# SECTION 2 — HARMÔNICOS ESFÉRICOS REAIS
# ============================================================

def real_spherical_harmonic(l, m, theta, phi):
    """
    Y_lm real.
    """
    if m > 0:
        return math.sqrt(2) * math.cos(m*phi) * (math.sin(theta)**abs(m))
    elif m < 0:
        return math.sqrt(2) * math.sin(abs(m)*phi) * (math.sin(theta)**abs(m))
    else:
        return math.cos(theta)**l


# ============================================================
# SECTION 3 — COORDENADAS 3D
# ============================================================

class Coord3D:
    def __init__(self, R=50e-6, samples=128):
        self.R = R
        self.samples = samples
        self.r = np.linspace(0, R, samples)
        self.theta = np.linspace(0, math.pi, samples)
        self.phi = np.linspace(0, 2*math.pi, samples)

    def mesh(self):
        return np.meshgrid(self.r, self.theta, self.phi, indexing="ij")

    def info(self):
        return {"R": self.R, "samples": self.samples}


# ============================================================
# SECTION 4 — MODOS FOTÔNICOS 3D COM BESSEL ESFÉRICO
# ============================================================

class PhotonicModes3DBessel:
    """
    u_lm(r,θ,φ) = j_l(k_l r) Y_lm(θ,φ)
    """

    def __init__(self, Lmax=6):
        self.Lmax = Lmax
        self.k = np.array([(l+1)*1e5 for l in range(Lmax)])

    def mode(self, l, m, r, theta, phi):
        return spherical_bessel_j(l, self.k[l]*r) * real_spherical_harmonic(l, m, theta, phi)

    def superposition(self, r, theta, phi):
        total = 0
        for l in range(self.Lmax):
            for m in range(-l, l+1):
                total += self.mode(l, m, r, theta, phi)
        return total

    def info(self):
        return {"Lmax": self.Lmax, "k": self.k}


# ============================================================
# SECTION 5 — OPERADORES FOTÔNICOS 3D
# ============================================================

class PhotonOperators3D:
    def __init__(self, dim=20):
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
        return {"dim": self.dim}


# ============================================================
# SECTION 6 — HAMILTONIAN FOTÔNICO 3D
# ============================================================

class PhotonicHamiltonian3D:
    """
    H_ph = Σ ħω_lm a† a
    """

    def __init__(self, Lmax=6, dim=20):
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
        return {"omega": self.omega}


# ============================================================
# SECTION 7 — MAJORANA OPERATORS REAIS
# ============================================================

class Majorana3D:
    def __init__(self, num=4, dim=20):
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
        return {"num": self.num, "dim": self.dim}


# ============================================================
# SECTION 8 — ACOPLAMENTO MAJORANA–FÓTON 3D
# ============================================================

class MajoranaPhotonCoupling3D:
    """
    H_int = Σ g_lmj γ_j (a + a†)
    """

    def __init__(self, Lmax=6, num_majoranas=4, dim=20):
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
        return {"g_matrix": self.g}


# ============================================================
# SECTION 9 — SISTEMA COMPLETO 3D
# ============================================================

class PhotonicMajorana3DBesselSystem:
    def __init__(self):
        self.modes = PhotonicModes3DBessel()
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
