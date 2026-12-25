import numpy as np

class LindbladSpatial3D:
    """
    Dissipadores espaciais Lindblad em 3D:
      - difusão espacial
      - amortecimento espacial
      - dissipação anisotrópica
      - dissipação vetorial TE/TM
      - dissipação espectral UV/IR
      - dissipação não-Markoviana simples
      - aplicação a campos escalares, vetoriais e spinors

    Compatível com:
      Grid3D, FFT3D, VectorModes3D.
    """

    def __init__(self, grid, fft, vector_modes=None):
        self.grid = grid
        self.fft = fft
        self.vector = vector_modes

    # ------------------------------------------------------------
    # Operadores básicos
    # ------------------------------------------------------------

    def laplacian(self, psi):
        return self.fft.laplacian(psi)

    def gradient(self, psi):
        return self.fft.gradient(psi)

    def divergence(self, Fx, Fy, Fz):
        return self.fft.divergence(Fx, Fy, Fz)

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
    # Difusão espacial
    # ------------------------------------------------------------

    def diffusion(self, psi, gamma):
        """
        Difusão espacial:
            L = sqrt(gamma) ∇
        """
        dx, dy, dz = self.gradient(psi)

        def L(p):
            px, py, pz = self.gradient(p)
            return gamma * (px + py + pz)

        return self.dissipator(L, psi)

    # ------------------------------------------------------------
    # Amortecimento espacial
    # ------------------------------------------------------------

    def damping(self, psi, gamma):
        """
        Amortecimento espacial:
            L = sqrt(gamma) psi
        """
        def L(p):
            return gamma * p
        return self.dissipator(L, psi)

    # ------------------------------------------------------------
    # Dissipação anisotrópica
    # ------------------------------------------------------------

    def anisotropic(self, psi, gx, gy, gz):
        """
        Dissipação anisotrópica:
            L = (gx ∂x + gy ∂y + gz ∂z)
        """
        dx, dy, dz = self.gradient(psi)

        def L(p):
            px, py, pz = self.gradient(p)
            return gx*px + gy*py + gz*pz

        return self.dissipator(L, psi)

    # ------------------------------------------------------------
    # Dissipação vetorial TE/TM
    # ------------------------------------------------------------

    def dissipate_TE(self, Fx, Fy, Fz, gamma):
        if self.vector is None:
            return Fx, Fy, Fz

        Fx_TE, Fy_TE, Fz_TE = self.vector.project_TE(Fx, Fy, Fz)

        def L(F):
            return gamma * F

        return (
            self.dissipator(L, Fx_TE),
            self.dissipator(L, Fy_TE),
            self.dissipator(L, Fz_TE)
        )

    def dissipate_TM(self, Fx, Fy, Fz, gamma):
        if self.vector is None:
            return Fx, Fy, Fz

        Fx_TM, Fy_TM, Fz_TM = self.vector.project_TM(Fx, Fy, Fz)

        def L(F):
            return gamma * F

        return (
            self.dissipator(L, Fx_TM),
            self.dissipator(L, Fy_TM),
            self.dissipator(L, Fz_TM)
        )

    # ------------------------------------------------------------
    # Dissipação espectral UV/IR
    # ------------------------------------------------------------

    def dissipate_uv(self, psi, gamma, kmin):
        psi_k = self.fft.fft(psi)
        mask = self.fft.K2 > kmin**2
        psi_k *= np.exp(-gamma * mask)
        return self.fft.ifft(psi_k)

    def dissipate_ir(self, psi, gamma, kmax):
        psi_k = self.fft.fft(psi)
        mask = self.fft.K2 < kmax**2
        psi_k *= np.exp(-gamma * mask)
        return self.fft.ifft(psi_k)

    # ------------------------------------------------------------
    # Dissipação não-Markoviana simples
    # ------------------------------------------------------------

    def non_markov(self, psi, gamma, tau):
        """
        Dissipação não-Markoviana:
            L = gamma * exp(-|x|^2 / tau^2)
        """
        x, y, z = self.grid.X, self.grid.Y, self.grid.Z
        kernel = np.exp(-(x**2 + y**2 + z**2) / tau**2)

        def L(p):
            return gamma * kernel * p

        return self.dissipator(L, psi)

    # ------------------------------------------------------------
    # Aplicação a campos escalares
    # ------------------------------------------------------------

    def apply_scalar(self, psi, gamma_diff=0, gamma_damp=0):
        out = psi.copy()

        if gamma_diff > 0:
            out += self.diffusion(psi, gamma_diff)

        if gamma_damp > 0:
            out += self.damping(psi, gamma_damp)

        return out

    # ------------------------------------------------------------
    # Aplicação a campos vetoriais
    # ------------------------------------------------------------

    def apply_vector(self, Fx, Fy, Fz, gamma_TE=0, gamma_TM=0):
        outx, outy, outz = Fx, Fy, Fz

        if gamma_TE > 0:
            tx, ty, tz = self.dissipate_TE(Fx, Fy, Fz, gamma_TE)
            outx += tx
            outy += ty
            outz += tz

        if gamma_TM > 0:
            mx, my, mz = self.dissipate_TM(Fx, Fy, Fz, gamma_TM)
            outx += mx
            outy += my
            outz += mz

        return outx, outy, outz

    # ------------------------------------------------------------
    # Aplicação a spinors (2 componentes)
    # ------------------------------------------------------------

    def apply_spin(self, psi, gamma_diff=0, gamma_damp=0):
        out = psi.copy()
        for i in range(2):
            out[i] = self.apply_scalar(psi[i], gamma_diff, gamma_damp)
        return out

    # ------------------------------------------------------------
    # Aplicação a Majorana (4 componentes)
    # ------------------------------------------------------------

    def apply_majorana(self, psi, gamma_diff=0, gamma_damp=0):
        out = psi.copy()
        for i in range(4):
            out[i] = self.apply_scalar(psi[i], gamma_diff, gamma_damp)
        return out

    # ------------------------------------------------------------
    # Info
    # ------------------------------------------------------------

    def info(self):
        return {
            "type": "LindbladSpatial3D",
            "grid": self.grid.shape(),
            "fft": self.fft.KX.shape
        }
