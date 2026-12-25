class FFT3D:
    """
    Módulo FFT 3D completo:
      - FFT e iFFT 3D
      - operadores espectrais (grad, laplaciano, divergência, curl)
      - split-step para NLSE e Dirac
      - filtros espectrais
      - convoluções via FFT
      - utilidades para modos TE/TM e gauge U(1)

    Este módulo é independente do Grid3D, mas pode receber
    as malhas espectrais geradas por ele.
    """

    def __init__(self, Nx, Ny, Nz, dx, dy, dz):
        self.Nx = Nx
        self.Ny = Ny
        self.Nz = Nz
        self.dx = dx
        self.dy = dy
        self.dz = dz

        # frequências FFT
        self.kx = 2 * math.pi * np.fft.fftfreq(Nx, dx)
        self.ky = 2 * math.pi * np.fft.fftfreq(Ny, dy)
        self.kz = 2 * math.pi * np.fft.fftfreq(Nz, dz)

        # malhas espectrais
        self.KX, self.KY, self.KZ = np.meshgrid(self.kx, self.ky, self.kz, indexing="ij")

        # operador laplaciano espectral
        self.K2 = self.KX**2 + self.KY**2 + self.KZ**2
