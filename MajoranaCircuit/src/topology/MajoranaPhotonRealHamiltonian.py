import numpy as np
import math
import cmath


# ============================================================
# SECTION 1 — REAL MAJORANA OPERATORS (γ_j)
# ============================================================

class MajoranaOperator:
    """
    Representação matricial real dos operadores de Majorana.
    Cada γ_j é uma matriz real antissimétrica.
    """

    def __init__(self, index, dim=8):
        self.index = index
        self.dim = dim
        self.matrix = self._generate_matrix()

    def _generate_matrix(self):
        M = np.zeros((self.dim, self.dim))
        for i in range(self.dim):
            j = (i + self.index + 1) % self.dim
            M[i, j] = 1
            M[j, i] = -1
        return M

    def __repr__(self):
        return f"γ{self.index}"


# ============================================================
# SECTION 2 — REAL TOPOLOGICAL HAMILTONIAN
# ============================================================

class RealMajoranaHamiltonian:
    """
    H_Maj = i Σ A_jk γ_j γ_k
    com A_jk real.
    """

    def __init__(self, num_majoranas=4, dim=8):
        self.num = num_majoranas
        self.dim = dim
        self.gamma = [MajoranaOperator(i, dim).matrix for i in range(num_majoranas)]
        self.A = np.random.rand(num_majoranas, num_majoranas)

    def build(self):
        H = np.zeros((self.dim, self.dim), dtype=complex)
        for j in range(self.num):
            for k in range(j+1, self.num):
                H += 1j * self.A[j, k] * (self.gamma[j] @ self.gamma[k])
        return H

    def info(self):
        return {
            "A_matrix": self.A,
            "gamma_shapes": [g.shape for g in self.gamma]
        }


# ============================================================
# SECTION 3 — PHOTON MODES (REAL HAMILTONIAN)
# ============================================================

class PhotonModes:
    """
    Modos fotônicos quantizados:
    H_ph = Σ ħω_m a†_m a_m
    """

    def __init__(self, num_modes=4):
        self.num_modes = num_modes
        self.omega = np.linspace(1e12, 5e12, num_modes)

    def creation(self, m, dim=8):
        M = np.zeros((dim, dim), dtype=complex)
        for i in range(dim-1):
            M[i+1, i] = math.sqrt(i+1)
        return M

    def annihilation(self, m, dim=8):
        M = np.zeros((dim, dim), dtype=complex)
        for i in range(dim-1):
            M[i, i+1] = math.sqrt(i+1)
        return M

    def hamiltonian(self, dim=8):
        H = np.zeros((dim, dim), dtype=complex)
        for m in range(self.num_modes):
            a = self.annihilation(m, dim)
            adag = self.creation(m, dim)
            H += self.omega[m] * (adag @ a)
        return H

    def info(self):
        return {
            "omega": self.omega
        }


# ============================================================
# SECTION 4 — REAL MAJORANA–PHOTON COUPLING
# ============================================================

class MajoranaPhotonCoupling:
    """
    H_int = Σ g_mj γ_j (a_m + a†_m)
    com g_mj real.
    """

    def __init__(self, num_modes=4, num_majoranas=4, dim=8):
        self.num_modes = num_modes
        self.num_majoranas = num_majoranas
        self.dim = dim
        self.g = np.random.rand(num_modes, num_majoranas)

    def build(self, gamma_list, photon_modes):
        H = np.zeros((self.dim, self.dim), dtype=complex)
        for m in range(self.num_modes):
            a = photon_modes.annihilation(m, self.dim)
            adag = photon_modes.creation(m, self.dim)
            for j in range(self.num_majoranas):
                H += self.g[m, j] * (gamma_list[j] @ (a + adag))
        return H

    def info(self):
        return {
            "g_matrix": self.g
        }


# ============================================================
# SECTION 5 — FULL REAL HAMILTONIAN
# ============================================================

class FullRealHamiltonian:
    """
    H_total = H_Maj + H_ph + H_int
    """

    def __init__(self, dim=8):
        self.dim = dim
        self.majorana = RealMajoranaHamiltonian(dim=dim)
        self.photons = PhotonModes()
        self.coupling = MajoranaPhotonCoupling(dim=dim)

    def build(self):
        H_M = self.majorana.build()
        H_P = self.photons.hamiltonian(self.dim)
        H_I = self.coupling.build(self.majorana.gamma, self.photons)
        return H_M + H_P + H_I

    def info(self):
        return {
            "majorana": self.majorana.info(),
            "photons": self.photons.info(),
            "coupling": self.coupling.info()
        }


# ============================================================
# SECTION 6 — TIME EVOLUTION
# ============================================================

class TimeEvolution:
    """
    Evolução temporal:
    ψ(t+dt) = exp(-iH dt) ψ(t)
    """

    def __init__(self, H, dt=1e-15):
        self.H = H
        self.dt = dt
        self.U = self._unitary()

    def _unitary(self):
        return np.linalg.expm(-1j * self.H * self.dt)

    def evolve(self, psi, steps=50):
        history = []
        state = psi.copy()

        for s in range(steps):
            state = self.U @ state
            history.append({
                "step": s,
                "norm": float(np.linalg.norm(state)),
                "state": state.copy()
            })

        return history


# ============================================================
# SECTION 7 — SYSTEM WRAPPER
# ============================================================

class MajoranaPhotonSystem:
    """
    Sistema completo com Hamiltoniano real e evolução temporal.
    """

    def __init__(self):
        self.full = FullRealHamiltonian()
        self.H = self.full.build()

    def run(self, steps=50):
        psi0 = np.zeros(self.full.dim, dtype=complex)
        psi0[0] = 1.0

        evolution = TimeEvolution(self.H)
        return evolution.evolve(psi0, steps)

    def info(self):
        return self.full.info()
