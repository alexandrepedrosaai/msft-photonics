import numpy as np

class LindbladNonMarkov3D:
    """
    Dissipadores não‑Markovianos em 3D:
      - kernels espaciais com memória
      - convolução espectral
      - dissipação retardada
      - dissipação integral (histórico)
      - aplicação a campos escalares, vetoriais, spinors e gauge

    Compatível com:
      Grid3D, FFT3D, VectorModes3D.
    """

    def __init__(self, grid, fft, memory_steps=32):
        self.grid = grid
        self.fft = fft
        self.memory_steps = memory_steps

        # histórico temporal
        self.history = []

        # kernel espacial padrão
        x, y, z = grid.X, grid.Y, grid.Z
        self.kernel = np.exp(-(x**2 + y**2 + z**2) / (4 * grid.dx**2))

    # ------------------------------------------------------------
    # Atualização do histórico
    # ------------------------------------------------------------

    def push_history(self, field):
        """
        Armazena o campo no histórico.
        """
        self.history.append(field.copy())
        if len(self.history) > self.memory_steps:
            self.history.pop(0)

    # ------------------------------------------------------------
    # Kernel espacial
    # ------------------------------------------------------------

    def set_kernel_gaussian(self, sigma):
        x, y, z = self.grid.X, self.grid.Y, self.grid.Z
        self.kernel = np.exp(-(x**2 + y**2 + z**2) / sigma**2)

    def set_kernel_lorentzian(self, gamma):
        x, y, z = self.grid.X, self.grid.Y, self.grid.Z
        r2 = x**2 + y**2 + z**2
        self.kernel = 1.0 / (1.0 + gamma * r2)

    # ------------------------------------------------------------
    # Convolução espectral
    # ------------------------------------------------------------

    def spectral_convolution(self, psi, kernel):
        psi_k = self.fft.fft(psi)
        ker_k = self.fft.fft(kernel)
        return self.fft.ifft(psi_k * ker_k)

    # ------------------------------------------------------------
    # Dissipador não‑Markoviano
    # ------------------------------------------------------------

    def dissipator(self, psi, gamma):
        """
        Dissipador não‑Markoviano:
            D[psi] = ∫ K(t - τ) * psi(τ) dτ
        Aqui implementado como soma discreta.
        """
        if len(self.history) == 0:
            return np.zeros_like(psi)

        out = np.zeros_like(psi)

        # pesos temporais exponenciais
        weights = np.exp(-gamma * np.arange(len(self.history))[::-1])

        for w, past in zip(weights, self.history):
            conv = self.spectral_convolution(past, self.kernel)
            out += w * conv

        return out / np.sum(weights)

    # ------------------------------------------------------------
    # Dissipação retardada
    # ------------------------------------------------------------

    def delayed(self, psi, delay_steps, gamma):
        """
        Dissipação retardada:
            usa psi(t - delay)
        """
        if len(self.history) < delay_steps:
            return np.zeros_like(psi)

        past = self.history[-delay_steps]
        conv = self.spectral_convolution(past, self.kernel)
        return gamma * conv

    # ------------------------------------------------------------
    # Dissipação integral
    # ------------------------------------------------------------

    def integral(self, psi, gamma):
        """
        Integral temporal:
            ∫ psi(τ) dτ
        """
        if len(self.history) == 0:
            return np.zeros_like(psi)

        acc = np.zeros_like(psi)
        for past in self.history:
            acc += past

        conv = self.spectral_convolution(acc, self.kernel)
        return gamma * conv / len(self.history)

    # ------------------------------------------------------------
    # Aplicação a campos escalares
    # ------------------------------------------------------------

    def apply_scalar(self, psi, gamma_nm=0, gamma_delay=None, gamma_int=None):
        out = psi.copy()

        if gamma_nm > 0:
            out += self.dissipator(psi, gamma_nm)

        if gamma_delay is not None:
            gamma, delay = gamma_delay
            out += self.delayed(psi, delay, gamma)

        if gamma_int is not None:
            out += self.integral(psi, gamma_int)

        self.push_history(psi)
        return out

    # ------------------------------------------------------------
    # Aplicação a campos vetoriais
    # ------------------------------------------------------------

    def apply_vector(self, Fx, Fy, Fz,
                     gamma_nm=0,
                     gamma_delay=None,
                     gamma_int=None):

        outx = self.apply_scalar(Fx, gamma_nm, gamma_delay, gamma_int)
        outy = self.apply_scalar(Fy, gamma_nm, gamma_delay, gamma_int)
        outz = self.apply_scalar(Fz, gamma_nm, gamma_delay, gamma_int)

        return outx, outy, outz

    # ------------------------------------------------------------
    # Aplicação a spinors (2 componentes)
    # ------------------------------------------------------------

    def apply_spin(self, psi, gamma_nm=0, gamma_delay=None, gamma_int=None):
        out = psi.copy()
        for i in range(2):
            out[i] = self.apply_scalar(psi[i], gamma_nm, gamma_delay, gamma_int)
        return out

    # ------------------------------------------------------------
    # Aplicação a Majorana (4 componentes)
    # ------------------------------------------------------------

    def apply_majorana(self, psi, gamma_nm=0, gamma_delay=None, gamma_int=None):
        out = psi.copy()
        for i in range(4):
            out[i] = self.apply_scalar(psi[i], gamma_nm, gamma_delay, gamma_int)
        return out

    # ------------------------------------------------------------
    # Aplicação ao gauge U(1)
    # ------------------------------------------------------------

    def apply_gauge(self, gauge, gamma_nm=0, gamma_delay=None, gamma_int=None):
        Ax = self.apply_scalar(gauge.Ax, gamma_nm, gamma_delay, gamma_int)
        Ay = self.apply_scalar(gauge.Ay, gamma_nm, gamma_delay, gamma_int)
        Az = self.apply_scalar(gauge.Az, gamma_nm, gamma_delay, gamma_int)
        A0 = self.apply_scalar(gauge.A0, gamma_nm, gamma_delay, gamma_int)
        return Ax, Ay, Az, A0

    # ------------------------------------------------------------
    # Info
    # ------------------------------------------------------------

    def info(self):
        return {
            "type": "LindbladNonMarkov3D",
            "memory_steps": self.memory_steps,
            "kernel_shape": self.kernel.shape
        }
