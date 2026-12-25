import numpy as np

class LindbladVector3D:
    """
    Dissipadores Lindblad para campos vetoriais 3D:
      - dissipação local
      - difusão vetorial
      - dissipação anisotrópica
      - dissipação TE/TM via modos vetoriais
      - dissipação espectral UV/IR
      - dissipação não-Markoviana
      - dissipação acoplada ao gauge U(1)
      - dissipação acoplada ao spin ou Majorana

    Compatível com:
      Grid3D, FFT3D, VectorModes3D.
    """

    def __init__(self, grid, fft, vector_modes=None):
        self.grid = grid
        self.fft = fft
        self.vector = vector_modes

    # ------------------------------------------------------------
    # Dissipador genérico
    # ------------------------------------------------------------

    def dissipator(self, L, F):
        """
        Dissipador Lindblad:
            D[F] = L F - 1/2 L†L F
        """
        LF = L(F)
        LLF = L(LF)
        return LF - 0.5 * LLF

    # ------------------------------------------------------------
    # Dissipação local
    # ------------------------------------------------------------

    def local(self, F, gamma):
        def L(p):
            return gamma * p
        return self.dissipator(L, F)

    # ------------------------------------------------------------
    # Difusão vetorial
    # ------------------------------------------------------------

    def diffusion(self, Fx, Fy, Fz, gamma):
        def L(F):
            dx, dy, dz = self.fft.gradient(F)
            return gamma * (dx + dy + dz)
        return (
            self.dissipator(L, Fx),
            self.dissipator(L, Fy),
            self.dissipator(L, Fz)
        )

    # ------------------------------------------------------------
    # Dissipação anisotrópica
    # ------------------------------------------------------------

    def anisotropic(self, Fx, Fy, Fz, gx, gy, gz):
        def L(F):
            dx, dy, dz = self.fft.gradient(F)
            return gx*dx + gy*dy + gz*dz
        return (
            self.dissipator(L, Fx),
            self.dissipator(L, Fy),
            self.dissipator(L, Fz)
        )

    # ------------------------------------------------------------
    # Dissipação TE/TM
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

    def spectral_uv(self, F, gamma, kmin):
        Fk = self.fft.fft(F)
        mask = self.fft.K2 > kmin**2
        Fk *= np.exp(-gamma * mask)
        return self.fft.ifft(Fk)

    def spectral_ir(self, F, gamma, kmax):
        Fk = self.fft.fft(F)
        mask = self.fft.K2 < kmax**2
        Fk *= np.exp(-gamma * mask)
        return self.fft.ifft(Fk)

    # ------------------------------------------------------------
    # Dissipação não-Markoviana
    # ------------------------------------------------------------

    def non_markov(self, F, gamma, tau):
        x, y, z = self.grid.X, self.grid.Y, self.grid.Z
        kernel = np.exp(-(x**2 + y**2 + z**2) / tau**2)

        def L(p):
            return gamma * kernel * p

        return self.dissipator(L, F)

    # ------------------------------------------------------------
    # Dissipação acoplada ao gauge U(1)
    # ------------------------------------------------------------

    def gauge_coupled(self, Fx, Fy, Fz, gauge, gamma):
        Ax, Ay, Az = gauge.Ax, gauge.Ay, gauge.Az

        def L(F):
            dx, dy, dz = self.fft.gradient(F)
            return gamma * (Ax*dx + Ay*dy + Az*dz)

        return (
            self.dissipator(L, Fx),
            self.dissipator(L, Fy),
            self.dissipator(L, Fz)
        )

    # ------------------------------------------------------------
    # Dissipação acoplada ao spin (2 componentes)
    # ------------------------------------------------------------

    def spin_coupled(self, Fx, Fy, Fz, spin, gamma):
        def L(F):
            mix = spin.psi[0].real + spin.psi[1].real
            return gamma * mix * F
        return (
            self.dissipator(L, Fx),
            self.dissipator(L, Fy),
            self.dissipator(L, Fz)
        )

    # ------------------------------------------------------------
    # Dissipação acoplada ao Majorana (4 componentes)
    # ------------------------------------------------------------

    def majorana_coupled(self, Fx, Fy, Fz, majorana, gamma):
        def L(F):
            mix = sum(majorana.psi[i].real for i in range(4))
            return gamma * mix * F
        return (
            self.dissipator(L, Fx),
            self.dissipator(L, Fy),
            self.dissipator(L, Fz)
        )

    # ------------------------------------------------------------
    # Aplicação geral ao campo vetorial
    # ------------------------------------------------------------

    def apply(self, Fx, Fy, Fz,
              gamma_local=0,
              gamma_diff=0,
              gamma_aniso=None,
              gamma_TE=0,
              gamma_TM=0,
              gamma_uv=None,
              gamma_ir=None,
              gamma_nonmarkov=None,
              gauge=None,
              spin=None,
              majorana=None):

        outx, outy, outz = Fx.copy(), Fy.copy(), Fz.copy()

        if gamma_local > 0:
            outx += self.local(Fx, gamma_local)
            outy += self.local(Fy, gamma_local)
            outz += self.local(Fz, gamma_local)

        if gamma_diff > 0:
            dx, dy, dz = self.diffusion(Fx, Fy, Fz, gamma_diff)
            outx += dx; outy += dy; outz += dz

        if gamma_aniso is not None:
            gx, gy, gz = gamma_aniso
            ax, ay, az = self.anisotropic(Fx, Fy, Fz, gx, gy, gz)
            outx += ax; outy += ay; outz += az

        if gamma_TE > 0:
            tx, ty, tz = self.dissipate_TE(Fx, Fy, Fz, gamma_TE)
            outx += tx; outy += ty; outz += tz

        if gamma_TM > 0:
            mx, my, mz = self.dissipate_TM(Fx, Fy, Fz, gamma_TM)
            outx += mx; outy += my; outz += mz

        if gamma_uv is not None:
            gamma, kmin = gamma_uv
            outx += self.spectral_uv(Fx, gamma, kmin)
            outy += self.spectral_uv(Fy, gamma, kmin)
            outz += self.spectral_uv(Fz, gamma, kmin)

        if gamma_ir is not None:
            gamma, kmax = gamma_ir
            outx += self.spectral_ir(Fx, gamma, kmax)
            outy += self.spectral_ir(Fy, gamma, kmax)
            outz += self.spectral_ir(Fz, gamma, kmax)

        if gamma_nonmarkov is not None:
            gamma, tau = gamma_nonmarkov
            outx += self.non_markov(Fx, gamma, tau)
            outy += self.non_markov(Fy, gamma, tau)
            outz += self.non_markov(Fz, gamma, tau)

        if gauge is not None:
            gx, gy, gz = self.gauge_coupled(Fx, Fy, Fz, gauge, gamma_local)
            outx += gx; outy += gy; outz += gz

        if spin is not None:
            sx, sy, sz = self.spin_coupled(Fx, Fy, Fz, spin, gamma_local)
            outx += sx; outy += sy; outz += sz

        if majorana is not None:
            mx, my, mz = self.majorana_coupled(Fx, Fy, Fz, majorana, gamma_local)
            outx += mx; outy += my; outz += mz

        return outx, outy, outz

    # ------------------------------------------------------------
    # Info
    # ------------------------------------------------------------

    def info(self):
        return {
            "type": "LindbladVector3D",
            "grid": self.grid.shape(),
            "fft": self.fft.KX.shape
        }
