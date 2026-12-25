import numpy as np

class NLSE3D_Dirac:
    """
    Equação de Dirac 3D com não linearidade NLSE:
        i ∂Ψ/∂t = (α · p + β m + V + NL) Ψ + dissipadores

    Recursos:
      - spinor 4 componentes
      - cinética relativística via FFT
      - matrizes de Dirac (α, β)
      - potencial externo
      - não linearidade tipo NLSE
      - acoplamento gauge U(1)
      - dissipadores Lindblad (spin, Majorana, não-Markov, espaciais)
      - evolução split-step relativística
    """

    def __init__(self, grid, fft, mass=1.0):
        self.grid = grid
        self.fft = fft
        self.mass = mass

        # potencial externo
        self.V = np.zeros(grid.shape())

        # não linearidade
        self.g = 0.0
        self.g_sat = 0.0

        # dissipadores
        self.L_spatial = None
        self.L_nonmarkov = None
        self.L_spin = None
        self.L_majorana = None

        # gauge opcional
        self.gauge = None

        # matrizes de Dirac
        self.alpha = self._alpha_matrices()
        self.beta = self._beta_matrix()

    # ------------------------------------------------------------
    # Matrizes de Dirac
    # ------------------------------------------------------------

    def _alpha_matrices(self):
        I = np.eye(2)
        sx = np.array([[0,1],[1,0]])
        sy = np.array([[0,-1j],[1j,0]])
        sz = np.array([[1,0],[0,-1]])

        alpha_x = np.block([[np.zeros((2,2)), sx],
                            [sx, np.zeros((2,2))]])

        alpha_y = np.block([[np.zeros((2,2)), sy],
                            [sy, np.zeros((2,2))]])

        alpha_z = np.block([[np.zeros((2,2)), sz],
                            [sz, np.zeros((2,2))]])

        return (alpha_x, alpha_y, alpha_z)

    def _beta_matrix(self):
        return np.block([[np.eye(2), np.zeros((2,2))],
                         [np.zeros((2,2)), -np.eye(2)]])

    # ------------------------------------------------------------
    # Configuração
    # ------------------------------------------------------------

    def set_potential(self, V):
        self.V = V

    def set_nonlinearity(self, g, g_sat=0.0):
        self.g = g
        self.g_sat = g_sat

    def set_gauge(self, gauge):
        self.gauge = gauge

    def set_dissipators(self,
                        spatial=None,
                        nonmarkov=None,
                        spin=None,
                        majorana=None):
        self.L_spatial = spatial
        self.L_nonmarkov = nonmarkov
        self.L_spin = spin
        self.L_majorana = majorana

    # ------------------------------------------------------------
    # Operadores
    # ------------------------------------------------------------

    def kinetic(self, psi):
        """
        α · p ψ  via FFT:
            p = -i ∇
        """
        dx, dy, dz = self.fft.gradient(psi)
        px = -1j * dx
        py = -1j * dy
        pz = -1j * dz

        ax, ay, az = self.alpha
        return ax @ px + ay @ py + az @ pz

    def mass_term(self, psi):
        return self.mass * (self.beta @ psi)

    def nonlinear(self, psi):
        dens = np.sum(np.abs(psi)**2, axis=0)
        nl = self.g * dens * psi
        if self.g_sat != 0:
            nl += self.g_sat * dens / (1 + dens) * psi
        return nl

    def gauge_term(self, psi):
        if self.gauge is None:
            return 0

        Ax, Ay, Az = self.gauge.Ax, self.gauge.Ay, self.gauge.Az
        A0 = self.gauge.A0

        dx, dy, dz = self.fft.gradient(psi)
        return Ax*dx + Ay*dy + Az*dz + A0*psi

    # ------------------------------------------------------------
    # Hamiltoniano completo
    # ------------------------------------------------------------

    def H(self, psi):
        return (
            self.kinetic(psi)
            + self.mass_term(psi)
            + self.V * psi
            + self.nonlinear(psi)
            + self.gauge_term(psi)
        )

    # ------------------------------------------------------------
    # Dissipação Lindblad
    # ------------------------------------------------------------

    def apply_lindblad(self, psi):
        out = psi.copy()

        if self.L_spatial is not None:
            for i in range(4):
                out[i] = self.L_spatial.apply_scalar(out[i])

        if self.L_nonmarkov is not None:
            for i in range(4):
                out[i] = self.L_nonmarkov.apply_scalar(out[i])

        if self.L_spin is not None:
            out = self.L_spin.apply(out)

        if self.L_majorana is not None:
            out = self.L_majorana.apply_majorana(out)

        return out

    # ------------------------------------------------------------
    # Evolução split-step relativística
    # ------------------------------------------------------------

    def step_split(self, psi, dt):
        # cinética relativística via FFT
        psi_k = self.fft.fft(psi)
        phase = np.exp(-1j * dt * np.sqrt(self.fft.K2 + self.mass**2))
        psi_k *= phase
        psi = self.fft.ifft(psi_k)

        # potencial + NL
        psi += -1j * dt * (self.V * psi + self.nonlinear(psi))

        # dissipação
        psi = self.apply_lindblad(psi)
        return psi

    # ------------------------------------------------------------
    # Evolução completa
    # ------------------------------------------------------------

    def evolve(self, psi, dt, steps, callback=None):
        for n in range(steps):
            psi = self.step_split(psi, dt)
            if callback is not None:
                callback(n, psi)
        return psi

    # ------------------------------------------------------------
    # Info
    # ------------------------------------------------------------

    def info(self):
        return {
            "type": "NLSE3D_Dirac",
            "grid": self.grid.shape(),
            "mass": self.mass,
            "nonlinearity": (self.g, self.g_sat)
        }
