import numpy as np
import math


class Grid3D:
    """
    Grade cartesiana 3D com suporte a:
      - malha espacial (x,y,z)
      - malha espectral (kx,ky,kz)
      - operadores diferenciais via FFT
      - normalização e utilidades

    Usada por NLSE, Dirac, Gauge U(1), Lindblad e Majorana.
    """

    def __init__(self, Lx=20e-6, Ly=20e-6, Lz=20e-6, Nx=128, Ny=128, Nz=128):
        self.Lx = Lx
        self.Ly = Ly
        self.Lz = Lz
        self.Nx = Nx
        self.Ny = Ny
        self.Nz = Nz

        # coordenadas espaciais
        self.x = np.linspace(-Lx/2, Lx/2, Nx)
        self.y = np.linspace(-Ly/2, Ly/2, Ny)
        self.z = np.linspace(-Lz/2, Lz/2, Nz)

        # espaçamentos
        self.dx = self.x[1] - self.x[0]
        self.dy = self.y[1] - self.y[0]
        self.dz = self.z[1] - self.z[0]

        # malhas espaciais
        self.X, self.Y, self.Z = np.meshgrid(self.x, self.y, self.z, indexing="ij")

        # malhas espectrais (FFT)
        self.Kx = 2 * math.pi * np.fft.fftfreq(Nx, self.dx)
        self.Ky = 2 * math.pi * np.fft.fftfreq(Ny, self.dy)
        self.Kz = 2 * math.pi * np.fft.fftfreq(Nz, self.dz)

        self.KX, self.KY, self.KZ = np.meshgrid(self.Kx, self.Ky, self.Kz, indexing="ij")

        # operador laplaciano espectral
        self.K2 = self.KX**2 + self.KY**2 + self.KZ**2

    # ------------------------------------------------------------
    # utilidades
    # ------------------------------------------------------------

    def shape(self):
        return (self.Nx, self.Ny, self.Nz)

    def volume_element(self):
        return self.dx * self.dy * self.dz

    # ------------------------------------------------------------
    # operadores diferenciais via FFT
    # ------------------------------------------------------------

    def laplacian(self, psi):
        """
        ∇²ψ via FFT:
            FFT^{-1} [ -K² * FFT(ψ) ]
        """
        psi_k = np.fft.fftn(psi)
        return np.fft.ifftn(-self.K2 * psi_k)

    def gradient(self, psi):
        """
        grad ψ = (∂x ψ, ∂y ψ, ∂z ψ)
        via FFT:
            ∂x ψ = FFT^{-1}[ i*Kx * FFT(ψ) ]
        """
        psi_k = np.fft.fftn(psi)
        dpsi_dx = np.fft.ifftn(1j * self.KX * psi_k)
        dpsi_dy = np.fft.ifftn(1j * self.KY * psi_k)
        dpsi_dz = np.fft.ifftn(1j * self.KZ * psi_k)
        return dpsi_dx, dpsi_dy, dpsi_dz

    def divergence(self, Fx, Fy, Fz):
        """
        div F = ∂x Fx + ∂y Fy + ∂z Fz
        """
        Fx_k = np.fft.fftn(Fx)
        Fy_k = np.fft.fftn(Fy)
        Fz_k = np.fft.fftn(Fz)

        div_k = 1j*self.KX*Fx_k + 1j*self.KY*Fy_k + 1j*self.KZ*Fz_k
        return np.fft.ifftn(div_k)

    def curl(self, Fx, Fy, Fz):
        """
        rot F = ∇ × F
        """
        Fx_k = np.fft.fftn(Fx)
        Fy_k = np.fft.fftn(Fy)
        Fz_k = np.fft.fftn(Fz)

        cx = np.fft.ifftn(1j*self.KY*Fz_k - 1j*self.KZ*Fy_k)
        cy = np.fft.ifftn(1j*self.KZ*Fx_k - 1j*self.KX*Fz_k)
        cz = np.fft.ifftn(1j*self.KX*Fy_k - 1j*self.KY*Fx_k)

        return cx, cy, cz

    # ------------------------------------------------------------
    # normalização
    # ------------------------------------------------------------

    def normalize(self, psi):
        """
        Normalização L²:
            psi / sqrt( ∫ |psi|² dV )
        """
        norm = np.sqrt(np.sum(np.abs(psi)**2) * self.volume_element())
        return psi / norm

    # ------------------------------------------------------------
    # criação de estados iniciais
    # ------------------------------------------------------------

    def gaussian(self, sigma=5e-6):
        """
        pacote gaussiano 3D normalizado
        """
        r2 = self.X**2 + self.Y**2 + self.Z**2
        psi = np.exp(-r2 / (2*sigma**2))
        return self.normalize(psi)

    def plane_wave(self, kx=0, ky=0, kz=0):
        """
        onda plana e^{i(k·r)}
        """
        psi = np.exp(1j * (kx*self.X + ky*self.Y + kz*self.Z))
        return self.normalize(psi)

    # ------------------------------------------------------------
    # info
    # ------------------------------------------------------------

    def info(self):
        return {
            "Lx": self.Lx, "Ly": self.Ly, "Lz": self.Lz,
            "Nx": self.Nx, "Ny": self.Ny, "Nz": self.Nz,
            "dx": self.dx, "dy": self.dy, "dz": self.dz
        }
