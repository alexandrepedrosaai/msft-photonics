import numpy as np

class GaugeFieldU1:
    """
    Campo gauge U(1) em 3D:
      - potenciais Ax, Ay, Az, A0
      - operadores covariantes
      - dinâmica Maxwell espectral
      - modos TE/TM
      - gauge fixing (Lorenz, Coulomb)
      - dissipação Lindblad
      - acoplamento com campos de matéria

    Compatível com:
      Grid3D, FFT3D, GaugeU1Operators,
      VectorOperators3D, LindbladOperators.
    """

    def __init__(self, grid, fft, gauge_ops,
                 vector_ops=None, lindblad_ops=None):

        self.grid = grid
        self.fft = fft
        self.gauge = gauge_ops
        self.vector = vector_ops
        self.lindblad = lindblad_ops

        # potenciais gauge
        self.Ax = np.zeros(grid.shape(), dtype=complex)
        self.Ay = np.zeros(grid.shape(), dtype=complex)
        self.Az = np.zeros(grid.shape(), dtype=complex)
        self.A0 = np.zeros(grid.shape(), dtype=complex)

    # ------------------------------------------------------------
    # Inicialização
    # ------------------------------------------------------------

    def initialize_zero(self):
        self.Ax[:] = 0
        self.Ay[:] = 0
        self.Az[:] = 0
        self.A0[:] = 0

    def initialize_gaussian(self, sigma=5e-6):
        g = self.grid.gaussian(sigma)
        self.Ax = g
        self.Ay = g
        self.Az = g
        self.A0 = g

    # ------------------------------------------------------------
    # Campos elétrico e magnético
    # ------------------------------------------------------------

    def electric_field(self):
        """
        E = -∇A0 - ∂t A
        (aqui ∂t A não é incluído; usado para dinâmica Maxwell)
        """
        dA0x, dA0y, dA0z = self.fft.gradient(self.A0)
        Ex = -dA0x
        Ey = -dA0y
        Ez = -dA0z
        return Ex, Ey, Ez

    def magnetic_field(self):
        """
        B = ∇ × A
        """
        Bx, By, Bz = self.fft.curl(self.Ax, self.Ay, self.Az)
        return Bx, By, Bz

    # ------------------------------------------------------------
    # Operadores covariantes
    # ------------------------------------------------------------

    def covariant_gradient(self, psi):
        dx, dy, dz = self.gauge.covariant_gradient(
            psi, self.Ax, self.Ay, self.Az
        )
        return dx, dy, dz

    def covariant_laplacian(self, psi):
        return self.gauge.covariant_laplacian(
            psi, self.Ax, self.Ay, self.Az
        )

    # ------------------------------------------------------------
    # Dinâmica Maxwell espectral
    # ------------------------------------------------------------

    def evolve_maxwell(self, dt):
        """
        Equações de Maxwell em gauge U(1):
            ∂t A = -E
            ∂t E = ∇ × B - J
        Aqui implementamos:
            ∂t A = -E
        """
        Ex, Ey, Ez = self.electric_field()

        self.Ax += -dt * Ex
        self.Ay += -dt * Ey
        self.Az += -dt * Ez

    # ------------------------------------------------------------
    # Gauge fixing
    # ------------------------------------------------------------

    def gauge_fix_lorenz(self):
        """
        Impõe gauge de Lorenz:
            ∂μ A^μ = 0
        """
        divA = self.fft.divergence(self.Ax, self.Ay, self.Az)
        self.A0 = divA.real

    def gauge_fix_coulomb(self):
        """
        Impõe gauge de Coulomb:
            ∇·A = 0
        """
        divA = self.fft.divergence(self.Ax, self.Ay, self.Az)
        divA_k = self.fft.fft(divA)

        Ax_k = self.fft.fft(self.Ax)
        Ay_k = self.fft.fft(self.Ay)
        Az_k = self.fft.fft(self.Az)

        Ax_k -= divA_k * self.fft.KX / self.fft.K2
        Ay_k -= divA_k * self.fft.KY / self.fft.K2
        Az_k -= divA_k * self.fft.KZ / self.fft.K2

        self.Ax = self.fft.ifft(Ax_k)
        self.Ay = self.fft.ifft(Ay_k)
        self.Az = self.fft.ifft(Az_k)

    # ------------------------------------------------------------
    # Projeções TE/TM
    # ------------------------------------------------------------

    def project_TE(self):
        if self.vector is None:
            return self.Ax, self.Ay, self.Az
        return self.vector.project_TE(self.Ax, self.Ay, self.Az)

    def project_TM(self):
        if self.vector is None:
            return self.Ax, self.Ay, self.Az
        return self.vector.project_TM(self.Ax, self.Ay, self.Az)

    # ------------------------------------------------------------
    # Acoplamento com campos de matéria
    # ------------------------------------------------------------

    def matter_current(self, psi):
        """
        Corrente de matéria:
            J = Im(psi* ∇ psi)
        """
        dx, dy, dz = self.fft.gradient(psi)
        Jx = (psi.conjugate() * dx).imag
        Jy = (psi.conjugate() * dy).imag
        Jz = (psi.conjugate() * dz).imag
        return Jx, Jy, Jz

    def couple_to_matter(self, psi, dt):
        """
        Acoplamento Maxwell–matéria:
            ∂t E = ∇ × B - J
        Aqui atualizamos apenas A via J.
        """
        Jx, Jy, Jz = self.matter_current(psi)
        Bx, By, Bz = self.magnetic_field()

        curlBx, curlBy, curlBz = self.fft.curl(Bx, By, Bz)

        self.Ax += dt * (curlBx - Jx)
        self.Ay += dt * (curlBy - Jy)
        self.Az += dt * (curlBz - Jz)

    # ------------------------------------------------------------
    # Dissipação Lindblad
    # ------------------------------------------------------------

    def apply_lindblad(self, L):
        if self.lindblad is None:
            return

        self.Ax += self.lindblad.dissipator(L, self.Ax)
        self.Ay += self.lindblad.dissipator(L, self.Ay)
        self.Az += self.lindblad.dissipator(L, self.Az)
        self.A0 += self.lindblad.dissipator(L, self.A0)

    # ------------------------------------------------------------
    # Energia eletromagnética
    # ------------------------------------------------------------

    def energy(self):
        Ex, Ey, Ez = self.electric_field()
        Bx, By, Bz = self.magnetic_field()

        E2 = np.abs(Ex)**2 + np.abs(Ey)**2 + np.abs(Ez)**2
        B2 = np.abs(Bx)**2 + np.abs(By)**2 + np.abs(Bz)**2

        return np.sum(E2 + B2) * self.grid.volume_element()

    # ------------------------------------------------------------
    # Info
    # ------------------------------------------------------------

    def info(self):
        return {
            "type": "GaugeFieldU1",
            "shape": self.grid.shape(),
            "energy": float(self.energy())
        }
