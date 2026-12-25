import numpy as np

class LindbladSpin3D:
    """
    Dissipadores Lindblad para campos de spin 1/2 em 3D:
      - dissipação local
      - difusão espacial
      - dissipação anisotrópica
      - dissipação TE/TM via modos vetoriais
      - dissipação espectral UV/IR
      - dissipação não-Markoviana
      - dissipação acoplada ao gauge U(1)
      - dissipação acoplada ao Majorana
      - dissipação de coerência de spin (σx, σy, σz)

    Compatível com:
      SpinField3D, Grid3D, FFT3D, VectorModes3D.
    """

    def __init__(self, grid, fft, pauli_ops, vector_modes=None):
        self.grid = grid
        self.fft = fft
        self.pauli = pauli_ops
        self.vector = vector_modes

    # ------------------------------------------------------------
    # Dissipador genérico
    # ------------------------------------------------------------

    def dissipator(self, L, psi):
        """
        Dissipador Lindblad:
            D[psi] = L psi - 1/2 L†L psi
        """
        Lpsi = L(psi)
        LLpsi = L(Lpsi)
        return Lpsi - 0.5 * LLpsi

    # ------------------------------------------------------------
    # Dissipação local
    # ------------------------------------------------------------

    def local(self, psi, gamma):
        def L(p):
            return gamma * p
        return self.dissipator(L, psi)

    # ------------------------------------------------------------
    # Difusão espacial
    # ------------------------------------------------------------

    def diffusion(self, psi, gamma):
        def L(p):
            dx, dy, dz = self.fft.gradient(p)
            return gamma * (dx + dy + dz)
        return self.dissipator(L, psi)

    # ------------------------------------------------------------
    # Dissipação anisotrópica
    # ------------------------------------------------------------

    def anisotropic(self, psi, gx, gy, gz):
        def L(p):
            dx, dy, dz = self.fft.gradient(p)
            return gx*dx + gy*dy + gz*dz
        return self.dissipator(L, psi)

    # ------------------------------------------------------------
    # Dissipação espectral UV/IR
    # ------------------------------------------------------------

    def spectral_uv(self, psi, gamma, kmin):
        psi_k = self.fft.fft(psi)
        mask = self.fft.K2 > kmin**2
        psi_k *= np.exp(-gamma * mask)
        return self.fft.ifft(psi_k)

    def spectral_ir(self, psi, gamma, kmax):
        psi_k = self.fft.fft(psi)
        mask = self.fft.K2 < kmax**2
        psi_k *= np.exp(-gamma * mask)
        return self.fft.ifft(psi_k)

    # ------------------------------------------------------------
    # Dissipação não-Markoviana
    # ------------------------------------------------------------

    def non_markov(self, psi, gamma, tau):
        x, y, z = self.grid.X, self.grid.Y, self.grid.Z
        kernel = np.exp(-(x**2 + y**2 + z**2) / tau**2)

        def L(p):
            return gamma * kernel * p

        return self.dissipator(L, psi)

    # ------------------------------------------------------------
    # Dissipação TE/TM aplicada ao spin
    # ------------------------------------------------------------

    def dissipate_TE(self, psi, gamma):
        if self.vector is None:
            return psi

        Fx_TE, Fy_TE, Fz_TE = self.vector.project_TE(psi, psi, psi)

        def L(p):
            return gamma * p

        return self.dissipator(L, Fx_TE)

    def dissipate_TM(self, psi, gamma):
        if self.vector is None:
            return psi

        Fx_TM, Fy_TM, Fz_TM = self.vector.project_TM(psi, psi, psi)

        def L(p):
            return gamma * p

        return self.dissipator(L, Fx_TM)

    # ------------------------------------------------------------
    # Dissipação de coerência de spin (σx, σy, σz)
    # ------------------------------------------------------------

    def spin_coherence(self, psi, gamma, sigma):
        """
        Dissipação de coerência:
            L = sqrt(gamma) σ psi
        """
        def L(p):
            return gamma * self.pauli.apply(sigma, p)
        return self.dissipator(L, psi)

    def decohere_x(self, psi, gamma):
        return self.spin_coherence(psi, gamma, self.pauli.sx)

    def decohere_y(self, psi, gamma):
        return self.spin_coherence(psi, gamma, self.pauli.sy)

    def decohere_z(self, psi, gamma):
        return self.spin_coherence(psi, gamma, self.pauli.sz)

    # ------------------------------------------------------------
    # Dissipação acoplada ao gauge U(1)
    # ------------------------------------------------------------

    def gauge_coupled(self, psi, gauge, gamma):
        Ax, Ay, Az = gauge.Ax, gauge.Ay, gauge.Az

        def L(p):
            dx, dy, dz = self.fft.gradient(p)
            return gamma * (Ax*dx + Ay*dy + Az*dz)

        return self.dissipator(L, psi)

    # ------------------------------------------------------------
    # Dissipação acoplada ao Majorana
    # ------------------------------------------------------------

    def majorana_coupled(self, psi, majorana, gamma):
        """
        Dissipação acoplada ao campo Majorana:
            L = gamma * (psi_majorana · psi_spin)
        """
        def L(p):
            mix = 0
            for i in range(4):
                mix += majorana.psi[i].real
            return gamma * mix * p

        return self.dissipator(L, psi)

    # ------------------------------------------------------------
    # Aplicação ao spin (2 componentes)
    # ------------------------------------------------------------

    def apply(self, spin,
              gamma_local=0,
              gamma_diff=0,
              gamma_aniso=None,
              gamma_TE=0,
              gamma_TM=0,
              gamma_uv=None,
              gamma_ir=None,
              gamma_nonmarkov=None,
              gamma_coherence=None,
              gauge=None,
              majorana=None):

        psi = spin.psi.copy()

        for i in range(2):
            p = psi[i]

            if gamma_local > 0:
                p += self.local(p, gamma_local)

            if gamma_diff > 0:
                p += self.diffusion(p, gamma_diff)

            if gamma_aniso is not None:
                gx, gy, gz = gamma_aniso
                p += self.anisotropic(p, gx, gy, gz)

            if gamma_TE > 0:
                p += self.dissipate_TE(p, gamma_TE)

            if gamma_TM > 0:
                p += self.dissipate_TM(p, gamma_TM)

            if gamma_uv is not None:
                gamma, kmin = gamma_uv
                p += self.spectral_uv(p, gamma, kmin)

            if gamma_ir is not None:
                gamma, kmax = gamma_ir
                p += self.spectral_ir(p, gamma, kmax)

            if gamma_nonmarkov is not None:
                gamma, tau = gamma_nonmarkov
                p += self.non_markov(p, gamma, tau)

            if gamma_coherence is not None:
                gamma, sigma = gamma_coherence
                p += self.spin_coherence(p, gamma, sigma)

            if gauge is not None:
                p += self.gauge_coupled(p, gauge, gamma_local)

            if majorana is not None:
                p += self.majorana_coupled(p, majorana, gamma_local)

            psi[i] = p

        return psi

    # ------------------------------------------------------------
    # Info
    # ------------------------------------------------------------

    def info(self):
        return {
            "type": "LindbladSpin3D",
            "grid": self.grid.shape(),
            "fft": self.fft.KX.shape
        }
