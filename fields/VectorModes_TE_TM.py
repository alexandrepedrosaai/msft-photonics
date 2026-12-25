import numpy as np

class VectorModes3D:
    """
    Modos vetoriais 3D:
      - projeções TE/TM
      - decomposição longitudinal/transversal
      - filtros espectrais vetoriais
      - curl, div, grad vetorial
      - modos eletromagnéticos para campos gauge e spin

    Compatível com FFT3D e VectorOperators3D.
    """

    def __init__(self, fft):
        self.fft = fft

    # ------------------------------------------------------------
    # FFT wrappers
    # ------------------------------------------------------------

    def fft(self, F):
        return self.fft.fft(F)

    def ifft(self, Fk):
        return self.fft.ifft(Fk)

    # ------------------------------------------------------------
    # Operadores diferenciais vetoriais
    # ------------------------------------------------------------

    def gradient_scalar(self, psi):
        return self.fft.gradient(psi)

    def divergence(self, Fx, Fy, Fz):
        return self.fft.divergence(Fx, Fy, Fz)

    def curl(self, Fx, Fy, Fz):
        return self.fft.curl(Fx, Fy, Fz)

    def laplacian_scalar(self, psi):
        return self.fft.laplacian(psi)

    # ------------------------------------------------------------
    # Decomposição longitudinal/transversal
    # ------------------------------------------------------------

    def longitudinal(self, Fx, Fy, Fz):
        """
        Componente longitudinal:
            F_L = (k (k·F)) / |k|^2
        """
        divF = self.divergence(Fx, Fy, Fz)
        divF_k = self.fft.fft(divF)

        Fx_k = self.fft.fft(Fx)
        Fy_k = self.fft.fft(Fy)
        Fz_k = self.fft.fft(Fz)

        Fx_Lk = divF_k * self.fft.KX / self.fft.K2
        Fy_Lk = divF_k * self.fft.KY / self.fft.K2
        Fz_Lk = divF_k * self.fft.KZ / self.fft.K2

        return (
            self.fft.ifft(Fx_Lk),
            self.fft.ifft(Fy_Lk),
            self.fft.ifft(Fz_Lk)
        )

    def transverse(self, Fx, Fy, Fz):
        """
        Componente transversal:
            F_T = F - F_L
        """
        Fx_L, Fy_L, Fz_L = self.longitudinal(Fx, Fy, Fz)
        return Fx - Fx_L, Fy - Fy_L, Fz - Fz_L

    # ------------------------------------------------------------
    # Modos TE/TM
    # ------------------------------------------------------------

    def project_TE(self, Fx, Fy, Fz):
        """
        Modo TE:
            k · E = 0
        """
        divE = self.divergence(Fx, Fy, Fz)
        divE_k = self.fft.fft(divE)

        Fx_k = self.fft.fft(Fx)
        Fy_k = self.fft.fft(Fy)
        Fz_k = self.fft.fft(Fz)

        Fx_TE_k = Fx_k - divE_k * self.fft.KX / self.fft.K2
        Fy_TE_k = Fy_k - divE_k * self.fft.KY / self.fft.K2
        Fz_TE_k = Fz_k - divE_k * self.fft.KZ / self.fft.K2

        return (
            self.fft.ifft(Fx_TE_k),
            self.fft.ifft(Fy_TE_k),
            self.fft.ifft(Fz_TE_k)
        )

    def project_TM(self, Fx, Fy, Fz):
        """
        Modo TM:
            k × E ≠ 0
        """
        cx, cy, cz = self.curl(Fx, Fy, Fz)
        return cx, cy, cz

    # ------------------------------------------------------------
    # Filtros espectrais vetoriais
    # ------------------------------------------------------------

    def filter_uv(self, Fx, Fy, Fz, kmax):
        Fx_k = self.fft.fft(Fx)
        Fy_k = self.fft.fft(Fy)
        Fz_k = self.fft.fft(Fz)

        mask = self.fft.K2 < kmax**2

        return (
            self.fft.ifft(Fx_k * mask),
            self.fft.ifft(Fy_k * mask),
            self.fft.ifft(Fz_k * mask)
        )

    def filter_ir(self, Fx, Fy, Fz, kmin):
        Fx_k = self.fft.fft(Fx)
        Fy_k = self.fft.fft(Fy)
        Fz_k = self.fft.fft(Fz)

        mask = self.fft.K2 > kmin**2

        return (
            self.fft.ifft(Fx_k * mask),
            self.fft.ifft(Fy_k * mask),
            self.fft.ifft(Fz_k * mask)
        )

    def filter_band(self, Fx, Fy, Fz, kmin, kmax):
        Fx_k = self.fft.fft(Fx)
        Fy_k = self.fft.fft(Fy)
        Fz_k = self.fft.fft(Fz)

        mask = (self.fft.K2 > kmin**2) & (self.fft.K2 < kmax**2)

        return (
            self.fft.ifft(Fx_k * mask),
            self.fft.ifft(Fy_k * mask),
            self.fft.ifft(Fz_k * mask)
        )

    # ------------------------------------------------------------
    # Energia vetorial
    # ------------------------------------------------------------

    def energy(self, Fx, Fy, Fz):
        """
        Energia vetorial:
            E = ∫ |F|² dV
        """
        F2 = np.abs(Fx)**2 + np.abs(Fy)**2 + np.abs(Fz)**2
        return np.sum(F2) * self.grid.volume_element()

    # ------------------------------------------------------------
    # Aplicação a campos gauge e spin
    # ------------------------------------------------------------

    def apply_to_gauge(self, gauge):
        """
        Aplica projeções TE/TM ao campo gauge U(1).
        """
        Ax_TE, Ay_TE, Az_TE = self.project_TE(gauge.Ax, gauge.Ay, gauge.Az)
        Ax_TM, Ay_TM, Az_TM = self.project_TM(gauge.Ax, gauge.Ay, gauge.Az)
        return (Ax_TE, Ay_TE, Az_TE), (Ax_TM, Ay_TM, Az_TM)

    def apply_to_spin(self, spin):
        """
        Aplica projeções TE/TM ao campo de spin.
        """
        out_TE = np.zeros_like(spin.psi)
        out_TM = np.zeros_like(spin.psi)

        for i in range(2):
            Fx_TE, Fy_TE, Fz_TE = self.project_TE(spin.psi[i],
                                                  spin.psi[i],
                                                  spin.psi[i])
            Fx_TM, Fy_TM, Fz_TM = self.project_TM(spin.psi[i],
                                                  spin.psi[i],
                                                  spin.psi[i])
            out_TE[i] = Fx_TE
            out_TM[i] = Fx_TM

        return out_TE, out_TM

    # ------------------------------------------------------------
    # Info
    # ------------------------------------------------------------

    def info(self):
        return {
            "type": "VectorModes3D",
            "fft_shape": self.fft.KX.shape
        }
