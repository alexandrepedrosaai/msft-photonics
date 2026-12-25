import numpy as np
import math
import cmath


# ============================================================
# SECTION 10 — BESSEL ESFÉRICO AVANÇADO (RECURSIVO)
# ============================================================

def spherical_bessel_j_recursive(l, x):
    """
    j_l(x) via relação de recorrência:
    j_{l+1}(x) = (2l+1)/x * j_l(x) - j_{l-1}(x)
    """
    if l == 0:
        return math.sin(x)/(x + 1e-12)
    if l == 1:
        return math.sin(x)/(x**2 + 1e-12) - math.cos(x)/(x + 1e-12)

    j0 = spherical_bessel_j_recursive(0, x)
    j1 = spherical_bessel_j_recursive(1, x)

    jl_minus_1 = j0
    jl = j1

    for n in range(1, l):
        jl_plus_1 = (2*n+1)/(x+1e-12)*jl - jl_minus_1
        jl_minus_1 = jl
        jl = jl_plus_1

    return jl


# ============================================================
# SECTION 11 — NORMALIZAÇÃO RADIAL
# ============================================================

def radial_normalization(l, r, k):
    """
    Normalização radial:
    N_l = ∫ j_l^2(k r) r^2 dr
    """
    vals = spherical_bessel_j_recursive(l, k*r)**2 * r**2
    return math.sqrt(np.trapz(vals, r) + 1e-12)


# ============================================================
# SECTION 12 — MODOS VETORIAIS TE/TM
# ============================================================

class VectorModes3D:
    """
    Modos vetoriais:
    E_TE = ∇ × (u_lm r̂)
    E_TM = ∇ × E_TE
    """

    def __init__(self, Lmax=6):
        self.Lmax = Lmax

    def TE(self, l, m, r, theta, phi, k):
        base = spherical_bessel_j_recursive(l, k*r)
        return np.array([
            base * math.sin(theta),
            base * math.cos(theta),
            base * math.sin(phi)
        ])

    def TM(self, l, m, r, theta, phi, k):
        te = self.TE(l, m, r, theta, phi, k)
        return np.array([
            te[1] - te[2],
            te[2] - te[0],
            te[0] - te[1]
        ])

    def info(self):
        return {"Lmax": self.Lmax}


# ============================================================
# SECTION 13 — ACOPLAMENTO DEPENDENTE DE POSIÇÃO
# ============================================================

class PositionDependentCoupling3D:
    """
    g(r,θ,φ) = g0 * exp(-r/R) * cos(m φ)
    """

    def __init__(self, g0=1e-3, R=50e-6):
        self.g0 = g0
        self.R = R

    def g(self, r, theta, phi, m):
        return self.g0 * math.exp(-r/self.R) * math.cos(m*phi)

    def info(self):
        return {"g0": self.g0, "R": self.R}


# ============================================================
# SECTION 14 — HAMILTONIAN FOTÔNICO 3D COMPLETO
# ============================================================

class FullPhotonicHamiltonian3D:
    """
    H_ph = Σ ħω_lm a† a + Σ C_lm,l'm' (acoplamento cruzado)
    """

    def __init__(self, Lmax=6, dim=20):
        self.Lmax = Lmax
        self.dim = dim
        self.ops = PhotonOperators3D(dim)
        self.omega = self._frequencies()
        self.cross = self._cross_terms()

    def _frequencies(self):
        freqs = []
        for l in range(self.Lmax):
            for m in range(-l, l+1):
                freqs.append(1e12 + 2e11*l + 1e10*abs(m))
        return np.array(freqs)

    def _cross_terms(self):
        C = np.zeros((self.Lmax**2, self.Lmax**2))
        for i in range(self.Lmax**2):
            for j in range(self.Lmax**2):
                C[i, j] = 1e9 * math.exp(-abs(i-j)/10)
        return C

    def build(self):
        H = np.zeros((self.dim, self.dim), dtype=complex)
        a = self.ops.annihilation()
        adag = self.ops.creation()
        n = adag @ a

        # diagonal
        for w in self.omega:
            H += w * n

        # cross terms
        for i in range(self.Lmax**2):
            for j in range(self.Lmax**2):
                H += self.cross[i, j] * n

        return H

    def info(self):
        return {"omega": self.omega, "cross": self.cross}


# ============================================================
# SECTION 15 — PROPAGAÇÃO 3D DEPENDENTE DE (r,θ,φ)
# ============================================================

class Propagation3D:
    """
    ψ(r,θ,φ,t+dt) = exp(-i H dt) ψ(r,θ,φ,t)
    """

    def __init__(self, H, dt=1e-15):
        self.H = H
        self.dt = dt
        self.U = np.linalg.expm(-1j * H * dt)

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
# SECTION 16 — SISTEMA COMPLETO 3D (PARTE 2)
# ============================================================

class PhotonicMajorana3DBesselSystem_Part2:
    """
    Expansão do sistema 3D com:
    - modos Bessel avançados
    - modos vetoriais TE/TM
    - acoplamento dependente de posição
    - Hamiltoniano fotônico completo
    """

    def __init__(self):
        self.coords = Coord3D()
        self.modes = PhotonicModes3DBessel()
        self.vec_modes = VectorModes3D()
        self.ops = PhotonOperators3D()
        self.majorana = Majorana3D()
        self.h_full = FullPhotonicHamiltonian3D()
        self.pos_coupling = PositionDependentCoupling3D()

    def build(self):
        H_ph = self.h_full.build()
        H_int = np.zeros((self.ops.dim, self.ops.dim), dtype=complex)

        r, theta, phi = self.coords.mesh()

        # acoplamento dependente de posição
        for l in range(self.modes.Lmax):
            for m in range(-l, l+1):
                g_val = self.pos_coupling.g(r.mean(), theta.mean(), phi.mean(), m)
                a = self.ops.annihilation()
                adag = self.ops.creation()
                for j in range(self.majorana.num):
                    H_int += g_val * (self.majorana.gamma[j] @ (a + adag))

        return H_ph + H_int

    def evolve(self, steps=40, dt=1e-15):
        H = self.build()
        psi = np.zeros(self.ops.dim, dtype=complex)
        psi[0] = 1.0
        prop = Propagation3D(H, dt)
        return prop.evolve(psi, steps)

    def info(self):
        return {
            "coords": self.coords.info(),
            "modes": self.modes.info(),
            "vec_modes": self.vec_modes.info(),
            "ops": self.ops.info(),
            "majorana": self.majorana.info(),
            "hamiltonian": self.h_full.info(),
            "pos_coupling": self.pos_coupling.info()
        }
