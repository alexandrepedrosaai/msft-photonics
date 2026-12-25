import numpy as np

class NLSE3D_Lindblad:
    """
    NLSE 3D com dissipadores Lindblad:
        i ∂ψ/∂t = H ψ + dissipadores

    Recursos:
      - cinética via FFT
      - potenciais arbitrários
      - não linearidade cúbica e saturada
      - acoplamento gauge U(1)
      - dissipadores Lindblad:
            * espaciais
            * não-Markovianos
            * spin
            * vetoriais
            * gauge
      - evolução temporal split-step
      - suporte para campos escalares, spinors e Majorana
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
        self.L_vector = None
        self.L_gauge = None

        # gauge opcional
        self.gauge = None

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
                        vector=None,
                        gauge=None):
        self.L_spatial = spatial
        self.L_nonmarkov = nonmarkov
        self.L_spin = spin
        self.L_vector = vector
        self.L_gauge = gauge

    # ------------------------------------------------------------
    # Operadores
    # ------------------------------------------------------------

    def kinetic(self, psi):
        lap = self.fft.laplacian(psi)
        return -0.5 / self.mass * lap

    def nonlinear(self, psi):
        dens = np.abs(psi)**2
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
            + self.V * psi
            + self.nonlinear(psi)
            + self.gauge_term(psi)
        )

    # ------------------------------------------------------------
    # Dissipação Lindblad
    # ------------------------------------------------------------

    def apply_lindblad_scalar(self, psi):
        out = psi.copy()

        if self.L_spatial is not None:
            out = self.L_spatial.apply_scalar(out)

        if self.L_nonmarkov is not None:
            out = self.L_nonmarkov.apply_scalar(out)

        if self.L_gauge is not None and self.gauge is not None:
            Ax, Ay, Az, A0 = self.L_gauge.apply_gauge(self.gauge)
            out += Ax + Ay + Az + A0

        return out

    def apply_lindblad_spin(self, psi):
        if self.L_spin is None:
            return psi
        return self.L_spin.apply(psi)

    def apply_lindblad_majorana(self, psi):
        out = psi.copy()
        for i in range(4):
            out[i] = self.apply_lindblad_scalar(out[i])
        return out

    # ------------------------------------------------------------
    # Evolução split-step
    # ------------------------------------------------------------

    def step_split_scalar(self, psi, dt):
        # cinética
        psi_k = self.fft.fft(psi)
        kinetic_phase = np.exp(-1j * 0.5 * dt * self.fft.K2 / self.mass)
        psi_k *= kinetic_phase
        psi = self.fft.ifft(psi_k)

        # potencial + NL
        phase = np.exp(-1j * dt * (self.V + self.g * np.abs(psi)**2))
        psi *= phase

        # segunda metade da cinética
        psi_k = self.fft.fft(psi)
        psi_k *= kinetic_phase
        psi = self.fft.ifft(psi_k)

        # dissipação Lindblad
        psi = self.apply_lindblad_scalar(psi)
        return psi

    def step_split_spin(self, psi, dt):
        out = psi.copy()
        for i in range(2):
            out[i] = self.step_split_scalar(psi[i], dt)
        out = self.apply_lindblad_spin(out)
        return out

    def step_split_majorana(self, psi, dt):
        out = psi.copy()
        for i in range(4):
            out[i] = self.step_split_scalar(psi[i], dt)
        out = self.apply_lindblad_majorana(out)
        return out

    # ------------------------------------------------------------
    # Evolução completa
    # ------------------------------------------------------------

    def evolve(self, psi, dt, steps, callback=None):
        for n in range(steps):
            psi = self.step_split_scalar(psi, dt)
            if callback is not None:
                callback(n, psi)
        return psi

    # ------------------------------------------------------------
    # Info
    # ------------------------------------------------------------

    def info(self):
        return {
            "type": "NLSE3D_Lindblad",
            "grid": self.grid.shape(),
            "mass": self.mass,
            "nonlinearity": (self.g, self.g_sat),
            "dissipators": {
                "spatial": self.L_spatial is not None,
                "nonmarkov": self.L_nonmarkov is not None,
                "spin": self.L_spin is not None,
                "vector": self.L_vector is not None,
                "gauge": self.L_gauge is not None
            }
        }
