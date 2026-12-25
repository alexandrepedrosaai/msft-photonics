import numpy as np
import math
import cmath


# ============================================================
# SECTION 1 — GRID 3D
# ============================================================

class Grid3D:
    def __init__(self, L=20e-6, N=96):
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

    def kmesh(self):
        kx = np.fft.fftfreq(self.N, self.dx) * 2*math.pi
        ky = np.fft.fftfreq(self.N, self.dy) * 2*math.pi
        kz = np.fft.fftfreq(self.N, self.dz) * 2*math.pi
        return np.meshgrid(kx, ky, kz, indexing="ij")


# ============================================================
# SECTION 2 — MAJORANA FIELD
# ============================================================

class MajoranaField3D:
    """
    Campo Majorana:
        M(x,y,z,t) = Σ c_j(t) exp(-r² / α_j)
    """

    def __init__(self, num=4):
        self.num = num
        self.c = np.random.randn(num) + 1j*np.random.randn(num)
        self.c /= np.linalg.norm(self.c)

    def update(self, dt):
        omega = np.linspace(1e12, 1e12 + self.num*1e11, self.num)
        self.c *= np.exp(1j * omega * dt)
        self.c /= np.linalg.norm(self.c)

    def field(self, x, y, z):
        r = np.sqrt(x**2 + y**2 + z**2)
        f = 0
        for j in range(self.num):
            f += self.c[j] * np.exp(-(r**2)/(1e-10*(j+1)))
        return np.real(f)


# ============================================================
# SECTION 3 — LINDBLAD OPERATORS 3D
# ============================================================

class Lindblad3D:
    """
    Operadores espaciais:
        L_j(x,y,z) = α_j exp(-(x²+y²+z²)/R_j²)
    """

    def __init__(self, num=3, alpha=1e6):
        self.num = num
        self.alpha = alpha
        self.R = np.linspace(5e-6, 15e-6, num)

    def operators(self, x, y, z):
        ops = []
        r2 = x**2 + y**2 + z**2
        for j in range(self.num):
            Lj = self.alpha * np.exp(-r2/(self.R[j]**2))
            ops.append(Lj)
        return ops


# ============================================================
# SECTION 4 — EXTERNAL POTENTIAL
# ============================================================

class ExternalPotential3D:
    def __init__(self, V0=1e12, R=10e-6):
        self.V0 = V0
        self.R = R

    def V(self, x, y, z):
        r2 = x**2 + y**2 + z**2
        return self.V0 * np.exp(-r2/(self.R**2 + 1e-12))


# ============================================================
# SECTION 5 — NLSE + LINDBLAD + MAJORANA
# ============================================================

class NLSE_LindbladMajorana3D:
    """
    i ∂ψ/∂t = -β/2 ∇²ψ + γ|ψ|²ψ + Vψ + Mψ
              + Σ_j (L_j ψ ξ_j - 1/2 L_j² ψ)
    """

    def __init__(self, beta=1e-26, gamma=1e-3, dt=1e-15, sigma=1e-3):
        self.beta = beta
        self.gamma = gamma
        self.dt = dt
        self.sigma = sigma

    def evolve_step(self, psi, V, M, KX, KY, KZ, L_ops):
        dt = self.dt

        # ----------------------------------------------------
        # 1) Dispersão espectral (split-step FFT)
        # ----------------------------------------------------
        disp = np.exp(-1j * dt * self.beta * (KX**2 + KY**2 + KZ**2) / 2)
        psi_k = np.fft.fftn(psi)
        psi = np.fft.ifftn(psi_k * disp)

        # ----------------------------------------------------
        # 2) Não-linearidade + potencial + Majorana
        # ----------------------------------------------------
        NL = self.gamma * np.abs(psi)**2 * psi
        psi = psi * np.exp(-1j * dt * (NL + V + M))

        # ----------------------------------------------------
        # 3) Dissipação Lindblad 3D
        # ----------------------------------------------------
        for Lj in L_ops:
            noise = self.sigma * np.sqrt(dt) * np.random.randn(*psi.shape)
            psi += Lj * psi * noise - 0.5 * (Lj**2) * psi * dt

        return psi


# ============================================================
# SECTION 6 — FULL SYSTEM
# ============================================================

class NLSE_LindbladMajorana_System3D:
    def __init__(self):
        self.grid = Grid3D()
        self.pot = ExternalPotential3D()
        self.majorana = MajoranaField3D()
        self.lindblad = Lindblad3D()
        self.nlse = NLSE_LindbladMajorana3D()

    def initial_state(self):
        x, y, z = self.grid.mesh()
        sigma = 5e-6
        psi0 = np.exp(-(x**2 + y**2 + z**2)/(2*sigma**2))
        return psi0 / np.sqrt(np.sum(np.abs(psi0)**2))

    def evolve(self, steps=40):
        x, y, z = self.grid.mesh()
        KX, KY, KZ = self.grid.kmesh()

        psi = self.initial_state()
        history = []

        for s in range(steps):
            # atualizar Majorana
            self.majorana.update(self.nlse.dt)
            M = self.majorana.field(x, y, z)

            # potencial
            V = self.pot.V(x, y, z)

            # operadores Lindblad
            L_ops = self.lindblad.operators(x, y, z)

            # evolução NLSE + Lindblad + Majorana
            psi = self.nlse.evolve_step(psi, V, M, KX, KY, KZ, L_ops)

            # normalização quântica
            norm = np.sqrt(np.sum(np.abs(psi)**2))
            psi /= norm

            history.append({
                "step": s,
                "norm": float(norm),
                "majorana_coeffs": self.majorana.c.copy(),
                "energy": float(np.sum(np.abs(psi)**2)),
            })

        return history

    def info(self):
        return {
            "grid": {"L": self.grid.L, "N": self.grid.N},
            "potential": {"V0": self.pot.V0, "R": self.pot.R},
            "nlse": {"beta": self.nlse.beta, "gamma": self.nlse.gamma, "dt": self.nlse.dt},
            "lindblad": {"num": self.lindblad.num, "alpha": self.lindblad.alpha},
            "majorana": {"num": self.majorana.num}
        }
