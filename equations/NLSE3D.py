import numpy as np

class NLSE3D:
    """
    Equação de Schrödinger Não Linear 3D:
        i ∂ψ/∂t = - (1/2m) ∇² ψ + V ψ + g |ψ|² ψ + termos extras

    Recursos:
      - cinética via FFT
      - potenciais arbitrários
      - não linearidade cúbica e saturada
      - acoplamento gauge U(1)
      - dissipadores Lindblad opcionais
      - evolução temporal explícita e semi-implícita
      - suporte para campos escalares, spinors e Majorana
    """

    def __init__(self, grid, fft, mass=1.0):
        self.grid = grid
        self.fft = fft
        self.mass = mass

        # potencial externo
        self.V = np.zeros(grid.shape())

        # parâmetros de não linearidade
        self.g = 0.0
        self.g_sat = 0.0

        # dissipadores opcionais
        self.dissipator_spatial = None
        self.dissipator_nonmarkov = None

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

    def set_dissipator_spatial(self, dissip):
        self.dissipator_spatial = dissip

    def set_dissipator_nonmarkov(self, dissip):
        self.dissipator_nonmarkov = dissip

    # ------------------------------------------------------------
    # Operadores
    # ------------------------------------------------------------

    def kinetic(self, psi):
        """
        Operador cinético:
            T ψ = - (1/2m) ∇² ψ
        """
        lap = self.fft.laplacian(psi)
        return -0.5 / self.mass * lap

    def nonlinear(self, psi):
        """
        Não linearidade:
            g |ψ|² ψ + g_sat |ψ|² / (1 + |ψ|²) ψ
        """
        dens = np.abs(psi)**2
        nl = self.g * dens * psi
        if self.g_sat != 0:
            nl += self.g_sat * dens / (1 + dens) * psi
        return nl

    def gauge_term(self, psi):
        """
        Acoplamento gauge U(1):
            A · ∇ψ + A0 ψ
        """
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
    # Dissipação
    # ------------------------------------------------------------

    def apply_dissipation(self, psi):
        out = psi.copy()

        if self.dissipator_spatial is not None:
            out = self.dissipator_spatial.apply_scalar(out)

        if self.dissipator_nonmarkov is not None:
            out = self.dissipator_nonmarkov.apply_scalar(out)

        return out

    # ------------------------------------------------------------
    # Evolução temporal explícita
    # ------------------------------------------------------------

    def step_explicit(self, psi, dt):
        """
        Passo explícito:
            ψ(t+dt) = ψ + dt * (-i H ψ)
        """
        Hpsi = self.H(psi)
        psi_new = psi + dt * (-1j * Hpsi)
        psi_new = self.apply_dissipation(psi_new)
        return psi_new

    # ------------------------------------------------------------
    # Evolução semi-implícita (split-step)
    # ------------------------------------------------------------

    def step_split(self, psi, dt):
        """
        Split-step FFT:
            ψ -> exp(-i T dt/2) ψ
            ψ -> exp(-i (V + NL) dt) ψ
            ψ -> exp(-i T dt/2) ψ
        """

        # cinética no espaço de Fourier
        psi_k = self.fft.fft(psi)
        kinetic_phase = np.exp(-1j * 0.5 * dt * self.fft.K2 / self.mass)
        psi_k *= kinetic_phase
        psi = self.fft.ifft(psi_k)

        # potencial + não linearidade
        phase = np.exp(-1j * dt * (self.V + self.g * np.abs(psi)**2))
        psi *= phase

        # segunda metade da cinética
        psi_k = self.fft.fft(psi)
        psi_k *= kinetic_phase
        psi = self.fft.ifft(psi_k)

        psi = self.apply_dissipation(psi)
        return psi

    # ------------------------------------------------------------
    # Evolução para spinors (2 componentes)
    # ------------------------------------------------------------

    def step_spin(self, psi, dt):
        out = psi.copy()
        for i in range(2):
            out[i] = self.step_split(psi[i], dt)
        return out

    # ------------------------------------------------------------
    # Evolução para Majorana (4 componentes)
    # ------------------------------------------------------------

    def step_majorana(self, psi, dt):
        out = psi.copy()
        for i in range(4):
            out[i] = self.step_split(psi[i], dt)
        return out

    # ------------------------------------------------------------
    # Evolução completa
    # ------------------------------------------------------------

    def evolve(self, psi, dt, steps, callback=None):
        """
        Evolução temporal:
            psi(t) por vários passos.
        """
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
            "type": "NLSE3D",
            "grid": self.grid.shape(),
            "mass": self.mass,
            "nonlinearity": (self.g, self.g_sat)
        }
