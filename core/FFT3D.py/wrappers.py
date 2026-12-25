 # ------------------------------------------------------------
    # FFT wrappers
    # ------------------------------------------------------------

    def fft(self, psi):
        return np.fft.fftn(psi)

    def ifft(self, psi_k):
        return np.fft.ifftn(psi_k)

    def fft_shift(self, psi):
        return np.fft.fftshift(psi)

    def ifft_shift(self, psi):
        return np.fft.ifftshift(psi)
